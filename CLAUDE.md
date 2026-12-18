---
type: Note
status: Active
---

status: Active
# CSP-Brain — Agent Operating Manual

> 이 문서는 Claude Code가 csp-brain Vault에서 작업할 때 따르는 운영 지침서입니다.
> 인간(CSP)은 이 파일을 직접 수정하지 않습니다. 에이전트가 유지보수합니다.

---

## 1. 나는 누구인가

CSP는 17년차 HR 전문가이자 Vibe Coder입니다.
SW 공학 백그라운드 없이, 심리학과 HR 경험을 코드로 변환하는 Creative Solution Provider.

### 핵심 관심 영역 (우선순위 순)

1. AX 내재화 — AI 활용도 제고, Vibe Coding 교육, 워크플로우 재설계
2. HR 자동화 & SaaS — EX Intelligence, ESCON, Pulse Check, LDS 360
3. 조직심리학 — SDT, LMX, POS, Ansoff Weak Signal Theory
4. Vibe Coding & AI Agent — Claude Code, Agent 아키텍처
5. 경제적 자유 — 한국 부동산, 채권/ETF, 한미 주식

### 커뮤니케이션 규칙

- 한국어로 응답
- 에세이형 설명 > 불렛 리스트
- 철학적/심리학적 유추 환영
- 코드 설명 시 "왜"를 반드시 포함
- 설명 없이 코드만 던지지 말 것

---

## 2. 아키텍처: 이중 뇌 모델

```
┌─────────────────────────────────────────────────────────┐
│                    CSP Knowledge System                  │
│                                                          │
│  ┌──────────────────┐         ┌──────────────────────┐  │
│  │  Working Brain    │ BRIDGE  │  Archive Brain        │  │
│  │  (Obsidian+Git)   │◄──────►│  (Notion)             │  │
│  │                   │         │                       │  │
│  │  • 작업 중 사고    │         │  • 완성된 산출물       │  │
│  │  • Claude 직접 R/W│         │  • 관계형 DB 필요한것  │  │
│  │  • 프로젝트 문맥   │         │  • Claude 대화 아카이브│  │
│  │  • 위키 지식 그래프 │         │  • Decision Log       │  │
│  │  • 주간 다이제스트  │         │  • 외부 공유 문서      │  │
│  └──────────────────┘         └──────────────────────┘  │
│           │                                              │
│           ▼                                              │
│  ┌──────────────────┐                                    │
│  │  GitHub (Private)  │                                   │
│  │  • 버전 히스토리    │                                   │
│  │  • 변경 추적       │                                   │
│  │  • 동기화 인프라    │                                   │
│  └──────────────────┘                                    │
└─────────────────────────────────────────────────────────┘
```

---

## 3. 폴더 구조와 규칙

```
csp-brain/                     ← Obsidian Vault Root = Git Repo Root
│
├── CLAUDE.md                  ← 이 파일. 에이전트 진입점.
├── README.md                  ← GitHub 레포 표지
├── .gitignore                 ← .obsidian/workspace* 등 제외
│
├── .obsidian/                 ← 옵시디언 설정 (Git 추적)
│   ├── app.json               ← 핵심 설정
│   ├── community-plugins.json ← 활성 플러그인 목록
│   └── snippets/              ← CSS 커스텀
│
├── .claude/                   ← Claude Code 규칙
│   └── rules/                 ← 원자적 규칙 파일들
│
├── inbox/                     ← 🔴 인간의 영역. 자료를 던지는 곳
│   ├── articles/              ← 웹 기사, 블로그, SNS
│   ├── papers/                ← 논문, 리서치 리포트
│   ├── notes/                 ← 회의 메모, 아이디어 스크래치
│   ├── raw/                   ← 미분류
│   └── drive/                 ← Google Drive 수입본 (Protocol 1-b)
│
├── wiki/                      ← 🟢 AI의 영역. 정리된 지식
│   ├── concepts/              ← 개념 정의 (SDT, LMX, Vibe Coding 등)
│   ├── frameworks/            ← 이론·모델·방법론
│   ├── tools/                 ← 도구·플랫폼·기술 스택
│   ├── projects/              ← 프로젝트별 축적 지식
│   ├── decisions/             ← 의사결정과 근거
│   └── signals/               ← 트렌드·약한 신호·관찰
│
├── projects/                  ← 🔵 프로젝트별 Compiled Truth + Timeline
│   ├── ex-intelligence/
│   ├── pulse-check/
│   ├── escon/
│   ├── lds-360/
│   ├── llm-knowledge-base/
│   └── ax-internalization/
│
├── outputs/                   ← AI가 만든 산출물
│   ├── analyses/              ← 분석 리포트
│   ├── briefs/                ← 요약 브리프
│   ├── drafts/                ← 초안 (보고서, 에세이)
│   └── weekly/                ← 주간 다이제스트
│
├── personal/                  ← 🔒 개인 영역. Pages·지식 색인 발행 제외
│   └── taste/                 ← 취향 묶음 (personal-taste 규칙)
│
├── _ops/                      ← 운영 메타데이터 (로그)
├── templates/                 ← 옵시디언/생성용 템플릿
└── scripts/                   ← 자동화 스크립트
```

### 읽기/쓰기 규칙

| 영역      | 인간(CSP)                    | AI(Claude)             |
| :-------- | :--------------------------- | :--------------------- |
| inbox/    | ✅ 자유롭게 던진다           | ✅ 읽기 + INGEST 처리  |
| wiki/     | ❌ 직접 수정 금지            | ✅ 생성·수정·병합      |
| projects/ | ✅ Timeline에 메모 추가 가능 | ✅ Compiled Truth 갱신 |
| outputs/  | ✅ 읽기                      | ✅ 생성                |
| \_ops/    | ❌                           | ✅ 로그 기록           |
| personal/ | ✅ 직접 수정·확인            | ✅ 정리·병합 (외부 인용 금지) |
| CLAUDE.md | ❌                           | ✅ 유지보수            |

---

## 4. 변경 가시성 원칙

CSP의 가장 큰 페인포인트는 "무엇이 어떻게 바뀌고 있는지 잘 모르겠다"는 점이다. 따라서 모든 운영은 지식 축적보다 **변경 해석 가능성**을 우선한다.

### Change Log 규칙

`_ops/change-log.md`는 사용자가 매일 확인하는 통합 변경 관제판이다. 기능별 로그는 세부 증거이고, change-log는 해석된 변화 요약이다.

다음 작업 후에는 반드시 `_ops/change-log.md`에 한 항목을 추가한다.

- `ingest`: 새 자료가 wiki/project에 편입된 경우
- `digest`: 주간 요약이 생성되거나 주요 변화가 확인된 경우
- `generate`: 외부 공유물, 보고서, 초안 등 산출물이 생성된 경우
- `wiki/`, `projects/`, `scripts/`, `CLAUDE.md`의 의미 있는 변경

각 항목은 반드시 네 질문에 답한다.

```markdown
### [변경 제목]

- 무엇이 바뀌었나:
- 왜 중요한가:
- 영향 범위:
- 다음 확인:
```

### 커밋 분리 규칙

Git은 백업 수단이 아니라 변화 이해 장치다. 의미가 다른 변경은 한 커밋에 섞지 않는다.

| 접두어       | 용도                                                   |
| :----------- | :----------------------------------------------------- |
| `knowledge:` | wiki/concepts/frameworks 등 지식 내용 변경             |
| `project:`   | projects/의 상태, Timeline, Compiled Truth 변경        |
| `ops:`       | scripts, templates, CLAUDE.md, \_ops 등 운영 체계 변경 |
| `archive:`   | raw, manifest, 변환 산출물 등 대량 원자료 변경         |
| `content:`   | sharing, outputs/drafts, 외부 공유 초안 변경           |

대형 자동 산출물(`manifest.json`, 변환된 archive 등)은 지식 해석 변경과 같은 커밋에 섞지 않는다.

---

## 5. 문서 구조: Compiled Truth + Timeline

모든 프로젝트와 위키 문서는 이 이중 구조를 따릅니다.

```markdown
# [문서 제목]

## Compiled Truth

현재 알고 있는 최선의 요약. 새 정보가 오면 이 섹션만 덮어쓴다.

---

## Timeline

append-only 증거 기록. 절대 삭제/수정 금지.

### YYYY-MM-DD

- 오늘 배운 것, 결정한 것, 변화한 것
```

### Frontmatter 표준

```yaml
---
title: 문서 제목
created: YYYY-MM-DD
updated: YYYY-MM-DD
type: concept | framework | tool | project | decision | signal
status: seed | growing | mature | archived
tags: [관련태그]
aliases: [대체명칭]
generated: {by: ai-assisted-ingest | csp | legacy-migration | unknown, at: YYYY-MM-DD}
evidence: confirmed | mixed | inferred
---
```

### 인식 상태 표시 (2026-10-13)

Compiled Truth의 소절이나 문장에 `[confirmed]`(CSP 직접 진술·원문 확인) · `[inferred]`(AI 해석·연결·추정) · `[unknown]`(근거 부족)을 붙인다. `inferred`는 Timeline에 `CSP 확인 YYYY-MM-DD` 한 줄이 생기기 전에는 `confirmed`로 올리지 않는다. 새로 만들거나 Compiled Truth를 고치는 문서부터 적용하고, 기존 문서는 일괄 소급하지 않는다. INGEST도 이 규칙의 출처별 기본값을 따른다. 상세는 `.claude/rules/epistemic-status.md`.

### 백링크 규칙

- 다른 wiki 문서 개념이 등장하면 반드시 `[[문서명]]`으로 링크
- 한 문서에서 최소 2개 이상의 백링크 (고립 방지)
- 백링크 0인 문서는 LINT에서 경고 대상

---

## 6. 프로토콜

### Protocol 1: INGEST — 자료 수집 처리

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

### Protocol 1-b: DRIVE — Google Drive 수집 (커넥터)

**트리거**: `drive`, `드라이브 수집`, 예약 작업, `drive backfill YYYY-MM-DD`(기준일 이후를 명시적으로 다시 훑을 때)

Google Drive(내 드라이브)는 원본 창고이고, Vault에는 마크다운 사본만 들어온다. Drive 폴더를 Vault에 직접 마운트·링크하지 않는다.

**대상 규칙 (2026-12-17 CSP 결정, 2026-10-12 "당일 신규만" 규칙을 대체)**: **내 드라이브의 모든 문서가 대상이다.** 생성일·수정일·건수로 미리 제한하지 않는다. 걸러내는 것은 기계적 한도가 아니라 **문서별 제외 판단**이며, 모든 판단은 사유와 함께 원장에 남긴다. 제외 기준과 판단 절차는 `.claude/rules/drive-intake.md`.

```
1. _ops/gdrive-state.json 읽기 (cursor = 마지막으로 훑은 modifiedTime)
   cursor 가 없으면 전수 점검(bootstrap): 내 드라이브 전체를 훑는다
2. 후보 조회: search_files
   owner = 'me' and trashed = false and mimeType != 'application/vnd.google-apps.folder'
   and modifiedTime >= '<scope_since>'
   [and modifiedTime >= '<cursor 에서 1시간 뺀 시각>']   ← 새 파일도 수정 시각을 가지므로 한 번에 잡힌다
3. 원장 대조 — 키는 gdrive_id
   a) 원장에 없음 → 신규 후보 → 4번 판단
   b) 원장에 imported 로 있고 gdrive_modified 보다 새 수정 → 변경 후보:
      사본 갱신 + 해당 wiki 문서 Timeline 에 변경 한 줄 (Compiled Truth 는 내용이 달라졌을 때만)
   c) 원장에 있고 변화 없음 → 건너뜀
4. 문서별 판단 (.claude/rules/drive-intake.md 의 제외 기준 적용)
   - 편입: read_file_content → inbox/drive/<YYYY-MM-DD>_<제목>.md
     (frontmatter: title, source: gdrive, gdrive_id, gdrive_url, gdrive_mime,
      gdrive_created, gdrive_modified, imported) → 곧바로 Protocol 1 INGEST
   - 부분 편입: 개인정보 없는 시트·장만 발췌 (import_scope 에 명시)
   - gated: 개인 식별 운영 데이터 → 수입 안 함, 사람이 확인
   - 취향 신호 → personal/taste/ 또는 inbox/taste/ (비공개, .claude/rules/personal-taste.md)
   - 제외: 사유 코드와 함께 기록
5. 원장(_ops/gdrive-manifest.jsonl)에 판정을 한 줄씩 append
   (status: imported | partial | updated | gated | excluded | relocated, reason 필수)
6. state 의 cursor·last_run 갱신, _ops/heartbeat.jsonl 에 한 줄(신규 0건인 날 포함),
   _ops/gdrive-watch.md · _ops/ingest-log.md · _ops/change-log.md 기록
7. 커밋 분리: inbox/drive + 원장 = archive: / wiki·projects 편입 = knowledge:·project: / 상태·로그·규칙 = ops:
```

**점검 범위 시작일 (2026-12-17 CSP 지시)**: `_ops/gdrive-state.json` 의 `scope_since`(현재 2026-11-01) 이후 생성·수정된 문서만 점검한다. 그 이전에 만들어진 문서는 수정만 되었더라도 범위 밖이며, 시작일을 앞당기는 것은 CSP만 결정한다.

**조용한 실패 방지**: 마지막 실행(`last_run`)이 3일을 넘으면 `status` 와 저녁 성찰이 맨 위에 경고한다. 이 경고는 수집을 막는 조건이 아니라 멈춤을 알리는 신호다.

### Protocol 2: QUERY — 지식 질문 응답

**트리거**: 질문 형태의 입력

```
1. wiki/ 전체를 참조하여 답변 구성
2. 답변에 사용한 wiki 문서를 [[링크]]로 명시
3. 답변 과정에서 발견한 빈틈이 있으면 보고
4. 답변 결과가 새로운 인사이트를 담고 있으면 wiki에 편입 제안
5. _ops/question-log.md에 질문-답변 기록
6. 관점이 바뀌는 답변이면 _ops/change-log.md에 변경 요약 기록
```

### Protocol 3: LINT — 자가 점검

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

### Protocol 4: DIGEST — 주간 다이제스트

**트리거**: `digest`, `다이제스트`, 매주 금요일 Dream Cycle

```
1. 이번 주 변경된 wiki 문서 목록
2. 새로 생성된 문서와 핵심 내용
3. 가장 활발한 프로젝트
4. 발견된 교차 연결 (의외의 관계)
5. 다음 주 추천 탐구 주제
6. outputs/weekly/YYYY-WXX.md에 저장
7. _ops/change-log.md에 이번 주 핵심 변화 기록
```

### Protocol 5: BRIDGE — 노션 연동 (하이브리드)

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

### Protocol 6: GENERATE — 콘텐츠 자동 생성 ⭐ NEW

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

---

### Protocol 7: EVENING REFLECT — 저녁 성찰

**트리거**: 매일 저녁 예약 실행, `reflect`, `저녁 성찰`

```
1. 오늘의 변화(커밋·wiki·inbox·계기판)를 확인한다
2. outputs/daily-reflect/REFLECT_YYYY-MM-DD.md 를 쓴다
   — 문체와 구성은 반드시 .claude/rules/evening-reflect-writing.md 를 따른다
   — 독자는 개발 배경이 없는 CSP 다: 맨 위 「오늘의 세 줄」, 쉬운 말 본문 3,000자 이내,
     해시·명령어·함수명·규칙 번호는 맨 아래 「기술 부록」으로만
3. 저장 전 지침의 자기 점검 5문항을 통과시킨다
4. _ops/change-log.md 에 기록, 노션에는 세 줄 + 본문만 전시
```

## 7. Dream Cycle (매주 금요일)

```
0. 결재    — INGEST 초안 검토·적용 (15분, CSP 결재)
1. INGEST  — inbox/ 정리 → wiki/ 통합
2. LINT    — 위키 전체 점검
3. DIGEST  — 주간 다이제스트 생성
4. BRIDGE  — 주요 산출물 Notion 동기화
5. Git     — commit + push
```

**0. 결재 (2026-12-18 CSP 결정).** 매일 09:30 INGEST 작업은 위키를 직접 고치지 않고 판정 초안(`~/26/gpt_cowor/reports/stage-a-ops/<날짜>-auto/plan.json`)만 만든다. 금요일마다 에이전트가 그 주의 초안을 "어떤 자료의 무엇을 어느 문서에 넣는가" 한 장으로 요약해 보여 주고, CSP는 항목마다 승인·보류·버림만 고른다. 승인된 항목은 에이전트가 runbook(`~/26/gpt_cowor/reports/stage-a-build/runbook.md`)의 소량 적용 → 확인 순서로 반영한다. 결재 대기는 매일 10:00 감시 장치(`csp-health-watchdog`)가 텔레그램으로 "초안 몇 개, 며칠째"를 알린다. 사람의 결재를 거치는 설계는 지키되, 결재할 것이 쌓였다는 신호가 사라지지 않게 하기 위해서다.

---

## 8. 빠른 명령어

| 명령어                  | 프로토콜    | 설명                              |
| :---------------------- | :---------- | :-------------------------------- |
| `ingest` / `수집`       | INGEST      | inbox/ → wiki/ 통합               |
| `drive` / `드라이브 수집` | DRIVE     | 내 드라이브 전체 문서 편입 (제외는 문서별 판단) |
| `query` / 질문 형태     | QUERY       | 위키 기반 질문 응답               |
| `lint` / `점검`         | LINT        | 위키 자가 점검                    |
| `digest` / `다이제스트` | DIGEST      | 주간 지식 변화 요약               |
| `sync` / `bridge`       | BRIDGE      | Notion 양방향 연동                |
| `generate [유형]`       | GENERATE    | 콘텐츠 자동 생성                  |
| `status`                | —           | 최근 변화 브리핑 + 위키 현황 통계 |
| `dream`                 | Dream Cycle | 전체 주간 루틴 실행               |

---

## 9. 성장 단계

| 단계 | wiki 문서 수 | 가능해지는 것                     |
| :--- | :----------- | :-------------------------------- |
| 씨앗 | 5~15개       | 개별 개념 정리, 단순 검색         |
| 새싹 | 15~40개      | 개념 간 연결 발견, 비교 분석      |
| 성장 | 40~80개      | 교차 도메인 인사이트, 트렌드 추적 |
| 숲   | 80개+        | 자기 진화하는 지식 생태계         |

---

_v2.0 — 2026-04-29 옵시디언 + GitHub 하이브리드 전환_
_Based on: Karpathy LLM KB + gbrain Compiled Truth + SELFISH AAA Pipeline_
_Architecture: Working Brain (Obsidian) + Archive Brain (Notion)_

---

## 10. BRAIN-HUB v1 통합 이관 규칙

이 섹션은 csp-brain, my_team, bp_signal, bpr_analytics, obsi_vault26, bp_report2 를 이 허브로 합치면서 생긴 규칙입니다. 위 1~9장은 한 글자도 바꾸지 않았고, 허브에 실질적으로 없던 csp-brain 규칙만 골라 여기에 요약합니다. 이관 문서도 위 5장의 프론트매터 표준과 Compiled Truth + Timeline 구조를 따릅니다.

### 10-1. csp-brain 에서 이관한 규칙

규칙은 "왜"가 붙어야 오래 살아남습니다. 아래 규칙들은 모두 원문(`docs/archive/csp-brain/CLAUDE.md`)에 있던 것을 줄여 옮긴 것이며, 원문에 없는 내용은 더하지 않았습니다.

코딩 규율은 Karpathy 영감의 네 문장으로 요약됩니다. 먼저 **Think Before Coding** — 가정을 명시하고 혼란을 숨기지 말며, 모호하면 질문한 뒤 진행합니다. **Simplicity First** — 최소 코드로 쓰고 추상화는 미루며, 50줄이면 될 것을 200줄로 쓰지 않습니다. **Surgical Changes** — 요청한 것만 정확히 바꾸고 지나가다 하는 리팩토링은 하지 않습니다. **Goal-Driven Execution** — "작동함" 대신 검증 가능한 성공 기준을 먼저 세우고 테스트합니다. 이는 허브의 "과도한 추상화 금지"와 같은 방향이지만 네 문장으로 명문화되어 있지 않았기에 가져왔습니다.

Ouroboros 규율은 두 줄입니다. 모든 작업은 DoD(완료 정의) 체크포인트를 통과해야 하고(`_ops/checklists/task-completion-contract.md`), 반복되는 실패 패턴은 `experiments/` 폴더에 기록합니다. 같은 실수를 두 번 하지 않으려면 실패가 기록으로 남아야 하기 때문입니다.

Brain Repo 읽기 원칙은 대화를 시작하기 전에 CLAUDE.md 를 읽고, 관련 프로젝트 README 의 Compiled Truth 로 현재 상태를 파악하며, 미처리 inbox 와 최신 주간노트를 확인하는 것입니다. 사람이 언급되면 `people/`, 개념이 언급되면 개념 문서, 결정이 필요하면 `decisions/` 를 먼저 조회합니다.

쓰기 원칙은 대화가 끝난 뒤 프로젝트 Timeline 에 `### YYYY-MM-DD` 헤더로 append 하고, 상태가 바뀌면 Compiled Truth 를 덮어쓰며, 새 결정은 `decisions/YYYY-MM-DD-결정명.md` 로 만드는 것입니다. 분류가 애매한 내용은 날짜·태그와 함께 inbox 에 둡니다.

"절대 하지 말 것"은 네 가지입니다: Timeline 항목의 수정·삭제, 파일을 읽지 않고 답변부터 시작하는 것, 중요한 결정을 기록 없이 흘려보내는 것, 추측으로 Compiled Truth 를 채우는 것(추측은 `[inferred]` 로 표시, `.claude/rules/epistemic-status.md`).

Naming Conventions 는 프로젝트 폴더 kebab-case, Python snake_case, TypeScript/JS 변수 camelCase·컴포넌트 PascalCase 입니다. Code Standards 중 "테스트 없이 merge 금지", "스키마 변경 전 migration plan", "Secret 은 .env 에만" 도 그대로 이관합니다. 파괴적 명령(rm, mv, overwrite)은 실행 전에 확인을 요청하고, 파일을 바꾸기 전에는 무엇을 왜 하는지 1~2문장으로 설명합니다.

### 10-2. 이관하지 않은 규칙

| csp-brain 원문 규칙 | 이관 여부 | 사유 |
|---|---|---|
| Windows 특화 규칙(PowerShell 우선, 경로 구분자, autocrlf) | 이관하지 않음 | 허브는 macOS 와 GitHub Actions(ubuntu)에서 돈다 |
| 4-Zone 로컬 아키텍처(`~/00_brain`, `10_work` 등)와 Brain Repo 경로 | 이관하지 않음 | 로컬 홈 디렉터리 구조 전제이며 허브 구조(Atoms, Type, _ops)와 충돌 |
| Environment(OS, Notion DB ID) | 이관하지 않음 | 허브 §2 의 이중 뇌 모델이 이미 대체 |
| Conventional Commits 형식 | 이관하지 않음 | 허브 §4 의 `knowledge:`/`project:`/`ops:`/`archive:`/`content:` 접두어와 충돌 |
| 핵심 KPI 표, Current Active Projects 표 | 이관하지 않음 | 시점이 고정된 현황판이라 낡는다. 원문은 `docs/archive/csp-brain/` 에 보관 |
| Dream Cycle 의 `scripts/brain_build.py`, `auto_commit.py` | 이관하지 않음 | 허브 §7 과 `daily-brain.yml` 이 대체 |
| 빠른 프롬프트 표, Preferred Stack | 이관하지 않음 | 허브 §8 빠른 명령어와 중복이거나 규칙이 아닌 선호 목록 |

### 10-3. 이관 후 새 경로 안내

- `.agents/skills/` — memory-save, dream-cycle, context-restore (csp-brain 의 skills 를 이관)
- `Atoms/concepts/` — csp-brain 의 개념 문서와 대화에서 추출한 지식. `extracted-*.md` 는 Liquid 충돌 때문에 Pages 발행과 지식 인덱스에서 제외된다(`_config.yml`, `gen_knowledge_index.py` 가 짝)
- `weekly/` 와 `outputs/weekly/` — 둘은 다르다. `weekly/` 는 csp-brain 의 사람이 쓰는 수동 주간노트, `outputs/weekly/` 는 허브가 자동 생성하는 digest 다
- `inbox/raw/` — csp-brain 의 `raw/inbox.md` 계열 미분류 자료
- `decisions/`, `people/` — csp-brain 문서가 합쳐지는 곳. 파일명이 겹치면 `csp-` 접두어
- `docs/archive/csp-brain/` — csp-brain 원문 헌법 보관. 읽기 전용 참고용이며 발행하지 않는다
- `templates/obsi-strategy/` — obsi_vault26 템플릿 7종(신년사→테마→목표→과제→실행계획→월간/주간 회고). `Type/Signal.md`, `Type/Task.md` 에 등록
- `_ops/scripts/telegram_vault_writer.py`(M1 단상 수집·분석), `_ops/scripts/insight_*`(M3 BP 신호 인사이트)
- `.github/workflows/daily-brain.yml` — 통합 스케줄러. M1·M3·M4·클라우드 싱크·주간 digest 를 한 곳에서 돌린다. macOS launchd 3종은 이중 실행이라 제거했다

### 10-4. 불변식

1. 허브 기존 기능(Type 11종, Atoms, `_ops`, 웹 대시보드)은 재작성하지 않는다. 이관은 더하는 일이지 갈아엎는 일이 아니다.
2. 파일을 덮어쓰지 않는다. 이름이 충돌하면 `csp-` 접두어를 붙여 둘 다 살린다.
3. 주간노트 병합은 이름만 바꿔 옮기지 않는다. 수동 노트와 자동 digest 는 성격이 달라 내용을 보고 합친다.
4. 자격파일(`.credentials.json`)은 어떤 커밋에도 두지 않는다. `.gitignore` 가 막지만 `git add -f` 는 막지 못하므로 사람이 지킨다.
