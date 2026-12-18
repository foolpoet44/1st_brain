---
title: 오토모드 끊김 대응
created: 2026-12-17
updated: 2026-12-17
type: concept
status: seed
tags: [Claude-Code, 오토모드, 컨텍스트, 훅, 운영]
aliases: [오토모드 끊김 대응 노트, auto-mode interruption]
generated: {by: ai-assisted-ingest, at: 2026-12-17}
evidence: mixed
---

# 오토모드 끊김 대응

## Compiled Truth

### 목표의 전환 [confirmed]
"중단을 막는다"에서 "중단돼도 이어진다"로 바꾸고, 기억은 대화가 아니라 파일에 둔다. 쉬운 작업이 끊기는 이유는 일이 커서가 아니라 작업 중 쌓이는 부산물(긴 도구 출력, 통째로 읽은 파일, 한 번에 쓴 긴 코드) 때문이다.

### 끊김의 네 유형 [confirmed]
출력 한도형, 입력 누적형, 압축 후 실종형, 조용한 잘림형(로컬 모델, num_ctx 기본값). 설정을 만지기 전에 유형부터 가른다. 진단은 세션 기록의 마지막 응답 `stop_reason`(end_turn이면 스스로 종료, max_tokens면 출력 한도)으로 한다.

### 처방 [confirmed]
파일 쓰기는 200~300줄로 분할하고 에러 시 같은 작업을 재시도하지 않는다. 진행 상태는 PROGRESS.md에 체크리스트로 두고, 스스로 종료가 문제라면 CLAUDE.md 규칙 → Stop 훅 → 헤드리스 래퍼 루프 순으로 강화한다. 압축 임계치는 70% 안팎, PreCompact 훅으로 상태를 저장한다. 훅은 모델이 어길 수 없다는 점이 규칙과 다르다.

### 주의 [unknown]
원문이 인용한 이슈·버전별 동작(압축 버퍼 약 33K 고정, 임계치 변수는 낮추는 방향으로만 작동, 일부 버전에서 settings.json env 미반영)은 보고 수준이며 원문도 로컬 모델 최소 64K를 추정으로 적었다. 적용 전에 사용 중인 버전에서 확인해야 한다.

### 해석 [inferred]
상태를 파일에 두는 방식은 이 vault의 Compiled Truth + Timeline 구조와 같은 발상이다. [[claude-code-workflow]]의 운영 규칙에 PROGRESS.md 관례를 합칠지는 CSP 판단 사항이다. 관련 도구는 [[claude-code]], 에이전트 설계는 [[agentic-engineering]].

### 출처
`inbox/drive/2026-11-20_오토모드_끊김_대응_노트.md` (Drive `1kFGQTt5RcapbZGwzfsJlZrvco9qgjRKT`)

---

## Timeline

### 2026-12-17
- Drive 수집으로 편입. 열린 질문(Anthropic 모델 vs 로컬 연결, 규칙·훅 파일화 여부)은 원문 그대로 미결.
