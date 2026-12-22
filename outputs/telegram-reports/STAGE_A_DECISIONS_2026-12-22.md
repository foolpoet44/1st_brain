---
type: Note
status: Active
domain: INGEST
date: 2026-12-22
mode: 판정 초안 (A안, 적용하지 않음)
tags: [stage-a, ingest, draft, review]
---
# 위키 편입 판정 초안 — 2026-12-22 (적용 전 검토용)

이 문서는 **판정 초안**이다. `stage_a_ingest.py apply` 는 실행하지 않았고, `wiki/`·`inbox/` 원문·`processed` 값은 하나도 바뀌지 않았다. 이 문서와 `outputs/telegram/LATEST.md` 카드만 썼다 — 알림 채널 파일은 카드 발송 경로이고, 지식 파일(`wiki/`)과 원문(`outputs/briefings/`)은 건드리지 않았다.

- Vault: `/Users/dkmac/csp-brain`
- 스캔: 전체 287편 — 확인 11 · 기존 표시(미검증) 137 · **대기 124** · 보류 12 · 실패 2 · 충돌 1
- 이번 회차 판정: **5편** (신규 2 · 병합 1 · 보류 2) → 적용 가능 **3건**
- 산출물: `/Users/dkmac/26/gpt_cowor/reports/stage-a-ops/2026-12-22-auto/` (`scan.json` · `plan-skeleton.json` · `decisions.json` · `plan.json`)

## 선정 기준 (2026-12-18 CSP 결정)

1. 최근 14일(12-09~12-22) 안의 대기 원문을 **최신 것부터** 채운다. 같은 날짜 안에서는 파일명 알파벳 순(HR-TECH → IO-PSYCH → MONEY-FLOW)으로 고정했다.
2. 5편이 차지 않으면 남은 자리를 **날짜가 오래된 원문부터** 채운다.
3. 날짜를 알 수 없는 대기 원문 4편(`inbox/notes/DX-Transformation.md`, `inbox/notes/SO-001-스마트팩토리-자동화.md`, `inbox/raw/inbox.md`)은 나이를 정할 수 없어 정렬에서 제외했다.

선정 결과: 12-22 HR-TECH · 12-22 IO-PSYCH · 12-22 MONEY-FLOW (14일 창의 최신 3편) + 08-14 HR-TECH SUMMARY · 08-25 INGEST REPORT (남은 2자리는 날짜가 가장 오래된 원문).

## 원문별 판정

### 1. `outputs/briefings/BRIEFING_HR-TECH_2026-12-22.md` → **신규**

이유 한 줄: 네 신호가 "판정이 언제 확정되는가"라는 한 질문으로 모이는데, 그 개념이 위키에 없다 — Workable·Challenger·14만2,393·감정 추론 네 검색어 모두 `wiki/` 0건이다.

- 신규: `wiki/signals/2026-12-22-finality-timestamp.md` — 「확정의 시각 — 판정은 언제 굳는가, 지원자는 그 시각을 아는가」
  - 도구는 확정을 미루고(360 Agent의 계속 재계산), 계측은 확정을 발표로 옮기고(Challenger 14만2,393건 = 전체 발표 감원 69만2,510건의 21%, 그런데 총 감원은 전년비 −41%), 법은 확정을 세 시계로 쪼갠다(옴니버스가 고위험 의무만 2027-12-02로 미루고, 제5조 감정 추론 금지·제50조 투명성은 발효 중).
  - 72%·0.3%·2,300곳은 벤더 자기보고라 `[unknown]`, 스탠퍼드 19%는 인과 추정 아님을 본문에 명시했다.
- 병합: `wiki/signals/2026-08-31-ai-decision-readiness-self-preferencing.md` ← 신호②(Cornerstone Agent Ready·SAP 어시스턴트 15·에이전트 62·Workday C1.ai·HiBob 1억6,600만 달러·MCP 커넥터). 이 문서의 '정확도→준비도'·'자기선호 편향'이 에이전트 평가로 확장된 사례이므로 독립 노트를 만들지 않았다.
- 제외: Human Gate 6종(운영 게이트 명세, `bp-signal-intelligence` 와 중복) · One Strategy·대시보드(운영 지시)

### 2. `outputs/briefings/BRIEFING_IO-PSYCH_2026-12-22.md` → **신규**

이유 한 줄: 다섯 편이 서로 다른 층(규칙·기록·관찰·보상·면접)에서 같은 것을 재지만, "압력은 세기가 아니라 닿는 자리에서 작동한다"는 개념이 위키에 없다(괴롭힘·백채널링·압력 위치 검색 0건).

- 신규: `wiki/signals/2026-12-22-pressure-locus.md` — 「압력의 위치 — 세기가 아니라 닿는 자리가 행동을 바꾼다」
  - 규칙: HireWatch(200문항·18개 모델·약 10만 회) — 압력이 높아지면 위법 질문이 급증, "법을 지켜라"로도 제거 불가
  - 기록: Organization of Harassment(형식 모형) — 처벌 상향은 공범 모집을 늘리고, 같은 피해자 기록 연결이 모집만 억제
  - 관찰: Human-as-a-Sensor(ICMI 2026) — 동료 신호만으로 개인 몰입·리더십 추정, 미수집 ≠ 미측정
  - 보상: Parallax(시뮬레이션) — 잔류 사유는 역량이 아니라 평판 우려, 사고 후 복귀율 72% vs 30%
  - 면접: N=28 2×2 — 지지적 문구와 잦은 끄덕임의 방향이 반대, 주관-객관 일치 67.9%
- 병합 없음. Human-as-a-Sensor는 `data-sensing`, Parallax는 `ai-adoption-psychological-contract` 와 가깝지만 두 문서 모두 정의 문서라 시간축 병합 대상이 아니다 → `related_to` 링크로만 연결.
- 제외: 브리핑의 INGEST 예상 판정·시냅스 제안 6건(개별 노드 6개 대신 한 문서로 묶어 과잉 분할 방지) · One Strategy

### 3. `outputs/briefings/BRIEFING_MONEY-FLOW_2026-12-22.md` → **병합**

이유 한 줄: 새 개념이 아니라 12/21 하루의 시장 흐름과 그 흐름을 재는 단위에 대한 기록이다. 자본 흐름 문서는 브리핑 1편당 날짜 항목으로 누적해 온 허브이고, 세 조항은 자산 계층을 재는 방법이라 개념 문서로 간다.

- 병합: `wiki/signals/2026-08-10-capital-flow-market-neutral.md` ← 기관 +1조3,015억(금융투자 +8,834억)·외국인 −4,757억 12거래일 연속(11/4 이후 −19조8,996억)·개인 −8,689억·외국인 선물 +1,379억·거래량 3개월 평균 −22%, 10년물 5.02%·2년 4.86%·30년 5.41%, 수출 788억5,800만달러(+83.5%)·반도체 +237.3%, 미 상원 5법안 만장일치(하원 미표결), 현대차 +15.23% vs 삼성전자 +4.21%, 원/달러 1,332.40
- 병합: `wiki/concepts/economic-freedom.md` ← 시간 단위 원장 · 서사 프리미엄 분리 · 환율·정책 노출 3개 조항 + L2 현재가치 환산계수(5.02%에서 6,128만원 / 4%에서 6,756만원)
- ⚠️ 기관 순매수는 유가증권 기준 1조2,962억, 코스피·코스닥 합산 1조4,379억으로 매체별로 갈린다. 한 값을 정답으로 고르지 않고 병기했다. 장비주 낙폭도 KLA −5.78% / −3.8% 로 갈린다.
- 제외: 신규 노드 제안 4건(하루치 수급·금리는 날짜 항목으로 흡수) · Human Gate 4종 YAML · `hr-conceptual-atoms` 새 원자 2건(조항 ①②로 이미 반영, 중복 기입 방지)

### 4. `outputs/briefings/BRIEFING_HR-TECH_2026-08-14_SUMMARY.md` → **보류**

이유 한 줄: 브리핑 전문이 아니라 텔레그램 전송 요약이다 — 신호 4건은 제목 한 줄씩이고 수치·출처·해석이 없으며, Human Gate 를 "4개"라 적고 5줄을 나열해 내부도 어긋난다. 원문(`BRIEFING_HR-TECH_2026-08-14.md`)은 이미 처리되어 이 요약본이 더할 정보는 전송 시각뿐이다.

### 5. `outputs/briefings/INGEST_REPORT_2026-08-25.md` → **보류**

이유 한 줄: 08-23·24 브리핑을 어떻게 처리했는지 적은 운영 보고서로, 스스로 "신규 0건 · 병합 2건"이라 적는다. 인용된 수치(EMN 29%·AUM 5.22조·해외포트 1,403억)는 `2026-08-10-capital-flow-market-neutral.md` 2.1~2.2절과 09-16 편입분에 이미 있다.

- ⚠️ 다만 이 보고서가 "일치 통계 5개"를 근거로 MONEY-FLOW 08-23을 자본 흐름 문서에 병합했다고 적은 부분은 공통 숫자 병합의 흔적이다. 사람이 한 번 확인할 만하다. 원문 상태는 건드리지 않았다.

## 검증 결과

- `plan` 실행 결과: items 5 · **applicable 3** · decision_counts `{new: 2, merge: 1, hold: 2}`
- `validation_errors`: 0건 (1회 실행에 통과, 재실행 없음). 링크 미존재 `warnings` 도 0건 — 신규 노트의 relation 링크 4~5개가 모두 실존 문서를 가리킨다.
- 병합 diff 는 모두 각 문서 `## Timeline` 말미에 날짜 절로 들어간다. 삭제 줄 0 (`-0`), 기존 본문 한 줄도 고치지 않는다.
- 원문 5편 모두 `changed_since_scan: false` — 스캔 이후 바뀌지 않았다.
- `git -C /Users/dkmac/csp-brain status --porcelain` 에 `wiki/` 항목 없음. 신규 노트 파일 2개도 아직 존재하지 않는다.

## 다음 단계

사람이 `decisions.json` 과 `plan.json` 을 검토한 뒤, runbook 의 apply 절차로 적용한다. 적용 전까지 위키·원문·`processed` 값은 그대로다.

- 대기 원문은 124편이고, 이 초안은 그중 3편(신규 2·병합 1)만 위키로 옮긴다. 12-21 초안 5편도 아직 적용 전이라 오늘 대기열에서 줄어드는 편수는 0이다. apply 단계가 스케줄에 없으므로 처리 속도는 사람의 검토 시간이다.
- 검토 기한을 정하지 않으면 초안은 계속 쌓이기만 한다(CSP 결정 제안: "초안 검토 기한 2일, 지나면 자동 보류").
- 산출물 권한은 `chmod 644` 로 맞춰 두었다.
