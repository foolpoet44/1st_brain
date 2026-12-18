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
# 기본 설정 = 2026-12-19 품질 개선 튜닝 결과. 튜닝에 쓰지 않은 확인용 42문항에서 recall@5 0.88 → 0.95.
# 문서 묶음 보강(agg)과 링크 이웃 확장(graph_w)은 확인용 점수를 올리지 못해 꺼 둔다.
DEFAULT_CONFIG = {"alpha": 0.7, "title_boost": 1.0, "include_timeline": False,
                  "agg": 0.0, "wiki_boost": 0.15, "date_boost": 1.5, "graph_w": 0.0}
# 공개 화면(키워드 검색만)의 보정값. 같은 방식으로 재면 0.82 → 0.87. atlas-search.json 에 실어 보낸다.
PUBLIC_CONFIG = {"wiki_boost": 0.3, "date_boost": 3.0}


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
    """색인을 불러와 질문에 대한 문서 순위를 계산한다.

    순위는 두 층으로 정한다.
      ① 조각 점수: 키워드(BM25)와 의미 유사도를 섞는다.
      ② 문서 점수: 조각 점수를 문서별로 모은 뒤, 아래 보정을 차례로 건다 (2026-12-19 품질 개선).
         - agg       : 가장 잘 맞는 조각 + 두 번째 조각 × agg. 근거가 여러 군데 있는 문서를 앞으로.
         - wiki_boost: 위키 문서 가산. 같은 내용이면 브리핑 원문보다 정리된 위키가 먼저 나오게.
         - date_boost: 질문에 "12월" 같은 시기가 있으면 그 시기 문서를 앞으로, 다른 시기 문서를 뒤로.
         - graph_w   : 상위 문서가 링크로 가리키는 이웃 문서에 점수를 나눠 준다 (GraphRAG 1판).
         - 중복 사본  : 같은 이름의 문서가 두 폴더에 있으면 하나만 남긴다(위키 쪽 우선).
    """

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
        self._qcache, self._scache = {}, {}
        self._build_doc_tables()

    def _build_doc_tables(self):
        """문서 단위 표: 번호, 날짜, 위키 여부, 중복 사본 대표, 링크 이웃."""
        self.docs = sorted({c["doc"] for c in self.chunks})
        pos = {d: i for i, d in enumerate(self.docs)}
        self.chunk_doc = np.array([pos[c["doc"]] for c in self.chunks])
        self.is_wiki = np.array([d.startswith("wiki/") for d in self.docs])
        self.is_conf = np.array([c["epistemic"] == "confirmed" for c in self.chunks])
        self.is_body = np.array([c["section"] != "timeline" for c in self.chunks])
        self.date = [doc_month(d) for d in self.docs]
        # 같은 이름의 문서 묶음 → 대표 하나(위키 쪽). 대표가 아닌 사본은 결과에서 뺀다
        groups = defaultdict(list)
        for d in self.docs:
            groups[canon(d)].append(d)
        self.is_copy = np.array([
            len(groups[canon(d)]) > 1 and d != sorted(groups[canon(d)], key=lambda x: (not x.startswith("wiki/"), x))[0]
            for d in self.docs])
        # 링크 이웃 — [[이름]] 과 [[경로/이름]] 모두 이름으로 맞춘다 (관제탑의 링크 계산과 같은 기준)
        by_name = defaultdict(list)
        for i, d in enumerate(self.docs):
            by_name[canon(d)].append(i)
        self.nbrs = [set() for _ in self.docs]
        for i, d in enumerate(self.docs):
            try:
                text = (ROOT / f"{d}.md").read_text(encoding="utf-8", errors="ignore")
            except OSError:
                continue
            for target in re.findall(r"\[\[([^\]|#]+)", text):
                for j in by_name.get(target.strip().lower().rsplit("/", 1)[-1], []):
                    if j != i:
                        self.nbrs[i].add(j)
                        self.nbrs[j].add(i)

    def query_vector(self, q):
        if q not in self._qcache:
            v = embed([q])
            self._qcache[q] = None if v is None else v[0].astype(np.float64)
        return self._qcache[q]

    def chunk_scores(self, q, cfg):
        """조각마다 점수: 키워드(정규화) × (1-alpha) + 의미 유사도 × alpha + 제목 가산."""
        key = (q, cfg["alpha"], cfg["title_boost"], cfg["include_timeline"])
        if key in self._scache:      # 채점 중 같은 질문을 여러 설정으로 돌리므로 기억해 둔다
            return self._scache[key]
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
            score = score * self.is_body
        self._scache[key] = score
        return score

    def search(self, q, cfg=None, k=5, confirmed_only=False):
        """문서 순위를 돌려준다: [(문서, 점수, 가장 잘 맞는 조각)]."""
        cfg = {**DEFAULT_CONFIG, **(cfg or {})}
        s = self.chunk_scores(q, cfg)
        if confirmed_only:
            s = s * self.is_conf
        # ② 문서별 1등·2등 조각 — 점수 내림차순으로 줄 세운 뒤 문서마다 처음 나온 자리가 1등
        order = np.argsort(-s)
        d_sorted = self.chunk_doc[order]
        _, first = np.unique(d_sorted, return_index=True)
        best_chunk = np.full(len(self.docs), -1)
        best_chunk[d_sorted[first]] = order[first]
        doc = np.zeros(len(self.docs))
        doc[d_sorted[first]] = s[order[first]]
        if cfg["agg"]:
            rest = np.ones(len(order), bool)
            rest[first] = False
            _, second = np.unique(d_sorted[rest], return_index=True)
            idx = order[rest][second]
            doc[self.chunk_doc[idx]] += cfg["agg"] * s[idx]
        doc = doc * (1 + cfg["wiki_boost"] * self.is_wiki)
        months = query_months(q)
        if months and cfg["date_boost"] > 1:
            for i, m in enumerate(self.date):
                if m:
                    doc[i] *= cfg["date_boost"] if m in months else 1 / cfg["date_boost"]
        if cfg["graph_w"]:
            # 상위 5개 문서의 링크 이웃에 점수의 일부를 나눠 준다 — 연결된 근거를 함께 끌어온다
            bonus = np.zeros_like(doc)
            for i in np.argsort(-doc)[:5]:
                for j in self.nbrs[i]:
                    bonus[j] += cfg["graph_w"] * doc[i]
            doc = doc + bonus * (doc > 0)   # 질문과 전혀 무관한 문서는 링크만으로 올리지 않는다
        doc[self.is_copy] = 0
        out = []
        for i in np.argsort(-doc)[:k]:
            if doc[i] <= 0 or best_chunk[i] < 0:
                break
            out.append((self.docs[i], float(doc[i]), self.chunks[best_chunk[i]]))
        return out


def canon(doc):
    """중복 판정용 이름: 폴더를 뗀 소문자 파일 이름."""
    return doc.rsplit("/", 1)[-1].lower()


def doc_month(doc):
    """경로의 날짜(YYYY-MM)로 문서의 시기를 정한다. 없으면 None — 시기 보정을 받지 않는다."""
    m = re.search(r"(20\d\d)-(\d\d)", doc)
    return f"{m.group(1)}-{m.group(2)}" if m else None


def query_months(q, today=None):
    """질문 속 시기 표현을 YYYY-MM 집합으로 바꾼다. 예: "12월", "6~7월", "2026년 9월".

    연도를 말하지 않으면 올해로 보되, 아직 오지 않은 달이면 작년으로 본다.
    """
    from datetime import date
    today = today or date.today()
    y = re.search(r"(20\d\d)\s*년", q)
    year = int(y.group(1)) if y else None
    months = set()
    for a, b in re.findall(r"(\d{1,2})\s*(?:[~\-–]\s*(\d{1,2}))?\s*월", q):
        lo, hi = int(a), int(b or a)
        for mth in range(lo, hi + 1):
            if 1 <= mth <= 12:
                yy = year or (today.year if mth <= today.month else today.year - 1)
                months.add(f"{yy}-{mth:02d}")
    return months


def normalize(a):
    """점수를 0~1 로 맞춘다. 키워드 점수와 의미 점수는 단위가 달라 그대로 더할 수 없다."""
    lo, hi = float(a.min()), float(a.max())
    return np.zeros_like(a) if hi - lo < 1e-9 else (a - lo) / (hi - lo)


# ───────────────────────── 5. 채점 (작은 AutoRAG) ─────────────────────────

GOLDEN_FILES = [RAG_DIR / "golden-draft.jsonl", RAG_DIR / "golden-paraphrase-draft.jsonl"]


def load_golden(paths):
    rows = []
    for path in paths:
        if Path(path).exists():
            rows += [json.loads(l) for l in Path(path).read_text(encoding="utf-8").splitlines() if l.strip()]
    return [r for r in rows if r.get("status") != "drop"]


def split_golden(rows):
    """튜닝용(홀수 번호)과 확인용(짝수 번호)으로 나눈다.

    같은 문제로 설정을 고르고 같은 문제로 점수를 매기면, 그 문제에만 맞춘 설정이 뽑힌다.
    시험 범위를 미리 알려 주고 치른 시험과 같다. 그래서 고를 때 보지 않은 절반으로 확인한다.
    """
    dev = [r for r in rows if int(re.sub(r"\D", "", r["id"])) % 2 == 1]
    test = [r for r in rows if int(re.sub(r"\D", "", r["id"])) % 2 == 0]
    return dev, test


def evaluate(searcher, golden, cfg, k=5):
    """recall@k: 정답 문서 중 상위 k 안에 든 비율. MRR: 첫 정답이 몇 번째에 나왔는지의 역수 평균.

    중복 사본은 같은 문서로 친다 — 정답이 브리핑 원문이고 결과가 같은 내용의 위키 사본이어도 맞힌 것.
    """
    by_type = defaultdict(lambda: {"recall": [], "mrr": []})
    misses = []
    for row in golden:
        ranked = [canon(d) for d, _, _ in searcher.search(row["q"], cfg, k=k)]
        gold = {canon(g) for g in row["gold"]}
        recall = len(gold & set(ranked)) / min(k, len(gold))
        rr = next((1 / (i + 1) for i, d in enumerate(ranked) if d in gold), 0.0)
        for t in (row["type"], "all"):
            by_type[t]["recall"].append(recall)
            by_type[t]["mrr"].append(rr)
        if recall < 1:
            misses.append((row["id"], row["q"], recall, ranked[:3]))
    summary = {t: {"recall@5": round(float(np.mean(v["recall"])), 3), "mrr": round(float(np.mean(v["mrr"])), 3),
                   "n": len(v["recall"])} for t, v in by_type.items()}
    return summary, misses


TUNE_GRID = {
    "alpha": (0.5, 0.7, 0.85),
    "title_boost": (0.0, 1.0),
    "include_timeline": (False,),
    "agg": (0.0, 0.3, 0.6),
    "wiki_boost": (0.0, 0.15, 0.3),
    "date_boost": (1.0, 1.5, 3.0),
    "graph_w": (0.0, 0.15, 0.3),
}


def tune(searcher, dev):
    """설정 조합 전부를 튜닝용 문제로 채점한다. 기준은 recall@5, 동점이면 MRR."""
    import itertools
    keys = list(TUNE_GRID)
    results = []
    for vals in itertools.product(*(TUNE_GRID[k] for k in keys)):
        cfg = dict(zip(keys, vals))
        if searcher.vecs is None and cfg["alpha"] > 0:
            continue
        s, _ = evaluate(searcher, dev, cfg)
        results.append((s["all"]["recall@5"], s["all"]["mrr"], cfg))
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


def fmt(summary):
    return " · ".join(f"{t} {summary[t]['recall@5']:.2f}" for t in ("all", "fact", "link", "global", "para") if t in summary)


def cmd_eval(args):
    from datetime import datetime
    s = Searcher()
    rows = load_golden(args.golden or GOLDEN_FILES)
    dev, test = split_golden(rows)
    cfg = load_config()
    if args.tune:
        results = tune(s, dev)
        best = results[0][2]
        print(f"튜닝용 {len(dev)}문항으로 {len(results)}개 설정 채점. 상위 3개:")
        for r5, mrr, c in results[:3]:
            print(f"  {r5:.3f} / {mrr:.3f}  {c}")
        # 하나씩 켜 보기: 기준선에서 보정 하나만 최적값으로 바꿨을 때 확인용 점수가 어떻게 변하는가
        base = {**DEFAULT_CONFIG, "agg": 0.0, "wiki_boost": 0.0, "date_boost": 1.0, "graph_w": 0.0,
                "alpha": best["alpha"], "title_boost": best["title_boost"]}
        print("\n확인용 문제로 본 보정별 효과 (recall@5):")
        print(f"  기준선(보정 없음)          {fmt(evaluate(s, test, base)[0])}")
        for key in ("agg", "wiki_boost", "date_boost", "graph_w"):
            print(f"  + {key:<10}= {best[key]:<5}  {fmt(evaluate(s, test, {**base, key: best[key]})[0])}")
        print(f"  전부 적용                  {fmt(evaluate(s, test, best)[0])}")
        (RAG_DIR / "config.json").write_text(json.dumps(best, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"→ 최적 설정 저장: {best}")
        cfg = best
    summary, misses = evaluate(s, test, cfg)
    print(f"\n확인용 {len(test)}문항 (튜닝에 쓰지 않은 절반): {fmt(summary)} · MRR {summary['all']['mrr']:.2f}")
    print(f"놓친 질문 {len(misses)}개:")
    for qid, q, r, top in misses[:args.show_misses]:
        print(f"  {qid} ({r:.2f}) {q}\n      → {', '.join(top)}")
    with open(RAG_DIR / "eval-history.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps({"at": datetime.now().isoformat(timespec="minutes"), "config": cfg, "split": "test",
                            "summary": summary}, ensure_ascii=False) + "\n")


# 공개 화면용 자료: 조각 본문 앞부분만 담는다. 전문을 담으면 수 MB 가 되어 휴대폰에서 느리다.
PUBLIC_SNIPPET = 400


def export_public(paths):
    """대시보드 질문 탭이 공개 화면(GitHub Pages)에서 쓰는 키워드 검색 자료를 쓴다.

    공개 화면에는 의미 검색 모델이 없으므로 브라우저가 이 자료로 키워드 검색을 한다.
    Timeline 조각은 뺀다(채점에서 빼는 편이 나았다). 날짜 같은 매번 바뀌는 값을 넣지 않아,
    위키가 바뀌지 않은 날에는 파일도 바뀌지 않는다 — 저장 기록에 빈 변경이 쌓이지 않게.
    """
    chunks = [c for c in collect_chunks() if c["section"] != "timeline"]
    # 중복 사본은 위키 쪽 하나만 싣는다 — 같은 브리핑이 결과 두 자리를 차지하지 않게
    groups = defaultdict(set)
    for c in chunks:
        groups[canon(c["doc"])].add(c["doc"])
    keep = {sorted(g, key=lambda x: (not x.startswith("wiki/"), x))[0] for g in groups.values()}
    chunks = [c for c in chunks if c["doc"] in keep]
    docs = sorted({c["doc"] for c in chunks})
    titles = {c["doc"]: c["title"] for c in chunks}
    pos = {d: i for i, d in enumerate(docs)}
    data = {"v": 2, "snippet": PUBLIC_SNIPPET, "cfg": PUBLIC_CONFIG,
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
    e.add_argument("--golden", nargs="*", help="시험지 파일들 (기본: 초안 + 바꿔 말한 질문)")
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
