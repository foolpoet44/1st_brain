---
title: BRAIN-HUB v1 통합 이관 규칙 (CLAUDE.md §10 원문)
created: 2026-12-19
updated: 2026-12-19
type: decision
status: archived
tags: [migration, brain-hub, 운영규칙]
---

> CLAUDE.md §10 의 원문이다. 2026-12-19 CSP 결정으로 항상 읽히는 헌법에서 분리했다. 지금도 유효한 규칙은 CLAUDE.md §10 요약에 남아 있고, 이 문서는 이관의 근거와 경위를 보관한다.

## 10. BRAIN-HUB v1 통합 이관 규칙

이 섹션은 csp-brain, my_team, bp_signal, bpr_analytics, obsi_vault26, bp_report2 를 이 허브로 합치면서 생긴 규칙입니다. 위 1~9장은 한 글자도 바꾸지 않았고, 허브에 실질적으로 없던 csp-brain 규칙만 골라 여기에 요약합니다. 이관 문서도 위 5장의 프론트매터 표준과 Compiled Truth + Timeline 구조를 따릅니다.

### 10-1. csp-brain 에서 이관한 규칙

규칙은 "왜"가 붙어야 오래 살아남습니다. 아래 규칙들은 모두 원문(`docs/archive/csp-brain/CONSTITUTION.md`)에 있던 것을 줄여 옮긴 것이며, 원문에 없는 내용은 더하지 않았습니다.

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
