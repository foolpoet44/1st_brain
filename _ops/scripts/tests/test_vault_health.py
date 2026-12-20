"""vault_health 테스트 — 전부 tmp_path 위의 가짜 볼트, 실제 볼트는 건드리지 않는다."""
import json
import sys
from pathlib import Path

# tests/ 에는 __init__.py 가 없으므로 상위 scripts/ 를 직접 경로에 추가한다 (기존 테스트와 같은 방식).
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import vault_health as vh  # noqa: E402


def make_vault(root: Path):
    """작은 가짜 볼트: 연결된 문서, 고아, 깨진 링크, 별칭, 개인 영역, inbox."""
    files = {
        "wiki/concepts/a.md": "---\ntitle: A\n---\n## Compiled Truth\n내용 [confirmed]\n[[b]] [[없는문서]]\n## Timeline\n",
        "wiki/concepts/b.md": "---\ntitle: B\naliases: [비]\n---\n[[a]]\n",
        "wiki/concepts/c.md": "---\ntitle: C\naliases:\n  - 씨\n---\n본문\n",
        "wiki/signals/s.md": "---\ntitle: S\n---\n[[비]] [[씨]] `[[코드안링크]]`\n",
        "Atoms/concepts/orphan.md": "\ufeff# 고아 원자\n",
        "inbox/notes/done.md": "---\nprocessed: true\n---\n",
        "inbox/notes/todo.md": "---\ntitle: 할일\n---\n",
        "personal/taste/secret.md": "[[개인전용깨진링크]]\n",
        "projects/worldmonitor/huge.md": "[[무시되어야함]]\n",
    }
    for rel, text in files.items():
        p = root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
    (root / "_ops").mkdir(exist_ok=True)


def test_measure_counts(tmp_path):
    make_vault(tmp_path)
    r = vh.measure(str(tmp_path))

    # 깨진 링크는 '없는문서' 하나뿐 — 코드 안, 개인 영역, worldmonitor 링크는 세지 않는다
    assert r["broken_targets"] == 1
    assert r["broken_top"][0]["target"] == "없는문서"
    assert "개인전용깨진링크" not in json.dumps(r, ensure_ascii=False)

    # 별칭으로 들어온 링크도 연결로 친다 → b, c 는 고아가 아니다. s 와 Atoms 원자는 고아.
    assert r["orphans"].get("wiki/concepts", 0) == 0
    assert r["orphans"]["wiki/signals"] == 1
    assert r["orphans"]["Atoms"] == 1

    # 구조 채택률: BOM 으로 시작하는 Atoms 문서는 머리말 없음으로 센다
    assert r["structure"]["wiki"]["compiled_truth"] == 1
    assert r["structure"]["wiki"]["epistemic"] == 1
    assert r["structure"]["Atoms"]["frontmatter"] == 0

    assert r["inbox_unprocessed"] == ["inbox/notes/todo.md"]


def test_write_is_idempotent_and_shows_delta(tmp_path):
    make_vault(tmp_path)
    r = vh.measure(str(tmp_path))
    assert vh.write_outputs(str(tmp_path), "2026-12-13", r) == "written"
    # 같은 날 재실행은 아무것도 덧붙이지 않는다
    assert vh.write_outputs(str(tmp_path), "2026-12-13", r) == "skipped"

    # 다음 주: 깨진 링크를 하나 더 만들고 다시 잰다
    (tmp_path / "wiki/concepts/b.md").write_text("---\ntitle: B\naliases: [비]\n---\n[[a]] [[또없음]]\n",
                                                encoding="utf-8")
    r2 = vh.measure(str(tmp_path))
    assert vh.write_outputs(str(tmp_path), "2026-12-20", r2) == "written"

    rows = (tmp_path / "_ops/vault-health.jsonl").read_text(encoding="utf-8").strip().splitlines()
    assert [json.loads(x)["date"] for x in rows] == ["2026-12-13", "2026-12-20"]
    log = (tmp_path / "_ops/lint-log.md").read_text(encoding="utf-8")
    assert log.count("주간 볼트 검진") == 2
    assert "지난번보다 +1" in log


def test_dry_run_writes_nothing(tmp_path):
    make_vault(tmp_path)
    assert vh.main(["--root", str(tmp_path), "--dry-run", "--date", "2026-12-20"]) == 0
    assert not (tmp_path / "_ops/vault-health.jsonl").exists()
    assert not (tmp_path / "_ops/lint-log.md").exists()


def test_bad_root_returns_error(tmp_path):
    assert vh.main(["--root", str(tmp_path / "nope"), "--dry-run"]) == 2


def test_corrupt_history_line_is_skipped(tmp_path):
    make_vault(tmp_path)
    (tmp_path / "_ops/vault-health.jsonl").write_text('{"date": "2026-12-06"}\n깨진줄\n', encoding="utf-8")
    rows = vh.load_history(str(tmp_path / "_ops/vault-health.jsonl"))
    assert [r["date"] for r in rows] == ["2026-12-06"]
