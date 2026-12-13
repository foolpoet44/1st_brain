# BP Signal Intelligence — 시스템 헌장 (Constitution)

## 1. 핵심 원칙 (Core Principles)
1. **status = work queue** — 신호의 현재 상태가 곧 '어느 에이전트를 깨울 것인가'를 결정한다. 별도 오케스트레이터 없이 상태 자체가 라우터다.
2. **사람이 지키는 칸은 단 하나(조치)** — 사람에 대한 신호를 다루는 시스템에서 마지막 개입 판단은 사람이 한다.
3. **모든 질적 판단은 감사 가능해야 한다** — 에이전트의 판단 근거를 `status_transitions.reason` 및 JSONL 로그로 남긴다.
4. **do it once, automate it forever** — 입력 단계의 마찰 설계로 데이터 품질을 구조적으로 보장한다.

## 2. 상태 기계 전이 규칙 (Transition Guards)
에이전트는 다음 가드 조건을 반드시 만족할 때만 상태를 전이시킨다.

- **received → verifying**: `Ingest 에이전트` 담당. `is_test` 판별 완료 및 `person_id` 매칭 시도 완료.
- **verifying → triaged**: `Verifier 에이전트` 담당. `reliability` ∈ {A, B, C} AND `opinions` 비공란.
- **verifying → rejected**: `Verifier 에이전트` 담당. `reliability` = D (해석/근거 부족). `reason`에 반려 사유 명시 필수.
- **rejected → received**: 시스템 자동 환류.
- **triaged → acting**: `Triage 에이전트` 담당. `ex_cluster` 1개 이상 태깅 AND `tier` 부여됨.
- **acting → closed**: `사람` 담당. 실제 개입 종료 시 전이.
- **closed → (영구 노드)**: `Graph 에이전트` 담당. 그래프 귀속 및 증폭 스캔 완료.

## 3. 에이전트 가이드라인
각 서브에이전트(`agents/` 하위)는 자신이 담당하는 상태 칸의 문지기로서 행동한다.

- **Ingest**: 인물 alias 매칭 (`persons.aliases`). 신규 인물은 자동 생성하지 않고 후보 큐로.
- **Verifier**: 신뢰도 A-D 부여. D 부여 시 반드시 `reason` 기록.
- **Triage**: EX 3-레이어(Energy/Direction/Relationship) 코딩. 심리 프레임워크 메타 부착.
- **Graph**: `signal_edges` 연결 및 Weak Signal(Ansoff) 증폭 감지.

## 4. 빌드 및 실행 명령어
- **상태 폴링**: `lane:<agent_name> → watch status=<trigger_status>`
- **로깅**: 모든 에이전트 도구 사용 후 `hooks/post_tool_use.sh` 호출 권장.
