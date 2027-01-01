---
title: BP Signal Intelligence (신호 생애주기 상태 기계)
created: 2026-07-18
updated: 2027-01-01
type: concept
status: growing
tags: [ex, signal, state-machine, claude-code, supabase, people-context-graph]
aliases: [BP 신호 인텔리전스, Signal Lifecycle State Machine, 신호 생애주기 상태 기계]
generated:
  by: ai-assisted-ingest
  at: 2026-07-18
evidence: mixed
---

# BP Signal Intelligence (신호 생애주기 상태 기계)

## Compiled Truth

### 무엇인가 [confirmed]

BP Signal Intelligence는 [[ex-intelligence]]의 Relation Verification 층을 정적 아카이브에서 살아있는 파이프라인으로 전환하는 운영 아키텍처다. 진단의 출발점은 뼈아프다 — BP(Business Partner) 아카이브의 신호 49건이 전부 '접수' 상태에 정체되어 있어, 시스템이 설계 의도였던 *active signal verifier*가 아니라 *passive reporter*에 머물러 있다는 것이다.

### 설계 사상 — status = work queue [confirmed]

핵심 설계 사상은 **"status = work queue"**다. 신호의 현재 상태가 곧 '어느 에이전트를 깨울 것인가'를 결정하므로 별도 오케스트레이터가 필요 없다. 상태 자체가 라우터다. 신호는 `접수(received) → 검증(verifying) → 분류(triaged) → 조치(acting) → 종결(closed)` 다섯 칸을 반드시 흘러가며, 신뢰도 D는 `반려(rejected)` 루프로 접수에 환류된다. 이 반려 루프가 BP를 passive reporter에서 active verifier로 강제 전환시키는 장치다 — 해석·근거 없는 단발 보고는 통과하지 못한다.

### 세 층의 회로 [confirmed]

시스템은 세 층의 회로다. (1) **신호 생애주기 상태 기계**가 무엇을 할 차례인지 정의하고, (2) **Claude Code 멀티에이전트 런타임**(각 상태 칸을 지키는 문지기 — Ingest·Verifier·Triage·Graph·Digest 5+1 서브에이전트, tmux 24/7 폴링/webhook)이 실행하며, (3) **People Context Graph**(persons·orgs·ex_clusters·signal_edges)가 결과를 시간축에 누적한다. 동일 인물에 critical·alert가 누적되면 [[weak-signal-theory]]의 약신호 증폭 경보가 켜진다 — 개별로는 일회성 면담이나 누적되면 강신호다.

### 두 가지 윤리적 못 [confirmed]

첫째, **사람이 지키는 칸은 단 하나(조치)** — 사람에 대한 신호를 다루는 시스템에서 마지막 개입 판단을 기계에 넘기면 EX Intelligence는 돌봄이 아니라 감시로 변질된다. 둘째, **모든 질적 판단은 감사 가능해야 한다** — 신뢰도·클러스터 판정 근거를 PostToolUse hook으로 JSONL과 `status_transitions.reason`에 남긴다.

### 아직 측정할 수 없는 지표 [confirmed]

`received → acting` 경과 시간이 곧 **time-to-action** KPI이며, 신호가 전부 접수 칸에 멈춰 있는 동안은 측정조차 불가능하다. 지표가 0으로 보고되는 것이 아니라, 지표가 아직 존재하지 않는다.

### 채택된 스키마 확장 — 2026-08-04 증거의 편입 [confirmed]

2026-08-04 브리핑 편입에서 네 번 반복 제안된 확장 중 둘을 채택했다. 이 단락은 그 결정을 Timeline에서 요약으로 올려 적은 것이다(2026-11-08 편입).

첫째, **`evolution_gate`** — 자기진화 에이전트가 평가 모델을 인간 승인 없이 수정할 수 있다는 구멍을 막는 필드다(`required`·`audit_log`·`rollback_enabled`·`validation_sample`). 3단계 게이트 설계는 [[2026-07-26-self-evolving-agents-evolution-gate]]에 있다. 이 확장은 위 「두 가지 윤리적 못」의 두 번째 못(감사 가능성)을 모델 자신에게까지 연장한다 — 판정의 근거만 남기는 것으로는 부족하고, 판정 기준이 바뀐 사실도 남아야 한다.

둘째, **`action_tier`에 `ai-offloading-risk` 추가** — "이 작업은 학습 필수이므로 AI 사용 금지"를 신호 등급 자체에 적어 두는 장치다. 근거는 [[2026-07-24-cognitive-offloading-skill-decay]]다. 이것은 조치 칸의 성격을 바꾼다. 조치는 '무엇을 할 것인가'만이 아니라 '무엇을 사람이 직접 해야 하는가'를 함께 지정한다.

넷째 제안은 확장이 아니라 외부 근거였다. [[2026-07-23-wadi-human-centric-design]]의 W2(의사결정 권한 배분)가 문헌 120편 중 14편만 다룬 병목이라는 발견은 「사람이 지키는 칸은 단 하나」 원칙에 문헌 근거를 댄다.

### 보류 중인 확장 — `stress_level` [unknown]

고스트레스 상태의 의사결정은 오류율이 오르므로 자동 에스컬레이션 트리거로 삼자는 제안이 있었다(근거는 [[2026-07-23-wadi-human-centric-design]]). 그러나 생체 신호 수집은 첫 번째 윤리적 못("돌봄이지 감시가 아니다")과 정면으로 부딪친다. 2026-08-04 에 **보류**로 기록됐고 그 뒤 판단된 바 없다. 채택·기각 모두 CSP 몫이다.

### 인접 노드와의 접속 [inferred]

분류(Triage) 단계의 분석 엔진은 [[ex-insight-mining-pipeline]]이 담당하고, 개인 노드의 성향(Disposition) 속성은 [[opq-framework]]의 UCF×Leader Edge 산출이 선행 소스로 채운다. 상위 로드맵과 정렬: Phase 0–1(스키마·49건 정제)=Q2, Phase 2–3(에이전트·그래프)=Q3, Phase 4(관측)=Q4.

### 핵심 판단 [inferred]

이것은 데이터 정제 프로젝트가 아니라 *입력 단계의 마찰 설계*다. `target` 자유텍스트 27종을 `person_id`로 정규화하는 단일 결정점이 개인 레벨 그래프의 구조적 갭을 메운다. 살아있는 파이프라인은 데이터를 한 번 청소하는 대신, 청소되지 않은 데이터가 애초에 흘러가지 못하게 막는다.

---

## Timeline

### 2026-07-18

- Drive 설계문서에서 편입: **BP Signal Intelligence 운영 시스템 개발 명세서**.
- status = work queue: 신호 상태가 곧 라우터. 5+1 Claude Code 서브에이전트가 각 상태 칸의 문지기.
- 상태 기계: 접수→검증→분류→조치→종결 + 반려 루프(신뢰도 D 환류). 조치 칸만 사람이 지킴(감시 아닌 돌봄).
- Supabase 스키마: `signal_status` enum, `reliability_grade`(A–D), `action_tier`(watch/alert/critical), persons·orgs·ex_clusters 마스터, signal_edges 그래프, status_transitions 로그.
- People Context Graph에서 동일 인물 누적 신호로 약신호 증폭 감지([[weak-signal-theory]] Ansoff).
- 감사 가능성: PostToolUse hook → JSONL, swim-lane 대시보드. Triage 엔진은 [[ex-insight-mining-pipeline]]이 수행.

### 2026-08-04

7월 넷째 주 브리핑 5건(HR Tech 07-26·07-29, I/O 심리학 07-23·07-24) INGEST 과정에서, 이 문서의 스키마에 대한 **동일한 확장 제안이 네 번 반복**되어 기록한다. 반복 자체가 신호다.

**1) `evolution_gate` 필드 확장** — 자기진화 에이전트가 평가 모델을 인간 승인 없이 수정할 수 있다는 문제 제기(07-26, 07-29). 상세 근거와 3단계 게이트 설계는 [[2026-07-26-self-evolving-agents-evolution-gate]]에 있다.

```yaml
evolution_gate:
  required: true # 모델 수정 시 인간 승인 필수
  audit_log: true # 진화를 촉발한 데이터 기록
  rollback_enabled: true # 이전 버전 복원 권한
  validation_sample: 10 # 분기별 무작위 검증 샘플
```

**2) `ai-offloading-risk` 태그를 `action_tier`에 추가** — "이 작업은 학습 필수이므로 AI 사용 금지"를 명시하는 장치. 근거는 [[2026-07-24-cognitive-offloading-skill-decay]](폴란드 대장내시경 연구: AI 도입 3개월 후 AI 없이 용종 발견율 -6%p).

**3) `stress_level` 속성 검토** — 고스트레스 상태의 의사결정은 편도체 지배로 오류율이 오르므로 자동 에스컬레이션 트리거로 삼자는 제안. 근거는 [[2026-07-23-wadi-human-centric-design]]. 다만 생체 신호 수집은 감시 문제와 직결되므로, 이 문서의 첫 번째 윤리적 못("돌봄이지 감시가 아니다")과 충돌하지 않는지 별도 판단이 필요하다. **보류.**

**4) 이론적 뒷받침 확보** — WADI 프레임워크의 W2(의사결정 권한 배분)가 문헌 120편 중 14편만 다룬 병목이라는 발견은, 이 문서의 "사람이 지키는 칸은 단 하나(조치)" 원칙에 외부 근거를 제공한다. 또한 LLM 성격 평가 연구(ICC 0.81~1.00 vs Pearson r 0.27)는 `reliability_grade` 설계가 전제한 **"신뢰도와 타당도는 다르다"**는 명제의 정량적 실증이다.

### 2026-11-08

복습 큐 1순위로 뽑혀 손질했다. 고친 것은 구조가 아니라 **소화 상태**다.

- 집행 전 측정: 본문 5,891바이트로 색인 제외 위키 125편 중 **크기 상위 10번째**(중앙값 1,893바이트의 3.1배), 나가는 링크 9건 **전부 도달**, Compiled Truth + Timeline 이중 구조 이미 보유, 위키 내 인용 **28편**. 즉 이 문서는 얇지도 끊기지도 고립되지도 않았다.
- 실제 부채는 다른 것이었다. 2026-08-04 브리핑 편입(사람 명의)이 이 문서에 **20행을 더했으나 전부 Timeline에만** 들어갔고 Compiled Truth는 한 글자도 바뀌지 않았다. 그래서 머리말 `updated: 2026-07-18`은 **틀린 날짜가 아니라 정확한 날짜**였다 — 요약은 진짜로 113일 동안 그대로였다.
- 금일 편입: 채택분 둘(`evolution_gate`, `action_tier`의 `ai-offloading-risk`)과 외부 근거 하나(WADI W2)를 Compiled Truth 소절로 올려 적었다. 보류분(`stress_level`)은 보류 상태 그대로 소절을 만들어 `[unknown]`으로 표시했다 — 보류는 결론이 아니라 미결이므로 지우지 않고 보이게 둔다.
- 인식 상태 표시 적용(원천 설계문서 기술 `[confirmed]` / 인접 노드 연결·핵심 판단 `[inferred]` / 보류 확장 `[unknown]`), `status` `seed` → `growing`, `generated`·`evidence` 신설, `aliases` 1개 추가, 머리말 `updated` 2026-07-18 → 2026-11-08.
- **나가는 도달 링크 증가분은 0이다.** 세 근거 문서는 이미 Timeline에서 링크되어 있었다. 11-06 손질이 링크를 0에서 5로, 11-07 손질이 2에서 10으로 늘린 것과 달리, 오늘의 부채는 도달이 아니라 소화였다.

<!-- stage-a:begin id=43c6e3f12cce8cb0 source=outputs/briefings/BRIEFING_HR-TECH_2026-12-17.md rev=c06a9aea6113 sha=d7360f313b9853d98524407d6849c2244bb6939f88e9f0aecdd6a12ad389736f -->
### 2026-12-17 — HR Tech 편입: 감사 가능성이 제품 기능이 되다 (권한·로그·서명)

- **감사 가능성이 PDF 에서 제품 기능으로 이동했다** — HR 테크 콘퍼런스(2026-10-22, 리빙HR 전언)의 정리. 에이전트가 행동하기 **전에** 사람이 승인하고, 모든 행동에 대해 무엇을 했고 어떤 데이터에 닿았고 누가 승인했는지 기록하며, 에이전트는 자신이 대신 일하는 사람의 권한을 그대로 물려받는다.
- **구현 사례**: Workday **Agent Passport**(제3자 에이전트를 신뢰하기 전에 검증), iCIMS(채용 결정을 Teams 안에서 제안·압박하고 최종 결정은 리크루터와 채용 관리자가), UKG(급여 수정안을 초안으로 만들고 급여 전문가가 검토). ADP 는 MCP 서버를 열어 외부 에이전트가 인력 데이터에 접근하게 했다.
- **이 문서의 두 번째 윤리적 못이 외부 제품 요구사항으로 확인된 사례다**: 위 「모든 질적 판단은 감사 가능해야 한다」 원칙이 벤더 시장에서 **에이전트 여권**이라는 이름으로 상품화됐다. 신뢰는 모델의 정확도가 아니라 감사 가능성이다 — 무엇을 했고, 어떤 데이터에 닿았고, 누가 승인했고, 어떻게 되돌릴 수 있는가. 네 질문에 답하지 못하면 에이전트는 편의를 제공하지만 책임을 남기지 않는다. 원문의 관찰대로 "권한이 가장 중요한 AI 기능인데 아무도 자랑하지 않는다" — 권한을 자랑하는 순간 그것은 통제되지 않은 권한이기 때문이다.
- **조달 함의**: 승인 전 행동·전 행동 로그·권한 상속·감사권·데이터 이동성을 계약 표준에 넣는다. 특히 채용 결정에서 "AI가 거절했다"는 문장은 결정의 설명이 아니라 **결정의 회피**다 — 최종 거부는 사람이 서명하고, 이의 제기 경로를 열고, 로그를 남긴다.
- **함정**: 컨퍼런스 전언과 벤더 발표다. 같은 원문의 표현대로 "보도자료와 로드맵이지 실제 고객 결과가 아니다". 감사 로그의 실제 충실도·분쟁 처리 실적은 아직 측정된 바 없다.

- 출처: [[BRIEFING_HR-TECH_2026-12-17]] (`outputs/briefings/BRIEFING_HR-TECH_2026-12-17.md`)
<!-- stage-a:end id=43c6e3f12cce8cb0 -->

<!-- stage-a:begin id=29b43fc39276ac42 source=outputs/briefings/BRIEFING_HR-TECH_2027-01-01.md rev=31a6df819a83 sha=e3d7f16c1d9be2b9d11d96fc71404e1edec529b6c2bff1b88a706ffe5e44eeda -->
### 2027-01-01 — 급여 회사가 인사 분석 도구를 사들인다

- 유럽의 급여·인사 서비스 회사 SD Worx가 2026-12-23 독일의 AI 인사 분석 회사 peopleIX를 인수하기로 했다고 발표했다. SD Worx는 매달 600만 명 이상의 급여를 처리하며, 이 기술을 자사 플랫폼에 넣을 계획이다. 회사 보도자료에서 확인했다. [confirmed]
- 보도자료에는 기존 peopleIX 고객의 계약이나 다른 회사 시스템과의 연결을 어떻게 할지가 나오지 않는다고 브리핑은 지적한다. [confirmed]
- 분석 도구의 주인이 바뀌면 무엇을 어떻게 잴지도 바뀔 수 있다. 계약할 때 지표의 계산식 공개, 외부 시스템 연결 유지, 데이터 반출 조건을 확인해야 한다. [inferred]

- 출처: [[BRIEFING_HR-TECH_2027-01-01]] (`outputs/briefings/BRIEFING_HR-TECH_2027-01-01.md`)
<!-- stage-a:end id=29b43fc39276ac42 -->
