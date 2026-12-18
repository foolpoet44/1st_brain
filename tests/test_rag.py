"""검색층 시험 — 조각내기·인식 상태 꼬리표·개인 영역 차단이 의도대로 동작하는지 본다.

색인이나 Ollama 없이 돌아간다. 실행: python3 tests/test_rag.py
"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "_ops" / "scripts"))
import rag  # noqa: E402

DOC = """---
title: 결정 피로
aliases: [decision fatigue]
---
# 결정 피로

## Compiled Truth

### 정의 [inferred]
결정 피로는 개인의 의지가 아니라 결정 구조의 문제로 본다. 누가 언제 얼마나 많은 결정을 떠안는가.

### 근거 [confirmed]
체계적 문헌고찰은 1,027편에서 출발해 23편을 최종 분석했다. 원인은 개인·조직·외부로 나뉜다.

## Timeline

### 2026-12-18
- 문서 신설. 브리핑 두 편의 논문을 원문 서지와 대조해 확인했다.
"""


class ChunkTest(unittest.TestCase):
    def setUp(self):
        self.chunks = rag.chunk_document("wiki/concepts/decision-fatigue.md", DOC)

    def test_sections_and_labels(self):
        by_heading = {c["heading"]: c for c in self.chunks}
        self.assertEqual(by_heading["정의 [inferred]"]["epistemic"], "inferred")
        self.assertEqual(by_heading["근거 [confirmed]"]["epistemic"], "confirmed")
        self.assertEqual(by_heading["2026-12-18"]["section"], "timeline")
        self.assertEqual(by_heading["근거 [confirmed]"]["section"], "body")

    def test_title_carried(self):
        self.assertTrue(all(c["title"] == "결정 피로" for c in self.chunks))
        self.assertEqual(self.chunks[0]["doc"], "wiki/concepts/decision-fatigue")


class TokenizeTest(unittest.TestCase):
    def test_particle_insensitive(self):
        # 조사가 붙어도 핵심 두 글자 조각이 겹쳐야 한다
        a, b = set(rag.tokenize("결정 피로")), set(rag.tokenize("결정 피로는"))
        self.assertTrue({"결정", "피로"} <= a & b)

    def test_english_words(self):
        self.assertIn("graphrag", rag.tokenize("GraphRAG 소개"))


class PrivacyTest(unittest.TestCase):
    def test_sources_never_include_personal(self):
        for pattern in rag.SOURCES:
            self.assertFalse(pattern.startswith(rag.BLOCKED_PREFIXES), pattern)
        self.assertIn("personal/", rag.BLOCKED_PREFIXES)


class SplitTest(unittest.TestCase):
    def test_long_split_on_paragraphs(self):
        text = "\n\n".join(["가" * 600] * 5)
        parts = rag.split_long(text)
        self.assertGreater(len(parts), 1)
        self.assertTrue(all(len(p) <= rag.MAX_CHUNK for p in parts))


class MonthTest(unittest.TestCase):
    def test_query_months(self):
        import datetime as dt
        today = dt.date(2026, 12, 19)
        self.assertEqual(rag.query_months("12월 브리핑", today), {"2026-12"})
        self.assertEqual(rag.query_months("6~7월 동안", today), {"2026-06", "2026-07"})
        self.assertEqual(rag.query_months("2025년 3월", today), {"2025-03"})
        self.assertEqual(rag.query_months("결정 피로", today), set())
        # 1월에 "12월"을 물으면 작년 12월이다
        self.assertEqual(rag.query_months("12월", dt.date(2027, 1, 5)), {"2026-12"})

    def test_doc_month(self):
        self.assertEqual(rag.doc_month("outputs/briefings/BRIEFING_HR-TECH_2026-12-17"), "2026-12")
        self.assertIsNone(rag.doc_month("wiki/concepts/decision-fatigue"))


class ExportTest(unittest.TestCase):
    def test_public_export_safe_and_stable(self):
        import json
        import tempfile
        with tempfile.TemporaryDirectory() as d:
            a, b = Path(d) / "a.json", Path(d) / "b.json"
            rag.export_public([a])
            rag.export_public([b])
            # 위키가 그대로면 파일도 그대로여야 한다 (빈 변경이 저장 기록에 쌓이지 않게)
            self.assertEqual(a.read_bytes(), b.read_bytes())
            data = json.loads(a.read_text(encoding="utf-8"))
            paths = [doc[0] for doc in data["docs"]]
            self.assertFalse([p for p in paths if p.startswith(rag.BLOCKED_PREFIXES)])
            self.assertTrue(all(len(c[3]) <= rag.PUBLIC_SNIPPET for c in data["chunks"]))


if __name__ == "__main__":
    unittest.main()
