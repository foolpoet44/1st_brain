"""비밀키 문지기 시험 — 임시 git 저장소에서 막을 것은 막고, 평범한 문서는 통과시키는지 본다.

가짜 키는 조각을 이어 붙여 만든다. 이 시험 파일 자체가 GitHub 비밀 탐지에 걸리지 않게 하기 위해서다.
실행: python3 tests/test_secret_guard.py
"""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

GUARD = Path(__file__).resolve().parents[1] / "_ops" / "scripts" / "secret_guard.py"


def run(cwd, *args):
    return subprocess.run(list(args), cwd=cwd, capture_output=True, text=True)


class GuardTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = Path(self.tmp.name)
        run(self.repo, "git", "init", "-q")
        # 이미 있던 내용은 문제 삼지 않는지 보기 위해, 키 형식 설명문을 먼저 커밋해 둔다
        (self.repo / "old.md").write_text("예전 문서: " + "ghp" + "_" + "a" * 36 + "\n", encoding="utf-8")
        run(self.repo, "git", "add", "-A")
        run(self.repo, "git", "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--no-verify", "-m", "init")

    def tearDown(self):
        self.tmp.cleanup()

    def stage(self, name, text):
        p = self.repo / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
        run(self.repo, "git", "add", "-A")
        return run(self.repo, sys.executable, str(GUARD))

    def test_plain_note_passes(self):
        r = self.stage("wiki/note.md", "# 결정 피로\n오후 결정은 다음 날 다시 본다.\n")
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_existing_content_not_rechecked(self):
        # 예전 줄은 그대로 두고 다른 줄만 고치면 통과해야 한다
        r = self.stage("old.md", "예전 문서: " + "ghp" + "_" + "a" * 36 + "\n새 줄\n")
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_new_key_blocked_and_not_printed(self):
        key = "sk-" + "ant-" + "x" * 40
        r = self.stage("notes/memo.md", f"키: {key}\n")
        self.assertEqual(r.returncode, 1)
        self.assertIn("Anthropic", r.stdout)
        self.assertNotIn(key, r.stdout)  # 키 값은 출력에 나오면 안 된다

    def test_plugin_bundle_blocked(self):
        r = self.stage(".obsidian/plugins/some-plugin/main.js", "console.log(1)\n")
        self.assertEqual(r.returncode, 1)
        self.assertIn("플러그인", r.stdout)

    def test_minified_line_blocked(self):
        r = self.stage("vendor/bundle.js", "a" * 25_000 + "\n")
        self.assertEqual(r.returncode, 1)

    def test_env_file_blocked(self):
        r = self.stage(".env", "X=1\n")
        self.assertEqual(r.returncode, 1)


if __name__ == "__main__":
    unittest.main()
