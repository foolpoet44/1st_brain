"""지식 관제탑(Knowledge Atlas) 데이터 생성기.

「CSP 위키 지층도」(얼마나·언제)와 「CSP 위키 테마 지형도」(무엇을)의 계산을
정해진 시간마다 다시 해서, 대시보드(atlas.html)가 늘 최신 값을 보이게 한다.

만드는 파일
- atlas.json (저장소 루트, 공개)        : GitHub Pages 의 atlas.html 이 읽는다
- _ops/web/atlas.json (공개 사본)       : 로컬 서버(localhost:8080)용
- _ops/web/atlas-local.json (비공개)    : 예약 작업 상태·결재 대기. .gitignore 의 *.json 규칙으로 저장소에 안 올라간다
- atlas.html (루트 사본)                : _ops/web/atlas.html 원본을 Pages 용으로 복사

AI 를 부르지 않는다. 같은 입력이면 늘 같은 결과가 나와 추세를 비교할 수 있고,
모델 종료 같은 바깥 사정으로 멈추지 않는다. 표준 라이브러리만 쓴다.

실행: python3 _ops/scripts/knowledge_atlas.py   (어디서 실행해도 저장소 루트를 스스로 찾는다)
"""
import collections
import datetime as dt
import json
import os
import pwd
import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from atlas_themes import KEYWORD_GROUPS, OVERRIDES, STRATA, THEMES, THRESHOLDS  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
WEB = ROOT / "_ops" / "web"
HOME = Path(pwd.getpwuid(os.getuid()).pw_dir)  # Hermes 가 HOME 을 바꿔도 실제 홈 폴더를 쓴다
JOBS_JSON = HOME / ".hermes" / "cron" / "jobs.json"
STAGE_A_OPS = HOME / "26" / "gpt_cowor" / "reports" / "stage-a-ops"
DAILY_BRIEFINGS = ["MONEY-FLOW", "HR-TECH", "IO-PSYCH"]
KW = {name: forms for _, group in KEYWORD_GROUPS for name, forms in group.items()}


# ---------------------------------------------------------------------------
# 공통 도구
# ---------------------------------------------------------------------------
def today():
    return dt.date.today()


def git(*args):
    """git 을 직접 호출한다. 셸을 거치지 않아 출력 축약 장치의 영향을 받지 않는다."""
    r = subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"git {' '.join(args[:2])} 실패: {r.stderr.strip()[:200]}")
    return r.stdout


def read(path):
    try:
        return Path(path).read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return ""


def frontmatter(text):
    if not text.startswith("---"):
        return "", text
    parts = text.split("\n---", 1)
    return (parts[0], parts[1]) if len(parts) == 2 else ("", text)


def stratum_of(date_str):
    for name, start, end in STRATA:
        if date_str >= start and (end is None or date_str <= end):
            return name
    return STRATA[0][0] if date_str < STRATA[0][1] else STRATA[-1][0]


def week_start(date_str):
    d = dt.date.fromisoformat(date_str)
    return (d - dt.timedelta(days=d.weekday())).isoformat()


# ---------------------------------------------------------------------------
# 1) 재료 수집
# ---------------------------------------------------------------------------
def git_events():
    """(날짜, 상태 A/M/D, 경로) 목록. 위키·브리핑 흐름 계산의 바탕."""
    out, day = [], None
    for line in git("log", "--name-status", "--format=@@%ad", "--date=short", "--no-renames").splitlines():
        if line.startswith("@@"):
            day = line[2:]
        elif line.strip():
            parts = line.split("\t")
            if len(parts) >= 2:
                out.append((day, parts[0][0], parts[-1]))
    return out


def uncommitted_wiki():
    """아직 저장하지 않은 위키 변경(로컬 실행 때 오늘 활동으로 센다)."""
    added, modified = set(), set()
    for line in git("status", "--porcelain", "--", "wiki").splitlines():
        code, path = line[:2], line[3:].strip().strip('"')
        if not path.endswith(".md"):
            continue
        (added if "?" in code or "A" in code else modified).add(path)
    return added, modified


def classify(text):
    t = text.lower()
    scores = {k: sum(t.count(w) for w in ws) for k, ws in THEMES.items()}
    return max(scores, key=scores.get) if any(scores.values()) else None


def wiki_docs(events, added_now, modified_now):
    first, last, touches = {}, {}, collections.Counter()
    for day, _, path in sorted(events):
        if path.startswith("wiki/") and path.endswith(".md"):
            first.setdefault(path, day)
            last[path] = day
            touches[path] += 1
    t0 = today().isoformat()
    docs = []
    for p in sorted(ROOT.glob("wiki/**/*.md")):
        rel = p.relative_to(ROOT).as_posix()
        text = read(p)
        fm, body = frontmatter(text)
        title = (re.search(r'^title:\s*["\']?(.+?)["\']?\s*$', fm, re.M) or [None, ""])[1] \
            or (re.search(r"^#\s+(.+)$", text, re.M) or [None, ""])[1] or p.stem
        m = re.search(r"^tags:\s*\[(.*?)\]", fm, re.M)
        if m:
            tags = [x.strip().strip("\"'").lower() for x in m.group(1).split(",") if x.strip()]
        else:
            mm = re.search(r"^tags:\s*\n((?:\s*-\s*.+\n)+)", fm + "\n", re.M)
            tags = [x.strip().strip("\"'").lower() for x in re.findall(r"-\s*(.+)", mm.group(1))] if mm else []
        theme = classify((title + " ") * 3 + " ".join(tags) * 2 + " " + body[:4000])
        for key, th in OVERRIDES.items():
            if key in title:
                theme = th
        born = first.get(rel) or (t0 if rel in added_now else None)
        touched = t0 if rel in modified_now or rel in added_now else last.get(rel)
        docs.append(dict(
            path=rel, name=p.stem, folder=rel.split("/")[1] if rel.count("/") > 1 else "(root)",
            title=title.strip(), theme=theme, born=born, touched=touched,
            touches=touches.get(rel, 0) + (1 if rel in modified_now else 0),
            # 경로가 붙은 링크([[wiki/concepts/x]])도 이름(x)으로 센다 — update_dashboard 와 같은 기준
            links=[l.strip().lower().rsplit("/", 1)[-1] for l in re.findall(r"\[\[([^\]|#]+)", text)],
            is_index=rel.endswith("_index.md"), text_lower=text.lower(),
        ))
    return docs


def briefings():
    """(날짜, 영역, 본문 소문자) 목록. 파일 이름의 날짜를 쓴다 — 저장일은 몰아서 올린 날이 섞인다."""
    out = []
    folder = ROOT / "outputs" / "briefings"
    for p in folder.glob("BRIEFING_*.md"):
        m = re.search(r"BRIEFING_([A-Z-]+)_(\d{4}-\d{2}-\d{2})\.md$", p.name)
        if m:
            out.append((m.group(2), m.group(1), read(p).lower()))
    return sorted(out)


def reflect_dates():
    out = []
    for p in (ROOT / "outputs" / "daily-reflect").glob("REFLECT_*.md"):
        m = re.search(r"REFLECT_(\d{4}-\d{2}-\d{2})", p.name)
        if m:
            out.append(m.group(1))
    return out


def health_history():
    rows = []
    for line in read(WEB / "history.jsonl").splitlines():
        try:
            h = json.loads(line)
            rows.append([h["date"], h["health"], h["stale"]])
        except (ValueError, KeyError):
            continue
    return rows


# ---------------------------------------------------------------------------
# 2) 계산 — 흐름(지층도)
# ---------------------------------------------------------------------------
def months_range(start="2026-04"):
    cur, end, out = dt.date.fromisoformat(start + "-01"), today().replace(day=1), []
    while cur <= end:
        out.append(cur.strftime("%Y-%m"))
        cur = (cur + dt.timedelta(days=32)).replace(day=1)
    return out


def flow_section(events, docs, brief, reflects, hist, added_now, modified_now):
    months = months_range()
    add, mod = collections.Counter(), collections.Counter()
    weekly = collections.defaultdict(lambda: [0, 0])
    for day, a, path in events:
        if path.startswith("wiki/") and path.endswith(".md") and a in "AM":
            (add if a == "A" else mod)[day[:7]] += 1
            weekly[week_start(day)][0 if a == "A" else 1] += 1
    t0 = today().isoformat()
    for _ in added_now:
        add[t0[:7]] += 1
        weekly[week_start(t0)][0] += 1
    for _ in modified_now:
        mod[t0[:7]] += 1
        weekly[week_start(t0)][1] += 1
    born = collections.Counter(d["born"][:7] for d in docs if d["born"])
    cum, run = [], 0
    for m in months:
        run += born[m]
        cum.append(run)
    bcount = collections.Counter(d[:7] for d, _, _ in brief)
    rcount = collections.Counter(d[:7] for d in reflects)
    # 주 목록은 빈 주도 0 으로 채운다 (멈춘 주가 보여야 한다)
    wk, start = [], dt.date.fromisoformat(week_start(min(weekly) if weekly else t0))
    while start <= today():
        k = start.isoformat()
        wk.append([k, weekly[k][0], weekly[k][1]])
        start += dt.timedelta(days=7)
    # 노화: 마지막 손질 이후 경과
    bins = [("0–14일", 0, 14), ("15–42일", 15, 42), ("43–90일", 43, 90), ("91–180일", 91, 180), ("180일 넘음", 181, 10**6)]
    ages = [(today() - dt.date.fromisoformat(d["touched"])).days for d in docs if d["touched"] and not d["is_index"]]
    aging = [[label, sum(1 for a in ages if lo <= a <= hi)] for label, lo, hi in bins]
    last_change = max((d["touched"] for d in docs if d["touched"]), default=None)
    return dict(
        months=months, cum=cum, wiki_add=[add[m] for m in months], wiki_mod=[mod[m] for m in months],
        briefing=[bcount[m] for m in months], reflect=[rcount[m] for m in months], weeks=wk,
        aging=aging, never_edited=sum(1 for d in docs if d["touches"] == 1 and not d["is_index"]),
        hist=hist, strata=[[n, s, e] for n, s, e in STRATA], last_wiki_change=last_change,
    )


# ---------------------------------------------------------------------------
# 3) 계산 — 내용(테마 지형도)
# ---------------------------------------------------------------------------
def content_section(docs, brief):
    core = [d for d in docs if not d["is_index"] and d["theme"]]
    names = [n for n, _, _ in STRATA]
    by_stratum = {n: collections.Counter() for n in names}
    for d in core:
        if d["born"]:
            by_stratum[stratum_of(d["born"])][d["theme"]] += 1
    # 브리핑 테마 비중: 각 브리핑 안에서 테마 핵심어 비율을 평균 (브리핑이 시작된 뒤 전체)
    share = collections.Counter()
    for _, _, text in brief:
        s = {k: sum(text.count(w) for w in ws) for k, ws in THEMES.items()}
        tot = sum(s.values()) or 1
        for k, v in s.items():
            share[k] += v / tot * 100
    brief_share = {k: round(share[k] / max(len(brief), 1), 1) for k in THEMES}
    first_brief = brief[0][0] if brief else "9999"
    late = [d for d in core if d["born"] and d["born"] >= first_brief]
    late_c = collections.Counter(d["theme"] for d in late)
    wiki_share = {k: round(late_c[k] / max(len(late), 1) * 100, 1) for k in THEMES}
    # 어휘 히트맵: 최근 6개월, 브리핑 한 편당 평균 등장 횟수
    bmonths = sorted({d[:7] for d, _, _ in brief})[-6:]
    n_by_m = collections.Counter(d[:7] for d, _, _ in brief)
    heat = {}
    for name, forms in KW.items():
        cnt = collections.Counter()
        for d, _, text in brief:
            if d[:7] in bmonths:
                cnt[d[:7]] += sum(text.count(f) for f in forms)
        heat[name] = [round(cnt[m] / n_by_m[m], 1) if n_by_m[m] else 0 for m in bmonths]
    wiki_kw = {}
    for name, forms in KW.items():
        concept = [d["title"] for d in docs if d["folder"] in ("concepts", "frameworks")
                   and any(f in (d["title"] + " " + d["name"]).lower() for f in forms)]
        wiki_kw[name] = dict(concept=bool(concept), mentions=sum(1 for d in docs if any(f in d["text_lower"] for f in forms)))
    # 테마 간 링크와 중심 문서
    theme_of = {d["name"].lower(): d["theme"] for d in docs if d["theme"]}
    links = collections.Counter()
    inbound = collections.Counter()
    for d in docs:
        for l in set(d["links"]):
            inbound[l] += 1
        if d["is_index"] or not d["theme"]:
            continue
        for l in d["links"]:
            t = theme_of.get(l)
            if t:
                links[tuple(sorted([d["theme"], t]))] += 1
    by_name = {d["name"].lower(): d for d in docs}
    hubs = [[n, by_name[k]["title"], by_name[k]["theme"], by_name[k]["born"]]
            for k, n in inbound.most_common(60) if k in by_name and not by_name[k]["is_index"]][:10]
    return dict(
        themes=list(THEMES), strata=names, wiki_st={n: dict(c) for n, c in by_stratum.items()},
        brief_share=brief_share, wiki_share=wiki_share, wiki_new=dict(late_c), first_brief=first_brief,
        heat_months=bmonths, heat=heat, kw_groups=[[g, list(kws)] for g, kws in KEYWORD_GROUPS],
        wiki_kw=wiki_kw, links=[[a, b, c] for (a, b), c in links.items()],
        doc_count=dict(collections.Counter(d["theme"] for d in core)), hubs=hubs, doc_total=len(core),
        brief_total=len(brief),
    )


# ---------------------------------------------------------------------------
# 4) 계산 — 행동(개념 후보·재소화 큐)
# ---------------------------------------------------------------------------
def concept_candidates(brief, wiki_kw, ref=None):
    """최근 4주에 급등했는데 위키에 개념 문서가 없는 어휘."""
    ref = ref or today()
    r0, p0 = (ref - dt.timedelta(days=28)).isoformat(), (ref - dt.timedelta(days=84)).isoformat()
    recent = [t for d, _, t in brief if d > r0]
    prior = [t for d, _, t in brief if p0 < d <= r0]
    out = []
    for name, forms in KW.items():
        rv = sum(sum(t.count(f) for f in forms) for t in recent) / max(len(recent), 1)
        pv = sum(sum(t.count(f) for f in forms) for t in prior) / max(len(prior), 1)
        if rv >= THRESHOLDS["candidate_min_recent"] and rv >= THRESHOLDS["candidate_growth"] * max(pv, 0.1) \
                and not wiki_kw.get(name, {}).get("concept"):
            out.append(dict(kw=name, recent=round(rv, 1), prior=round(pv, 1), mentions=wiki_kw.get(name, {}).get("mentions", 0)))
    return sorted(out, key=lambda x: -x["recent"])


def reheat_queue(docs, hubs):
    """많이 기대는 중심 문서인데 6주 넘게 손대지 않은 것 — 다시 손볼 순서."""
    hub_n = {h[1]: h[0] for h in hubs}
    rows = []
    for d in docs:
        if d["title"] in hub_n and d["touched"]:
            days = (today() - dt.date.fromisoformat(d["touched"])).days
            if days > 42:
                rows.append(dict(title=d["title"], days=days, inbound=hub_n[d["title"]], theme=d["theme"]))
    return sorted(rows, key=lambda r: -(r["days"] * r["inbound"]))[:6]


# ---------------------------------------------------------------------------
# 5) 신호등 (판정 규칙은 여기 한 곳에만 둔다)
# ---------------------------------------------------------------------------
def signal_digest(days_since):
    if days_since is None:
        return "gray"
    if days_since >= THRESHOLDS["digest_red_days"]:
        return "red"
    return "yellow" if days_since >= THRESHOLDS["digest_yellow_days"] else "green"


def signal_health(delta):
    if delta is None:
        return "gray"
    if delta < -THRESHOLDS["health_red_drop"]:  # "3점 넘게" 떨어지면 빨강
        return "red"
    return "yellow" if delta < 0 else "green"


def signal_approval(ages):
    if not ages:
        return "green"
    return "red" if max(ages) > THRESHOLDS["approval_red_days"] else "yellow"


def signal_collect(missing_briefings, reflect_ok, failed_jobs):
    problems = len(missing_briefings) + (0 if reflect_ok else 1)
    if failed_jobs or problems >= 2:
        return "red"
    return "yellow" if problems == 1 else "green"


# ---------------------------------------------------------------------------
# 6) 로컬 전용 — 예약 작업·결재 대기 (내 컴퓨터에서만 읽힌다)
# ---------------------------------------------------------------------------
def pending_applicable(plan_path):
    """초안의 적용 가능 항목 중 원문에 아직 처리 완료(processed: true)가 없는 것의 수."""
    try:
        items = json.loads(Path(plan_path).read_text(encoding="utf-8")).get("items", [])
    except (ValueError, OSError):
        return 0
    n = 0
    for it in items:
        if it.get("applicable") and it.get("decision") in ("new", "merge"):
            fm, _ = frontmatter(read(ROOT / it.get("source", "")))
            if not re.search(r"^processed:\s*true", fm, re.M):
                n += 1
    return n


def local_section():
    if not JOBS_JSON.exists():
        return None
    now = dt.datetime.now()
    t0, yday = now.date().isoformat(), (now.date() - dt.timedelta(days=1)).isoformat()
    jobs = []
    try:
        data = json.loads(JOBS_JSON.read_text(encoding="utf-8"))
        for j in data.get("jobs", []):
            if j.get("enabled"):
                jobs.append(dict(name=j.get("name"), status=j.get("last_status"),
                                 last_run=(j.get("last_run_at") or "")[:16].replace("T", " "),
                                 error=(str(j.get("last_error") or ""))[:140]))
    except (ValueError, OSError) as e:
        jobs.append(dict(name="jobs.json", status="error", last_run="", error=str(e)[:140]))
    failed = [j for j in jobs if j["status"] not in (None, "ok")]
    # 브리핑은 08:00~08:30 에 쓰이므로 08:45 전에는 "아직 대기"로 본다
    due = now.hour * 60 + now.minute >= 8 * 60 + 45
    missing = [d for d in DAILY_BRIEFINGS
               if due and not (ROOT / "outputs" / "briefings" / f"BRIEFING_{d}_{t0}.md").exists()]
    reflect_ok = any((ROOT / "outputs" / "daily-reflect").glob(f"REFLECT_{yday}*.md"))
    waiting = []
    for plan in STAGE_A_OPS.glob("*-auto/plan.json"):
        folder = plan.parent
        try:
            age = (now.date() - dt.date.fromisoformat(folder.name[:10])).days
            applicable = json.loads(plan.read_text(encoding="utf-8")).get("applicable") or 0
        except (ValueError, OSError):
            continue
        if age > 30 or applicable <= 0 or list(folder.glob("apply*.json")):
            continue
        pending = pending_applicable(plan)
        if pending:  # 같은 자료가 다른 초안으로 이미 적용됐으면 대기로 세지 않는다
            waiting.append(dict(day=folder.name[:10], applicable=pending, age=age))
    waiting.sort(key=lambda w: -w["age"])
    return dict(
        generated_at=now.strftime("%Y-%m-%d %H:%M"),
        jobs=jobs, failed=[j["name"] for j in failed], missing_briefings=missing, briefings_due=due,
        reflect_yesterday=reflect_ok, waiting=waiting,
        signals=dict(collect=signal_collect(missing, reflect_ok, failed),
                     approval=signal_approval([w["age"] for w in waiting])),
    )


# ---------------------------------------------------------------------------
# 7) 오늘의 세 줄 — 규칙으로 쓴다 (AI 를 부르지 않는다)
# ---------------------------------------------------------------------------
def three_lines(flow, candidates, health_now, health_delta, local=None):
    weeks = flow["weeks"][-1:] if flow["weeks"] else []
    week_add = sum(w[1] for w in weeks)
    week_mod = sum(w[2] for w in weeks)
    last = flow["last_wiki_change"]
    days = (today() - dt.date.fromisoformat(last)).days if last else None
    lines = []
    if local:  # 로컬 화면: 수집+위키 한 줄, 결재 한 줄, 어휘 한 줄
        if not local["briefings_due"]:
            first = "오늘 아침 브리핑은 아직 작성 시간 전이다."
        elif local["missing_briefings"]:
            first = f"오늘 브리핑 {len(local['missing_briefings'])}편이 아직 없다."
        else:
            first = "오늘 브리핑 3편이 모두 들어왔다."
        if local["failed"]:
            first += f" 예약 작업 {len(local['failed'])}개가 실패 상태다."
    if week_add or week_mod:
        wiki_line = f"이번 주 위키는 새 문서 {week_add}편, 고친 문서 {week_mod}편이다."
    elif days is not None:
        wiki_line = f"이번 주 위키 변경은 아직 없다. 마지막 변경은 {days}일 전이다."
    else:
        wiki_line = ""
    lines.append(f"{first} {wiki_line}".strip() if local else wiki_line)
    if local:
        w = local["waiting"]
        lines.append(f"결재를 기다리는 초안이 {len(w)}개, 가장 오래된 것이 {w[0]['age']}일째다." if w
                     else "결재를 기다리는 초안은 없다.")
    elif health_now is not None:
        trend = "지난주와 같다" if not health_delta else (f"지난주보다 {abs(health_delta)}점 " + ("올랐다" if health_delta > 0 else "내렸다"))
        lines.append(f"위키 건강 점수는 {health_now}점으로 {trend}.")
    if candidates:
        c = candidates[0]
        lines.append(f"최근 4주 브리핑에서 \"{c['kw']}\"가 크게 늘었는데, 위키에는 이를 정의한 개념 문서가 없다.")
    else:
        lines.append("최근 4주 동안 새로 급등한 어휘는 없다.")
    return [l for l in lines if l][:3]


# ---------------------------------------------------------------------------
# 8) 조립과 저장
# ---------------------------------------------------------------------------
def build():
    events = git_events()
    added_now, modified_now = uncommitted_wiki()
    docs = wiki_docs(events, added_now, modified_now)
    brief = briefings()
    hist = health_history()
    flow = flow_section(events, docs, brief, reflect_dates(), hist, added_now, modified_now)
    content = content_section(docs, brief)
    cands = concept_candidates(brief, content["wiki_kw"])
    health_now = hist[-1][1] if hist else None
    health_delta = (hist[-1][1] - hist[-8][1]) if len(hist) >= 8 else None
    last = flow["last_wiki_change"]
    days = (today() - dt.date.fromisoformat(last)).days if last else None
    public = dict(
        version=1, generated_at=dt.datetime.now().strftime("%Y-%m-%d %H:%M"),
        signals=dict(digest=signal_digest(days), health=signal_health(health_delta)),
        summary=dict(wiki_total=content["doc_total"], days_since_wiki_change=days,
                     health=health_now, health_delta=health_delta),
        three_lines=three_lines(flow, cands, health_now, health_delta),
        flow=flow, content=content,
        actions=dict(candidates=cands, reheat=reheat_queue(docs, content["hubs"])),
    )
    local = local_section()
    if local:
        local["three_lines"] = three_lines(flow, cands, health_now, health_delta, local)
    return public, local


def write_json(path, data):
    tmp = Path(str(path) + ".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    os.replace(tmp, path)  # 쓰는 도중의 반쪽 파일을 화면이 읽지 않게 한 번에 교체


def main():
    try:
        public, local = build()
    except Exception as e:  # 계산이 실패해도 이전 대시보드 파일은 그대로 둔다
        print(f"❌ atlas 계산 실패: {e}")
        return 1
    write_json(ROOT / "atlas.json", public)
    write_json(WEB / "atlas.json", public)
    if local:
        write_json(WEB / "atlas-local.json", local)
    src = WEB / "atlas.html"
    if src.exists():
        shutil.copyfile(src, ROOT / "atlas.html")
    # 질문 탭의 공개 검색 자료 (2026-12-19). 실패해도 관제탑 갱신은 성공으로 둔다 — 질문 탭만 옛 자료를 쓴다
    try:
        import rag
        rag.export_public([ROOT / "atlas-search.json", WEB / "atlas-search.json"])
    except Exception as e:
        print(f"⚠️ 질문 탭 검색 자료 갱신 실패: {e}")
    s = public["signals"]
    print(f"✅ atlas: 위키 {public['summary']['wiki_total']}편 · 소화 {s['digest']} · 건강 {s['health']}"
          + (f" · 수집 {local['signals']['collect']} · 결재 {local['signals']['approval']}" if local else " · (로컬 정보 없음)"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
