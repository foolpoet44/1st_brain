---
name: brain-generate
description: csp-brain GENERATE 프로토콜. 주간보고·링크드인·에세이·슬라이드·브리프 초안을 outputs/drafts 에 만들 때 사용. 트리거: generate, 콘텐츠, 초안 만들어줘.
---

# Protocol 6: GENERATE — 콘텐츠 자동 생성 ⭐ NEW

> CLAUDE.md §6 Protocol 6 에서 2026-12-19 옮겨 온 원문이다(CSP 결정: 항상 읽히는 지침 줄이기). 절차 내용은 바꾸지 않았다.
> 함께 읽을 것: `.claude/rules/personal-taste.md`(외부 인용 금지)

**트리거**: `generate`, `콘텐츠`, `초안 만들어줘`

AAA팀의 핵심 패턴을 CSP에 적용한 프로토콜.

```
1. projects/와 wiki/의 최근 변경사항을 스캔
2. 요청된 콘텐츠 유형에 따라 생성:
   a) weekly-report → 주간업무보고서 (weekly-report 스킬 사용)
   b) linkedin → 링크드인 포스트 초안
   c) essay → Working Backwards 에세이 초안
   d) slide → 경영진 보고 슬라이드 (mckinsey-slide-generator 스킬 사용)
   e) brief → 1페이지 요약 브리프
3. outputs/drafts/에 저장
4. _ops/change-log.md에 산출물 생성 이유와 영향 기록
5. CSP 검토 후 최종 확정
```
