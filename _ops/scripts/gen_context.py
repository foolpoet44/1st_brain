"""세션용 컨텍스트 파일 생성기 — 지도(INDEX.md)와 현황판(NOW.md).

왜 필요한가 (2026-12-19 CSP 결정, outputs/drafts/2026-12-19_context-window-strategy.md):
저장소 전체는 어떤 컨텍스트 윈도우에도 들어가지 않는다. 그래서 LLM 이 세션을 시작할 때
"무엇이 어디 있는지"(지도)와 "지금 어떤 상태인지"(현황판)만 먼저 읽고, 필요한 문서만
골라 내려가게 한다. 지금까지는 세션마다 여러 파일을 열어 상황을 다시 맞췄는데,
같은 일을 하루 한 번만 해서 두 장으로 남겨 두는 것이다.

만드는 파일
- _ops/context/INDEX.md : wiki/·projects/·decisions/ 문서 한 줄 목록
- _ops/context/NOW.md   : 활성 프로젝트, 최근 변경, 수집 상태

요약 칸 규칙 (우선순위 순):
1. 문서 머리말의 summary:            — 표시 없음
2. 요약 장부의 confirmed 줄           — 표시 없음 (CSP 확인)
3. 요약 장부의 draft 줄               — ✎ (AI 초안, CSP 확인 전)
4. Compiled Truth(없으면 본문) 첫 문장 — ≈ (자동 발췌)

요약 장부(_ops/context/summaries.tsv)를 따로 두는 이유: 기존 문서 머리말에 요약을 써넣으면
그 문서가 "이번에 고친 문서"로 저장 기록에 잡힌다. 지식 관제탑은 저장 기록으로 문서의 나이를
세므로, 145편을 한꺼번에 고치면 "오래 손대지 않은 문서" 같은 건강 지표가 하루아침에 왜곡된다.

AI 를 부르지 않고 표준 라이브러리만 쓴다. 같은 입력이면 같은 결과가 나온다.
개인 영역(personal/, inbox/taste/)은 읽지도 싣지도 않는다.

실행: python3 _ops/scripts/gen_context.py   (어디서 실행해도 저장소 루트를 찾는다)
"""
import datetime as dt
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "_ops" / "context"
KST = dt.timezone(dt.timedelta(hours=9))

INDEX_GROUPS = [
    ("위키", "wiki/**/*.md"),
    ("프로젝트", "projects/*/README.md"),
    ("프로젝트 (단일 문서)", "projects/*.md"),
    ("결정", "decisions/*.md"),
]
PRIVATE_PREFIXES = ("personal/", "inbox/taste/")
SUMMARY_MAX = 90
RECENT_DAYS = 7
LEDGER = OUT / "summaries.tsv"
MARKS = {"fm": "", "confirmed": "", "draft": "✎ ", "auto": "≈ "}
DRIVE_WARN_DAYS = 3
# 요약이 아니라 출처·날짜를 적은 줄 — 자동 발췌에서 건너뛴다
META_LINE = re.compile(r"^(\(|（|(작성일|작성자|출처|원문|날짜|태그|관련|source|date)\s*[:：]|\d{4}-\d{2}-\d{2}\s*(신설|갱신|작성|생성))", re.I)


# ---------------------------------------------------------------------------
# 문서 읽기
# ---------------------------------------------------------------------------
def split_frontmatter(text):
    """(머리말 dict, 본문). 최상위 `key: value` 줄만 읽는다 — 요약에 필요한 칸은 모두 한 줄짜리다."""
    if not text.startswith("---"):
        return {}, text
    end = text.find("\n---", 3)
    if end < 0:
        return {}, text
    fm = {}
    for line in text[3:end].splitlines():
        m = re.match(r"^([A-Za-z_][\w-]*):\s*(.*)$", line)
        if m:
            fm[m.group(1)] = m.group(2).strip().strip("\"'")
    return fm, text[end + 4:].lstrip("\n")


def plain(s):
    """마크다운 장식을 걷어 한 줄 글로 만든다."""
    s = re.sub(r"\[\[([^\]|]+)\|([^\]]+)\]\]", r"\2", s)
    s = re.sub(r"\[\[([^\]]+)\]\]", lambda m: m.group(1).split("/")[-1], s)
    s = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", s)
    s = re.sub(r"\[(confirmed|inferred|unknown|disputed)\]", "", s)
    s = re.sub(r"[*_`>]", "", s)
    return re.sub(r"\s+", " ", s).strip()


def first_sentence(body):
    """Compiled Truth 가 있으면 그 안에서, 없으면 본문에서 첫 문장을 뽑는다."""
    m = re.search(r"^##\s*Compiled Truth\s*$(.*?)(?=^##\s|\Z)", body, re.M | re.S)
    region = m.group(1) if m else body
    for raw in region.splitlines():
        line = raw.strip()
        if not line or line.startswith(("#", "|", "---", "```", "<!--")):
            continue
        line = plain(re.sub(r"^([-*+]|\d+\.)\s+", "", line))
        if len(line) < 12 or META_LINE.match(line):
            continue
        sent = re.split(r"(?<=[.!?。])\s|(?<=다\.)", line, maxsplit=1)[0].strip()
        return clip(sent)
    return ""


def clip(s, n=SUMMARY_MAX):
    return s if len(s) <= n else s[: n - 1].rstrip() + "…"


def title_of(fm, body, path):
    if fm.get("title"):
        return plain(fm["title"])
    m = re.search(r"^#\s+(.+)$", body, re.M)
    return plain(m.group(1)) if m else path.stem


def describe(path):
    """INDEX 한 줄에 필요한 것: 제목, 성격(type·status·evidence), 요약, 자동 발췌 여부."""
    text = path.read_text(encoding="utf-8", errors="ignore")
    fm, body = split_frontmatter(text)
    if fm.get("summary"):
        summary, src = clip(plain(fm["summary"])), "fm"
    else:
        summary, src = first_sentence(body), "auto"
    meta = "·".join(x for x in (fm.get("type"), fm.get("status"), fm.get("evidence")) if x)
    return dict(title=title_of(fm, body, path), meta=meta, summary=summary, src=src, auto=src == "auto",
                status=fm.get("status", ""), updated=fm.get("updated", ""))


def load_ledger(path=LEDGER):
    """요약 장부: `경로<TAB>요약<TAB>상태(draft|confirmed)<TAB>날짜`. # 으로 시작하는 줄은 설명."""
    ledger = {}
    if not path.exists():
        return ledger
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        cols = line.split("\t")
        if len(cols) >= 3 and cols[1].strip() and cols[2].strip() in ("draft", "confirmed"):
            ledger[cols[0].strip()] = (clip(cols[1].strip()), cols[2].strip())
    return ledger


def is_private(rel):
    return rel.startswith(PRIVATE_PREFIXES)


def collect(root=ROOT, ledger=None):
    if ledger is None:
        ledger = load_ledger(root / "_ops" / "context" / "summaries.tsv")
    groups = []
    for label, pattern in INDEX_GROUPS:
        rows = []
        for p in sorted(root.glob(pattern)):
            rel = p.relative_to(root).as_posix()
            if is_private(rel) or p.name == "_index.md":
                continue
            row = dict(path=rel, **describe(p))
            if row["src"] == "auto" and rel in ledger:
                row["summary"], row["src"] = ledger[rel]
                row["auto"] = False
            rows.append(row)
        groups.append((label, rows))
    return groups


# ---------------------------------------------------------------------------
# INDEX.md
# ---------------------------------------------------------------------------
def render_index(groups, today):
    rows = [r for _, rs in groups for r in rs]
    count = {k: sum(1 for r in rows if r["src"] == k) for k in MARKS}
    out = [
        "# 지도 — 위키·프로젝트·결정 문서 한 줄 목록",
        "",
        f"> 자동 생성 {today} · `_ops/scripts/gen_context.py` · 직접 고치지 말 것. 요약을 고치려면 문서 머리말 `summary:` 또는 `_ops/context/summaries.tsv`.",
        f"> 문서 {len(rows)}편 · 확인된 요약 {count['fm'] + count['confirmed']}편 · ✎ AI 초안(확인 전) {count['draft']}편 · ≈ 자동 발췌 {count['auto']}편.",
        "> 쓰는 법: 여기서 읽을 문서를 고르고, 그 문서의 Compiled Truth 부터 읽는다.",
        "",
    ]
    for label, rs in groups:
        if not rs:
            continue
        out += [f"## {label} ({len(rs)})", ""]
        sub = None
        for r in rs:
            folder = r["path"].rsplit("/", 1)[0]
            if label == "위키" and folder != sub:
                sub = folder
                out += ["", f"### {folder}/"]
            meta = f" ({r['meta']})" if r["meta"] else ""
            mark = MARKS[r["src"]] if r["summary"] else ""
            summ = f" — {mark}{r['summary']}" if r["summary"] else ""
            out.append(f"- `{r['path']}` {r['title']}{meta}{summ}")
        out.append("")
    return "\n".join(out).replace("\n\n\n", "\n\n") + "\n"


# ---------------------------------------------------------------------------
# NOW.md
# ---------------------------------------------------------------------------
def recent_changes(changelog_text, today, days=RECENT_DAYS):
    """change-log 의 `## [YYYY-MM-DD] 제목 [태그]` 머리줄 중 최근 days 일 것만, 적힌 순서대로."""
    since = today - dt.timedelta(days=days)
    out = []
    for m in re.finditer(r"^## \[(\d{4}-\d{2}-\d{2})\]\s*(.+)$", changelog_text, re.M):
        try:
            d = dt.date.fromisoformat(m.group(1))
        except ValueError:
            continue
        if since <= d <= today:
            out.append((m.group(1), m.group(2).strip()))
    return out


def inbox_unprocessed(root=ROOT):
    n = 0
    for p in (root / "inbox").rglob("*.md"):
        rel = p.relative_to(root).as_posix()
        if is_private(rel):
            continue
        fm, _ = split_frontmatter(p.read_text(encoding="utf-8", errors="ignore"))
        if fm.get("processed", "").lower() != "true":
            n += 1
    return n


def read_json(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def render_now(groups, today, root=ROOT):
    out = [
        "# 현황판 — 세션을 시작할 때 먼저 읽는 한 장",
        "",
        f"> 자동 생성 {today} · `_ops/scripts/gen_context.py` · 직접 고치지 말 것.",
        "> 다음 단계: 주제가 정해지면 `_ops/context/INDEX.md` 에서 문서를 고르고 Compiled Truth 를 읽는다.",
        "",
    ]
    atlas = read_json(root / "atlas.json")
    lines = atlas.get("three_lines") or []
    if lines:
        out += [f"## 이번 주 세 줄 (지식 관제탑, {atlas.get('generated_at', '?')})", ""]
        out += [f"- {x}" for x in lines] + [""]

    out += ["## 프로젝트", ""]
    projects = dict(groups).get("프로젝트", [])
    active = [r for r in projects if r["status"] != "archived"]
    for r in active:
        upd = f", 갱신 {r['updated']}" if r["updated"] else ""
        mark = MARKS[r["src"]] if r["summary"] else ""
        out.append(f"- **{r['title']}** (`{r['path']}`, {r['status'] or '상태 미기재'}{upd}) — {mark}{r['summary'] or '요약 없음'}")
    out.append("")

    changes = recent_changes((root / "_ops" / "change-log.md").read_text(encoding="utf-8", errors="ignore")
                             if (root / "_ops" / "change-log.md").exists() else "", today)
    out += [f"## 최근 {RECENT_DAYS}일 변경 ({len(changes)}건, `_ops/change-log.md`)", ""]
    out += [f"- {d} {t}" for d, t in changes[:15]] or ["- 기록 없음"]
    if len(changes) > 15:
        out.append(f"- …외 {len(changes) - 15}건")
    out.append("")

    out += ["## 수집 상태", ""]
    out.append(f"- inbox 미처리 문서: {inbox_unprocessed(root)}편 (`processed: true` 없는 것, 취향 카드 제외)")
    state = read_json(root / "_ops" / "gdrive-state.json")
    last = state.get("last_run")
    if last:
        try:
            gap = (today - dt.date.fromisoformat(last)).days
            warn = f" ⚠ {gap}일째 멈춤" if gap > DRIVE_WARN_DAYS else ""
            out.append(f"- 드라이브 수집 마지막 실행: {last} ({gap}일 전){warn}, 점검 범위 시작일 {state.get('scope_since', '?')}")
        except ValueError:
            out.append(f"- 드라이브 수집 마지막 실행: {last}")
    weekly = sorted((root / "outputs" / "weekly").glob("[0-9][0-9][0-9][0-9]-W[0-9][0-9].md"))
    if weekly:
        out.append(f"- 최신 주간 다이제스트: `{weekly[-1].relative_to(root).as_posix()}`")
    out.append("- 금요일 결재 대기 수는 로컬 관제탑(localhost:8080/atlas.html)에서 확인한다 — 결재 초안은 저장소 밖에 있다.")
    out.append("")
    return "\n".join(out) + "\n"


def main():
    today = dt.datetime.now(KST).date()
    groups = collect()
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "INDEX.md").write_text(render_index(groups, today), encoding="utf-8")
    (OUT / "NOW.md").write_text(render_now(groups, today), encoding="utf-8")
    rows = [r for _, rs in groups for r in rs]
    c = {k: sum(1 for r in rows if r["src"] == k) for k in MARKS}
    print(f"context: INDEX {len(rows)} docs (frontmatter {c['fm']}, confirmed {c['confirmed']}, "
          f"draft {c['draft']}, auto {c['auto']}), NOW written")


if __name__ == "__main__":
    main()
