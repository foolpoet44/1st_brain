---
type: Note
status: Active
related_to: "[[csp-brain]]"
---
# 기다리는 편입 판정 — 한 장부

**만든 시각** 2026-12-24 22:00 KST (저녁 성찰 작업)
**만든 이유** 12-21·12-22·12-23 세 편의 성찰이 같은 일을 세 번 요청했고 세 번 미이행이었다. 요청은 "여덟 건을 한 문서로"였는데, 그 사이 12-24 초안이 다섯 건을 더 만들었다.
**이 문서가 하지 않는 일** 승인하지 않는다. 판정을 바꾸지 않는다. `wiki/`·`inbox/`·`outputs/briefings/` 의 원문과 `processed` 값을 건드리지 않는다. 오직 **무엇이 언제부터 기다리는지**를 적는다.

## 1. 요약

| 항목 | 값 |
| :-- | :-- |
| 기다리는 원문 | **13편** |
| 그중 적용하면 새 노트가 되는 것 | **10편** |
| 그중 기존 문서에 병합하는 것 | **3편** (병합 대상 파일 6곳) |
| 가장 오래 기다린 판정 | **3일** (12-21 회차) |
| 지금까지 적용된 판정 | **0건** |
| 위키 편수 | **145편** (12-18 이후 변화 없음, 6일째) |

## 2. 열세 줄

| # | 판정일 | 경과 | 원문 | 판정 | 반영 위치 |
| :-- | :-- | :-- | :-- | :-- | :-- |
| 1 | 12-21 | 3일 | `BRIEFING_HR-TECH_2026-12-21.md` | new | `wiki/signals/2026-12-21-algorithmic-signature-gate.md` |
| 2 | 12-21 | 3일 | `BRIEFING_HR-TECH_2026-12-20.md` | new | `wiki/signals/2026-12-20-junior-pipeline-contraction.md` |
| 3 | 12-21 | 3일 | `BRIEFING_IO-PSYCH_2026-12-21.md` | new | `wiki/concepts/delegated-judgment-return-ledger.md` |
| 4 | 12-21 | 3일 | `BRIEFING_IO-PSYCH_2026-12-20.md` | new | `wiki/concepts/placement-as-design-variable.md` |
| 5 | 12-21 | 3일 | `BRIEFING_MONEY-FLOW_2026-12-21.md` | merge | `capital-flow-market-neutral` · `economic-freedom` |
| 6 | 12-22 | 2일 | `BRIEFING_HR-TECH_2026-12-22.md` | new | `wiki/signals/2026-12-22-finality-timestamp.md` |
| 7 | 12-22 | 2일 | `BRIEFING_IO-PSYCH_2026-12-22.md` | new | `wiki/signals/2026-12-22-pressure-locus.md` |
| 8 | 12-22 | 2일 | `BRIEFING_MONEY-FLOW_2026-12-22.md` | merge | `capital-flow-market-neutral` · `economic-freedom` |
| 9 | 12-24 | 0일 | `BRIEFING_IO-PSYCH_2026-12-24.md` | new | `wiki/signals/2026-12-24-delegation-invoice-judgment.md` |
| 10 | 12-24 | 0일 | `BRIEFING_HR-TECH_2026-12-24.md` | new + merge 2 | `wiki/signals/2026-12-24-hr-vendor-data-silence-and-workforce-hub.md` · `ai-boom-labor-distribution` · `employee-voice-listening` |
| 11 | 12-24 | 0일 | `BRIEFING_MONEY-FLOW_2026-12-23.md` | new | `wiki/signals/2026-12-23-credit-ledger-calendar-risk.md` |
| 12 | 12-24 | 0일 | `BRIEFING_IO-PSYCH_2026-12-23.md` | new | `wiki/signals/2026-12-23-condition-design-judgment.md` |
| 13 | 12-24 | 0일 | `BRIEFING_MONEY-FLOW_2026-12-24.md` | merge | `capital-flow-market-neutral` |

출처: 1~5 `outputs/telegram-reports/STAGE_A_DECISIONS_2026-12-21.md` · 6~8 `..._2026-12-22.md` · 9~13 `outputs/stage-a-ops/STAGE-A_DRAFT_2026-12-24.md`.

## 3. 이 장부를 만들고 나서야 보인 것 — 순서대로 적용할 수 없다

세 회차 초안의 병합 대상을 세어 보면 **같은 파일이 여러 번 나온다.**

| 병합 대상 파일 | 나오는 횟수 | 회차 |
| :-- | :-- | :-- |
| `wiki/signals/2026-08-10-capital-flow-market-neutral.md` | **3회** | 12-21 · 12-22 · 12-24 |
| `wiki/concepts/economic-freedom.md` | **2회** | 12-21 · 12-22 |
| `wiki/signals/2026-05-18-ai-boom-labor-distribution.md` | 1회 | 12-24 |
| `wiki/concepts/employee-voice-listening.md` | 1회 | 12-24 |

더 정확히는, 세 회차 계획이 **같은 파일 상태를 상대로** 세워졌다. 세 `plan.json` 이 `capital-flow-market-neutral` 에 고정한 지문이 모두 `3dcde95ef1…` 로 같고, `economic-freedom` 은 12-21·12-22 가 모두 `09ce4fc7ca…` 로 같다. 지금 파일의 지문도 `3dcde95ef1…` 과 일치한다 — 세 계획 모두 아직 유효하고, 그래서 셋 다 동시에 유효할 수는 없다.

12-24 초안은 이 충돌을 이미 알고 한 곳에 적었다. plan 단계의 `target_sha256` 이 고정이므로 같은 파일에 두 원문을 병합하면 두 번째 적용이 `target_changed_since_plan` 으로 실패한다. 12-24 초안이 MONEY-FLOW 12-23 을 기존 문서가 아니라 새 노트로 보낸 이유도 이것이다.

즉 **13건을 1번부터 차례로 적용하면 5번에서 성공하고 8번에서 실패한다.** 실패는 판정이 틀려서가 아니라 파일이 이미 바뀌어서다. 먼저 붙인 쪽이 이기고, 나중 것은 같은 파일을 다시 읽어 새로 계획해야 한다.

이 사실이 바꾸는 것: 13건은 "한 번에 처리할 일감 묶음"이 아니라 **의존 관계가 있는 목록**이다. 목록의 단위를 줄이는 이유가 의지가 아니라 산수다.

## 4. 다음 한 걸음 (내가 정하지 않는다)

- 병합 대상 충돌이 없는 줄부터 고른다. 충돌 없는 후보는 **#1·#2·#3·#4·#6·#7·#9·#10·#11·#12** — 새 노트를 만드는 10건이다. 새 노트는 기존 파일을 건드리지 않으므로 서로 순서를 다투지 않는다.
- 병합 3건(#5·#8·#13)은 마지막에 한 번에 다시 계획해야 한다. 같은 파일에 세 번 붙는 일은 apply 단계가 아니라 plan 단계에서 합쳐야 한다.
- 승인·보류는 CSP 결정이다. 이 문서는 결정을 대신하지 않는다.
