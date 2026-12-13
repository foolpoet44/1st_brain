#!/usr/bin/env python3
"""Acceptance tests for the step-1 memo handler.

Default: isolated temp store, exercises CLI + HTTP dedupe/pending/privacy.
--live: sends one realistic Telegram update to the real private store and
        leaves that memo as the step-1 smoke record.

Run:
  python3 scripts/test_memo_handler.py
  python3 scripts/test_memo_handler.py --live
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import memo_handler  # noqa: E402

CHAT_ID = 8432145059
LIVE_TEXT = (
    "1단계 스모크 테스트 — 입구는 빠르게, 출구는 신중하게. "
    "HR 메모에서 '저장됐다'와 '공유됐다'는 같은 말이 아니다. "
    "이 메시지는 실제 수신 경로를 확인하기 위한 것이며, 민감 정보는 담지 않았다."
)


def telegram_update(text: str, message_id: int, chat_id: int = CHAT_ID) -> dict:
    return {
        "update_id": message_id,
        "message": {
            "message_id": message_id,
            "from": {"id": chat_id, "is_bot": False, "first_name": "DK"},
            "chat": {"id": chat_id, "type": "private"},
            "date": int(time.time()),
            "text": text,
        },
    }


def start_server(outdir: Path, token: str | None = None):
    httpd = memo_handler.make_server(outdir, port=0, token=token)
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    return httpd, httpd.server_port


def post(port: int, payload: dict, token: str | None = None):
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    headers = {"Content-Type": "application/json; charset=utf-8"}
    if token:
        headers["X-Memo-Token"] = token
    request = urllib.request.Request(
        f"http://127.0.0.1:{port}/memo", data=body, headers=headers, method="POST"
    )
    try:
        with urllib.request.urlopen(request, timeout=3) as response:
            return response.status, json.loads(response.read())
    except urllib.error.HTTPError as exc:
        return exc.code, json.loads(exc.read())


def get_pending(port: int) -> dict:
    with urllib.request.urlopen(f"http://127.0.0.1:{port}/pending", timeout=3) as r:
        return json.loads(r.read())


def count_memos(root: Path) -> int:
    return len(list(root.rglob("*.md")))


class Report:
    def __init__(self) -> None:
        self.passed = 0
        self.failed = 0

    def check(self, name: str, condition: bool, detail: str = "") -> bool:
        if condition:
            self.passed += 1
            print(f"  PASS  {name}" + (f"  — {detail}" if detail else ""))
        else:
            self.failed += 1
            print(f"  FAIL  {name}" + (f"  — {detail}" if detail else ""))
        return condition


def run_cli(root: Path, report: Report) -> None:
    print("\n[CLI]")
    first = subprocess.run(
        [
            sys.executable,
            str(Path(__file__).resolve().parent / "memo_handler.py"),
            "--text",
            "CLI로 넣은 메모입니다.",
            "--outdir",
            str(root),
            "--source",
            "manual",
            "--client-id",
            "cli-1",
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    try:
        data = json.loads(first.stdout)
    except json.JSONDecodeError:
        data = {}
    report.check(
        "CLI 저장 성공",
        first.returncode == 0 and data.get("ok") is True,
        f"exit={first.returncode}",
    )
    report.check(
        "CLI 응답에 ID·경로·공개 여부 포함",
        all(key in data for key in ("id", "path", "public"))
        and data.get("public") is False
        and Path(data.get("path", "")).is_file(),
        f"id={data.get('id')}",
    )
    report.check("CLI 대기 건수 1", data.get("pending") == 1, f"pending={data.get('pending')}")

    duplicate = subprocess.run(
        [
            sys.executable,
            str(Path(__file__).resolve().parent / "memo_handler.py"),
            "--text",
            "CLI로 넣은 메모입니다.",
            "--outdir",
            str(root),
            "--source",
            "manual",
            "--client-id",
            "cli-2",
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    try:
        dup_data = json.loads(duplicate.stdout)
    except json.JSONDecodeError:
        dup_data = {}
    report.check(
        "CLI 재전송 중복 없음",
        duplicate.returncode == 0
        and dup_data.get("duplicate") is True
        and dup_data.get("id") == data.get("id")
        and dup_data.get("path") == data.get("path"),
        f"duplicate={dup_data.get('duplicate')}",
    )
    report.check("CLI 재전송 후 대기 건수 유지", dup_data.get("pending") == 1)


def run_http_flow(root: Path, report: Report) -> None:
    print("\n[HTTP / Telegram update]")
    httpd, port = start_server(root)
    try:
        baseline = get_pending(port)["pending"]
        report.check("시작 대기 건수 0", baseline == 0, f"pending={baseline}")

        message = "회의는 짧을수록 좋지만, 결론은 오래 남아야 한다."
        payload = telegram_update("/memo " + message, 1001)
        started = time.perf_counter()
        status, resp = post(port, payload)
        wall = time.perf_counter() - started

        report.check("새 메시지 저장 성공", status == 200 and resp.get("ok") is True)
        report.check(
            "1초 이내 저장 (핸들러 측정)",
            resp.get("latency_ms", 999999) < 1000,
            f"{resp.get('latency_ms')} ms",
        )
        report.check(
            "1초 이내 저장 (벽시계)",
            wall < 1.0,
            f"{wall * 1000:.1f} ms",
        )
        report.check(
            "응답에 ID·경로·공개 여부",
            all(key in resp for key in ("id", "path", "public"))
            and resp.get("public") is False
            and resp.get("visibility") == "private"
            and resp.get("status") == "inbox"
            and Path(resp.get("path", "")).is_file(),
            f"id={resp.get('id')}",
        )
        report.check(
            "본문 보존",
            message in Path(resp["path"]).read_text(encoding="utf-8"),
        )

        after_new = get_pending(port)["pending"]
        report.check("대기 건수 증가 0→1", after_new == 1, f"pending={after_new}")

        resend_payload = telegram_update("/memo " + message, 1002)  # 새 message_id, 같은 내용
        status2, resp2 = post(port, resend_payload)
        files_before_resend = count_memos(root)
        report.check(
            "재전송 중복 파일 없음",
            status2 == 200
            and resp2.get("duplicate") is True
            and resp2.get("id") == resp.get("id")
            and resp2.get("path") == resp.get("path"),
            f"duplicate={resp2.get('duplicate')}",
        )
        report.check(
            "재전송 후 대기 건수 유지",
            get_pending(port)["pending"] == 1,
        )
        report.check(
            "재전송 후 파일 수 불변",
            count_memos(root) == files_before_resend,
            f"files={count_memos(root)}",
        )

        second = "두 번째 메모: 대기 건수는 새 메모에서만 증가한다."
        status3, resp3 = post(port, telegram_update("/memo " + second, 1003))
        report.check(
            "새 메모 두 번째 → 대기 2",
            status3 == 200 and resp3.get("pending") == 2,
            f"pending={resp3.get('pending')}",
        )

        conflict_status, conflict = post(
            port,
            {
                "text": "같은 client id에 다른 내용.",
                "source": "manual",
                "client_id": "1001",
            },
        )
        report.check(
            "같은 client id + 다른 내용 → 충돌",
            conflict_status == 409 and conflict.get("ok") is False,
            f"status={conflict_status}",
        )
        report.check("충돌 후 대기 건수 유지", get_pending(port)["pending"] == 2)

        ignored_status, ignored = post(
            port, telegram_update("일반 대화는 저장하지 않는다.", 1004)
        )
        report.check(
            "/memo 없는 메시지는 무시",
            ignored_status == 200
            and ignored.get("ignored") is True
            and ignored.get("reason") == "missing_memo_command",
        )
        report.check("무시 후 대기 건수 유지", get_pending(port)["pending"] == 2)
    finally:
        httpd.shutdown()
        httpd.server_close()


def run_live(outdir: Path, report: Report) -> None:
    print("\n[LIVE 실제 사설 저장소]")
    outdir = outdir.expanduser().resolve()
    before = get_pending_from_cli(outdir)
    print(f"  저장소: {outdir}")
    print(f"  대기 전: {before}")

    httpd, port = start_server(outdir, token="live-test-token")
    try:
        started = time.perf_counter()
        status, resp = post(
            port,
            telegram_update("/memo " + LIVE_TEXT, 900001),
            token="live-test-token",
        )
        wall = time.perf_counter() - started
        print("\n  응답:")
        print(json.dumps(resp, ensure_ascii=False, indent=2))
        report.check("실제 메시지 저장 성공 또는 중복", status == 200 and resp.get("ok") is True)
        report.check(
            "응답에 ID·경로·공개 여부",
            all(key in resp for key in ("id", "path", "public"))
            and resp.get("public") is False
            and resp.get("visibility") == "private"
            and Path(resp.get("path", "")).is_file(),
            f"id={resp.get('id')}",
        )
        report.check(
            "1초 이내 (핸들러 측정)",
            resp.get("latency_ms", 999999) < 1000,
            f"{resp.get('latency_ms')} ms",
        )
        report.check(
            "1초 이내 (벽시계)",
            wall < 1.0,
            f"{wall * 1000:.1f} ms",
        )

        after = get_pending_from_cli(outdir)
        print(f"\n  대기 후: {after}")
        if resp.get("duplicate"):
            report.check(
                "이미 저장된 메시지 재전송 → 중복 없음/대기 유지",
                resp.get("duplicate") is True and after == before,
                f"before={before}, after={after}",
            )
        else:
            report.check(
                "대기 건수 증가",
                after == before + 1,
                f"before={before}, after={after}",
            )

        status2, resp2 = post(
            port,
            telegram_update("/memo " + LIVE_TEXT, 900002),  # 새 message_id, 같은 내용
            token="live-test-token",
        )
        report.check(
            "실제 저장소 재전송 → 중복 파일 없음",
            status2 == 200
            and resp2.get("duplicate") is True
            and resp2.get("id") == resp.get("id")
            and resp2.get("path") == resp.get("path"),
        )
        after2 = get_pending_from_cli(outdir)
        report.check("재전송 후 대기 유지", after2 == after, f"after={after2}")
    finally:
        httpd.shutdown()
        httpd.server_close()

    memo_path = Path(resp["path"])
    print("\n  저장된 파일:")
    print(f"  {memo_path}")
    print("\n  본문 앞부분:")
    print("\n".join("  " + line for line in memo_path.read_text(encoding="utf-8").splitlines()[:12]))


def get_pending_from_cli(outdir: Path) -> int:
    result = subprocess.run(
        [
            sys.executable,
            str(Path(__file__).resolve().parent / "memo_handler.py"),
            "--pending",
            "--outdir",
            str(outdir),
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    try:
        return int(json.loads(result.stdout)["pending"])
    except (json.JSONDecodeError, KeyError, TypeError):
        return -1


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--live", action="store_true", help="Use the real private store")
    parser.add_argument(
        "--outdir",
        type=Path,
        default=Path(
            os.environ.get(
                "CSP_MEMO_DIR",
                "/Users/dkmac/Desktop/@26/csp-private/memos",
            )
        ),
    )
    args = parser.parse_args()

    report = Report()
    print("=== CSP-Brain 1단계 메모 핸들러 수락 테스트 ===")

    if args.live:
        run_live(args.outdir, report)
    else:
        with tempfile.TemporaryDirectory(prefix="csp-memo-cli-") as tmp_cli:
            run_cli(Path(tmp_cli), report)
        with tempfile.TemporaryDirectory(prefix="csp-memo-http-") as tmp_http:
            run_http_flow(Path(tmp_http), report)

    print("\n" + "=" * 46)
    print(f"결과: {report.passed} 통과 / {report.failed} 실패")
    return 0 if report.failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())