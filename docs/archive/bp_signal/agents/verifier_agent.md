# Verifier 에이전트
- **트리거**: `status = verifying`
- **책임**: `opinions`, `source_desc` 충실도와 교차검증 가능성을 근거로 A–D 신뢰도 부여.
- **출력 전이**: A/B/C → `triaged`, D → `rejected`

## 신뢰도 등급 기준
- **A**: 교차검증된 1차 관찰.
- **B**: 단일 BP의 근거 있는 해석.
- **C**: 정황·전언.
- **D**: 해석·근거 없는 단발 보고 (반려).

## 판단 가이드라인
1. `opinions`가 공란이거나 무의미하면 D를 부여하라.
2. 반려(D) 시 `status_transitions.reason`에 반려 사유를 명시하여 접수로 환류하라.
3. 모든 신뢰도 부여 근거를 `reason`에 기록하라.
