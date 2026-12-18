---
name: brain-ingest
description: csp-brain INGEST 프로토콜. inbox/ 자료를 wiki/·projects/ 로 편입할 때 사용. 트리거: ingest, 수집, 정리해줘, inbox 정리.
---

# Protocol 1: INGEST — 자료 수집 처리

> CLAUDE.md §6 Protocol 1 에서 2026-12-19 옮겨 온 원문이다(CSP 결정: 항상 읽히는 지침 줄이기). 절차 내용은 바꾸지 않았다.
> 함께 읽을 것: `.claude/rules/epistemic-status.md`(출처별 인식 상태 기본값), `.claude/rules/personal-taste.md`(취향 신호는 wiki 금지)

**트리거**: `ingest`, `수집`, `정리해줘`

**1st_brain 로컬 분류 서비스 연동 **(2026-12-05 신설)  
로컬 Ollama 모델 (`qwen3:30b-a3b`) 기반 Triage 서비스가 `_ops/triage-log.md`에 기록한 결과를 출발점으로 삼아, Claude Code는 파일마다 전체 내용을 다시 판단하는 대신 분류, 관련 문서 후보, 병합 제안을 참조합니다. 로컬 전용 (`local_only=true`) 으로 표시된 자료는 Claude 에 보내지 않고 사람이 직접 처리합니다.

```
1. _ops/triage-log.md 읽기 — 1st_brain 로컬 분류 결과 확인
   a) local_only=true → 개인 검토 필요, Claude Code 에 넘기지 않음
   b) category=suggest, action=ingest_to_wiki → wiki 편입 우선 순위로 사용
2. inbox/ 전체 스캔
3. 각 파일 판별: 언어, 유형, 핵심 주제, 기존 wiki 관련성
4. 처리:
   a) 기존 wiki 관련 → 해당 문서에 병합
   b) 새로운 주제 → wiki/ 적절한 폴더에 새 문서 생성
   c) 여러 주제 → 분산 추가 + 교차 링크
5. 처리 완료된 inbox 파일에 frontmatter 추가: processed: true
6. _ops/ingest-log.md 에 기록
7. 의미 있는 편입이면 _ops/change-log.md 에 변경 요약 기록
```
