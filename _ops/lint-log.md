---
type: Note
---

status: Active

## LINT-LOG: 2026-12-18 — claude-obsidian 결정적 검진 첫 실행 + 1차 수리

> 도구: claude-obsidian 3.0.1 `lint`(읽기 전용, 링크·형식만 본다. 내용 모순은 보지 않는다). 범위: `wiki/` 152편, 링크 820개.

| 항목 | 검진 | 1차 수리 후 |
| :-- | --: | --: |
| 모호한 링크(같은 이름 문서가 여러 폴더에) | 130 | 123 |
| 죽은 링크 | 48 | 42 |
| 고립 문서 | 25 | 18 |
| 머리말 누락 문서 | 39 | 32 (title 누락 0) |
| 낡은 목차 항목 | 13 | 0 |
| 빈 소절 | 2 | 2 |
| **합계** | **257** | **217** |

- 근본 원인: `Atoms/concepts`·`raw/legacy-concepts`(각 235편)와 `inbox/` 에 위키 개념과 같은 이름의 사본이 있어 링크가 어느 파일인지 확정되지 않는다. 고립 판정의 상당수(ax-internalization, vibe-coding 등 기둥 개념)도 이 때문이다 [inferred].
- 1차 수리: 목차 13줄(경로 지정 7, 갈 곳 없는 항목은 링크만 풀고 "(문서 미작성)" 표기 5, 깨진 제목 1), 머리말 title 25편·created 날짜(파일명 기준) 보충. updated·tags 는 추측이 필요해 비워 둠.
- 남은 안건: (1) 사본 처리 방식 — 다음 금요일 결재(CSP 결정). (2) 브리핑이 이름만 붙인 개념 링크 약 30건 — 만들 것/풀 것 판단, decision-fatigue 는 개념 후보로. (3) 빈 소절 2곳은 Timeline 이라 지우지 않고 "내용 없음" 덧붙이기 검토.
- 해석 못 한 머리말 값 79건은 검진기 한계(`generated: {by, at}` 같은 접힌 형식)이며 문서 결함이 아니다.

## LINT-LOG: 2026-10-13 — 인식 상태 기준선 (1단계 도입)

> `.claude/rules/epistemic-status.md` 도입 시점의 기준선. 앞으로 LINT 는 이 표와 비교해 보고한다.

| 항목 | 도입 전 | 시범 적용 후 |
| :-- | --: | --: |
| wiki 문서 (`_index.md` 제외) | 122 | 122 |
| Compiled Truth 구조 보유 | 36 | 36 |
| 인식 상태 표시 보유 | 0 | 2 (`vibe-coding`, `knowledge-capitalization`) |
| `generated` 기록 보유 | 0 | 2 |
| 표시율 (표시 보유 / Compiled Truth 보유) | 0% | 5.6% |

- 소급 일괄 표시는 하지 않는다. 새로 만들거나 Compiled Truth 를 고치는 문서부터 늘어난다.
- 시범 2 편에서 나온 사실: `knowledge-capitalization` 의 정의·원칙은 이관 문서라 작성 주체가 [unknown]이고, Timeline 이 언급한 `scripts/brain_build.py` 는 저장소와 이력 어디에도 없다.

- **2026-10-13 갱신**: `autonomous-factory`·`work-network-data-governance` 에 표시 적용 → 표시 보유 4 / Compiled Truth 보유 40 = **10.0%** (PR #26 편입 2 편 추가, `vibe-to-prompt-music` 은 비공개 묶음으로 이전).

### 별건 발견 — 링크 부스팅 손상 (수정 보류, CSP 확인 필요)

- 2026-07-27 Hermes Agent 의 `chore: bulk update - Type assignment, link boosting` 커밋(`82164c3`) 계열이 단어 일부를 위키링크로 치환했다. 예: `Compiled Truth` → `Compiled T[[Understand-Anything/…|ru]]th`, `Table of Contents` → `Cont[[…]]ts`.
- 영향: `[[Understand-Anything/understand-anything-plu` 문자열 보유 파일이 저장소 전체 약 430 개, 그중 `wiki/` 25 편, `projects/` 44, `outputs/` 55, `raw/` 241, `templates/` 3.
- 조치: 이번에는 `templates/wiki-note.md` 만 복구했다(같은 커밋에서 새 필드를 넣느라 직접 다시 썼다). 나머지는 손상 이전 판본과 대조해 자동 복원할 수 있지만 범위가 커서 별도 작업으로 제안한다.

---

## LINT-LOG: 2026-06-27 (wiki-scoped)

> 대시보드 고아 탐지가 레포 전체를 스캔해 루트 스크래치 파일(`2605.md`, `KNOWLEDGE_PULSE.md` 등)을 오탐하던 문제를 발견. `wiki/`만 정밀 스캔하니 실제 구조적 부채가 드러남.

### 점검 전 (Before)

- 고립 문서 (inbound 0): **30개** (개념 9, 신호 19, 프레임워크 1, 프로토콜 1)
- 필수 필드 누락: **51개** (자동 수집 문서들이 `title/created/updated` 없이 `date`만 보유)
- Frontmatter 파싱 실패: 0개
- 갱신 정체(6주+): 24개 (단, `updated` 필드 자체가 없어 과소 집계됨)

### 조치 (Actions)

1. **프론트매터 정규화 (51개)** — 누락된 `title`(H1/파일명 유도)·`created`·`updated`·`status` 보강, `type` 값 소문자 정규화(Note→concept). 날짜는 문서의 `date` 필드 또는 파일명 날짜 접두사에서 가져와 **정체 신호를 위조하지 않음**.
2. **고립 해소 (30개)** — 각 섹션 `_index.md` 허브가 깨진 제목 링크(`[[AI Boom and Labor Distribution]]`) 대신 **해결 가능한 stem 링크**로 모든 문서를 가리키도록 재구성. `wiki/signals/_index.md`(19개 전체 주제별 재편), `wiki/concepts/_index.md`(누락 9개 추가), `wiki/frameworks/_index.md`(손상된 줄번호 접두사 복구 + `weak-signal-ansoff` 추가), `wiki/protocols/_index.md`(신규 생성).

### 점검 후 (After)

- 고립 문서: **0개** ✅
- 필수 필드 누락: **0개** ✅
- Frontmatter 파싱 실패: 0개 ✅
- 인덱스 링크 해결 불가: 0개 ✅
- 갱신 정체(6주+): **56개** — 정규화로 `updated`가 정직하게 채워지며 드러난 콘텐츠 신선도 백로그. 날짜 위조 대신 후속 과제로 보고.

### 남은 과제 (CSP 보고)

- 56개 노후 문서(대부분 2026-04-29 생성 후 미갱신)의 Compiled Truth 재방문 — 특히 조직심리학 코어(SDT, LMX, weak-signal-theory)는 최신 신호와 재연결 필요.
- 대시보드 고아 탐지 로직을 `wiki/` 스코프로 한정하는 수정 권고(현재 루트 파일 오탐).

---

## LINT-LOG: 2026-05-17 14:28:47

### [Isolated Documents (Backlinks: 0)]

- [[claude-code]] (wiki/tools/claude-code.md)
- [[notion]] (wiki/tools/notion.md)
- [[obsidian]] (wiki/tools/obsidian.md)
- [[_index]] (wiki/tools/\_index.md)
- [[2026-05-10-system-evolution]] (wiki/decisions/2026-05-10-system-evolution.md)
- [[csp]] (wiki/people/csp.md)
- [[pulse-check]] (wiki/concepts/pulse-check.md)
- [[competency-question]] (wiki/concepts/competency-question.md)
- [[self-determination-theory]] (wiki/concepts/self-determination-theory.md)
- [[ax-internalization]] (wiki/concepts/ax-internalization.md)
- [[vibe-coding]] (wiki/concepts/vibe-coding.md)
- [[leader-member-exchange]] (wiki/concepts/leader-member-exchange.md)
- [[ai-recruitment-behavioral-economics]] (wiki/concepts/ai-recruitment-behavioral-economics.md)
- [[economic-freedom]] (wiki/concepts/economic-freedom.md)
- [[weak-signal-theory]] (wiki/concepts/weak-signal-theory.md)
- [[knowledge-capitalization]] (wiki/concepts/knowledge-capitalization.md)
- [[data-sensing]] (wiki/concepts/data-sensing.md)
- [[ex-intelligence]] (wiki/concepts/ex-intelligence.md)
- [[csp-brain-system]] (wiki/concepts/csp-brain-system.md)
- [[memory-save]] (wiki/skills/memory-save.md)
- [[context-restore]] (wiki/skills/context-restore.md)
- [[dream-cycle]] (wiki/skills/dream-cycle.md)
- [[weak-signal-ansoff]] (wiki/frameworks/weak-signal-ansoff.md)
- [[7-layer-architecture]] (wiki/frameworks/7-layer-architecture.md)
- [[compiled-truth-timeline]] (wiki/frameworks/compiled-truth-timeline.md)
- [[protocols]] (wiki/frameworks/protocols.md)

### [Outdated (No update for 6+ weeks)]

### [Frontmatter Issues]

- wiki/decisions/2026-05-10-system-evolution.md (YAML Error: mapping values are not allowed here
  in "<unicode string>", line 1, column 35:
  title: 2026-05-10 System Evolution: Transition to Coding Factory C ...
  ^)
- wiki/concepts/ai-recruitment-behavioral-economics.md (YAML Error: mapping values are not allowed here
  in "<unicode string>", line 1, column 32:
  title: AI Recruitment Solutions: Collaboration & Behavioral Eco ...
  ^)
- wiki/frameworks/layer-1-compass.md (YAML Error: mapping values are not allowed here
  in "<unicode string>", line 1, column 15:
  title: Layer 1: COMPASS (방향)
  ^)
- wiki/frameworks/weak-signal-ansoff.md (YAML Error: while parsing a block mapping
  in "<unicode string>", line 1, column 1:
  title: "Ansoff's Weak Signal Fra ...
  ^
  expected <block end>, but found ','
  in "<unicode string>", line 4, column 34:
  related_to: "[[layer-1-compass]]", "[[opq-framework]]"
  ^)

---

# Lint Log

위키 자가 점검 결과 기록입니다.

---

## 2026-04-30 Dream Cycle

- status 점검 실행: `bash scripts/status.sh`
- 발견 사항:
  - 미추적 폴더: `dev/`
  - 고립 문서 후보: `wiki/frameworks/compiled-truth-timeline.md`
  - 비어 있는 운영 로그: `question-log.md`, `bridge-log.md`
- 조치:
  - 변경 가시성 로그와 weekly/dashboard는 정상 작동 확인
  - 고립 문서와 `dev/` 폴더는 별도 정리 대상으로 보류

---

## LINT-LOG: 2026-10-13 — 링크 부스팅 손상 일괄 복원

> 2026-07-27 Hermes Agent 의 링크 부스터(`fecec41`·`82164c3`·`7a51a3e`·`694e697`)가 본문 문자열을 무관한 파일 링크로 바꾼 손상을 CSP 결정으로 일괄 복원했다.

- **손상의 모양.** 단어 일부를 링크로 치환(`Compiled Truth` → `Compiled T[[…ru.md|ru]]th`, `www.notion.so` → `www.[[wiki/tools/notion.md|notion]].so`)했다. 대소문자도 바꿨다(`Claude` → `[[CLAUDE.md|CLAUDE]]`, `skill_manage` → `SKILL_manage`). 제목 줄 전체를 자기 링크로 덮기도 했다(`# SOUL.md - The Synaptic Orchestrator…` → `# [[SOUL.md|SOUL]]`). 그래서 링크를 푸는 것만으로는 원문이 돌아오지 않는다.
- **복원 방법.** 손상 커밋이 바꾼 줄을 직전 판본의 줄과 짝지어 "손상 줄 → 원래 줄" 사전(965 쌍)을 만들었다. 그 뒤 현재 파일에서 손상 줄과 정확히 같은 줄만 되돌렸다(`scripts/restore_link_boost_lines.py`). 이후에 정상적으로 편집되어 사전과 어긋난 줄은 링크만 풀었다(`scripts/restore_link_boost_unwrap.py`). 원본이 없는 파일 몇 개는 사람이 줄 단위로 고쳤다.
- **결과.** 487 개 파일, 1,089 줄 복원. 손상 커밋 외에는 손대지 않은 파일 442 개는 손상 이전 판본의 줄이 **하나도 빠짐없이** 돌아왔다(검산 442/442). 부스터가 함께 넣은 `type`/`status` 머리말 정보는 정당한 변경이라 유지했다.
- **의도적으로 남긴 것.** 손상을 *설명하는* 기록(`_ops/bridge-log.md` 675 행, `_ops/change-log.md`, `scripts/fix_wikilinks.py` 주석, 저녁 성찰 인용)은 원문 그대로 두었다. `templates/wiki-note.md` 는 PR #28 에서 새로 쓰므로 제외했다.
- **원문을 알 수 없어 추정한 곳 (3 곳).** `inbox/notes/2026-07-14.md` 제목은 처음부터 손상된 채 만들어져 "README 생성 SKILL"로, `무제.md` 의 URL 은 `claude.ai` 로, `변재민 등.md` 711 행의 `SKILLii` 는 대소문자를 알 수 없어 그대로 두었다.
- **덤으로 확인한 것.** 첫 시도의 보조 스크립트가 `git ls-files` 를 그대로 읽어 한글 이름 파일을 전부 건너뛰었다. 10-11 저녁 성찰이 지적한 것과 같은 함정이다. `-z` 옵션으로 고쳤다.

## 2026-12-21 주간 볼트 검진 (자동, vault_health.py)

### 연결 상태
- 지식 문서 444편 중 다른 문서가 한 번도 가리키지 않는 고아 노트는 290편.
- 고아가 가장 많은 곳: `Atoms` 230/237, `projects/ex-intelligence` 44/45, `projects/ax-internalization` 7/7
- 깨진 링크는 309곳을 가리키며 모두 835번 나온다.
- 가장 많이 깨진 링크: `[[Economic Freedom]]` 210번, `[[OKA Project]]` 84번, `[[human-gate-design-patterns]]` 22번, `[[hr-tech-evidence-bank]]` 12번, `[[trust-ladder-framework]]` 12번

### 문서 구조 (Compiled Truth / Timeline / 머리말 / 인식 상태 표시)
| 영역 | 문서 | Compiled Truth | Timeline | 머리말 | 인식 표시 |
| :-- | --: | --: | --: | --: | --: |
| wiki | 145 | 76 | 81 | 145 | 45 |
| projects | 62 | 7 | 7 | 62 | 0 |
| Atoms | 237 | 2 | 6 | 3 | 0 |

### 미처리 inbox
- 처리 표시가 없는 inbox 문서 6편.
  - `inbox/notes/2026-12-13.md`
  - `inbox/notes/CEO-2025-신년사.md`
  - `inbox/notes/DX-Transformation.md`
  - `inbox/notes/Dashboard-2025.md`
  - `inbox/notes/SO-001-스마트팩토리-자동화.md`
  - `inbox/raw/inbox.md`

### 다음 확인
- 깨진 링크 상위 항목은 대상 문서 이름을 맞추거나 머리말 aliases 로 이어 준다.
- 고아가 많은 영역은 금요일 결재 항목으로 올려 위키 문서와 잇는다.

## 2026-12-28 주간 볼트 검진 (자동, vault_health.py)

### 연결 상태
- 지식 문서 444편 중 다른 문서가 한 번도 가리키지 않는 고아 노트는 290편 (지난번과 같음).
- 고아가 가장 많은 곳: `Atoms` 230/237, `projects/ex-intelligence` 44/45, `projects/ax-internalization` 7/7
- 깨진 링크는 355곳을 가리키며 모두 944번 나온다 (지난번보다 +109).
- 가장 많이 깨진 링크: `[[Economic Freedom]]` 228번, `[[OKA Project]]` 98번, `[[human-gate-design-patterns]]` 23번, `[[measurement-unit-mismatch]]` 15번, `[[hr-tech-evidence-bank]]` 12번

### 문서 구조 (Compiled Truth / Timeline / 머리말 / 인식 상태 표시)
| 영역 | 문서 | Compiled Truth | Timeline | 머리말 | 인식 표시 |
| :-- | --: | --: | --: | --: | --: |
| wiki | 145 | 76 | 81 | 145 | 45 |
| projects | 62 | 7 | 7 | 62 | 0 |
| Atoms | 237 | 2 | 6 | 3 | 0 |

### 미처리 inbox
- 처리 표시가 없는 inbox 문서 7편 (지난번보다 +1).
  - `inbox/notes/2026-12-13.md`
  - `inbox/notes/2026-12-24-텔레그램-활용-대화.md`
  - `inbox/notes/CEO-2025-신년사.md`
  - `inbox/notes/DX-Transformation.md`
  - `inbox/notes/Dashboard-2025.md`
  - `inbox/notes/SO-001-스마트팩토리-자동화.md`
  - `inbox/raw/inbox.md`

### 다음 확인
- 깨진 링크 상위 항목은 대상 문서 이름을 맞추거나 머리말 aliases 로 이어 준다.
- 고아가 많은 영역은 금요일 결재 항목으로 올려 위키 문서와 잇는다.
