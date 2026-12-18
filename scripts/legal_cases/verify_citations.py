"""케이스 카드의 인용을 원문과 대조한다. 원문과 일치하지 않는 인용은 탈락시킨다.

왜 코드인가: 인용이 원문에 실제로 있는지는 AI 의 말이 아니라 문자열 일치로 확인해야 한다.
유사도 기준을 두지 않은 이유: "비슷하면 통과"는 틀린 인용을 통과시킨다. 공백 차이만 무시한다.
"""
import re
import sys
from pathlib import Path

import yaml

SOURCE_KINDS = {"법령", "판례", "정부해석", "사내판단"}
STATUSES = {"초안", "승인", "재검토"}
ARTICLE = re.compile(r"^제\d+조(의\d+)?$")
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def _norm(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def load_card(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---", text, re.S)
    return yaml.safe_load(m.group(1) if m else text) or {}


def verify(card: dict, root: Path) -> list[str]:
    errs: list[str] = []
    src = card.get("source") or {}
    if src.get("종류") not in SOURCE_KINDS:
        errs.append(f"source.종류 는 {sorted(SOURCE_KINDS)} 중 하나여야 한다: {src.get('종류')!r}")
    if not DATE.match(str(src.get("일자") or "")):
        errs.append("source.일자 는 YYYY-MM-DD 형식이어야 한다")

    original = None
    p = src.get("원문경로")
    if not p:
        errs.append("source.원문경로 가 없다")
    else:
        fp = root / p
        if not fp.is_file():
            errs.append(f"원문 파일을 찾을 수 없다: {p}")
        else:
            original = _norm(fp.read_text(encoding="utf-8"))

    quote = _norm(str(card.get("quote") or ""))
    if not quote:
        errs.append("quote 가 비어 있다")
    elif original is not None and quote not in original:
        errs.append("quote 가 원문에 그대로 존재하지 않는다 (탈락)")

    doc_no = str(src.get("문서번호") or "")
    if original is not None and doc_no and doc_no not in original:
        errs.append(f"문서번호 {doc_no!r} 가 원문에 없다")

    laws = card.get("law") or []
    if not laws:
        errs.append("law 항목이 없다")
    for i, law in enumerate(laws):
        if not law.get("법령"):
            errs.append(f"law[{i}].법령 이 비어 있다")
        if not ARTICLE.match(str(law.get("조항") or "")):
            errs.append(f"law[{i}].조항 형식이 아니다(예: 제56조, 제56조의2): {law.get('조항')!r}")
        if not DATE.match(str(law.get("적용시점") or "")):
            errs.append(f"law[{i}].적용시점 은 YYYY-MM-DD 형식이어야 한다")

    status = card.get("status")
    if status not in STATUSES:
        errs.append(f"status 는 {sorted(STATUSES)} 중 하나여야 한다: {status!r}")
    if status == "승인" and not card.get("reviewer"):
        errs.append("승인 카드에는 reviewer 가 필요하다")
    return errs


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print("사용법: verify_citations.py <카드.md|yaml> [저장소 루트]")
        return 2
    root = Path(argv[2]) if len(argv) > 2 else Path(".")
    errs = verify(load_card(Path(argv[1])), root)
    for e in errs:
        print("탈락:", e)
    print("통과" if not errs else f"위반 {len(errs)}건")
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
