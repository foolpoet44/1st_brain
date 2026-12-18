"""지식 관제탑 판정 규칙 시험 — 신호등 기준(2026-12-18 CSP 승인)이 의도대로 동작하는지 확인한다.

실행: python3 tests/test_knowledge_atlas.py
"""
import datetime as dt
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "_ops" / "scripts"))
import knowledge_atlas as ka  # noqa: E402


class SignalTest(unittest.TestCase):
    def test_digest(self):
        # 위키 변경 없는 날: 6일 초록, 7일 노랑, 14일 빨강
        self.assertEqual(ka.signal_digest(0), "green")
        self.assertEqual(ka.signal_digest(6), "green")
        self.assertEqual(ka.signal_digest(7), "yellow")
        self.assertEqual(ka.signal_digest(13), "yellow")
        self.assertEqual(ka.signal_digest(14), "red")
        self.assertEqual(ka.signal_digest(None), "gray")

    def test_health(self):
        # 건강 점수: 같거나 오르면 초록, 1~3점 내리면 노랑, 3점 넘게 내리면 빨강
        self.assertEqual(ka.signal_health(0), "green")
        self.assertEqual(ka.signal_health(2), "green")
        self.assertEqual(ka.signal_health(-1), "yellow")
        self.assertEqual(ka.signal_health(-3), "yellow")
        self.assertEqual(ka.signal_health(-4), "red")

    def test_approval(self):
        # 결재 대기: 없으면 초록, 7일 이하 노랑, 7일 넘으면 빨강
        self.assertEqual(ka.signal_approval([]), "green")
        self.assertEqual(ka.signal_approval([1, 7]), "yellow")
        self.assertEqual(ka.signal_approval([8, 1]), "red")

    def test_collect(self):
        self.assertEqual(ka.signal_collect([], True, []), "green")
        self.assertEqual(ka.signal_collect(["HR-TECH"], True, []), "yellow")
        self.assertEqual(ka.signal_collect(["HR-TECH"], False, []), "red")
        # 12월 초처럼 예약 작업이 실패하면 파일이 있어도 빨강
        self.assertEqual(ka.signal_collect([], True, ["Daily HR Tech Insight Briefing"]), "red")


class CandidateTest(unittest.TestCase):
    def test_surge_without_concept_is_candidate(self):
        ref = dt.date(2026, 12, 18)
        brief = [("2026-12-10", "IO", "목소리 목소리 목소리"), ("2026-12-15", "IO", "목소리 목소리 목소리 목소리"),
                 ("2026-10-10", "IO", "신뢰"), ("2026-10-20", "IO", "")]
        wiki_kw = {"목소리·청취": {"concept": False, "mentions": 1}}
        names = [c["kw"] for c in ka.concept_candidates(brief, wiki_kw, ref)]
        self.assertIn("목소리·청취", names)

    def test_existing_concept_is_not_candidate(self):
        ref = dt.date(2026, 12, 18)
        brief = [("2026-12-10", "IO", "결정 피로 " * 5)]
        wiki_kw = {"결정 피로": {"concept": True, "mentions": 13}}
        names = [c["kw"] for c in ka.concept_candidates(brief, wiki_kw, ref)]
        self.assertNotIn("결정 피로", names)


class StrataTest(unittest.TestCase):
    def test_stratum_boundaries(self):
        self.assertEqual(ka.stratum_of("2026-05-31"), "① 창세기")
        self.assertEqual(ka.stratum_of("2026-07-27"), "③ 브리핑 엔진")
        self.assertEqual(ka.stratum_of("2026-12-18"), "⑥ 금요일 결재")


if __name__ == "__main__":
    unittest.main()
