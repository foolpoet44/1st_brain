"""insight_weekly.py 검증 — M3 파이프라인이 허브 Signal 노트까지 가는 종단 경로(A7).

합성 신호만 쓴다. 키가 없는 오프라인 경로라 LLM 단계는 건너뛰고, 그래도 노트가 정상 생성되며
원문·식별 정보가 노트에 새지 않는지 확인한다.
"""

import os
import sys
from datetime import date
from pathlib import Path

import pandas as pd
import pytest

os.environ.pop("OPENAI_API_KEY", None)
os.environ.pop("ANTHROPIC_API_KEY", None)

# tests/bpr/ 에서 _ops/scripts 를 import 경로에 올린다(conftest 없이도 단독 실행되게).
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import insight_weekly as iw  # noqa: E402

# 노트에 절대 나오면 안 되는 문자열(원문 흉내). 노트에 새면 테스트가 실패한다.
SECRET_SUMMARY = "ZZ비밀요약-팀장이름홍길동-인력공백"
SECRET_OPINION = "ZZ비밀의견-특정조직A팀"


@pytest.fixture(autouse=True)
def clear_env(monkeypatch):
    monkeypatch.delenv("SUPABASE_URL", raising=False)
    monkeypatch.delenv("SUPABASE_SERVICE_KEY", raising=False)


@pytest.fixture
def signal_csv(tmp_path):
    ids = ["abcdef01-0000-0000-0000-00000000000%d" % i for i in range(6)]
    pd.DataFrame({
        "id": ids,
        "summary": [SECRET_SUMMARY + str(i) for i in range(6)],
        "opinions": [SECRET_OPINION] * 6,
        "risk_level": ["HIGH", "MEDIUM", "LOW", "HIGH", "LOW", "CRITICAL"],
    }).to_csv(tmp_path / "s.csv", index=False)
    return str(tmp_path / "s.csv")


def test_short_ids_are_unique_even_when_prefixes_collide():
    """앞부분이 같은 ID 도 서로 구별되도록 길이를 늘린다(고정 8자리면 전부 같은 ID 로 보인다)."""
    ids = ["f0e1d2c3-1111-4111-8111-%012d" % i for i in range(5)]
    short = iw.short_ids(ids)
    assert len(set(short)) == 5
    assert all(len(s) >= 8 for s in short)


def test_short_ids_stay_short_when_already_unique():
    ids = ["aaaaaaaa-0000-4000-8000-000000000001", "bbbbbbbb-0000-4000-8000-000000000002"]
    assert iw.short_ids(ids) == ["aaaaaaaa", "bbbbbbbb"]


def test_iso_week_id():
    assert iw.iso_week_id(date(2026, 12, 11)) == "2026-W50"
    assert iw.iso_week_id(date(2026, 1, 1)) == "2026-W01"


def test_skips_when_no_source(tmp_path, capsys):
    """자격증명도 CSV 도 없으면 실패가 아니라 건너뜀(종료 0). Actions 가 빨갛게 되지 않게."""
    code = iw.main(["--source", "auto", "--vault", str(tmp_path), "--date", "2026-12-14"])
    assert code == 0
    assert "skipped" in capsys.readouterr().out
    assert not (tmp_path / "Atoms").exists()


def test_end_to_end_writes_signal_note(tmp_path, signal_csv, capsys):
    code = iw.main(["--source", "csv", "--csv", signal_csv, "--vault", str(tmp_path),
                    "--date", "2026-12-14"])
    assert code == 0
    note = tmp_path / "Atoms/signals/bp-signal-insight-2026-W51.md"
    assert note.exists()
    text = note.read_text(encoding="utf-8")
    assert text.startswith("---\ntype: Signal\n")
    assert "# BP 신호 주간 인사이트 2026-W51" in text
    assert "분석한 신호: **6건**" in text
    assert "위험도 분포" in text and "HIGH 2" in text
    assert "## 핵심 통계" in text and "## csp-brain 연결점" in text  # Type/Signal 양식의 섹션
    assert "LLM 단계" in text and "미사용" in text  # 키 없음을 숨기지 않는다


def test_note_leaks_no_raw_text_or_full_ids(tmp_path, signal_csv):
    iw.main(["--source", "csv", "--csv", signal_csv, "--vault", str(tmp_path), "--date", "2026-12-14"])
    text = (tmp_path / "Atoms/signals/bp-signal-insight-2026-W51.md").read_text(encoding="utf-8")
    assert "ZZ비밀" not in text
    assert "홍길동" not in text
    assert "abcdef01-0000" not in text  # 전체 UUID 는 쓰지 않는다


def test_rerun_same_week_keeps_one_note(tmp_path, signal_csv):
    for _ in range(2):
        iw.main(["--source", "csv", "--csv", signal_csv, "--vault", str(tmp_path), "--date", "2026-12-14"])
    notes = list((tmp_path / "Atoms/signals").glob("*.md"))
    assert len(notes) == 1
    assert not list((tmp_path / "Atoms/signals").glob("*.part"))


def test_bad_date_is_config_error(tmp_path):
    assert iw.main(["--vault", str(tmp_path), "--date", "내일"]) == 2


def test_missing_csv_is_failure_not_skip(tmp_path):
    """명시적으로 csv 를 지정했는데 파일이 없으면 조용히 넘기지 않고 실패(1)."""
    code = iw.main(["--source", "csv", "--csv", str(tmp_path / "없음.csv"), "--vault", str(tmp_path),
                    "--date", "2026-12-14"])
    assert code == 1


def test_signal_note_follows_hub_signal_type(tmp_path, signal_csv):
    """Type/Signal.md 가 요구하는 프론트매터 키(source, date, related_to)와 섹션을 지킨다."""
    iw.main(["--source", "csv", "--csv", signal_csv, "--vault", str(tmp_path), "--date", "2026-12-14"])
    text = (tmp_path / "Atoms/signals/bp-signal-insight-2026-W51.md").read_text(encoding="utf-8")
    front = text.split("---\n")[1]
    for key in ("type: Signal", "source:", "date: 2026-12-14", "related_to:"):
        assert key in front
