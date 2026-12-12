"""InsightExporter가 bp_signal 적재 계약(EX_PIPELINE_CONTRACT)을 정확히 따르는지 검증.

오프라인(키 없음)에서도 유효한 페이로드가 생성되며, 비어 있는 LLM 산출을
날조하지 않는지(framework_meta/cluster_ref 부재) 확인한다.
"""

import os
import pandas as pd
import pytest

os.environ.pop("OPENAI_API_KEY", None)
os.environ.pop("ANTHROPIC_API_KEY", None)

from insight_pipeline import InsightPipeline  # noqa: E402
from persistence.insight_exporter import (  # noqa: E402
    build_payload,
    make_run_id,
    assert_idempotent_keys,
)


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
        "opinions": ["충원 시급.", "코칭 필요.", "결속 높음.", "처우 개선.", "성장 확보.", "번아웃 경보."],
        "risk_level": ["HIGH", "MEDIUM", "LOW", "HIGH", "LOW", "CRITICAL"],
    })


def test_payload_matches_contract_offline(sample_df):
    results = InsightPipeline().run_pipeline(sample_df)
    run_id = make_run_id()
    payload = build_payload(results, run_id)

    # 최상위 계약 구조
    assert payload["run_id"] == run_id
    assert isinstance(payload["insights"], list)
    assert isinstance(payload["enrichments"], list)

    valid_ids = set(sample_df["id"])
    for enr in payload["enrichments"]:
        assert enr["report_id"] in valid_ids          # report_id 필수, 실재 id
        assert len(enr) > 1                            # report_id 외 보강값 존재
        # 오프라인: LLM 산출은 날조하지 않음
        assert "framework_meta" not in enr
        assert "cluster_ref" not in enr
        if "novelty_score" in enr:
            assert 0.0 <= enr["novelty_score"] <= 1.0

    for ins in payload["insights"]:
        assert ins["kind"] and ins["scope"]            # 필수 필드
        assert ins["payload"] is not None
        # 오프라인 가용 insight는 novelty 뿐
        assert ins["kind"] == "novelty"
        assert ins["scope"].startswith("report:")


def test_idempotent_keys_unique(sample_df):
    results = InsightPipeline().run_pipeline(sample_df)
    payload = build_payload(results, make_run_id())
    # UNIQUE(run_id, kind, scope) 위반이 없어야 한다
    assert assert_idempotent_keys(payload) is True


def test_deterministic_for_same_run_id(sample_df):
    results = InsightPipeline().run_pipeline(sample_df)
    p1 = build_payload(results, "ex-fixed")
    p2 = build_payload(results, "ex-fixed")
    assert p1 == p2  # 동일 run_id·동일 results → 동일 페이로드(멱등)


def test_json_serializable(sample_df):
    import json
    results = InsightPipeline().run_pipeline(sample_df)
    payload = build_payload(results, make_run_id())
    json.dumps(payload, ensure_ascii=False)  # 예외 없이 직렬화되어야 함
