"""파이프라인이 API 키 없이도 실제 데이터로 끝까지 동작하는지 검증하는 스모크 테스트.

LLM 단계는 키가 없으면 자동으로 건너뛰므로, 이 테스트는 오프라인 경로
(전처리 → 임베딩 폴백 → 차원축소 → 클러스터링 → 신규성)가 깨지지 않는지 확인한다.
"""

import os
import pandas as pd
import pytest

# 키 없이 오프라인 폴백 경로를 강제
os.environ.pop("OPENAI_API_KEY", None)
os.environ.pop("ANTHROPIC_API_KEY", None)

from insight_pipeline import InsightPipeline  # noqa: E402
from preprocessing.text_processor import TextProcessor  # noqa: E402


@pytest.fixture
def sample_df():
    return pd.DataFrame({
        "id": [f"00000000-0000-0000-0000-00000000000{i}" for i in range(6)],
        "summary": [
            "인력 공백으로 업무 과부하가 발생한다.",
            "리더와 소통이 어려워 방향성을 잃었다.",
            "협업이 잘 되어 프로젝트를 성공했다.",
            "보상 불만으로 이탈 우려가 있다.",
            "새 기술 도입으로 유능성이 향상됐다.",
            "충원 지연으로 소진이 가속된다.",
        ],
        "opinions": [
            "충원 시급, 소진 위험.",
            "리더십 코칭 필요.",
            "결속력 높음.",
            "처우 개선 검토.",
            "성장 동력 확보.",
            "번아웃 경보.",
        ],
        "risk_level": ["HIGH", "MEDIUM", "LOW", "HIGH", "LOW", "CRITICAL"],
    })


def test_text_processor_filters_noise():
    proc = TextProcessor()
    row = {"summary": "test222", "opinions": "유의미한 내용"}
    out = proc.process_signal(row)
    assert out["summary"] == ""
    assert "유의미한 내용" in out["combined_text"]


def test_pipeline_runs_offline(sample_df):
    results = InsightPipeline().run_pipeline(sample_df)

    # 오프라인 폴백 경로가 선택됐는지
    assert results["backends"]["embedder"] == "offline-tfidf"
    assert results["backends"]["llm_available"] is False

    # 클러스터 라벨이 각 신호에 대해 1:1로 산출됐는지
    assert len(results["cluster_labels"]) == len(sample_df)

    # 신규성 점수가 모든 신호에 대해 산출됐고 0~1 범위인지
    assert len(results["novelty"]) == len(sample_df)
    for n in results["novelty"]:
        assert 0.0 <= n["novelty_score"] <= 1.0

    # LLM 미가용이므로 인과/평정은 비어 있어야 한다(가짜값 없음)
    assert results["causal_chains"] == {}
    assert results["positive_deviance"] is None


def test_empty_dataframe_guard():
    results = InsightPipeline().run_pipeline(pd.DataFrame())
    assert results["cluster_labels"] == []
    assert results["novelty"] == []
    assert "combined_text" in results["processed_data"].columns


def test_tiny_sample_all_noise():
    """min_cluster_size 미만 표본은 크래시 없이 전부 노이즈(-1)여야 한다."""
    tiny = pd.DataFrame({
        "summary": ["인력 공백.", "협업 성공."],
        "opinions": ["충원 시급.", "결속 높음."],
    })
    results = InsightPipeline().run_pipeline(tiny)
    assert list(int(x) for x in results["cluster_labels"]) == [-1, -1]
