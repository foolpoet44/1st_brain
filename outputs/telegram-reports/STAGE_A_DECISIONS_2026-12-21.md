---
type: Note
status: Active
domain: INGEST
date: 2026-12-21
mode: 판정 초안 (A안, 적용하지 않음)
tags: [stage-a, ingest, draft, review]
---
# 위키 편입 판정 초안 — 2026-12-21 (적용 전 검토용)

이 문서는 **판정 초안**이다. `stage_a_ingest.py apply` 는 실행하지 않았고, `wiki/`·`inbox/` 원문·`processed` 값은 하나도 바뀌지 않았다.

- Vault: `/Users/dkmac/csp-brain`
- 스캔: 전체 284편 — 확인 11 · 기존 표시(미검증) 137 · **대기 121** · 보류 12 · 실패 2 · 충돌 1
- 이번 회차 판정: **5편** (신규 4 · 병합 1) → 적용 가능 **5건**
- 산출물: `/Users/dkmac/26/gpt_cowor/reports/stage-a-ops/2026-12-21-auto/` (`scan.json` · `plan-skeleton.json` · `decisions.json` · `plan.json`)

## 선정 기준 (2026-12-18 CSP 결정)

1. 최근 14일(12-07~12-21) 안의 대기 원문을 **최신 것부터** 채운다. 같은 날짜 안에서는 파일명 알파벳 순(HR-TECH → IO-PSYCH → MONEY-FLOW)으로 고정했다.
2. 5편이 차지 않으면 남은 자리를 **날짜가 오래된 원문부터** 채운다. 이번에는 14일 창 안에서 5편이 모두 채워져 오래된 쪽 보충은 없었다.

선정 결과: 12-21 HR-TECH · 12-21 IO-PSYCH · 12-21 MONEY-FLOW · 12-20 HR-TECH · 12-20 IO-PSYCH.

## 원문별 판정

### 1. `outputs/briefings/BRIEFING_HR-TECH_2026-12-21.md` → **신규**

이유 한 줄: EU 품질일자리법과 콜로라도 SB26-189 가 '실질적 인간 검토'의 기준을 법조문으로 못 박은 사건은 Vault 에 없다. 기존 `agentic-recruitment-proxy`(판단의 외주화)·`2026-07-22-autonomous-hiring-paradox`(효율·품질 역설)와 이어지지만 두 문서 어디에도 규제·설명 요구권·검토 기준·집행정지 사실이 없다.

- 신규: `wiki/signals/2026-12-21-algorithmic-signature-gate.md` — 「알고리즘이 결정해도 서명은 사람」
- 병합: `wiki/signals/2026-07-22-autonomous-hiring-paradox.md` ← AI 부메랑(포드 350명·1,163명 중 55%·되돌림 3분의 2·재고용 비용 30.9%) + 노동부 초지능 인력 허브
- 제외: One Strategy·대시보드(운영 지시). 스탠퍼드 19% 는 12-20 원문과 같은 원출처 — 인용 2건으로 표기했다.

### 2. `outputs/briefings/BRIEFING_HR-TECH_2026-12-20.md` → **신규**

이유 한 줄: '뽑지 않음'이 남기는 학습·암묵지 손실은 어느 문서에도 없다(해고는 공시되지만 미충원은 장부에 없다). 6개국 신입 채용 축소 수치와 앤트로픽 내부 장부가 이를 뒷받침한다.

- 신규: `wiki/signals/2026-12-20-junior-pipeline-contraction.md` — 「입구의 폐쇄」
- 병합: `2026-07-22-autonomous-hiring-paradox` ← 3년짜리 감원 계획(챌린저 75,321건·AI 사유 28%·누적 142,393건) + 노동공급의 법률화(순이주 2만 8천 명 순유출·H-1B 10만 달러 수수료·나이키 40억 달러)
- 병합: `wiki/concepts/agentic-recruitment-proxy.md` ← 데이포스–리본 AI(음성·영상 면접 100만 건, 시선·응답시간 사기 탐지) → 프록시 스키마에 '측정 항목 고지'·'자동 판정 금지 신호 목록' 추가 근거

### 3. `outputs/briefings/BRIEFING_IO-PSYCH_2026-12-21.md` → **신규**

이유 한 줄: 다섯 편이 '판단을 넘긴 뒤 무엇이 돌아오는가'라는 하나의 회계 주제인데, 위임의 귀환 형식을 세는 장부가 Vault 에 없다.

- 신규: `wiki/concepts/delegated-judgment-return-ledger.md` — 「넘긴 판단은 돌아오지 않는다」
  - 위임 빈도와 유창성(239명·30개국), 복창 브리프(수행 +19.5%·토큰 −62.0%), 말투가 순위를 흔듦(켄달 타우 0.468~0.760·평균 2.7~4.3계단), 합성 응답 경계(모수 확정은 인간 표본 200명), 대신 말하기(N=34, 수용도 불변), 팀 공동 적응(이론, g=0.64 / g=−0.23)
- 병합: `wiki/signals/2026-07-24-cognitive-offloading-skill-decay.md` ← 위임 빈도 설문(논문 1)과 '설명 없는 재현' Human Gate
- 제외: 시냅스 제안 6건·One Strategy(운영 제안). 개별 노드 5개 대신 한 개념 노트로 묶어 과잉 분할을 피했다.

### 4. `outputs/briefings/BRIEFING_IO-PSYCH_2026-12-20.md` → **신규**

이유 한 줄: '사람을 어디에 세울 것인가'라는 배치 변수(레버리지·전환 속도·경험 배분·회복 부채)를 다루는 문서가 Vault 에 없고, 전환 70% 단축 시 이탈 8.0%→26.0% 는 기존 문서 어디와도 겹치지 않는 새 수치다.

- 신규: `wiki/concepts/placement-as-design-variable.md` — 「배치는 측정 이전의 측정이다」
- 병합 없음. `hr-conceptual-atoms` 는 원문 출처가 미해소(`[unknown]`)인 상태여서 공통 단어만으로 병합하지 않았다.

### 5. `outputs/briefings/BRIEFING_MONEY-FLOW_2026-12-21.md` → **병합**

이유 한 줄: 새 개념이 아니라 기존 자본 흐름 신호 문서의 시간축 갱신이다. 12/18 사상 최대 동시 만기(7조6,000억 달러)와 마지막 매수자(정부) 구도는 그 문서의 만기·수급 기록으로 붙는다.

- 병합: `wiki/signals/2026-08-10-capital-flow-market-neutral.md` ← 만기 7조6,000억 달러, 마이크론 −6.22% vs 앤트로픽 +12.78%, 집중도 3종(44.6%·51.8%·88.3%), 외국인 11거래일 순매도·예탁금 −41.6%·증안펀드 1조760억, 원/달러 1,338.1 vs 매매기준율 1,349.90
- 병합: `wiki/concepts/economic-freedom.md` ← 만기일 기록·집중도 상한·최후 매수자 3개 조항 + HR 함의(베스팅 만기 구조·집중도와 성과급)
- 제외: 원문이 제안한 신규 노드 4건(같은 사건을 네 번 반복하게 됨), 이번 주 관찰 항목(전망·예정)
- ⚠️ Equity Market Neutral 29% 의 원출처(HFR 2026 Q2 vs Barclays H2 2026) 불일치는 2026-09-16 기록과 같은 쟁점이라 확정하지 않고 그대로 남겼다.

## 검증 결과

- `plan` 실행 결과: items 5 · **applicable 5** · decision_counts `{new: 4, merge: 1}`
- `validation_errors`: 0건. 링크 미존재 경고(`warnings`)도 0건 — 신규 노트의 relation 링크 4~3개가 모두 실존 문서를 가리킨다.
- 병합 diff 는 모두 각 문서 `## Timeline` 말미에 날짜 절로 들어간다(기존 줄 삭제·수정 없음).
- 원문 5편은 스캔 이후 변경되지 않았다(`changed_since_scan: false`).

## 다음 단계

사람이 `decisions.json` 과 `plan.json` 을 검토한 뒤, runbook 의 apply 절차로 적용한다. 적용 전까지 위키·원문·`processed` 값은 그대로다.
