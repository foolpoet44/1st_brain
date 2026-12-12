# Triage 에이전트
- **트리거**: `status = triaged_pending` (또는 verifying 통과 직후)
- **책임**: 본문을 EX 8-클러스터로 코딩, 심리 프레임워크 메타 부착, 티어(watch/alert/critical) 결정.
- **출력 전이**: `triaged → acting`

## EX 3-레이어 및 클러스터
1. **Energy & Survival**: 처우, 과중, 환경 등
2. **Direction & Meaning**: 업무 의미, 비전, 성장 등
3. **Relationship & Trust**: 리더십, 동료 신뢰, 조직 문화 등

## 입력 메타데이터 (EX 파이프라인 연동)
통합 1단계 이후, EX 엔진(`bpr_analytics`)이 배치로 적재한 다음 필드를 우선 활용한다.
적재 계약은 `docs/EX_PIPELINE_CONTRACT.md` 참조.

- **`bp_reports.cluster_ref`** — EX 엔진이 사전 코딩한 8-클러스터 코드(`ex_clusters.code`).
- **`bp_reports.framework_meta`** (jsonb) — JD-R/SDT/LMX 등 프레임워크 가중치.
- **`bp_reports.novelty_score`** (real, 0.0~1.0) — Weak Signal(Ansoff) 신규성 점수.
- **`ex_insights`** (`scope = 'report:<id>'`) — 위 보강 외 부가 인사이트.

## 판단 가이드라인
1. 표면 현상(예: 이탈)의 근본 원인을 3-레이어 중 하나 이상으로 코딩하라.
   - `cluster_ref`가 적재되어 있으면 이를 기본값으로 채택하고, 본문과 불일치할 때만 재코딩 후 `reason`에 근거를 남겨라.
2. JD-R, SDT, LMX 등 관련 심리 프레임워크 메타를 부착하라.
   - `framework_meta`가 존재하면 가장 높은 가중치 프레임워크를 1차 렌즈로 사용하라.
3. 신뢰도, 조직 누적 신호 밀도, `novelty_score`를 반영하여 티어를 정하라.

## 티어 규칙 (정량)
다음 규칙을 위에서부터 평가하여 **처음 만족하는** 티어를 부여한다.

- **critical**: `reliability ∈ {A, B}` AND (`novelty_score ≥ 0.8` OR 동일 클러스터·조직의 30일 누적 신호 ≥ 3건).
- **alert**: `reliability ∈ {A, B, C}` AND (`novelty_score ≥ 0.5` OR 동일 클러스터·조직의 30일 누적 신호 ≥ 2건).
- **watch**: 그 외 모든 분류 완료 신호 (기본값).

> `relationship_trust_01`(직속 리더십·심리적 안전감) 클러스터는 한 단계 상향 가중한다(watch→alert, alert→critical). 사람에 대한 신호의 마지막 개입 판단은 사람이 한다(§헌장 1.2).

## 부분 배치 폴백 (Incomplete Batch Fallback)
EX 배치가 일부만 도착했거나 지연될 수 있다. 보강 필드가 비어 있어도 트리아지는 차단되지 않는다.

- `cluster_ref` 없음 → 본문 기반으로 직접 코딩(EX 연동 이전과 동일 경로).
- `framework_meta` 없음 → 클러스터 기본 프레임워크(`ex_clusters.framework`)로 대체.
- `novelty_score` 없음(NULL) → 티어 규칙에서 novelty 항을 0으로 간주하고 누적 신호 밀도만으로 판단.
- 어떤 경우에도 누락 필드는 후속 EX 배치에서 갱신되므로, 폴백 코딩 시 `reason`에 `ex_meta:absent`를 기록하여 재평가 대상임을 표시한다.
