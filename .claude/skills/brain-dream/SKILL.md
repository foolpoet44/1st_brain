---
name: brain-dream
description: csp-brain 금요일 주간 루틴(결재→INGEST→LINT→DIGEST→BRIDGE→Git). 트리거: dream, Dream Cycle, 금요일 결재.
---

# 7. Dream Cycle (매주 금요일)

> CLAUDE.md §7 Dream Cycle 에서 2026-12-19 옮겨 온 원문이다(CSP 결정: 항상 읽히는 지침 줄이기). 절차 내용은 바꾸지 않았다.
> 함께 읽을 것: brain-ingest·brain-lint·brain-digest·brain-bridge 스킬을 순서대로 쓴다

```
0. 결재    — INGEST 초안 검토·적용 (15분, CSP 결재)
1. INGEST  — inbox/ 정리 → wiki/ 통합
2. LINT    — 위키 전체 점검
3. DIGEST  — 주간 다이제스트 생성
4. BRIDGE  — 주요 산출물 Notion 동기화
5. Git     — commit + push
```

**0. 결재 (2026-12-18 CSP 결정).** 매일 09:30 INGEST 작업은 위키를 직접 고치지 않고 판정 초안(`~/26/gpt_cowor/reports/stage-a-ops/<날짜>-auto/plan.json`)만 만든다. 금요일마다 에이전트가 그 주의 초안을 "어떤 자료의 무엇을 어느 문서에 넣는가" 한 장으로 요약해 보여 주고, CSP는 항목마다 승인·보류·버림만 고른다. 승인된 항목은 에이전트가 runbook(`~/26/gpt_cowor/reports/stage-a-build/runbook.md`)의 소량 적용 → 확인 순서로 반영한다. 결재 대기는 매일 10:00 감시 장치(`csp-health-watchdog`)가 텔레그램으로 "초안 몇 개, 며칠째"를 알린다. 사람의 결재를 거치는 설계는 지키되, 결재할 것이 쌓였다는 신호가 사라지지 않게 하기 위해서다.
