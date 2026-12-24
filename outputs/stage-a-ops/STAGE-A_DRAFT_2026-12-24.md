---
type: Note
status: Active
related_to: "[[csp-brain]]"
---
# 위키 편입 판정 초안 — 2026-12-24

**모드** 판정 초안(A안) · 적용하지 않음
**검토 대상** scan 대기(pending) 원문 중 5편 (최근 14일 최신순)
**결과 폴더** `/Users/dkmac/26/gpt_cowor/reports/stage-a-ops/2026-12-24-auto/`

## 1. 판정 요약

| 원문 | 판정 | 이유 (한 줄) |
|---|---|---|
| BRIEFING_MONEY-FLOW_2026-12-24.md | **merge** | 미래대응기금 39조4,000억의 「시장 중립」 운용 개시는 `2026-08-10-capital-flow-market-neutral` 이 세운 개념이 민간 전략에서 국가 집행 원칙으로 내려온 같은 개념의 연장이다. |
| BRIEFING_IO-PSYCH_2026-12-24.md | **new** | arXiv 2612.31382·2612.33819·2612.37099·2612.31770·2612.33599 는 위키에 없고, 「검토 초안이 정확해질수록 상위 검토자 비용이 는다」는 축도 기존 문서(decision-fatigue·execution-surface)에 없다. |
| BRIEFING_HR-TECH_2026-12-24.md | **new** (+병합 2) | HR 벤더 학습데이터 침묵 89%와 국가 인력 허브는 대응 문서가 없어 새 노트로, AI 배당의 분배는 `2026-05-18-ai-boom-labor-distribution` 에, 증인 진술서 AI 지침은 `employee-voice-listening` 에 각각 병합했다. |
| BRIEFING_MONEY-FLOW_2026-12-23.md | **new** | 「약속의 유효기간(신용 등급·정치 일정·흡수력)」이라는 측정 축이 위키에 없고, 이 원문의 중립 관련 서술은 한 절뿐이라 capital-flow 병합 대상이 아니다. |
| BRIEFING_IO-PSYCH_2026-12-23.md | **new** | arXiv 2612.32343·2612.31931·2612.32963·2612.33268·2612.32575 는 모두 위키에 없고, 「판단은 조건에서 나온다」는 축이 비어 있다. |

**applicable** 5 / 5 · **validation_errors** 0
**결정 구성** 새 노트 4편 · 기존 문서 병합 3곳(서로 다른 파일 3개)

## 2. 반영 위치

| 새 노트 | 원문 | 담은 내용 |
|---|---|---|
| `wiki/signals/2026-12-24-delegation-invoice-judgment.md` | IO-PSYCH 12-24 | 검토 부하 +48%, 출력 형식 편향 21.4%/29.9%, 합성 응답 82,800건, AI PR 댓글 650,638개, 메타인지 스캐폴딩 |
| `wiki/signals/2026-12-24-hr-vendor-data-silence-and-workforce-hub.md` | HR-TECH 12-24 | 인사·채용 도구 217개 중 89% 학습 여부 미기재, SI 인력 허브 40+ 파트너 |
| `wiki/signals/2026-12-23-credit-ledger-calendar-risk.md` | MONEY-FLOW 12-23 | S.6088 331대 0, 엔비디아 AA→AA−, 흡수율 음수, 신용 등급 원장·정치 일정 노출 조항 |
| `wiki/signals/2026-12-23-condition-design-judgment.md` | IO-PSYCH 12-23 | 지시 문구 8→26%p, 스캐폴딩 하한 16.08 대 12.75, 릴리스 +7% 대 제출 +92%, 침묵 2~3배 지연, 동조=정보 우위 |

| 병합 대상 | 원문 | 담은 내용 |
|---|---|---|
| `wiki/signals/2026-08-10-capital-flow-market-neutral.md` | MONEY-FLOW 12-24 | 39조4,000억 위탁·채권 61.9%, 국고 3년 8개월 최저, 근원 PCE 3.4% 대 나스닥 +1.14%, 트럼프 두 문장, 외국인 현물 +59억·선물 −3,911억 |
| `wiki/signals/2026-05-18-ai-boom-labor-distribution.md` | HR-TECH 12-24 | 채용 30% 대 감원 21% 역전, 임금 인상 계획 59%(3년 최저), AI 프리미엄 41%, 지원자 35→50명 |
| `wiki/concepts/employee-voice-listening.md` | HR-TECH 12-24 | 영국 고용심판소 증인 진술서 AI 지침 — 목소리 소실 네 번째 지점(작성 단계) |

## 3. 판정 근거 메모

- **중복 배치 회피**: 같은 원문의 인사이트를 새 노트와 병합처에 중복 기재하지 않았다. 침묵 나선(arXiv:2612.33268)은 `employee-voice-listening` 과 개념이 겹치지만, IO-PSYCH 12-23 원문이 스스로 세운 다섯 문턱 구도(지시·연습·대기·침묵·문화)를 깨지 않기 위해 새 노트에 두고 연결만 걸었다.
- **한 파일에 두 원문 병합 금지**: plan 단계의 target_sha256 이 고정이므로 같은 대상 파일에 두 원문을 병합하면 두 번째 적용이 `target_changed_since_plan` 으로 실패한다. 그래서 MONEY-FLOW 12-23 은 capital-flow 가 아니라 새 노트로 보냈다.
- **확인 불가 표기**: 영국 고용심판소 지침 원문, 집리크루터 표본 설계, 벤더 약관 분석의 독립 검증은 확인하지 못했다. 각 반영 블록에 ⚠️ 로 명시했다.
- **인용 금지 표기**: 2612.32575(이론 모형)·2612.33268(계산 모형)·2612.32963(관측 연구)·2612.33599(N=24·자기보고)는 수치 일반화 금지를 블록 안에 적었다.

## 4. 산출물 경로

- 판정 원본 `/Users/dkmac/26/gpt_cowor/reports/stage-a-ops/2026-12-24-auto/decisions.json`
- 수정안 `/Users/dkmac/26/gpt_cowor/reports/stage-a-ops/2026-12-24-auto/plan.json`
- 스캔 `/Users/dkmac/26/gpt_cowor/reports/stage-a-ops/2026-12-24-auto/scan.json`
- 골격 `/Users/dkmac/26/gpt_cowor/reports/stage-a-ops/2026-12-24-auto/plan-skeleton.json`

이 초안은 적용하지 않았다. 사람이 검토한 뒤 runbook 의 apply 절차로 적용한다.
