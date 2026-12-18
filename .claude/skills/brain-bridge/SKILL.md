---
name: brain-bridge
description: csp-brain BRIDGE 프로토콜. Obsidian 저장소와 Notion 사이 동기화에 사용. 트리거: sync, 노션 연동, bridge.
---

# Protocol 5: BRIDGE — 노션 연동 (하이브리드)

> CLAUDE.md §6 Protocol 5 에서 2026-12-19 옮겨 온 원문이다(CSP 결정: 항상 읽히는 지침 줄이기). 절차 내용은 바꾸지 않았다.
> 함께 읽을 것: `.claude/rules/personal-taste.md`(personal/ 내용은 노션으로 옮기지 않는다)

**트리거**: `sync`, `노션 연동`, `bridge`

```
방향 1: Obsidian → Notion (내보내기)
  - outputs/의 완성된 산출물을 Notion 아카이브에 저장
  - 대상 DB: 💬 Claude 대화 아카이브 (d012343e-b2a2-461e-944b-6f166e91d8e9)
  - 메타데이터 자동 생성: 제목, 주제, 태그, 중요도, 상태

방향 2: Notion → Obsidian (가져오기)
  - Notion에서 관련 페이지 검색 → inbox/에 마크다운 저장
  - 이후 INGEST 프로토콜로 wiki에 통합

기록: _ops/bridge-log.md에 동기화 이력
```
