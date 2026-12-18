---
name: brain-lint
description: csp-brain LINT 프로토콜. 위키 자가 점검(고립 문서, 6주 미갱신, 모순, 머리말 누락, 인식 상태)에 사용. 트리거: lint, 점검, 검증.
---

# Protocol 3: LINT — 자가 점검

> CLAUDE.md §6 Protocol 3 에서 2026-12-19 옮겨 온 원문이다(CSP 결정: 항상 읽히는 지침 줄이기). 절차 내용은 바꾸지 않았다.
> 함께 읽을 것: `.claude/rules/epistemic-status.md`

**트리거**: `lint`, `점검`, `검증`

```
1. 백링크 0인 고립 문서 찾기
2. Compiled Truth가 6주 이상 갱신 안 된 문서 찾기
3. 모순되는 정보가 있는 문서 쌍 찾기
4. frontmatter 누락/불일치 찾기
5. 인식 상태: Compiled Truth 보유 문서 중 표시가 있는 비율, generated/evidence 기록 비율 보고
6. AI 대화·AI 해석이 출처인데 [confirmed]로 적힌 문장 찾기 (승격 기록 없는 confirmed)
7. 결과를 _ops/lint-log.md에 기록
8. 수정 제안을 CSP에게 보고
```
