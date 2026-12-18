import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from verify_citations import verify  # noqa: E402

SRC = "제56조(연장·야간 및 휴일 근로)\n사용자는   연장근로에 대하여 통상임금의 100분의 50 이상을 가산하여 지급하여야 한다."


def card(**over):
    base = {
        "source": {"종류": "법령", "문서번호": "제56조", "일자": "2026-01-01", "원문경로": "src.txt"},
        "law": [{"법령": "근로기준법", "조항": "제56조", "적용시점": "2026-01-01"}],
        "quote": "통상임금의 100분의 50 이상을 가산하여 지급하여야 한다",
        "status": "초안",
    }
    base.update(over)
    return base


class VerifyTest(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.TemporaryDirectory()
        (Path(self.d.name) / "src.txt").write_text(SRC, encoding="utf-8")
        self.root = Path(self.d.name)

    def tearDown(self):
        self.d.cleanup()

    def test_valid_card_passes_even_with_whitespace_difference(self):
        self.assertEqual(verify(card(quote="사용자는 연장근로에 대하여 통상임금의 100분의 50 이상을"), self.root), [])

    def test_quote_not_in_source_is_rejected(self):
        errs = verify(card(quote="통상임금의 100분의 30 이상을 가산하여"), self.root)
        self.assertTrue(any("원문에 그대로 존재하지 않는다" in e for e in errs))

    def test_missing_source_file(self):
        c = card()
        c["source"]["원문경로"] = "nope.txt"
        self.assertTrue(any("찾을 수 없다" in e for e in verify(c, self.root)))

    def test_doc_number_must_appear_in_source(self):
        c = card()
        c["source"]["문서번호"] = "임금근로시간정책팀-9999"
        self.assertTrue(any("문서번호" in e for e in verify(c, self.root)))

    def test_bad_article_format_and_kind(self):
        c = card(law=[{"법령": "근로기준법", "조항": "56조", "적용시점": "2026-01-01"}])
        c["source"]["종류"] = "블로그"
        errs = verify(c, self.root)
        self.assertTrue(any("조항 형식" in e for e in errs))
        self.assertTrue(any("source.종류" in e for e in errs))

    def test_approved_card_needs_reviewer(self):
        self.assertTrue(any("reviewer" in e for e in verify(card(status="승인"), self.root)))
        self.assertEqual(verify(card(status="승인", reviewer="담당자"), self.root), [])


if __name__ == "__main__":
    unittest.main()
