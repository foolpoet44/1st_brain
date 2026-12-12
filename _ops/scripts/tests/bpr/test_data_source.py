"""원문 소스 로더 검증 — 자격증명 없을 때 CSV 폴백이 동작하는지.

라이브 Supabase 호출은 자격증명/네트워크가 필요하므로 여기서는 다루지 않는다.
"""

import pandas as pd
import pytest

from ingestion.data_source import (
    load_signals,
    supabase_available,
    default_table,
    _normalize_jsonb,
)


@pytest.fixture(autouse=True)
def clear_supabase_env(monkeypatch):
    """테스트 격리: 세션 환경변수가 폴백 검증에 새지 않도록 per-test로 제거한다."""
    monkeypatch.delenv("SUPABASE_URL", raising=False)
    monkeypatch.delenv("SUPABASE_SERVICE_KEY", raising=False)


def test_supabase_unavailable_without_creds():
    assert supabase_available() is False


@pytest.fixture
def synthetic_csv(tmp_path):
    """합성 신호 CSV.

    원본 테스트는 저장소 루트의 실데이터 CSV(bp_reports_rows_260615.csv)를 읽었다. 그 파일은
    조직 신호 원문이라 허브(공개 발행 가능)에 이관하지 않았으므로(명세: 원본 권위는 bp_report2
    Supabase), 같은 폴백 코드 경로를 합성 데이터로 검증한다.
    """
    path = tmp_path / "signals.csv"
    pd.DataFrame({
        "id": ["00000000-0000-0000-0000-000000000001", "00000000-0000-0000-0000-000000000002"],
        "summary": ["합성 신호 하나", "합성 신호 둘"],
        "opinions": ["의견 하나", "의견 둘"],
        "risk_level": ["HIGH", "LOW"],
    }).to_csv(path, index=False)
    return str(path)


def test_auto_falls_back_to_csv(synthetic_csv):
    df, used = load_signals(source="auto", csv_path=synthetic_csv)
    assert used == "csv"
    assert len(df) > 0
    assert "summary" in df.columns


def test_explicit_csv_source(synthetic_csv):
    df, used = load_signals(source="csv", csv_path=synthetic_csv)
    assert used == "csv"
    assert len(df) > 0


def test_missing_csv_raises(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_signals(source="csv", csv_path=str(tmp_path / "없는파일.csv"))


def test_supabase_forced_without_creds_errors():
    with pytest.raises(RuntimeError):
        load_signals(source="supabase")


def test_default_table_env(monkeypatch):
    assert default_table() == "bp_reports"
    monkeypatch.setenv("SUPABASE_BP_TABLE", "custom_reports")
    assert default_table() == "custom_reports"


def test_normalize_jsonb_matches_csv_string_shape():
    """Supabase jsonb 컬럼(list/dict)을 CSV와 동일한 JSON 문자열로 직렬화한다."""
    df = pd.DataFrame([
        {"id": "a", "opinions": ["테스트"], "details": [], "summary": "현장"},
        {"id": "b", "opinions": [], "details": {"k": "v"}, "summary": "현장2"},
    ])
    out = _normalize_jsonb(df)
    # 다운스트림 clean_text가 .strip()을 호출할 수 있도록 모두 문자열이어야 한다
    assert out["opinions"].map(lambda v: isinstance(v, str)).all()
    assert out["details"].map(lambda v: isinstance(v, str)).all()
    # 한글이 유니코드 이스케이프 없이(ensure_ascii=False) CSV와 동일하게 보존
    assert out.loc[0, "opinions"] == '["테스트"]'
    assert out.loc[0, "details"] == "[]"
    # 스칼라 컬럼은 그대로 둔다
    assert out.loc[0, "summary"] == "현장"
