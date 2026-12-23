"""머리말 날짜 문지기 시험 — 임시 git 저장소에 진짜 pre-commit 훅을 깔고 실제 커밋으로 확인한다.

볼트의 노트는 하나도 건드리지 않는다. 훅·두 문지기 스크립트를 임시 저장소로 복사해서 쓴다.
실행: python3 tests/test_frontmatter_dates.py
"""
import shutil
import subprocess
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

VAULT = Path(__file__).resolve().parents[1]
TODAY = datetime.now(timezone(timedelta(hours=9))).strftime("%Y-%m-%d")
OLD = "---\ntitle: 예전 노트\ncreated: 2026-04-14\nupdated: 2026-07-18\ntype: concept\n---\n\n# 예전 노트\n\n첫 문단.\n"


def run(cwd, *args):
    """명령을 실행한다. git 은 훅 출력을 stderr 로 내보내므로 out 에 둘을 합쳐 둔다."""
    r = subprocess.run(list(args), cwd=cwd, capture_output=True, text=True)
    r.out = r.stdout + r.stderr
    return r


class DatesTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = Path(self.tmp.name)
        r = self.repo
        run(r, "git", "init", "-q")
        run(r, "git", "config", "user.name", "t")
        run(r, "git", "config", "user.email", "t@t")
        for rel in (".githooks/pre-commit", "_ops/scripts/frontmatter_dates.py", "_ops/scripts/secret_guard.py"):
            (r / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(VAULT / rel, r / rel)
        run(r, "git", "config", "core.hooksPath", ".githooks")
        self.write("wiki/concepts/old.md", OLD)
        self.write("wiki/concepts/nodate.md", "---\ntitle: 칸 없음\ncreated: 2026-05-01\n---\n본문\n")
        self.write("wiki/concepts/_index.md", "---\nupdated: 2026-01-01\n---\n- [[old]]\n")
        self.write("_ops/note.md", "---\ncreated: 2026-01-01\nupdated: 2026-01-01\n---\n본문\n")
        run(r, "git", "add", "-A")
        run(r, "git", "commit", "-q", "--no-verify", "-m", "init")

    def tearDown(self):
        self.tmp.cleanup()

    # --- 도우미 ---
    def write(self, rel, text):
        p = self.repo / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")

    def commit(self, *paths, msg="t"):
        for p in paths:
            run(self.repo, "git", "add", "--", p)
        return run(self.repo, "git", "commit", "-q", "-m", msg)

    def committed(self, rel):
        return run(self.repo, "git", "show", f"HEAD:{rel}").stdout

    def worktree(self, rel):
        return (self.repo / rel).read_text(encoding="utf-8")

    # --- 시험 ---
    def test_body_change_sets_updated_today(self):
        self.write("wiki/concepts/old.md", OLD + "\n보강 문단.\n")
        r = self.commit("wiki/concepts/old.md")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn(f"updated: {TODAY}", self.committed("wiki/concepts/old.md"))
        self.assertIn(f"updated: {TODAY}", self.worktree("wiki/concepts/old.md"))
        self.assertIn("created: 2026-04-14", self.committed("wiki/concepts/old.md"))
        self.assertEqual(run(self.repo, "git", "status", "--short").stdout.strip(), "")  # 남은 차이 없음

    def test_frontmatter_only_keeps_updated(self):
        self.write("wiki/concepts/old.md", OLD.replace("title: 예전 노트", "title: 새 제목"))
        self.commit("wiki/concepts/old.md")
        self.assertIn("updated: 2026-07-18", self.committed("wiki/concepts/old.md"))

    def test_whitespace_only_keeps_updated(self):
        self.write("wiki/concepts/old.md", OLD.replace("첫 문단.\n", "첫 문단.   \n\n\n"))
        self.commit("wiki/concepts/old.md")
        self.assertIn("updated: 2026-07-18", self.committed("wiki/concepts/old.md"))

    def test_index_and_out_of_scope_untouched(self):
        self.write("wiki/concepts/_index.md", "---\nupdated: 2026-01-01\n---\n- [[old]]\n- [[new]]\n")
        self.write("_ops/note.md", "---\ncreated: 2026-01-01\nupdated: 2026-01-01\n---\n본문 바뀜\n")
        self.commit("wiki/concepts/_index.md", "_ops/note.md")
        self.assertIn("updated: 2026-01-01", self.committed("wiki/concepts/_index.md"))
        self.assertIn("updated: 2026-01-01", self.committed("_ops/note.md"))

    def test_new_note_gets_updated_from_created(self):
        self.write("outputs/drafts/new.md", "---\ntitle: 새 초안\ncreated: 2026-12-17\n---\n본문\n")
        r = self.commit("outputs/drafts/new.md")
        self.assertIn("FRONTMATTER_DATES_FILL", r.out)
        text = self.committed("outputs/drafts/new.md")
        self.assertIn("created: 2026-12-17\nupdated: 2026-12-17\n", text)

    def test_missing_updated_inserted_after_created(self):
        self.write("wiki/concepts/nodate.md", "---\ntitle: 칸 없음\ncreated: 2026-05-01\n---\n본문 보강\n")
        self.commit("wiki/concepts/nodate.md")
        self.assertIn(f"created: 2026-05-01\nupdated: {TODAY}\n", self.committed("wiki/concepts/nodate.md"))

    def test_created_change_warns_but_commits(self):
        self.write("wiki/concepts/old.md", OLD.replace("created: 2026-04-14", "created: 2026-12-18"))
        r = self.commit("wiki/concepts/old.md")
        self.assertEqual(r.returncode, 0)
        self.assertIn("FRONTMATTER_DATES_WARN", r.out)
        self.assertIn("created: 2026-12-18", self.committed("wiki/concepts/old.md"))

    def test_unstaged_edits_are_not_swept_in(self):
        # 스테이징한 보강만 커밋되고, 그 뒤에 쓴(스테이징 안 한) 문장은 작업 파일에만 남아야 한다
        self.write("wiki/concepts/old.md", OLD + "\n스테이징한 보강.\n")
        run(self.repo, "git", "add", "wiki/concepts/old.md")
        self.write("wiki/concepts/old.md", OLD + "\n스테이징한 보강.\n\n아직 저장 안 한 문장.\n")
        r = run(self.repo, "git", "commit", "-q", "-m", "partial")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        c = self.committed("wiki/concepts/old.md")
        self.assertIn(f"updated: {TODAY}", c)
        self.assertNotIn("아직 저장 안 한 문장", c)
        w = self.worktree("wiki/concepts/old.md")
        self.assertIn("아직 저장 안 한 문장", w)
        self.assertIn(f"updated: {TODAY}", w)

    def test_grouped_commits_like_nightly_sync(self):
        # sync_brain.sh 처럼 전부 담았다가 풀고, 폴더별로 다시 담아 커밋한다
        self.write("wiki/concepts/old.md", OLD + "\n밤 저장 보강.\n")
        self.write("outputs/briefings/B.md", "---\ncreated: 2026-12-23\n---\n브리핑\n")
        run(self.repo, "git", "add", "-A")
        run(self.repo, "git", "reset", "-q")
        self.assertEqual(self.commit("wiki/", msg="knowledge").returncode, 0)
        self.assertEqual(self.commit("outputs/", msg="content").returncode, 0)
        self.assertIn(f"updated: {TODAY}", self.committed("wiki/concepts/old.md"))
        self.assertIn("updated: 2026-12-23", self.committed("outputs/briefings/B.md"))
        self.assertEqual(run(self.repo, "git", "status", "--short").stdout.strip(), "")

    def test_pathspec_commit(self):
        self.write("wiki/concepts/old.md", OLD + "\n경로 지정 커밋.\n")
        r = run(self.repo, "git", "commit", "-q", "-m", "p", "--", "wiki/concepts/old.md")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn(f"updated: {TODAY}", self.committed("wiki/concepts/old.md"))

    def test_secret_guard_still_blocks(self):
        self.write("wiki/concepts/old.md", OLD + "\n" + "ghp" + "_" + "b" * 36 + "\n")
        r = self.commit("wiki/concepts/old.md")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("SECRET_GUARD_BLOCK", r.out)


if __name__ == "__main__":
    unittest.main(verbosity=2)
