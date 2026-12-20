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
│  │  GitHub (Public)   │                                   │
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
│   ├── rules/                 ← 원자적 규칙 파일들 (paths: 로 해당 경로 작업 때만 읽힘)
│   └── skills/                ← 프로토콜 상세 (brain-ingest 등, §6)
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
│   └── context/               ← 세션용 지도 INDEX.md · 현황판 NOW.md (매일 자동 생성)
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

개인 취향 신호(음악·유머·작품 반응)는 어떤 작업 중에 만나도 `wiki/` 가 아니라 `personal/taste/` 또는 `inbox/taste/` 로 보낸다. 상세는 `.claude/rules/personal-taste.md`.

### 세션 시작 순서 — 컨텍스트는 층으로 (2026-12-19 CSP 결정)

저장소 전체를 컨텍스트에 넣지 않는다. 위키는 전체의 일부이고 나머지는 원자료·산출물·로그·사본이라, 다 읽으면 지금 작업에 쓸 주의가 흩어진다. 필요한 층까지만 내려간다.

1. **현황판** `_ops/context/NOW.md` — 활성 프로젝트, 최근 변경, 수집 상태. 세션 시작 시 먼저 읽는다.
2. **지도** `_ops/context/INDEX.md` — 위키·프로젝트·결정 문서 한 줄 목록. 무엇을 열지 여기서 고른다.
3. **요약** 고른 문서의 Compiled Truth. Timeline 은 근거가 필요할 때만 읽는다.
4. **원문·검색** raw·브리핑·로그는 검색으로 골라 읽는다. 기본 검색에서 빠지는 소음 목록은 루트의 `.ignore`.

두 파일은 `_ops/scripts/gen_context.py` 가 매일 자정(KST) 다시 만든다. 사람이 언급되면 `people/`, 결정이 필요하면 `decisions/` 를 먼저 조회한다.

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
summary: 한 줄 요약 (80자 이내, _ops/context/INDEX.md 에 그대로 실린다)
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

`summary:` 는 새로 만드는 문서부터 머리말에 쓴다. 기존 문서의 요약은 `_ops/context/summaries.tsv`(요약 장부, `draft`=AI 초안 → `confirmed`=CSP 확인)에 둔다. 기존 문서 머리말을 한꺼번에 고치면 저장 기록상 "고친 문서"가 되어 관제탑의 문서 나이 지표가 왜곡되기 때문이다.

### 인식 상태 표시 (2026-10-13)

Compiled Truth의 소절이나 문장에 `[confirmed]`(CSP 직접 진술·원문 확인) · `[inferred]`(AI 해석·연결·추정) · `[unknown]`(근거 부족)을 붙인다. `inferred`는 Timeline에 `CSP 확인 YYYY-MM-DD` 한 줄이 생기기 전에는 `confirmed`로 올리지 않는다. 새로 만들거나 Compiled Truth를 고치는 문서부터 적용하고, 기존 문서는 일괄 소급하지 않는다. INGEST도 이 규칙의 출처별 기본값을 따른다. 상세는 `.claude/rules/epistemic-status.md`.

### 백링크 규칙

- 다른 wiki 문서 개념이 등장하면 반드시 `[[문서명]]`으로 링크
- 한 문서에서 최소 2개 이상의 백링크 (고립 방지)
- 백링크 0인 문서는 LINT에서 경고 대상

---

## 6. 프로토콜

프로토콜의 상세 절차는 스킬 파일에 있다. 프로토콜을 실행하기 전에 해당 파일을 읽고 그대로 따른다. Claude Code 는 Skill 도구로 이름(`brain-ingest` 등)을 불러오고, 다른 에이전트(Hermes·Codex 등)는 아래 경로의 파일을 직접 읽는다. 원문은 바꾸지 않고 옮겼다(2026-12-19 CSP 결정: 매 세션 읽히는 지침을 줄여, 그 자리를 실제 작업 문맥에 돌려주기 위해서다).

| 프로토콜 | 트리거 | 상세 (`.claude/skills/…/SKILL.md`) | 한 줄 요지 |
| :-- | :-- | :-- | :-- |
| 1 INGEST | `ingest`, `수집`, `정리해줘` | `brain-ingest` | `_ops/triage-log.md`(local_only 제외) → inbox 판별 → wiki 병합·신설 → `processed: true` → ingest-log·change-log |
| 1-b DRIVE | `drive`, `드라이브 수집`, 예약 작업 | `brain-drive` | 내 드라이브 전체가 대상, `scope_since` 이후만. 제외는 문서별 판단과 사유 코드(`.claude/rules/drive-intake.md`) |
| 2 QUERY | 질문 형태의 입력 | `brain-query` | `_ops/context/INDEX.md` 로 문서를 고르고, 답변에 쓴 문서를 `[[링크]]`로 밝히고, question-log 에 기록 |
| 3 LINT | `lint`, `점검`, `검증` | `brain-lint` | 고립·6주 미갱신·모순·머리말·인식 상태 점검 → lint-log, CSP에게 보고 |
| 4 DIGEST | `digest`, `다이제스트`, 금요일 | `brain-digest` | 이번 주 변화 → `outputs/weekly/YYYY-WXX.md` |
| 5 BRIDGE | `sync`, `노션 연동`, `bridge` | `brain-bridge` | outputs ↔ Notion, bridge-log 기록 |
| 6 GENERATE | `generate`, `콘텐츠`, `초안 만들어줘` | `brain-generate` | 산출물 초안 → `outputs/drafts/`, CSP 검토 후 확정 |
| 7 EVENING REFLECT | 매일 저녁, `reflect`, `저녁 성찰` | `brain-reflect` | 비개발자 독자 기준 성찰(`.claude/rules/evening-reflect-writing.md`) |

---

## 7. Dream Cycle (매주 금요일)

결재 → INGEST → LINT → DIGEST → BRIDGE → Git 순서로 돈다. 0단계 결재(매일 INGEST 판정 초안을 금요일에 CSP가 항목별로 승인·보류·버림, 2026-12-18 결정)를 포함한 상세는 `.claude/skills/brain-dream/SKILL.md`.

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

## 10. 작업 규율 (BRAIN-HUB v1 이관 규칙 요약)

csp-brain 등 여섯 저장소를 이 허브로 합치며 생긴 규칙이다. 이관 경위·이관하지 않은 규칙 표·새 경로 안내 원문은 `docs/migration/brain-hub-v1.md` 에 있다(2026-12-19 분리). 아래는 지금도 유효한 규칙만 남긴 것이다.

- **코딩 규율 네 문장.** Think Before Coding(가정을 밝히고 모호하면 묻는다) · Simplicity First(최소 코드, 추상화는 미룬다) · Surgical Changes(요청한 것만 바꾼다) · Goal-Driven Execution(검증 가능한 성공 기준을 먼저 세우고 시험한다).
- **완료 정의.** 모든 작업은 DoD 체크포인트(`_ops/checklists/task-completion-contract.md`)를 통과한다. 반복되는 실패 패턴은 `experiments/` 에 기록한다.
- **쓰기 원칙.** 대화가 끝나면 프로젝트 Timeline 에 `### YYYY-MM-DD` 로 append, 상태가 바뀌면 Compiled Truth 덮어쓰기, 새 결정은 `decisions/YYYY-MM-DD-결정명.md`. 분류가 애매하면 날짜·태그와 함께 inbox 에 둔다.
- **절대 하지 말 것.** Timeline 항목 수정·삭제, 파일을 읽지 않고 답부터 하기, 중요한 결정을 기록 없이 흘려보내기, 추측으로 Compiled Truth 채우기(추측은 `[inferred]`).
- **이름·코드.** 프로젝트 폴더 kebab-case, Python snake_case, JS 변수 camelCase·컴포넌트 PascalCase. 테스트 없이 merge 금지, 스키마 변경 전 migration plan, Secret 은 `.env` 에만. 파괴적 명령(rm, mv, overwrite)은 실행 전 확인을 받고, 파일을 바꾸기 전에는 무엇을 왜 하는지 1~2문장으로 설명한다.
- **경로 주의.** `Atoms/concepts/extracted-*.md` 는 발행·지식 인덱스 제외. `weekly/`(사람이 쓰는 주간노트)와 `outputs/weekly/`(자동 digest)는 다르다. `decisions/`·`people/` 에서 파일명이 겹치면 `csp-` 접두어.
- **불변식.** ① 허브 기존 기능(Type 11종, Atoms, `_ops`, 웹 대시보드)은 재작성하지 않는다. ② 파일을 덮어쓰지 않는다, 충돌하면 `csp-` 접두어로 둘 다 살린다. ③ 수동 주간노트와 자동 digest 는 이름만 바꿔 합치지 않는다. ④ 자격파일(`.credentials.json`)은 어떤 커밋에도 두지 않는다.
- **동시 작업 확인.** 이 저장소에는 여러 세션(Claude·Hermes·밤 11시 자동 저장)이 함께 쓴다. 커밋·pull·rebase 직전에 `.git/rebase-merge`·`.git/rebase-apply`·`.git/MERGE_HEAD`·`.git/index.lock` 이 있는지 보고, 하나라도 있으면 다른 작업이 끝날 때까지 기다린다. 커밋에는 내가 바꾼 파일만 골라 담고(`git add -A` 금지), 남의 미저장 변경이 있는 작업 폴더에서 `pull --autostash` 를 쓰지 않는다(2026-12-20 저장 충돌 사건).
