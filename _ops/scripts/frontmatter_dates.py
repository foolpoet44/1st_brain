"""머리말 날짜 문지기 — 커밋 직전에 updated 를 "본문이 실제로 바뀐 날"로 맞춘다.

2026-12-23 신설. 규칙 원문은 .claude/rules/frontmatter-dates.md.
W51 검증에서 ax-internalization 은 본문이 4줄 늘었는데 updated 가 07-18 그대로라
주간 표(신규·갱신 집계)에서 빠졌다. 사람이든 에이전트든 날짜 칸을 손으로 고치는 일은
반드시 잊힌다. 그래서 "본문이 바뀌었는가"를 git 이 판정하고 날짜는 기계가 쓴다.

하는 일 (스테이징된 wiki/·projects/·outputs/ 아래 .md, _index.md 제외):
  1) HEAD 에 있던 파일이고 머리말 아래 본문이 바뀌었으면 → updated 를 오늘(KST)로.
     공백만 바뀐 경우와 머리말만 바뀐 경우는 그대로 둔다.
  2) 새 파일인데 updated 가 없으면 → created 값으로 채운다.
  3) 기존 파일의 created 가 바뀌었으면 → 경고만 출력한다(커밋은 막지 않는다).

왜 "스테이징된 판본"을 직접 고치나:
  작업 파일을 다시 git add 하면, 아직 스테이징하지 않은 다른 수정까지 커밋에 섞인다.
  그래서 고친 내용을 git 객체로 만들어 색인(index)의 그 파일 자리에만 끼워 넣고,
  작업 파일에는 같은 날짜 줄만 반영한다.

사용: python3 _ops/scripts/frontmatter_dates.py   (pre-commit 훅이 부른다)
종료 코드: 항상 0. 이 문지기가 고장 나도 밤 저장이 멈추면 안 되기 때문이다.
          문제는 FRONTMATTER_DATES_WARN / FRONTMATTER_DATES_ERROR 줄로 남긴다.
"""
import re
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

SCOPE = re.compile(r"^(wiki|projects|outputs)/.+\.md$")
KST = timezone(timedelta(hours=9))
# 머리말 최상위 줄 "key: value" (들여쓰기된 하위 항목은 건드리지 않는다)
KEY_LINE = re.compile(r"^(created|updated):[ \t]*(.*?)[ \t]*$")


class GitError(Exception):
    pass


def git(*args, input_bytes=None):
    """git 을 불러 출력(바이트)을 돌려준다. GIT_INDEX_FILE 등 환경은 그대로 물려받는다."""
    r = subprocess.run(["git", *args], input=input_bytes, capture_output=True)
    if r.returncode != 0:
        raise GitError(f"git {' '.join(args)}: {r.stderr.decode('utf-8', 'replace').strip()[:200]}")
    return r.stdout


def split_frontmatter(text):
    """(머리말 줄 목록, 본문 문자열)로 나눈다. 머리말이 없으면 (None, 전체)."""
    lines = text.splitlines(keepends=True)
    if not lines or lines[0].rstrip("\r\n") != "---":
        return None, text
    for i in range(1, len(lines)):
        if lines[i].rstrip("\r\n") in ("---", "..."):
            return lines[: i + 1], "".join(lines[i + 1 :])
    return None, text  # 닫는 줄이 없으면 머리말로 보지 않는다


def read_dates(fm_lines):
    """머리말에서 created·updated 값을 읽는다(따옴표는 벗긴다). 없으면 None."""
    found = {}
    for line in fm_lines or []:
        m = KEY_LINE.match(line.rstrip("\r\n"))
        if m:
            found[m.group(1)] = m.group(2).strip("'\"")
    return found.get("created"), found.get("updated")


def body_changed(old_body, new_body):
    """공백만 다른 경우는 바뀌지 않은 것으로 본다(띄어쓰기·빈 줄·줄 끝 공백)."""
    return " ".join(old_body.split()) != " ".join(new_body.split())


def set_updated(text, value):
    """머리말의 updated 값을 바꾼다. 칸이 없으면 created 바로 아래(없으면 머리말 끝)에 넣는다.
    원래 따옴표 모양은 지킨다. 머리말이 없는 파일은 건드리지 않고 None 을 돌려준다."""
    fm, body = split_frontmatter(text)
    if fm is None:
        return None
    nl = "\r\n" if fm[0].endswith("\r\n") else "\n"
    out, done, created_at = [], False, None
    for line in fm:
        m = KEY_LINE.match(line.rstrip("\r\n"))
        if m and m.group(1) == "updated" and not done:
            raw = m.group(2)
            q = raw[0] if raw[:1] in ("'", '"') and raw[-1:] == raw[:1] and len(raw) > 1 else ""
            out.append(f"updated: {q}{value}{q}{nl}")
            done = True
            continue
        if m and m.group(1) == "created":
            created_at = len(out)
        out.append(line)
    if not done:
        pos = created_at + 1 if created_at is not None else len(out) - 1  # 닫는 --- 바로 앞
        out.insert(pos, f"updated: {value}{nl}")
    return "".join(out) + body


def staged_entries():
    """스테이징된 변경 중 범위 안의 파일: (상태, HEAD 쪽 경로 또는 None, 새 경로)."""
    has_head = subprocess.run(["git", "rev-parse", "-q", "--verify", "HEAD"], capture_output=True).returncode == 0
    if not has_head:  # 첫 커밋: 색인에 있는 것이 모두 새 파일
        names = git("ls-files", "-z").decode("utf-8").split("\0")
        return [("A", None, p) for p in names if p and SCOPE.match(p) and Path(p).name != "_index.md"]
    raw = git("diff", "--cached", "--name-status", "-z", "-M", "--diff-filter=ACMR").decode("utf-8")
    parts = [p for p in raw.split("\0")]
    out, i = [], 0
    while i < len(parts) and parts[i]:
        status = parts[i]
        if status[0] in ("R", "C"):
            old, new = parts[i + 1], parts[i + 2]
            i += 3
        else:
            old = new = parts[i + 1]
            i += 2
        if not SCOPE.match(new) or Path(new).name == "_index.md":
            continue
        kind = status[0]
        out.append(("A" if kind in ("A", "C") else "M", None if kind in ("A", "C") else old, new))
    return out


def write_index(path, text):
    """고친 내용을 git 객체로 만들어 색인의 그 파일 자리에만 넣는다(모드는 그대로)."""
    mode = git("ls-files", "-s", "--", path).decode("utf-8").split()[0]
    sha = git("hash-object", "-w", "--stdin", input_bytes=text.encode("utf-8")).decode().strip()
    git("update-index", "--cacheinfo", f"{mode},{sha},{path}")


def mirror_worktree(path, value):
    """작업 파일에도 같은 updated 값을 반영한다. 그래야 커밋 뒤 '날짜가 되돌아간' 차이가 남지 않는다."""
    p = Path(path)
    if not p.is_file():
        return
    try:
        text = p.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return
    if read_dates(split_frontmatter(text)[0])[1] == value:
        return
    new = set_updated(text, value)
    if new is not None and new != text:
        p.write_text(new, encoding="utf-8")


def process(today):
    """스테이징된 파일을 돌며 규칙을 적용하고, 출력할 메시지 목록을 돌려준다."""
    msgs = []
    for kind, old_path, path in staged_entries():
        try:
            new_text = git("show", f":{path}").decode("utf-8")
        except (GitError, UnicodeDecodeError):
            continue
        new_fm, new_body = split_frontmatter(new_text)
        if new_fm is None:
            continue  # 머리말 없는 노트는 규칙 밖
        created, updated = read_dates(new_fm)

        if kind == "A":
            # 새 노트: updated 가 비어 있으면 created 로 채운다
            if not updated and created:
                fixed = set_updated(new_text, created)
                write_index(path, fixed)
                mirror_worktree(path, created)
                msgs.append(f"FRONTMATTER_DATES_FILL {path}: updated ← created {created}")
            continue

        try:
            old_text = git("show", f"HEAD:{old_path}").decode("utf-8")
        except (GitError, UnicodeDecodeError):
            continue
        old_fm, old_body = split_frontmatter(old_text)
        old_created, _ = read_dates(old_fm)

        if old_created and created != old_created:
            msgs.append(f"FRONTMATTER_DATES_WARN {path}: created 가 바뀜 {old_created} → {created} "
                        "(created 는 처음 저장한 날로 고정. 재작성이면 rewritten: 날짜를 쓰세요)")

        if body_changed(old_body, new_body) and updated != today:
            fixed = set_updated(new_text, today)
            write_index(path, fixed)
            mirror_worktree(path, today)
            msgs.append(f"FRONTMATTER_DATES_SET {path}: updated {updated or '(없음)'} → {today}")
    return msgs


def main():
    today = datetime.now(KST).strftime("%Y-%m-%d")
    try:
        for m in process(today):
            print(m)
    except Exception as e:  # 날짜 정리 실패가 커밋을 막으면 안 된다
        print(f"FRONTMATTER_DATES_ERROR {type(e).__name__}: {str(e)[:200]} — 날짜 정리 없이 계속합니다")
    return 0


if __name__ == "__main__":
    sys.exit(main())
