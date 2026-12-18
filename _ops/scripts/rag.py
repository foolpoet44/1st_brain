"""csp-brain 검색층 — 질문에 맞는 근거 문서를 찾아오는 부분 (RAG 기획 2단계, 2026-12-19).

답을 쓰는 것은 Claude Code 이고, 이 프로그램은 근거 문서와 구절을 찾아 돌려주기만 한다.
기획서: outputs/drafts/2026-12-19_rag-graphrag-plan.md

세 가지 일을 한다.
  index : 위키·브리핑을 소절 단위 조각으로 자르고, 조각마다 키워드 색인과 의미 벡터를 만든다
  query : 질문 하나에 대해 근거 문서 순위를 보여 준다
  eval  : 시험지(정답 있는 질문 모음)로 검색 방식을 채점하고, 설정 조합을 비교한다 (작은 AutoRAG)

사용:
  python3 _ops/scripts/rag.py index
  python3 _ops/scripts/rag.py query "결정 피로를 줄이는 설계" [--k 5] [--confirmed-only]
  python3 _ops/scripts/rag.py eval [--golden _ops/rag/golden-draft.jsonl] [--tune]
  python3 _ops/scripts/rag.py export        # 대시보드 공개 화면용 키워드 검색 자료(atlas-search.json)

의미 벡터는 로컬 Ollama 의 bge-m3 모델로 만든다(외부 전송 없음). 모델이 없으면 키워드 검색만으로 동작한다.
"""
import argparse
import json
import math
import re
import sys
import urllib.request
from collections import Counter, defaultdict
from pathlib import Path

try:
    import numpy as np
except ImportError:  # export 는 numpy 없이 돈다 — GitHub 자동 작업(지식 관제탑 갱신)에는 numpy 가 없다
    np = None

ROOT = Path(__file__).resolve().parents[2]
RAG_DIR = ROOT / "_ops" / "rag"
INDEX_DIR = RAG_DIR / "index"          # 다시 만들 수 있는 산출물 — git 에 올리지 않는다
OLLAMA = "http://localhost:11434"
EMBED_MODEL = "bge-m3"

# 검색 범위 (CSP 결정 대기 — 기획서 권장안: 위키 + 브리핑)
SOURCES = ["wiki/**/*.md", "outputs/briefings/*.md"]
# 개인 영역은 어떤 경우에도 색인하지 않는다 (personal-taste 규칙). 시험이 이 목록을 확인한다.
BLOCKED_PREFIXES = ("personal/", "inbox/taste/")
SKIP_NAMES = {"_index.md"}

MAX_CHUNK = 1500   # 조각 하나의 최대 글자 수. 넘으면 문단 경계에서 나눈다

# 기본 설정 = 2026-12-19 초안 시험지 튜닝 결과(recall@5 0.877). eval --tune 은 더 나은 조합을
# _ops/rag/config.json 에 저장한다. 저장소가 *.json 을 무시하므로 그 파일은 이 컴퓨터에만 남는다.
DEFAULT_CONFIG = {"alpha": 0.7, "title_boost": 0.0, "include_timeline": False}


# ───────────────────────── 1. 문서를 조각으로 자르기 ─────────────────────────

def split_frontmatter(text):
    """머리말(--- ... ---)과 본문을 나눈다. 머리말은 단순 키: 값만 읽는다."""
    meta = {}
    if text.startswith("---"):
        end = text.find("\n---", 3)
        if end != -1:
            for line in text[3:end].splitlines():
                m = re.match(r"^([A-Za-z_]+):\s*(.*)$", line)
                if m:
                    meta[m.group(1)] = m.group(2).strip().strip('"')
            text = text[end + 4:]
    return meta, text


def epistemic_of(heading, body):
    """조각의 인식 상태. 소절 제목의 표시가 우선이고, 없으면 본문에 하나만 있을 때 그것을 쓴다."""
    for tag in ("confirmed", "inferred", "unknown"):
        if f"[{tag}]" in heading:
            return tag
    found = {t for t in ("confirmed", "inferred", "unknown") if f"[{t}]" in body}
    return found.pop() if len(found) == 1 else ("mixed" if found else "none")


def chunk_document(rel, text):
    """문서 하나를 소절(##, ###) 단위 조각들로 자른다.

    조각마다 문서 제목과 소절 제목을 앞에 붙인다. "정의" 라는 소절만 떼어 놓으면
    무엇의 정의인지 알 수 없기 때문이다. Timeline 아래 조각은 section='timeline' 으로 표시한다.
    """
    meta, body = split_frontmatter(text)
    title = meta.get("title") or Path(rel).stem
    aliases = meta.get("aliases", "").strip("[]")
    chunks, heading, section, buf = [], "", "body", []

    def flush():
        content = "\n".join(buf).strip()
        if len(content) < 10:          # 제목만 있고 내용이 없는 소절은 버린다 (Timeline 한 줄 기록은 살린다)
            return
        for part in split_long(content):
            chunks.append({
                "doc": rel[:-3], "title": title, "aliases": aliases, "heading": heading,
                "section": section, "epistemic": epistemic_of(heading, part),
                "text": part,
            })

    for line in body.splitlines():
        m = re.match(r"^(#{2,3})\s+(.*)", line)
        if m:
            flush()
            buf = []
            heading = m.group(2).strip()
            if m.group(1) == "##":
                section = "timeline" if heading.lower().startswith("timeline") else "body"
            continue
        buf.append(line)
    flush()
    return chunks


def split_long(content):
    """MAX_CHUNK 를 넘는 조각을 문단 경계에서 나눈다."""
    if len(content) <= MAX_CHUNK:
        return [content]
    parts, cur = [], ""
    for para in content.split("\n\n"):
        if cur and len(cur) + len(para) > MAX_CHUNK:
            parts.append(cur)
            cur = ""
        cur = (cur + "\n\n" + para).strip()
    if cur:
        parts.append(cur)
    return parts


def collect_chunks():
    """검색 범위의 모든 문서를 조각으로 만든다. 개인 영역이 섞이면 즉시 멈춘다."""
    chunks = []
    for pattern in SOURCES:
        for p in sorted(ROOT.glob(pattern)):
            rel = p.relative_to(ROOT).as_posix()
            if p.name in SKIP_NAMES:
                continue
            if rel.startswith(BLOCKED_PREFIXES):
                raise SystemExit(f"개인 영역이 검색 범위에 들어왔습니다: {rel}")
            chunks.extend(chunk_document(rel, p.read_text(encoding="utf-8", errors="ignore")))
    return chunks


# ───────────────────────── 2. 키워드 검색 (BM25) ─────────────────────────

def tokenize(text):
    """한국어는 두 글자씩 겹쳐 자르고(결정피로는 → 결정·정피·피로·로는), 영어는 단어로 자른다.

    한국어는 조사가 붙어 단어 모양이 바뀌므로 통째로 비교하면 '결정 피로'와 '결정 피로는'이 달라진다.
    두 글자 조각으로 비교하면 형태소 분석기 없이도 대부분 맞물린다.
    """
    text = text.lower()
    tokens = re.findall(r"[a-z][a-z0-9\-]{1,}", text)
    for word in re.findall(r"[가-힣]+", text):
        if len(word) == 1:
            continue
        tokens.extend(word[i:i + 2] for i in range(len(word) - 1))
    return tokens


class BM25:
    """조각 단위 BM25. 점수 계산식은 표준(k1=1.5, b=0.75)을 그대로 쓴다."""

    def __init__(self, docs_tokens, k1=1.5, b=0.75):
        self.k1, self.b = k1, b
        self.tf = [Counter(t) for t in docs_tokens]
        self.len = np.array([len(t) for t in docs_tokens], dtype=float)
        self.avg = self.len.mean() if len(self.len) else 1.0
        df = Counter(term for tf in self.tf for term in tf)
        n = len(docs_tokens)
        self.idf = {t: math.log(1 + (n - d + 0.5) / (d + 0.5)) for t, d in df.items()}
        self.postings = defaultdict(list)
        for i, tf in enumerate(self.tf):
            for term in tf:
                self.postings[term].append(i)

    def scores(self, query_tokens):
        s = np.zeros(len(self.tf))
        for term in set(query_tokens):
            idf = self.idf.get(term)
            if idf is None:
                continue
            for i in self.postings[term]:
                f = self.tf[i][term]
                s[i] += idf * f * (self.k1 + 1) / (f + self.k1 * (1 - self.b + self.b * self.len[i] / self.avg))
        return s


# ───────────────────────── 3. 의미 벡터 (Ollama bge-m3) ─────────────────────────

def embed(texts, batch=32):
    """로컬 Ollama 로 문장을 벡터로 바꾼다. 실패하면 None — 그때는 키워드 검색만 쓴다."""
    out = []
    try:
        for i in range(0, len(texts), batch):
            req = urllib.request.Request(
                f"{OLLAMA}/api/embed",
                data=json.dumps({"model": EMBED_MODEL, "input": texts[i:i + batch]}).encode(),
                headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=300) as r:
                out.extend(json.load(r)["embeddings"])
            if len(texts) > batch:
                print(f"\r  벡터 {min(i + batch, len(texts))}/{len(texts)}", end="", file=sys.stderr)
        if len(texts) > batch:
            print(file=sys.stderr)
    except Exception as e:
        print(f"⚠️ 의미 벡터를 만들지 못했습니다({e}). 키워드 검색만 사용합니다.", file=sys.stderr)
        return None
    v = np.array(out, dtype=np.float32)
    return v / np.linalg.norm(v, axis=1, keepdims=True)


def chunk_text_for_embedding(c):
    return f"{c['title']} — {c['heading']}\n{c['text']}"


# ───────────────────────── 4. 색인 저장·불러오기 ─────────────────────────

def build_index():
    chunks = collect_chunks()
    INDEX_DIR.mkdir(parents=True, exist_ok=True)
    with open(INDEX_DIR / "chunks.jsonl", "w", encoding="utf-8") as f:
        for c in chunks:
            f.write(json.dumps(c, ensure_ascii=False) + "\n")
    vecs = embed([chunk_text_for_embedding(c) for c in chunks])
    if vecs is not None:
        np.save(INDEX_DIR / "vectors.npy", vecs)
    elif (INDEX_DIR / "vectors.npy").exists():
        (INDEX_DIR / "vectors.npy").unlink()   # 조각과 짝이 맞지 않는 옛 벡터를 남기지 않는다
    docs = len({c["doc"] for c in chunks})
    print(f"✅ 색인: 문서 {docs}편 · 조각 {len(chunks)}개 · 의미 벡터 {'있음' if vecs is not None else '없음'}")


class Searcher:
    """색인을 불러와 질문에 대한 문서 순위를 계산한다."""

    def __init__(self):
        path = INDEX_DIR / "chunks.jsonl"
        if not path.exists():
            raise SystemExit("색인이 없습니다. 먼저: python3 _ops/scripts/rag.py index")
        self.chunks = [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines()]
        self.bm25 = BM25([tokenize(f"{c['title']} {c['heading']} {c['text']}") for c in self.chunks])
        # 제목·별칭만 따로 색인한다 — 질문이 문서 이름을 부를 때 그 문서를 앞으로 당기기 위해
        self.title_bm25 = BM25([tokenize(f"{c['title']} {c['aliases']}") for c in self.chunks])
        vp = INDEX_DIR / "vectors.npy"
        # float64 로 계산한다 — macOS 수학 라이브러리가 float32 행렬곱에서 근거 없는 경고를 낸다(결과는 정상)
        self.vecs = np.load(vp).astype(np.float64) if vp.exists() else None
        if self.vecs is not None and len(self.vecs) != len(self.chunks):
            print("⚠️ 벡터와 조각 수가 맞지 않아 키워드 검색만 씁니다. index 를 다시 돌리세요.", file=sys.stderr)
            self.vecs = None
        self._qcache = {}

    def query_vector(self, q):
        if q not in self._qcache:
            v = embed([q])
            self._qcache[q] = None if v is None else v[0].astype(np.float64)
        return self._qcache[q]

    def chunk_scores(self, q, cfg):
        """조각마다 점수: 키워드(정규화) × (1-alpha) + 의미 유사도 × alpha + 제목 가산."""
        qt = tokenize(q)
        kw = normalize(self.bm25.scores(qt))
        title = normalize(self.title_bm25.scores(qt)) * cfg["title_boost"] * 0.3
        sem = None
        if self.vecs is not None and cfg["alpha"] > 0:
            qv = self.query_vector(q)
            if qv is not None:
                # macOS Accelerate 의 알려진 오경보(결과는 유한값)라 경고만 끄고, 만약을 위해 비정상 값은 0 으로 둔다
                with np.errstate(divide="ignore", over="ignore", invalid="ignore"):
                    sem = normalize(np.nan_to_num(self.vecs @ qv))
        score = kw + title if sem is None else (1 - cfg["alpha"]) * kw + cfg["alpha"] * sem + title
        if not cfg["include_timeline"]:
            score = score * np.array([c["section"] != "timeline" for c in self.chunks])
        return score

    def search(self, q, cfg=None, k=5, confirmed_only=False):
        """문서 순위를 돌려준다. 문서 점수 = 그 문서에서 가장 잘 맞는 조각의 점수."""
        cfg = {**DEFAULT_CONFIG, **(cfg or {})}
        s = self.chunk_scores(q, cfg)
        best = {}
        for i in np.argsort(-s):
            c = self.chunks[i]
            if s[i] <= 0:
                break
            if confirmed_only and c["epistemic"] != "confirmed":
                continue
            if c["doc"] not in best:
                best[c["doc"]] = (float(s[i]), c)
            if len(best) >= k:
                break
        return [(doc, sc, c) for doc, (sc, c) in best.items()]


def normalize(a):
    """점수를 0~1 로 맞춘다. 키워드 점수와 의미 점수는 단위가 달라 그대로 더할 수 없다."""
    lo, hi = float(a.min()), float(a.max())
    return np.zeros_like(a) if hi - lo < 1e-9 else (a - lo) / (hi - lo)


# ───────────────────────── 5. 채점 (작은 AutoRAG) ─────────────────────────

def load_golden(path):
    rows = [json.loads(l) for l in Path(path).read_text(encoding="utf-8").splitlines() if l.strip()]
    return [r for r in rows if r.get("status") != "drop"]


def evaluate(searcher, golden, cfg, k=5):
    """recall@k: 정답 문서 중 상위 k 안에 든 비율. MRR: 첫 정답이 몇 번째에 나왔는지의 역수 평균."""
    by_type = defaultdict(lambda: {"recall": [], "mrr": []})
    misses = []
    for row in golden:
        ranked = [d for d, _, _ in searcher.search(row["q"], cfg, k=k)]
        gold = set(row["gold"])
        hit = len(gold & set(ranked))
        recall = hit / min(k, len(gold))
        rr = next((1 / (i + 1) for i, d in enumerate(ranked) if d in gold), 0.0)
        for t in (row["type"], "all"):
            by_type[t]["recall"].append(recall)
            by_type[t]["mrr"].append(rr)
        if recall < 1:
            misses.append((row["id"], row["q"], recall, ranked[:3]))
    summary = {t: {"recall@5": round(float(np.mean(v["recall"])), 3), "mrr": round(float(np.mean(v["mrr"])), 3),
                   "n": len(v["recall"])} for t, v in by_type.items()}
    return summary, misses


def tune(searcher, golden):
    """설정 조합을 바꿔 가며 같은 시험지로 채점한다. 기준은 전체 recall@5, 동점이면 MRR."""
    grid = [{"alpha": a, "title_boost": tb, "include_timeline": tl}
            for a in (0.0, 0.3, 0.5, 0.7, 1.0) for tb in (0.0, 1.0, 2.0) for tl in (True, False)]
    if searcher.vecs is None:
        grid = [g for g in grid if g["alpha"] == 0.0]
    results = []
    for cfg in grid:
        s, _ = evaluate(searcher, golden, cfg)
        results.append((s["all"]["recall@5"], s["all"]["mrr"], cfg, s))
    results.sort(key=lambda r: (-r[0], -r[1]))
    return results


# ───────────────────────── 6. 명령 ─────────────────────────

def load_config():
    p = RAG_DIR / "config.json"
    return {**DEFAULT_CONFIG, **json.loads(p.read_text(encoding="utf-8"))} if p.exists() else dict(DEFAULT_CONFIG)


def cmd_query(args):
    s = Searcher()
    if args.json:
        # 대시보드 서버(/api/ask)가 읽는 형식. 본문은 앞부분만 보낸다
        hits = s.search(args.question, load_config(), args.k, args.confirmed_only)
        mode = "hybrid" if s.vecs is not None else "keyword"
        print(json.dumps({"mode": mode, "results": [
            {"doc": doc, "score": round(sc, 3), "title": c["title"], "heading": c["heading"],
             "epistemic": c["epistemic"], "section": c["section"], "text": c["text"][:400]}
            for doc, sc, c in hits]}, ensure_ascii=False))
        return
    for rank, (doc, sc, c) in enumerate(s.search(args.question, load_config(), args.k, args.confirmed_only), 1):
        print(f"{rank}. [[{doc}]]  ({sc:.2f}, {c['epistemic']}, {c['section']})")
        print(f"   {c['title']} › {c['heading']}")
        print("   " + c["text"][:200].replace("\n", " ") + "…")


def cmd_eval(args):
    s = Searcher()
    golden = load_golden(args.golden)
    if args.tune:
        results = tune(s, golden)
        print("상위 5개 설정 (전체 recall@5 / MRR):")
        for r5, mrr, cfg, summ in results[:5]:
            per = " · ".join(f"{t} {summ[t]['recall@5']}" for t in ("fact", "link", "global") if t in summ)
            print(f"  {r5:.3f} / {mrr:.3f}  {cfg}  ({per})")
        base = next(r for r in results if r[2]["alpha"] == 0.0 and r[2]["title_boost"] == 1.0 and r[2]["include_timeline"])
        print(f"키워드만 쓴 기준선: {base[0]:.3f} / {base[1]:.3f}")
        best = results[0][2]
        (RAG_DIR / "config.json").write_text(json.dumps(best, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"→ 최적 설정을 _ops/rag/config.json 에 저장: {best}")
        cfg = best
    else:
        cfg = load_config()
    summary, misses = evaluate(s, golden, cfg)
    print(json.dumps(summary, ensure_ascii=False, indent=1))
    print(f"놓친 질문 {len(misses)}개 (상위 3개 결과와 함께):")
    for qid, q, r, top in misses[:args.show_misses]:
        print(f"  {qid} ({r:.2f}) {q}\n      → {', '.join(Path(d).name for d in top)}")
    hist = {"config": cfg, "summary": summary, "golden": Path(args.golden).name}
    with open(RAG_DIR / "eval-history.jsonl", "a", encoding="utf-8") as f:
        from datetime import datetime
        f.write(json.dumps({"at": datetime.now().isoformat(timespec="minutes"), **hist}, ensure_ascii=False) + "\n")


# 공개 화면용 자료: 조각 본문 앞부분만 담는다. 전문을 담으면 수 MB 가 되어 휴대폰에서 느리다.
PUBLIC_SNIPPET = 400


def export_public(paths):
    """대시보드 질문 탭이 공개 화면(GitHub Pages)에서 쓰는 키워드 검색 자료를 쓴다.

    공개 화면에는 의미 검색 모델이 없으므로 브라우저가 이 자료로 키워드 검색을 한다.
    Timeline 조각은 뺀다(채점에서 빼는 편이 나았다). 날짜 같은 매번 바뀌는 값을 넣지 않아,
    위키가 바뀌지 않은 날에는 파일도 바뀌지 않는다 — 저장 기록에 빈 변경이 쌓이지 않게.
    """
    chunks = [c for c in collect_chunks() if c["section"] != "timeline"]
    docs = sorted({c["doc"] for c in chunks})
    titles = {c["doc"]: c["title"] for c in chunks}
    pos = {d: i for i, d in enumerate(docs)}
    data = {"v": 1, "snippet": PUBLIC_SNIPPET,
            "docs": [[d, titles[d]] for d in docs],
            "chunks": [[pos[c["doc"]], c["heading"], c["epistemic"], c["text"][:PUBLIC_SNIPPET]] for c in chunks]}
    body = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    for path in paths:
        tmp = Path(str(path) + ".tmp")
        tmp.write_text(body, encoding="utf-8")
        tmp.replace(path)   # 반쪽 파일을 화면이 읽지 않게 한 번에 교체
    return len(docs), len(chunks)


def main():
    ap = argparse.ArgumentParser(description="csp-brain 검색층")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("index")
    q = sub.add_parser("query")
    q.add_argument("question")
    q.add_argument("--k", type=int, default=5)
    q.add_argument("--confirmed-only", action="store_true")
    q.add_argument("--json", action="store_true")
    sub.add_parser("export")
    e = sub.add_parser("eval")
    e.add_argument("--golden", default=str(RAG_DIR / "golden-draft.jsonl"))
    e.add_argument("--tune", action="store_true")
    e.add_argument("--show-misses", type=int, default=15)
    args = ap.parse_args()
    if args.cmd == "export":
        n_docs, n_chunks = export_public([ROOT / "atlas-search.json", ROOT / "_ops" / "web" / "atlas-search.json"])
        print(f"✅ 공개 검색 자료: 문서 {n_docs}편 · 조각 {n_chunks}개")
        return
    {"index": lambda a: build_index(), "query": cmd_query, "eval": cmd_eval}[args.cmd](args)


if __name__ == "__main__":
    main()
