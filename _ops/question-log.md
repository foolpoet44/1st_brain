---
type: Note
status: Active
---

status: Active

# Question Log

위키 기반 질문과 답변 기록입니다.

---

## [2026-12-19] 이 저장소를 컨텍스트 윈도우에 반영하는 최적의 방법은?

- 질문: LLM과의 최적 협업을 위해 저장소 내용을 컨텍스트에 어떻게 넣어야 하는가.
- 답 요지: 전부 넣지 않는다(약 700만 토큰 추정, wiki는 4% 미만). 네 층(L0 헌법·L1 지도와 현황판·L2 Compiled Truth·L3 검색)으로 나누어 필요할 때 내려간다. 가장 먼저 할 일은 매 세션 자동으로 읽히는 지침 56KB를 15KB 이하로 줄이는 것이다. 다른 저장소에서 온 ex-analyzer 지침 12KB도 여기에 포함된다.
- 사용 문서: [[2026-12-19_rag-graphrag-plan]], `CLAUDE.md`, `.claude/rules/*`, `.agents/skills/context-restore.md`
- 발견한 빈틈: 위키 문서에 한 줄 요약(summary) 칸이 0편. Compiled Truth 보유 49%.
- 산출물: `outputs/drafts/2026-12-19_context-window-strategy.md`
