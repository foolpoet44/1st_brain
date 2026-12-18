"""세션용 컨텍스트 생성기 시험 — 요약 우선순위, 자동 발췌, 개인 영역 차단, 최근 변경 필터.

실행: python3 tests/test_gen_context.py
"""
import datetime as dt
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "_ops" / "scripts"))
import gen_context as gc  # noqa: E402

DOC_WITH_SUMMARY = """---
title: "결정 피로"
summary: 의지가 아니라 결정 구조의 문제
type: concept
status: seed
evidence: mixed
---
# 결정 피로

## Compiled Truth

### 정의 [inferred]

결정을 거듭할수록 질이 떨어진다. 둘째 문장.
"""

DOC_WITHOUT_SUMMARY = """---
title: Pulse Check
type: project
status: growing
---
# Pulse Check

## Compiled Truth

조직 건강도 실시간 진단 도구. [[wiki/concepts/sdt|자기결정이론]] 기반.

---

## Timeline

### 2026-04-29

- Timeline 문장은 요약에 쓰이지 않는다.
"""


class SummaryTest(unittest.TestCase):
    def write(self, root, rel, text):
        p = root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
        return p

    def test_frontmatter_summary_wins(self):
        with tempfile.TemporaryDirectory() as d:
            r = gc.describe(self.write(Path(d), "wiki/concepts/a.md", DOC_WITH_SUMMARY))
        self.assertEqual(r["summary"], "의지가 아니라 결정 구조의 문제")
        self.assertFalse(r["auto"])
        self.assertEqual(r["meta"], "concept·seed·mixed")

    def test_auto_summary_from_compiled_truth(self):
        with tempfile.TemporaryDirectory() as d:
            r = gc.describe(self.write(Path(d), "projects/pulse-check/README.md", DOC_WITHOUT_SUMMARY))
        self.assertTrue(r["auto"])
        self.assertEqual(r["summary"], "조직 건강도 실시간 진단 도구.")
        self.assertNotIn("Timeline", r["summary"])

    def test_plain_strips_links_and_tags(self):
        self.assertEqual(gc.plain("**굵게** [[wiki/x|별칭]] [[y]] [confirmed]"), "굵게 별칭 y")

    def test_meta_lines_skipped(self):
        body = "## Compiled Truth\n\n2026-11-11 신설.\n\n(원문: Drive 문서, 사본 inbox/drive/x.md)\n\n작성일: 2026-07-31\n\n진짜 첫 문장은 이것이다. 다음 문장.\n"
        self.assertEqual(gc.first_sentence(body), "진짜 첫 문장은 이것이다.")

    def test_clip(self):
        self.assertEqual(len(gc.clip("가" * 200)), gc.SUMMARY_MAX)

    def test_private_and_index_excluded(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self.write(root, "wiki/concepts/a.md", DOC_WITH_SUMMARY)
            self.write(root, "wiki/concepts/_index.md", "# 목차\n")
            self.write(root, "personal/taste/b.md", DOC_WITH_SUMMARY)
            paths = [r["path"] for _, rs in gc.collect(root) for r in rs]
            self.assertEqual(paths, ["wiki/concepts/a.md"])
            self.assertTrue(gc.is_private("inbox/taste/card.md"))


class NowTest(unittest.TestCase):
    def test_recent_changes_window(self):
        log = "## [2026-12-18] 새 문서 [KNOWLEDGE]\n\n## [2026-12-01] 오래된 일 [OPS]\n\n## [2026-12-12] 경계 [OPS]\n"
        got = gc.recent_changes(log, dt.date(2026, 12, 19))
        self.assertEqual(got, [("2026-12-18", "새 문서 [KNOWLEDGE]"), ("2026-12-12", "경계 [OPS]")])

    def test_render_now_without_optional_files(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "projects" / "p").mkdir(parents=True)
            (root / "projects" / "p" / "README.md").write_text(DOC_WITHOUT_SUMMARY, encoding="utf-8")
            text = gc.render_now(gc.collect(root), dt.date(2026, 12, 19), root)
        self.assertIn("Pulse Check", text)
        self.assertIn("기록 없음", text)


if __name__ == "__main__":
    unittest.main()
