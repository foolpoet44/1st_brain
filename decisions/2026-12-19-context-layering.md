---
title: 컨텍스트 층 나누기 — 저장소를 LLM에게 건네는 방식
summary: 저장소 전체를 넣지 않고 헌법·지도·요약·검색 네 층으로 나눠 필요한 만큼만 읽힌다
created: 2026-12-19
updated: 2026-12-19
type: decision
status: growing
tags: [context-engineering, claude-code, 운영규칙]
generated: {by: ai-assisted-ingest, at: 2026-12-19}
evidence: mixed
---

# 컨텍스트 층 나누기 — 저장소를 LLM에게 건네는 방식

## Compiled Truth

### 결정 [confirmed]

CSP가 2026-12-19 제안서([[2026-12-19_context-window-strategy]])의 네 결정 사항을 모두 승인했다. ① 이 저장소에 들어와 있던 ex-analyzer 지침(`.claude/CLAUDE.md`)은 필요 없으므로 삭제한다. ② CLAUDE.md 구조를 바꿔 프로토콜 상세는 스킬로, BRAIN-HUB 이관 기록은 docs로 옮긴다. ③ 문서 머리말에 `summary:` 칸을 둔다. ④ 검색 소음 목록(`.ignore`)을 적용한다.

### 이유 [inferred]

컨텍스트 윈도우는 LLM의 작업 기억이다. 매 세션 읽히는 지침에 상관없는 규칙이 섞이면 지금 작업의 규칙을 덜 정확히 따르고, 지도 없이 문서를 찾으면 탐색 비용이 기억을 채운다. 그래서 위층(헌법·지도)은 아래층(요약·원문)을 가리키기만 하고 내용을 복사하지 않는다.

### 적용 결과

- 매 세션 자동으로 읽히는 지침: 약 56KB → 약 19KB. CLAUDE.md 27.8KB → 17.9KB. 규칙 네 편은 해당 경로를 다룰 때만 읽힌다. [confirmed]
- 지도 `_ops/context/INDEX.md`(158편)와 현황판 `_ops/context/NOW.md`를 `_ops/scripts/gen_context.py`가 매일 자정 만든다. 사람이 쓴 summary는 아직 0편이라 모든 줄이 자동 발췌(≈)다. [confirmed]
- 관련: [[csp-brain-system]], [[context-corpus]]

---

## Timeline

### 2026-12-19

- CSP 확인 2026-12-19: 1 ex-analyzer 지침 필요 없음, 2 CLAUDE.md 구조 변경 승인, 3 summary 칸 승인, 4 검색 제외 목록 승인.
- 같은 날 적용. 목표였던 15KB에는 못 미쳤다(19KB). 남은 큰 덩어리는 §2 구조 그림과 §3 폴더 나무로, 지도 역할을 하므로 이번에는 두었다.
- CSP 확인 2026-12-19: 요약 장부의 AI 초안 158편을 모두 확인으로 승인. 장부 상태를 draft → confirmed 로 바꿨다.
