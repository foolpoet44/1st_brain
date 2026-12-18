---
name: brain-query
description: csp-brain QUERY 프로토콜. 위키 지식에 기대 질문에 답할 때 사용. 트리거: query, 위키·프로젝트에 관한 질문 형태의 입력.
---

# Protocol 2: QUERY — 지식 질문 응답

> CLAUDE.md §6 Protocol 2 에서 2026-12-19 옮겨 온 원문이다(CSP 결정: 항상 읽히는 지침 줄이기). 절차 내용은 바꾸지 않았다.
> 함께 읽을 것: `_ops/context/INDEX.md`(위키 지도 — 어떤 문서를 읽을지 먼저 고른다)

**트리거**: 질문 형태의 입력

```
1. wiki/ 전체를 참조하여 답변 구성
2. 답변에 사용한 wiki 문서를 [[링크]]로 명시
3. 답변 과정에서 발견한 빈틈이 있으면 보고
4. 답변 결과가 새로운 인사이트를 담고 있으면 wiki에 편입 제안
5. _ops/question-log.md에 질문-답변 기록
6. 관점이 바뀌는 답변이면 _ops/change-log.md에 변경 요약 기록
```
