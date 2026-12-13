"""InsightPipeline 산출물 → bp_signal 적재 계약(JSON) 변환기.

bpr_analytics는 Supabase에 직접 쓰지 않는다. 대신 bp_signal의
`scripts/load_insights.py`가 소비하는 페이로드를 생성한다(디커플링).

계약(SSOT): bp_signal/docs/EX_PIPELINE_CONTRACT.md
    payload = {
      "run_id": str,
      "insights":    [ {kind, scope, payload, confidence?} ],   # → ex_insights
      "enrichments": [ {report_id, framework_meta?, novelty_score?, cluster_ref?} ]  # → bp_reports
    }
멱등 키: ex_insights UNIQUE(run_id, kind, scope) — 한 run 내 (kind, scope)는 1행으로 수렴.
"""

import math
from datetime import datetime, timezone


def make_run_id(prefix="ex"):
    return f"{prefix}-{datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%MZ')}"


def _f(x):
    """numpy/float → JSON 직렬화 가능한 python float, 비정상값은 None."""
    if x is None:
        return None
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    return v if math.isfinite(v) else None


def _cell(row, key):
    if key not in row:
        return None
    v = row[key]
    try:
        import pandas as pd
        if v is None or (not isinstance(v, (list, dict)) and pd.isna(v)):
            return None
    except Exception:
        if v is None:
            return None
    return v


def build_payload(results, run_id):
    """파이프라인 results를 적재 계약 페이로드(dict)로 변환한다.

    report_id(=bp_reports.id)가 없는 행은 적재 대상에서 제외한다(계약상 필수).
    LLM 미가용으로 비어 있는 산출(평정/클러스터/인과/PD)은 **날조하지 않고** 생략한다.
    """
    processed = results.get("processed_data")
    novelty = results.get("novelty") or []
    evaluations = results.get("evaluations") or []
    centroids = results.get("centroids") or {}
    causal = results.get("causal_chains") or {}
    pd_result = results.get("positive_deviance")

    insights = []
    enrichments = []

    if processed is not None and len(processed) > 0:
        rows = processed.reset_index(drop=True)
        # 인과: centroid 행 index → report_id 매핑(대표 신호 단위 scope)
        idx_to_id = {}
        for i in range(len(rows)):
            row = rows.iloc[i].to_dict()
            rid = _cell(row, "id")
            if rid is None:
                continue
            rid = str(rid)
            idx_to_id[i] = rid

            enr = {"report_id": rid}
            nov = novelty[i] if i < len(novelty) else None
            ns = _f(nov["novelty_score"]) if nov else None
            if ns is not None:
                enr["novelty_score"] = round(ns, 6)
            fm = evaluations[i] if i < len(evaluations) else None
            if fm:
                enr["framework_meta"] = fm
            cref = _cell(row, "cluster_ref")
            if cref:
                enr["cluster_ref"] = cref
            # report_id 외에 실제 보강값이 하나라도 있을 때만 적재
            if len(enr) > 1:
                enrichments.append(enr)

            # insight: 약신호(novelty)
            if nov and nov.get("is_novel") and ns is not None:
                insights.append({
                    "kind": "novelty",
                    "scope": f"report:{rid}",
                    "payload": {"novelty_score": round(ns, 6), "is_novel": True},
                    "confidence": round(ns, 6),
                })
            # insight: 클러스터 코딩
            if cref:
                insights.append({
                    "kind": "cluster_assignment",
                    "scope": f"report:{rid}",
                    "payload": {"cluster_ref": cref},
                    "confidence": None,
                })

        # insight: 인과 사슬(대표 신호 scope)
        for label, chain in causal.items():
            if not chain:
                continue
            rep_idx = centroids.get(label)
            rid = idx_to_id.get(rep_idx)
            if rid is None:
                continue
            insights.append({
                "kind": "causal_pattern",
                "scope": f"report:{rid}",
                "payload": chain,
                "confidence": None,
            })

    # insight: Positive Deviance(전역 대조)
    if pd_result:
        insights.append({
            "kind": "pd_marker",
            "scope": "global",
            "payload": pd_result,
            "confidence": None,
        })

    return {"run_id": run_id, "insights": insights, "enrichments": enrichments}


def assert_idempotent_keys(payload):
    """계약 멱등 키 UNIQUE(run_id, kind, scope) 위반을 사전 검출(fail-fast)."""
    seen = set()
    for ins in payload["insights"]:
        key = (ins["kind"], ins["scope"])
        if key in seen:
            raise ValueError(f"중복 멱등 키(kind, scope)={key} — 적재 시 충돌한다.")
        seen.add(key)
    return True
