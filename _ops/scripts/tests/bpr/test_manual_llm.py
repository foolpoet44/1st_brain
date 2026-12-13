"""수동 LLM 운영 모드 검증.

ANTHROPIC_API_KEY 없이도, 운영자(Claude Code)가 작성한 답안 파일이 있으면
평정/인과 단계가 manual 모드로 동작하고, 없으면 off로 안전하게 비워지는지 확인한다.
"""

import os
import json

from llm.manual_store import load_manual_store
from evaluation.framework_evaluator import FrameworkEvaluator
from insights.insight_engine import InsightEngine

os.environ.pop("ANTHROPIC_API_KEY", None)


def _write_answers(tmp_path):
    sid = "00000000-0000-0000-0000-000000000001"
    answers = {
        f"framework:{sid}": {
            "sdt": {"autonomy": 0.5, "competence": 0.6, "relatedness": 0.4},
            "ldx": {"leader_member_exchange": 0.4},
            "pos": {"perceived_org_support": 0.3},
            "jdr": {"demand": 0.9, "resource": 0.2, "burnout_risk": 0.85},
            "evidence": "과부하",
            "rationale": "demand 지배",
        },
        f"causal:{sid}": {
            "chain": ["인력 공백", "과부하", "이탈"],
            "edges": [{"src": "인력 공백", "dst": "과부하", "relation": "causal", "weight": 0.9}],
        },
    }
    p = tmp_path / "llm_answers_test.json"
    p.write_text(json.dumps({"run_id": "test", "answers": answers}), encoding="utf-8")
    return str(p), sid


def test_off_mode_without_answers(monkeypatch):
    monkeypatch.setenv("EX_LLM_ANSWERS", "/nonexistent/none.json")
    assert FrameworkEvaluator().mode == "off"
    assert FrameworkEvaluator().available is False
    assert FrameworkEvaluator().evaluate_signal("text", signal_id="x") is None


def test_manual_mode_injects_answers(tmp_path, monkeypatch):
    path, sid = _write_answers(tmp_path)
    monkeypatch.setenv("EX_LLM_ANSWERS", path)

    store = load_manual_store()
    assert store.available and store.count("framework") == 1

    fe = FrameworkEvaluator()
    assert fe.mode == "manual" and fe.available
    res = fe.evaluate_signal("ignored text", signal_id=sid)
    assert res["jdr"]["burnout_risk"] == 0.85
    # 답안 없는 신호는 날조하지 않고 None
    assert fe.evaluate_signal("t", signal_id="unknown") is None

    ie = InsightEngine()
    assert ie.mode == "manual"
    chain = ie.extract_causal_chain("ignored", signal_id=sid)
    assert chain["chain"][0] == "인력 공백"


def test_manual_schema_validation_rejects_bad(tmp_path, monkeypatch):
    bad = tmp_path / "llm_answers_bad.json"
    bad.write_text(
        json.dumps({"answers": {"framework:s1": {"sdt": {"autonomy": 0.1}}}}),  # 필수 필드 누락
        encoding="utf-8",
    )
    monkeypatch.setenv("EX_LLM_ANSWERS", str(bad))
    fe = FrameworkEvaluator()
    assert fe.mode == "manual"
    assert fe.evaluate_signal("t", signal_id="s1") is None  # 스키마 위반 → None
