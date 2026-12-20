"""볼트 주간 검진 — Dream Cycle LINT 단계의 숫자를 자동으로 뽑는다.

왜 만드는가:
  LINT(Protocol 3)는 사람이 말해야 돌아갔고, 그래서 10월 이후 정식 기록이 드물었다.
  매주 같은 자로 같은 숫자를 재면 "이번 주에 나아졌나"를 증감으로 볼 수 있다.

무엇을 재는가 (파일을 고치지 않고 읽기만 한다):
  1. 구조 채택률 — wiki/projects/Atoms 문서 중 Compiled Truth·Timeline·머리말·인식 상태 표시가 있는 수
  2. 고아 노트 — 들어오는 [[링크]]가 하나도 없는 지식 문서
  3. 깨진 링크 — 가리키는 문서가 볼트 어디에도 없는 [[링크]]
  4. 미처리 inbox — processed: true 표시가 없는 inbox 문서

어디에 쓰는가 (이 두 파일만 append 한다):
  - _ops/vault-health.jsonl : 한 주에 한 줄. 지난주 대비 증감 계산용
  - _ops/lint-log.md        : 사람이 읽는 주간 검진 요약

개인 영역(personal/, inbox/taste/)은 링크 해석에는 쓰지만, 그 안의 제목·경로는
보고서에 옮기지 않는다 (.claude/rules/personal-taste.md 외부 인용 금지).

사용법:
  python3 _ops/scripts/vault_health.py            # 측정 + 기록
  python3 _ops/scripts/vault_health.py --dry-run  # 측정만, 화면 출력
"""
import argparse
import collections
import json
import os
import re
import sys
from datetime import datetime, timedelta, timezone

KST = timezone(timedelta(hours=9))

# 링크를 "보내는 쪽"으로 검사할 영역. 외부 도구 사본(open-design 등)은 제외한다.
SOURCE_DIRS = ["wiki", "projects", "Atoms", "inbox", "outputs", "people",
               "decisions", "weekly", "moc", "Type", "templates", "_ops", "docs"]
# 어디서도 읽지 않는 경로 (Git 추적 제외 대용량 사본, 개인 영역)
SKIP_PREFIXES = ("projects/worldmonitor", "personal", "inbox/taste", ".git")
SKIP_PARTS = ("node_modules", "__pycache__")
# 구조 채택률·고아 노트를 재는 지식 영역
KNOWLEDGE_DIRS = ("wiki", "projects", "Atoms")

CODE_RE = re.compile(r"```.*?```|`[^`\n]*`", re.S)       # 코드 안의 [[ ]]는 링크가 아니다
LINK_RE = re.compile(r"\[\[([^\]|#^]+)")                 # [[대상|별칭#제목]] 에서 대상만
EPI_RE = re.compile(r"\[(confirmed|inferred|unknown)\]")
PROCESSED_RE = re.compile(r"^processed:\s*true\b", re.M)


def _skipped(rel):
    """이 상대 경로를 검사에서 뺄지 판단한다."""
    rel = rel.replace(os.sep, "/")
    if rel == ".":
        return False
    if any(rel == p or rel.startswith(p + "/") for p in SKIP_PREFIXES):
        return True
    return any(part in SKIP_PARTS for part in rel.split("/"))


def read_text(path):
    """파일을 읽는다. BOM(보이지 않는 표식)은 떼어 내고, 읽지 못하면 빈 문자열."""
    try:
        with open(path, encoding="utf-8-sig", errors="ignore") as f:
            return f.read()
    except OSError as e:
        print(f"[경고] 읽기 실패: {path} ({e})", file=sys.stderr)
        return ""


def collect_sources(root):
    """검사 대상 마크다운을 {상대경로: 본문}으로 모은다."""
    files = {}
    for top in SOURCE_DIRS:
        base = os.path.join(root, top)
        if not os.path.isdir(base):
            continue
        for dp, dn, fn in os.walk(base):
            rel_dir = os.path.relpath(dp, root)
            if _skipped(rel_dir):
                dn[:] = []
                continue
            for f in fn:
                if f.endswith(".md"):
                    rel = os.path.join(rel_dir, f).replace(os.sep, "/")
                    files[rel] = read_text(os.path.join(root, rel))
    return files


def parse_aliases(text):
    """머리말(frontmatter)의 aliases 를 읽는다. 옵시디언은 별칭으로도 링크를 해석한다."""
    if not text.startswith("---"):
        return []
    end = text.find("\n---", 3)
    if end == -1:
        return []
    fm = text[3:end]
    m = re.search(r"^aliases:\s*\[(.*?)\]\s*$", fm, re.M)       # aliases: [a, b]
    if m:
        return [a.strip().strip("'\"") for a in m.group(1).split(",") if a.strip()]
    m = re.search(r"^aliases:\s*\n((?:\s*-\s*.+\n?)+)", fm, re.M)  # aliases:\n  - a
    if m:
        return [ln.split("-", 1)[1].strip().strip("'\"") for ln in m.group(1).splitlines() if "-" in ln]
    return []


def build_name_index(root, sources):
    """링크 이름 → 실제 파일 목록. 볼트 전체(개인 영역 포함)를 해석 대상으로 삼는다.

    왜 전체인가: 링크가 '깨졌다'고 말하려면 볼트 어디에도 없어야 하기 때문이다.
    """
    index = collections.defaultdict(set)
    for dp, dn, fn in os.walk(root):
        rel_dir = os.path.relpath(dp, root).replace(os.sep, "/")
        if rel_dir.startswith(".git") or any(p in SKIP_PARTS for p in rel_dir.split("/")):
            dn[:] = []
            continue
        for f in fn:
            rel = f if rel_dir == "." else f"{rel_dir}/{f}"
            stem = os.path.splitext(f)[0]
            for key in (f, stem, os.path.splitext(rel)[0], rel):
                index[key.lower()].add(rel)
    for rel, text in sources.items():
        for alias in parse_aliases(text):
            index[alias.lower()].add(rel)
    return index


def resolve(target, index):
    """링크 대상 문자열을 파일 집합으로 바꾼다. 못 찾으면 빈 집합."""
    key = target.strip().lower().rstrip("/")
    for k in (key, key + ".md", os.path.basename(key), os.path.basename(key) + ".md"):
        if k in index:
            return index[k]
    return set()


def group_of(rel):
    """보고용 묶음 이름: wiki/concepts 처럼 두 단계, Atoms 같은 곳은 한 단계."""
    parts = rel.split("/")
    if parts[0] in ("wiki", "projects", "outputs", "inbox") and len(parts) > 2:
        return "/".join(parts[:2])
    return parts[0]


def measure(root):
    """볼트를 한 번 훑어 지표와 세부 목록을 돌려준다. 파일은 바꾸지 않는다."""
    sources = collect_sources(root)
    index = build_name_index(root, sources)

    inbound = collections.Counter()
    broken = collections.Counter()
    broken_src = collections.defaultdict(set)
    for rel, text in sources.items():
        for m in LINK_RE.finditer(CODE_RE.sub("", text)):
            hits = resolve(m.group(1), index)
            if hits:
                for h in hits:
                    if h != rel:          # 자기 자신을 가리키는 링크는 연결로 치지 않는다
                        inbound[h] += 1
            else:
                broken[m.group(1).strip()] += 1
                broken_src[m.group(1).strip()].add(rel)

    structure = {}
    orphans = collections.Counter()
    totals = collections.Counter()
    orphan_samples = []
    for rel, text in sorted(sources.items()):
        top = rel.split("/")[0]
        if top not in KNOWLEDGE_DIRS or os.path.basename(rel) == "_index.md":
            continue
        s = structure.setdefault(top, {"n": 0, "compiled_truth": 0, "timeline": 0,
                                       "frontmatter": 0, "epistemic": 0})
        s["n"] += 1
        s["compiled_truth"] += "## Compiled Truth" in text
        s["timeline"] += "## Timeline" in text
        s["frontmatter"] += text.startswith("---")
        s["epistemic"] += bool(EPI_RE.search(text))
        g = group_of(rel)
        totals[g] += 1
        if inbound[rel] == 0:
            orphans[g] += 1
            orphan_samples.append(rel)

    unprocessed = sorted(r for r, t in sources.items()
                         if r.startswith("inbox/") and not PROCESSED_RE.search(t[:3000]))

    by_src = collections.Counter()
    for srcs in broken_src.values():
        for s in srcs:
            by_src[group_of(s)] += 1

    return {
        "structure": structure,
        "orphans": dict(orphans),
        "orphan_totals": dict(totals),
        "orphan_samples": orphan_samples[:10],
        "broken_targets": len(broken),
        "broken_occurrences": sum(broken.values()),
        "broken_top": [{"target": t, "count": c, "example": sorted(broken_src[t])[0]}
                       for t, c in broken.most_common(10)],
        "broken_by_source": dict(by_src.most_common(8)),
        "inbox_unprocessed": unprocessed,
    }


def history_row(date, result):
    """jsonl 한 줄에 남길 요약. 세부 목록은 빼고 숫자만 남긴다."""
    return {
        "date": date,
        "structure": result["structure"],
        "orphans": result["orphans"],
        "orphan_totals": result["orphan_totals"],
        "broken_targets": result["broken_targets"],
        "broken_occurrences": result["broken_occurrences"],
        "inbox_unprocessed": len(result["inbox_unprocessed"]),
    }


def load_history(path):
    """기존 기록을 읽는다. 깨진 줄은 건너뛰고 경고만 남긴다."""
    rows = []
    if not os.path.exists(path):
        return rows
    with open(path, encoding="utf-8") as f:
        for i, line in enumerate(f, 1):
            line = line.strip()
            if not line:
                continue
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError:
                print(f"[경고] {path} {i}번째 줄을 읽지 못해 건너뜀", file=sys.stderr)
    return rows


def _delta(now, prev):
    """지난주 대비 증감 문구. 지난 기록이 없으면 빈 문자열."""
    if prev is None:
        return ""
    d = now - prev
    return " (지난번과 같음)" if d == 0 else f" (지난번보다 {d:+d})"


def render_report(date, result, prev):
    """lint-log 에 붙일 사람이 읽는 요약. 숫자마다 뜻을 함께 쓴다."""
    p = prev or {}
    st = result["structure"]
    lines = [f"\n## {date} 주간 볼트 검진 (자동, vault_health.py)\n"]

    lines.append("### 연결 상태")
    orph_total = sum(result["orphans"].values())
    know_total = sum(result["orphan_totals"].values())
    lines.append(f"- 지식 문서 {know_total}편 중 다른 문서가 한 번도 가리키지 않는 고아 노트는 "
                 f"{orph_total}편{_delta(orph_total, sum(p.get('orphans', {}).values()) if prev else None)}.")
    worst = sorted(result["orphans"].items(), key=lambda kv: -kv[1])[:3]
    if worst:
        lines.append("- 고아가 가장 많은 곳: " + ", ".join(
            f"`{g}` {c}/{result['orphan_totals'].get(g, c)}" for g, c in worst))
    lines.append(f"- 깨진 링크는 {result['broken_targets']}곳을 가리키며 모두 "
                 f"{result['broken_occurrences']}번 나온다"
                 f"{_delta(result['broken_occurrences'], p.get('broken_occurrences')) if prev else ''}.")
    if result["broken_top"]:
        lines.append("- 가장 많이 깨진 링크: " + ", ".join(
            f"`[[{b['target']}]]` {b['count']}번" for b in result["broken_top"][:5]))

    lines.append("\n### 문서 구조 (Compiled Truth / Timeline / 머리말 / 인식 상태 표시)")
    lines.append("| 영역 | 문서 | Compiled Truth | Timeline | 머리말 | 인식 표시 |")
    lines.append("| :-- | --: | --: | --: | --: | --: |")
    for top in KNOWLEDGE_DIRS:
        if top in st:
            s = st[top]
            lines.append(f"| {top} | {s['n']} | {s['compiled_truth']} | {s['timeline']} | "
                         f"{s['frontmatter']} | {s['epistemic']} |")

    n_inbox = len(result["inbox_unprocessed"])
    lines.append("\n### 미처리 inbox")
    lines.append(f"- 처리 표시가 없는 inbox 문서 {n_inbox}편"
                 f"{_delta(n_inbox, p.get('inbox_unprocessed')) if prev else ''}.")
    for rel in result["inbox_unprocessed"][:10]:
        lines.append(f"  - `{rel}`")

    lines.append("\n### 다음 확인")
    lines.append("- 깨진 링크 상위 항목은 대상 문서 이름을 맞추거나 머리말 aliases 로 이어 준다.")
    lines.append("- 고아가 많은 영역은 금요일 결재 항목으로 올려 위키 문서와 잇는다.")
    return "\n".join(lines) + "\n"


def write_outputs(root, date, result, dry_run=False):
    """기록 두 곳에 append 한다. 같은 날짜가 이미 있으면 다시 쓰지 않는다(재실행 안전)."""
    hist_path = os.path.join(root, "_ops", "vault-health.jsonl")
    log_path = os.path.join(root, "_ops", "lint-log.md")
    history = load_history(hist_path)
    prev = next((r for r in reversed(history) if r.get("date") != date), None)
    report = render_report(date, result, prev)

    if dry_run:
        print(report)
        return "dry-run"
    if any(r.get("date") == date for r in history):
        print(f"{date} 기록이 이미 있어 건너뜀")
        return "skipped"
    os.makedirs(os.path.dirname(hist_path), exist_ok=True)
    with open(hist_path, "a", encoding="utf-8") as f:
        f.write(json.dumps(history_row(date, result), ensure_ascii=False) + "\n")
    with open(log_path, "a", encoding="utf-8") as f:
        f.write(report)
    print(report)
    return "written"


def main(argv=None):
    ap = argparse.ArgumentParser(description="볼트 주간 검진 (읽기 측정 + 로그 append)")
    ap.add_argument("--root", default=os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")),
                    help="볼트 루트 (기본: 이 파일 기준 두 단계 위)")
    ap.add_argument("--date", default=datetime.now(KST).strftime("%Y-%m-%d"), help="기록 날짜 (KST)")
    ap.add_argument("--dry-run", action="store_true", help="기록하지 않고 화면에만 출력")
    args = ap.parse_args(argv)

    if not os.path.isdir(os.path.join(args.root, "wiki")):
        print(f"[오류] 볼트 루트가 아닌 것 같습니다: {args.root} (wiki/ 없음)", file=sys.stderr)
        return 2
    try:
        result = measure(args.root)
        write_outputs(args.root, args.date, result, dry_run=args.dry_run)
    except Exception as e:  # 주간 잡 전체를 멈추지 않도록, 원인만 남기고 실패 코드로 끝낸다
        print(f"[오류] 검진 실패: {type(e).__name__}: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
