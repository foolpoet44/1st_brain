#!/usr/bin/env python3
"""CSP-Brain memo intake: one atomic, private memo file per /memo message.

Design contract (step 1):
  * capture only — no wiki edit, no promotion, no publication
  * one file per memo, atomic write (temp + fsync + os.replace)
  * dedupe by normalized content hash and Telegram message id
  * response includes id, path, public/private flag, status, pending count
  * default store is outside the public git repository

Usage:
  python3 scripts/memo_handler.py --text "메모 내용"
  python3 scripts/memo_handler.py --update update.json
  python3 scripts/memo_handler.py --pending
  python3 scripts/memo_handler.py serve --host 127.0.0.1 --port 8765

Environment:
  CSP_MEMO_DIR    capture root (default: /Users/dkmac/Desktop/@26/csp-private/memos)
  CSP_MEMO_TOKEN  when set, HTTP writes require X-Memo-Token
"""
from __future__ import annotations

import argparse
import fcntl
import hashlib
import json
import os
import re
import sys
import tempfile
import time
import uuid
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

DEFAULT_MEMO_DIR = Path(
    os.environ.get("CSP_MEMO_DIR", "/Users/dkmac/Desktop/@26/csp-private/memos")
)
MAX_BODY_BYTES = 1_000_000
COMMAND_RE = re.compile(r"^/memo(?:@[A-Za-z0-9_]+)?(?:\s+([\s\S]*))?$", re.IGNORECASE)
META_KEYS = ("id", "status", "created", "source_ref", "content_hash", "processed")


def normalize_text(text: str) -> str:
    """Normalize for hashing only; the stored body stays raw."""
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    lines = [line.rstrip() for line in text.split("\n")]
    return "\n".join(lines).strip("\n")


def content_hash(text: str) -> str:
    digest = hashlib.sha256(normalize_text(text).encode("utf-8")).hexdigest()
    return f"sha256:{digest}"


def yaml_scalar(value: Any) -> str:
    """JSON string syntax is valid inside a YAML double-quoted scalar."""
    return json.dumps(value, ensure_ascii=False)


def build_memo(
    *,
    memo_id: str,
    created: datetime,
    source: str,
    source_ref: str | None,
    visibility: str,
    title: str,
    digest: str,
    body: str,
) -> str:
    lines = [
        "---",
        f"id: {yaml_scalar(memo_id)}",
        f"created: {yaml_scalar(created.isoformat())}",
        f"updated: {yaml_scalar(created.isoformat())}",
        f"source: {yaml_scalar(source)}",
        f"source_ref: {yaml_scalar(source_ref) if source_ref else 'null'}",
        'status: "inbox"',
        f"visibility: {yaml_scalar(visibility)}",
        'type: "memo"',
        f"title: {yaml_scalar(title)}",
        f"content_hash: {yaml_scalar(digest)}",
        "processed: false",
        'promoted_to: ""',
        "---",
        "",
        body,
        "",
    ]
    return "\n".join(lines)


def read_meta(path: Path) -> dict[str, Any]:
    """Read the small frontmatter we need; never parse the whole body."""
    try:
        head = path.read_text(encoding="utf-8")[:8192]
    except (OSError, UnicodeDecodeError):
        return {}

    def get(key: str) -> Any:
        match = re.search(rf"^{re.escape(key)}:\s*(.*)$", head, re.MULTILINE)
        if not match:
            return None
        raw = match.group(1).strip()
        if raw == "null":
            return None
        if len(raw) >= 2 and raw[0] == raw[-1] == '"':
            try:
                return json.loads(raw)
            except json.JSONDecodeError:
                return raw[1:-1]
        return raw

    return {key: get(key) for key in META_KEYS}


def write_atomic(path: Path, data: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    fd, tmp_name = tempfile.mkstemp(prefix=".tmp-", dir=path.parent)
    tmp = Path(tmp_name)
    try:
        os.fchmod(fd, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp, path)
    except BaseException:
        try:
            tmp.unlink()
        except OSError:
            pass
        raise


def find_existing(
    root: Path, digest: str, source_ref: str | None
) -> tuple[Path | None, str | None]:
    """Return (path, matched_field). Content hash wins; source_ref is fallback."""
    for path in root.rglob("*.md"):
        try:
            head = path.read_text(encoding="utf-8")[:8192]
        except (OSError, UnicodeDecodeError):
            continue
        if f"content_hash: {yaml_scalar(digest)}" in head:
            return path, "content_hash"
        if source_ref and f"source_ref: {yaml_scalar(source_ref)}" in head:
            return path, "source_ref"
    return None, None


def pending_stats(root: Path) -> tuple[int, datetime | None]:
    """Count unprocessed memos (status inbox) and find the oldest one."""
    count = 0
    oldest: datetime | None = None
    for path in root.rglob("*.md"):
        meta = read_meta(path)
        status = str(meta.get("status") or "").lower()
        processed = str(meta.get("processed") or "").lower() == "true"
        if status not in ("inbox", "pending") or processed:
            continue
        count += 1
        created_raw = meta.get("created")
        if not created_raw:
            continue
        try:
            created = datetime.fromisoformat(str(created_raw))
        except ValueError:
            continue
        if oldest is None or created < oldest:
            oldest = created
    return count, oldest


def verify_write(path: Path, memo_id: str, digest: str, body: str) -> bool:
    try:
        data = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return False
    head = data[:4096]
    return (
        f"id: {yaml_scalar(memo_id)}" in head
        and f"content_hash: {yaml_scalar(digest)}" in head
        and body in data
        and len(data.encode("utf-8")) > 0
    )


def append_log(root: Path, entry: dict[str, Any]) -> None:
    log_dir = root / "_log"
    log_dir.mkdir(parents=True, exist_ok=True, mode=0o700)
    log_path = log_dir / "captures.jsonl"
    with open(log_path, "a", encoding="utf-8") as handle:
        handle.write(json.dumps(entry, ensure_ascii=False, separators=(",", ":")) + "\n")
        handle.flush()
        os.fsync(handle.fileno())
    try:
        os.chmod(log_path, 0o600)
    except OSError:
        pass


def ingest_memo(
    text: str,
    *,
    source: str = "manual",
    source_ref: str | None = None,
    visibility: str = "private",
    title: str = "",
    outdir: Path = DEFAULT_MEMO_DIR,
    now: datetime | None = None,
) -> dict[str, Any]:
    started = time.perf_counter()
    now = now or datetime.now().astimezone()
    root = outdir.expanduser().resolve()
    body = text.strip("\n")
    digest = content_hash(body)

    def result(**fields: Any) -> dict[str, Any]:
        payload = {
            "ok": False,
            "latency_ms": round((time.perf_counter() - started) * 1000, 2),
            "received_at": now.isoformat(),
            "storage": "private-local",
            "public": False,
            "shared": False,
            "published": False,
        }
        payload.update(fields)
        return payload

    if not normalize_text(body):
        return result(error="empty_memo", message="메모 내용이 비어 있습니다.")

    root.mkdir(parents=True, exist_ok=True, mode=0o700)
    try:
        os.chmod(root, 0o700)
    except OSError:
        pass

    lock_path = root / ".lock"
    with open(lock_path, "a+", encoding="utf-8") as lock_handle:
        fcntl.flock(lock_handle.fileno(), fcntl.LOCK_EX)
        try:
            existing, matched = find_existing(root, digest, source_ref)
            if existing is not None:
                meta = read_meta(existing)
                if matched == "source_ref" and meta.get("content_hash") != digest:
                    return result(
                        ok=False,
                        error="idempotency_conflict",
                        message="같은 client id로 다른 내용이 들어왔습니다.",
                        id=meta.get("id"),
                        path=str(existing),
                        existing_content_hash=meta.get("content_hash"),
                    )
                count, oldest = pending_stats(root)
                return result(
                    ok=True,
                    duplicate=True,
                    id=meta.get("id"),
                    path=str(existing),
                    status=meta.get("status") or "inbox",
                    visibility=meta.get("visibility") or visibility,
                    content_hash=digest,
                    pending=count,
                    oldest=oldest.isoformat() if oldest else None,
                    bytes=existing.stat().st_size,
                    message="이미 저장된 메모입니다. 새 파일을 만들지 않았습니다.",
                )

            memo_id = f"{now.strftime('%Y%m%dT%H%M%S%z')}-{uuid.uuid4().hex[:12]}"
            short = memo_id.split("-")[-1][:8]
            target = root / now.strftime("%Y-%m") / (
                f"{now.strftime('%Y-%m-%d-%H%M%S')}-{short}.md"
            )
            suffix = 1
            while target.exists():
                target = target.with_name(f"{target.stem}-{suffix}.md")
                suffix += 1

            data = build_memo(
                memo_id=memo_id,
                created=now,
                source=source,
                source_ref=source_ref,
                visibility=visibility,
                title=title,
                digest=digest,
                body=body,
            )
            write_atomic(target, data)

            if not verify_write(target, memo_id, digest, body):
                return result(
                    ok=False,
                    error="write_verification_failed",
                    message="파일을 다시 읽지 못했습니다. 저장 상태를 확인해야 합니다.",
                    path=str(target),
                )

            append_log(
                root,
                {
                    "ts": now.isoformat(),
                    "result": "written",
                    "id": memo_id,
                    "path": str(target),
                    "source": source,
                    "source_ref": source_ref,
                    "visibility": visibility,
                    "content_hash": digest,
                    "chars": len(body),
                    "bytes": len(data.encode("utf-8")),
                },
            )
            count, oldest = pending_stats(root)
            return result(
                ok=True,
                duplicate=False,
                id=memo_id,
                path=str(target),
                status="inbox",
                visibility=visibility,
                content_hash=digest,
                pending=count,
                oldest=oldest.isoformat() if oldest else None,
                oldest_age_seconds=(
                    round((now - oldest).total_seconds()) if oldest else None
                ),
                bytes=len(data.encode("utf-8")),
                message="로컬 사설 저장소에 저장했습니다. 공유/게시된 것이 아닙니다.",
            )
        finally:
            fcntl.flock(lock_handle.fileno(), fcntl.LOCK_UN)


def extract_payload(data: Any) -> tuple[str | None, str, str | None, bool]:
    """Return (text, source, source_ref, is_telegram_update)."""
    if not isinstance(data, dict):
        return None, "manual", None, False

    message = data.get("message") or data.get("edited_message")
    if isinstance(message, dict):
        text = message.get("text")
        chat = message.get("chat") or {}
        message_id = message.get("message_id")
        source_ref = str(message_id) if message_id is not None else None
        return text, "telegram", source_ref, True

    if "text" in data:
        text = data.get("text")
        source_ref = data.get("client_id") or data.get("source_ref")
        return text, str(data.get("source", "manual")), (
            str(source_ref) if source_ref else None
        ), False

    return None, "manual", None, False


def memo_body_from(text: str | None, is_update: bool) -> tuple[str | None, str | None]:
    if text is None:
        return None, "no_text"
    if is_update and not COMMAND_RE.match(text):
        return None, "missing_memo_command"
    match = COMMAND_RE.match(text)
    body = match.group(1) if match else text
    return body, None


def make_handler(outdir: Path, token: str | None):
    class MemoHandler(BaseHTTPRequestHandler):
        server_version = "CSPMemo/1.0"

        def _send(self, code: int, payload: dict[str, Any]) -> None:
            body = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode(
                "utf-8"
            )
            self.send_response(code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self) -> None:  # noqa: N802
            if self.path == "/health":
                self._send(200, {"status": "ok", "service": "csp-memo"})
                return
            if self.path == "/pending":
                count, oldest = pending_stats(outdir)
                self._send(
                    200,
                    {
                        "ok": True,
                        "pending": count,
                        "oldest": oldest.isoformat() if oldest else None,
                    },
                )
                return
            self._send(404, {"ok": False, "error": "not_found"})

        def do_POST(self) -> None:  # noqa: N802
            if self.path != "/memo":
                self._send(404, {"ok": False, "error": "not_found"})
                return
            expected = os.environ.get("CSP_MEMO_TOKEN")
            if expected and self.headers.get("X-Memo-Token") != expected:
                self._send(401, {"ok": False, "error": "unauthorized"})
                return
            try:
                length = int(self.headers.get("Content-Length", "0"))
            except ValueError:
                self._send(400, {"ok": False, "error": "bad_content_length"})
                return
            if length <= 0:
                self._send(400, {"ok": False, "error": "empty_body"})
                return
            if length > MAX_BODY_BYTES:
                self._send(413, {"ok": False, "error": "body_too_large"})
                return
            raw = self.rfile.read(length)
            try:
                data = json.loads(raw)
            except json.JSONDecodeError:
                self._send(400, {"ok": False, "error": "invalid_json"})
                return

            text, source, source_ref, is_update = extract_payload(data)
            body, error = memo_body_from(text, is_update)
            if error:
                self._send(
                    200,
                    {
                        "ok": True,
                        "ignored": True,
                        "reason": error,
                        "message": "/memo 명령으로 시작하지 않은 메시지는 저장하지 않습니다.",
                    },
                )
                return
            if body is not None and not normalize_text(body):
                self._send(
                    400,
                    {
                        "ok": False,
                        "error": "empty_memo",
                        "message": "메모 내용이 비어 있습니다.",
                    },
                )
                return

            result = ingest_memo(
                body or "",
                source=source,
                source_ref=source_ref,
                outdir=outdir,
            )
            code = 200 if result.get("ok") else 409 if result.get("error") == "idempotency_conflict" else 400
            self._send(code, result)

    return MemoHandler


def make_server(
    outdir: Path, host: str = "127.0.0.1", port: int = 8765, token: str | None = None
) -> ThreadingHTTPServer:
    httpd = ThreadingHTTPServer((host, port), make_handler(outdir, token))
    httpd.outdir = outdir  # type: ignore[attr-defined]
    return httpd


def run_server(outdir: Path, host: str, port: int) -> int:
    token = os.environ.get("CSP_MEMO_TOKEN") or None
    httpd = make_server(outdir, host=host, port=port, token=token)
    print(
        f"memo handler listening on http://{host}:{httpd.server_port} "
        f"(private capture: {outdir})",
        flush=True,
    )
    print("capture only: no wiki edit, no promotion, no publication", flush=True)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        httpd.server_close()
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="CSP-Brain private memo capture")
    parser.add_argument("--text", help="Memo text, or '-' to read stdin")
    parser.add_argument("--update", help="Telegram update JSON file, or '-' for stdin")
    parser.add_argument("--outdir", type=Path, default=DEFAULT_MEMO_DIR)
    parser.add_argument("--source", default="manual", help="Source label")
    parser.add_argument("--client-id", help="Idempotency key (e.g. Telegram message_id)")
    parser.add_argument(
        "--visibility",
        choices=["private", "private-hold", "public-candidate"],
        default="private",
    )
    parser.add_argument("--title", default="")
    parser.add_argument("--serve", action="store_true", help="Run HTTP endpoint")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--pending", action="store_true", help="Show pending count")
    args = parser.parse_args()

    if args.serve:
        return run_server(args.outdir, args.host, args.port)

    if args.pending:
        count, oldest = pending_stats(args.outdir.expanduser().resolve())
        print(
            json.dumps(
                {
                    "ok": True,
                    "pending": count,
                    "oldest": oldest.isoformat() if oldest else None,
                    "outdir": str(args.outdir.expanduser().resolve()),
                },
                ensure_ascii=False,
                indent=2,
            )
        )
        return 0

    if args.update:
        raw = sys.stdin.read() if args.update == "-" else Path(args.update).read_text(
            encoding="utf-8"
        )
        try:
            data = json.loads(raw)
        except json.JSONDecodeError as exc:
            print(json.dumps({"ok": False, "error": "invalid_json", "detail": str(exc)}, ensure_ascii=False))
            return 2
        text, source, source_ref, is_update = extract_payload(data)
        body, error = memo_body_from(text, is_update)
        if error:
            print(json.dumps({"ok": True, "ignored": True, "reason": error}, ensure_ascii=False))
            return 0
        if body is not None and not normalize_text(body):
            print(json.dumps({"ok": False, "error": "empty_memo"}, ensure_ascii=False))
            return 2
        result = ingest_memo(
            body or "",
            source=source,
            source_ref=source_ref,
            outdir=args.outdir,
        )
    elif args.text is not None:
        text = sys.stdin.read() if args.text == "-" else args.text
        result = ingest_memo(
            text,
            source=args.source,
            source_ref=args.client_id,
            visibility=args.visibility,
            title=args.title,
            outdir=args.outdir,
        )
    else:
        parser.error("provide --text, --update, --serve, or --pending")

    print(json.dumps(result, ensure_ascii=False, indent=2))
    if not result.get("ok"):
        if result.get("error") == "idempotency_conflict":
            return 4
        if result.get("error") == "empty_memo":
            return 2
        return 3
    return 0


if __name__ == "__main__":
    raise SystemExit(main())