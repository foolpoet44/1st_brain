---
title: "채용 기록은 누가 쥐고 있나 — 복구의 마지막 단계는 대조다"
summary: "채용 시스템이 멈췄을 때 드러난 지원자 기록의 보관·복구·대조 문제"
type: signal
created: 2026-12-31
updated: 2026-12-31
status: seed
tags: ["hr-tech", "data-custody", "vendor-risk", "recovery", "payroll"]
related_to:
  - "[[work-network-data-governance]]"
  - "[[2026-12-23-ai-ledger-single-entry]]"
  - "[[agentic-recruitment-proxy]]"
source: "outputs/briefings/BRIEFING_HR-TECH_2026-12-29.md"
generated: {by: ai-assisted-ingest, at: 2026-12-31}
evidence: mixed
---
# 채용 기록은 누가 쥐고 있나 — 복구의 마지막 단계는 대조다

## Compiled Truth

<!-- stage-a:begin id=5eb4c27b71454540 source=outputs/briefings/BRIEFING_HR-TECH_2026-12-29.md rev=af504d6d9421 sha=fd9a0d3bc073685bb7979532211ad9811c656aa9979094f8b0cc1d681fe67f95 -->
### 한 문장 [inferred]

채용 시스템을 빌려 쓰는 회사는 지원자 기록을 가진 것이 아니라 **접근권**을 가진 것이며, 그 차이는 시스템이 멈춘 날 드러난다.

### 무슨 일이 있었나 [confirmed]

- **iCIMS**: 2026-12-17 전 제품을 오프라인으로 내렸다. 12-28에 네트워크 무단 접근을 확인하고, 예고했던 12-29 복구를 취소했다. 12-23 고객 안내는 재해복구 시스템도 함께 꺼져 데이터를 내보낼 수 없다고 밝혔다.
- **Gem**: 12-24 보안 사건으로 플랫폼을 내렸고 12-28 복구를 선언했다.
- **대조 요구**: iCIMS의 복구 점검표는 중단 시점부터 복구 시점까지의 기록을, 고객이 따로 적어 둔 자료와 대조해 다시 만들라고 요구한다.

### HR이 확인할 것 [inferred]

- **사본**: 지원자·채용 결정·입사 예정자 기록을 벤더 밖에 정기적으로 내려받아 열어 본다. 벤더의 재해복구가 같은 사건으로 함께 멈출 수 있기 때문이다.
- **임시 기록 양식**: 시스템이 멈춘 동안 쓸 최소 양식을 미리 정한다.
- **대조 책임자**: 복구 뒤 어느 기록을 사실로 채택할지 정할 사람을 둔다.
- **계약**: 중단 중에도 데이터를 내보낼 수 있는지, 사고를 며칠 안에 알리는지 확인한다.

이 문제는 데이터의 정의와 권한을 다룬 [[work-network-data-governance]] 의 앞 단계이고, 기록이 한쪽에만 남는 문제를 다룬 [[2026-12-23-ai-ledger-single-entry]] 와 이어진다. AI가 일으킨 실패가 아니라 보안 사건이므로 [[agentic-recruitment-proxy]] 의 판단 위임 문제와는 구별한다.

### 아직 모르는 것 [unknown]

- 지원자 정보가 실제로 유출됐는지, iCIMS가 언제 복구되는지는 2026-12-29 현재 확정되지 않았다.
- 고객사들이 중단 기간의 기록을 얼마나 따로 적어 두었는지는 알려지지 않았다.

- 출처: [[BRIEFING_HR-TECH_2026-12-29]] (`outputs/briefings/BRIEFING_HR-TECH_2026-12-29.md`)
<!-- stage-a:end id=5eb4c27b71454540 -->

---

## Timeline

### 2026-12-31

- stage-a 편입으로 신규 생성 (원문: [[BRIEFING_HR-TECH_2026-12-29]])
