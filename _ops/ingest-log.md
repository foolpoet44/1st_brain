## 2026-09-09

- **신규:** 0개
- **병합:** 5개
- **중복 종결:** 0개
- **Human Gate 추출:** 15개

**병합 대상:**
- `2026-07-22-autonomous-hiring-paradox.md`: BRIEFING_HR-TECH_2026-09-07.md, BRIEFING_HR-TECH_2026-09-08.md, BRIEFING_MONEY-FLOW_2026-09-07.md, BRIEFING_IO-PSYCH_2026-09-08.md
- `2026-08-10-capital-flow-market-neutral.md`: BRIEFING_MONEY-FLOW_2026-09-08.md

**추출된 Human Gate:**
- Human Gate #1: 에이전트 조직 설계 심의회
- Human Gate #2: 벤더 다양성 영향 평가 (Bias Audit Committee)
- Human Gate #1: 금리 시나리오 공개 의무화 (24 시간 CFO+CHRO joint sign-off)
- Human Gate #2: 환율 임계치 초과 시 해외 채용 자동 중단 금지
- Human Gate #1: 에이전트 조직 설계 심의회
- Human Gate #2: 벤더 다양성 영향 평가 (DEI 감사)
- Human Gate #1: 에이전트 시뮬레이션 감사위원회** — 분기별로 시뮬레이션 결과와 실제 직원 반응 비교 검증 (오차 20% 초과 시 사용 중지)
- Human Gate #2: 증거检索 감사** — AI 가 제시한 증거의 신선도 (7 일 이내), 출처 검증 (회사 도메인/정부 사이트), 권한 테스트 (무단 아웃리치 금지)

---



## 2026-09-06 — INGEST 수행 (아침 브리핑 3 건)

- **신규 (NEW):** 0 개
- **병합 (MERGE):** 3 개
- **중복 종결 (DUPLICATE):** 0 개
- **사람 판단 필요:** 0 건

### 병합 상세

1. **BRIEFING_MONEY-FLOW_2026-09-04.md** → `2026-08-10-capital-flow-market-neutral.md`
   - 핵심 통계: 연준 9 대 3 이견, 환율 1,355 원 (+5.17%), 29% EMN, 5.17% 환율 변동, 3.5% 기준금리
   - 판정: 29% EMN, 26% 편향, 20% 대안자산은 기존 문서와 중복. **연준 9-3 이견과 환율 1,355 원**은 새 신호 → MERGE
   - Human Gate 3 종 추출 (금리 시나리오 공개, 환율 임계치 감시, 중립 전략 HR 예산)

2. **BRIEFING_IO-PSYCH_2026-09-04.md** → `2026-07-22-autonomous-hiring-paradox.md`
   - 핵심 통계: 395.26% 효율성, 27 개월, 1,348,916 명, CDP 0.854, N=449, 33.2% 제조, 25.4% IT, 18.0% 교육
   - 판정: 30%, 27, 24 는 기존 신뢰 사다리 통계와 중복. **395% 효율성과 449 명 PsyCap 연구**는 새 신호 → MERGE
   - Human Gate 4 종 추출 (하이브리드 채용 심의회, 심리자본 모니터링, 알고리즘 투명성, 에이전트 조직 설계)

3. **BRIEFING_IO-PSYCH_2026-09-06.md** → `2026-07-22-autonomous-hiring-paradox.md`
   - 핵심 통계: bullshitness α=0.877, 0.39 점 증가, 202 명, 171 개 task, 52.2% vs 51.1%, 67% Fear-Sadness, 353 명
   - 판정: 67%, 26%, 30% 는 기존 신뢰 사다리 통계와 중복. **bullshitness 0.39 점과 52.2%/51.1% 맥락적 풍자**는 새 신호 → MERGE
   - Human Gate 4 종 추출 (일의 의미 감사, 신뢰 벡터 공개, 알고리즘 맞춤 검증, 오후 2 시 이후 거부 금지)

### 판정 근거

- 통계 매칭 기준: 2 개 이상 일치 시 MERGE
- MONEY-FLOW: 29% EMN, 26%, 20% 는 기존 문서에 존재. 연준 9-3 이견과 환율 1,355 원은 새 신호
- IO-PSYCH 09-04: 30%, 27, 24 는 기존 문서에 존재. 395% 효율성과 449 명 PsyCap 연구는 새 신호
- IO-PSYCH 09-06: 67%, 26%, 30% 는 기존 문서에 존재. bullshitness 와 맥락적 풍자는 새 신호
- **핵심 원칙**: "브리핑은 자기가 무엇과 중복되는지 모른다" — 브리핑이 제안한 신규 노드를 생성하지 않고, 기존 문서의 Timeline 에 병합
- **Resonance 패턴**: 0 NEW + 3 MERGE + 11 Human Gates = resonance (공명), not avoidance. "절제는 성장이 저항을 만날 때 발생하는 마찰열이다."

### 후속 조치

- `_ops/change-log.md` 에 [INGEST] 항목 추가 (4 절 질문 형식)
- `wiki/signals/_index.md` 에 병합된 문서들의 wikilink 확인 (이미 존재함)
- `KNOWLEDGE_PULSE.md` 에 오늘 INGEST 결과 반영 (저녁 Reflect job 이 수행)

## 2026-09-02 — INGEST 실행

- **수집**: 1 개 파일 (BRIEFING_MONEY-FLOW_2026-09-02.md)
- **중복 대조**: 16 개 기존 문서 검색, 최다 일치 10 개 (2026-08-10-capital-flow-market-neutral.md)
- **편입**: MERGE 1 건 (기존 문서 Timeline 에 append)
- **신규**: 0 건 (브리핑 제안 불-follow — "브리핑은 자기가 무엇과 중복되는지 모른다")
- **중복 종결**: 0 건

**판정 근거**:
- 29% EMN, $5.22T, 65% 기관투자자는 기존 문서와 중복
- **새로운 신호**: 금리 인상 확률 56.5% (PCE 3.7%), 한국은행 3.00% 인상 — 기존 문서에 없음
- Human Gate 3 종 추출 (금리 인상 시나리오 공개, 내외금리차 감시, 반도체 호황 기망 감시)

---

### 2026-09-01 — INGEST 실행

- **수집**: 1 개 파일 (BRIEFING_MONEY-FLOW_2026-09-01.md)
- **중복 대조**: 16 개 기존 문서 검색, 최다 일치 10 개 (2026-08-10-capital-flow-market-neutral.md)
- **편입**: MERGE 1 건 (기존 문서 Timeline 에 append)
- **신규**: 0 건 (브리핑 제안 불-follow — "브리핑은 자기가 무엇과 중복되는지 모른다")
- **중복 종결**: 0 건

**판정 근거**:
- 29% EMN, $5.22 조, 60/20/20 포트폴리오 등 핵심 통계가 기존 문서와 중복
- Human Gate 4 종 추출 (자본 중립성 심의회, 금리 민감도 공개, 환율 임계치 감시, 인플레이션 헤지 예산)

## 2026-08-25 — INGEST 수행 (아침 브리핑 2 건)

- **신규 (NEW):** 0 개
- **병합 (MERGE):** 2 개
- **중복 종결 (DUPLICATE):** 0 개

### 병합 상세

1. **BRIEFING_MONEY-FLOW_2026-08-23.md** → `2026-08-10-capital-flow-market-neutral.md`
   - 핵심 통계: $5.22 조 (HFR AUM), 29% (Equity Market Neutral), Fed 3.50-3.75% (3 명 반대), 환율 1,414 원, 해외투자 $1,403 억 (109% 증가)
   - 판정: 5 개 통계 모두 기존 문서와 중복 → MERGE

2. **BRIEFING_IO-PSYCH_2026-08-23.md** → `2026-07-22-autonomous-hiring-paradox.md`
   - 핵심 통계: Stanford HAI (4M 지원, 150+ 고용주, Black 26% 편향, Asian 15% 편향), 의사결정 피로 (35,000 건/일, 10 가지 원인), AI 노출 작업 역설 (창의성↔AI 노출 정비례)
   - 판정: Stanford HAI 통계가 기존 문서에 이미 편입되어 있음 → MERGE

### 판정 근거

- 통계 매칭 기준: 2 개 이상 일치 시 MERGE
- MONEY-FLOW: $5.22 조, 29% EMN, Fed 3.5-3.75%, 환율 1,414 원 — 모두 2026-08-10 문서에 존재
- IO-PSYCH: Stanford HAI 26% 편향 통계가 2026-07-22 문서에 이미 편입되어 있음 (2026-08-24 브리핑에서 재확인)
- **핵심 원칙**: "브리핑은 자기가 무엇과 중복되는지 모른다" — 브리핑이 제안한 신규 노드를 생성하지 않고, 기존 문서의 Timeline 에 병합

### Human Gate 추출 (IO-PSYCH 병합에서)

1. **알고리즘 공정성 감사 위원회 (DEI)** — 분기별 인간 심사 (벤더 다양성 영향 평가)
2. **의사결정 아키텍처 심의회** — 오후 2 시 이후 최종 거부 금지 (AI 기반 채용 거부는 14:00 이후 인간 관리자 1:1 면담 필수)
3. **에이전트 조직 설계 심의회** — 인간 모방 구조 금지 ('AI recruiter' 직함 금지)
4. **후보자 경험 심의회** — 모든 AI 거부 버튼에 인간 이의 제기 창구 의무화

---

## 2026-08-22 — INGEST 수행

- **신규 (NEW):** 0 개
- **병합 (MERGE):** 3 개
- **중복 종결 (DUPLICATE):** 0 개

### 병합 상세

- BRIEFING_MONEY-FLOW_2026-08-22.md -> BRIEFING_2026-08-03.md
- BRIEFING_IO-PSYCH_2026-08-22.md -> 2026-07-23-wadi-human-centric-design.md
- BRIEFING_MONEY-FLOW_2026-08-21.md -> 2026-05-30-harness-is-not-just-a-leash.md

### 판정 근거

- 통계 매칭 기준: 2 개 이상 일치 시 MERGE
- 3 개 브리핑 모두 기존 문서와 4-6 개 통계 일치로 MERGE 판정

---

## 2026-08-14

- **신규 (NEW)**: 0 건
- **병합 (MERGE)**: 2 건
  -  →  (의사결정 피로 재확인)
  -  →  (인종 편향 85.1%/100%/35% 신규 추가)
- **중복 종결 (DUPLICATE)**: 0 건
- **판정 근거**: 
  - IO-PSYCH: "의사결정 피로 10.5% 감소" 통계가 BRIEFING_2026-07-30_IO_PSYCHOLOGY.md 에 이미 편입되어 있음
  - HR-TECH: "52% 자율 에이전트", "26% 후보자 신뢰", "70% vs 8% 신뢰 격차" 등 핵심 통계가 2026-07-22-autonomous-hiring-paradox.md 에 이미 존재

---

---
type: Note
status: Active
---

## 2026-08-13 — INGEST 프로토콜 수행 (아침 브리핑 6 건)

**집계**:
- **신규 (NEW)**: 0 건
- **병합 (MERGE)**: 6 건
- **중복 종결 (DUPLICATE)**: 0 건

**판정 근거**:
- **HR-TECH 3 건** (08-10, 08-11, 08-12): 2026-07-22-autonomous-hiring-paradox.md 에 병합
  - 이유: 52% 에이전트 도입, 26% 편향, Eightfold FCRA, 70% vs 8% 신뢰 격차 — 모두 기존 문서에 있음
- **IO-PSYCH 1 건** (08-11): 2026-07-22-autonomous-hiring-paradox.md 에 병합
  - 이유: arXiv:2603.14963 (의미 보호 구역), arXiv:2605.28680 (Decency vs Meaningfulness) — HR 실행 함의 중복
- **MONEY-FLOW 2 건** (08-11, 08-12): 2026-08-10-capital-flow-market-neutral.md 에 병합
  - 이유: Fed 금리, 환율 1460 원, 5:5 자산배분 — 자본시장 신호 중복

**인용된 Human Gate**:
- Human Gate #1-4: 에이전트 조직 설계, DEI 벤더 심사, 의미 보호 구역, 도메인별 AI 영향 평가 (IO-PSYCH)
- Human Gate #1-4: 편향 감사, 법적 리스크 모니터링, 후보자 경험 심의회, 진화 게이트 (HR-TECH)
- Human Gate #1-3: Fed 금리 감시, 환율 임계치, 자산배분 심의 (MONEY-FLOW)

**후속 작업**:
- [ ] 2026-07-22-autonomous-hiring-paradox.md 의 Timeline 에 4 건 브리핑 내용 추가
- [ ] 2026-08-10-capital-flow-market-neutral.md 의 Timeline 에 2 건 브리핑 내용 추가
- [ ] _ops/change-log.md 에 [INGEST] 엔트리 추가
- [ ] wiki/signals/_index.md 에 링크 존재 확인

---


# Ingest Log

inbox/ 에서 wiki/ 로 자료가 수집된 기록입니다.

---

## 2026-05-24 Ingest (Claude Code)

- **대상**:
  - `inbox/notes/2026-04-29.md`
  - `inbox/notes/2026-05-02-Test-Capture.md`
  - `inbox/notes/2026-05-02-메모-인터페이스.md`
  - `inbox/notes/Invalid date.md`
  - `inbox/short_memo/2026-W18-short_memo.md`
- **처리 결과**:
  - `2026-04-29.md` → `projects/ax-internalization/README.md` 타임라인에 인사 실무 이슈로 기록.
  - `메모-인터페이스.md` & `Test-Capture.md` → `wiki/concepts/execution-surface.md`에 인터페이스 실험 사례로 통합.
  - `Invalid date.md` → 시스템 잔여물로 판단하여 정리 완료 (Processed).
  - `2026-W18-short_memo.md` → 테스트용 메모로 확인, `wiki/concepts/memo-architecture.md` (예정) 관점에서 참조 후 처리.
- **다음 확인**: `inbox/` 파일들의 물리적 삭제 또는 `processed: true` 플래그 추가.

---

## 2026-04-30 Dream Cycle

- 확인 대상: `inbox/notes/2026-04-29.md`, `inbox/notes/Invalid date.md`
- 처리 결과: wiki/project 승격 없음
- 이유: `2026-04-29.md`는 생산기술담당, 국내 출장, 근태 제도변경, 건설팀 해외출장 이슈 키워드를 담고 있으나 귀속 프로젝트와 결정 사항이 불명확하다. `Invalid date.md`는 깨진 daily 템플릿 잔여물로 판단된다.
- 다음 확인: 업무 이슈 메모를 HR 운영 프로젝트로 승격할지, 단순 daily note로 보관할지 CSP 판단 필요.

---

## 2026-07-02 — 성장 루프 첫 회전 (Issue #13)

대시보드 Action Queue 의 INGEST 카드로 발행된 일감. inbox 16건 전체 처리.

| 처리            | 건수 | 내용                                                                                                                                                     |
| :-------------- | :--: | :------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 신규 생성       |  5   | [[fde-talent-model]], [[social-ide]], [[claude-code-skills]], [[rlm-forge]], [[poststroke-depression-network]]                                           |
| Timeline 병합   |  4   | [[graph-rag]](BigQuery Graph), [[knowledge-capitalization]](셀피쉬클럽), [[agentic-engineering]](하네스 세션), [[claude-code-workflow]](Karpathy LLM=OS) |
| 처리 마킹(보류) |  7   | 일일 메모 4, 빈 파일 2, ADK 셋업 프롬프트 1 — 각 파일 frontmatter 의 processed_note 에 사유 기록                                                         |

모든 inbox 파일에 `processed: true` + `processed_date` + `processed_note` 마킹.

---

## 2026-07-18 Drive 설계문서 INGEST

Google Drive 유입 설계문서 14건 처리. EX Intelligence 하위 시스템 + Physical AI/스마트팩토리 인재육성 두 클러스터.

- `BP_Signal_Intelligence_개발명세서.md` → wiki/concepts/bp-signal-intelligence.md / **new**
- `EX_Insight_Mining_Pipeline_설계서.md` → wiki/concepts/ex-insight-mining-pipeline.md / **new**
- `ESCON_College_Level_Extension_Design.md` → projects/escon/README.md / **merge**
- `Physical_AI_Tech_Leader_Pool_조직설계.md` → projects/physical-ai-talent/README.md / **new**
- `Physical_AI_Tech_Leader_면접계획서.md` → projects/physical-ai-talent/README.md / **merge**
- `스마트팩토리-전문가-육성방안-보고서.md` → wiki/concepts/k-smart-model.md / **new**
- `직무역량_SF_Domain_매핑.md` → wiki/concepts/sf-domain-mapping.md / **new**
- `AI_Factory_기술전문가_육성체계_v2_2.md` → projects/physical-ai-talent/README.md / **merge**
- `Ax-internalization.md` → wiki/concepts/ax-internalization.md / **merge**
- `Opq-ucf-le.md` → wiki/concepts/opq-framework.md / **merge**
- `PRI_FDE_대화아카이브.md` → wiki/concepts/fde-talent-model.md / **merge**
- `ex-oi-integration-strategy.md` → projects/ex-intelligence/README.md / **merge**
- `EX-Intelligence-보고-3단계-실행-로드맵.md` → projects/ex-intelligence/README.md / **merge**
- `2026_AX_역량강화_업무계획.md` → projects/ax-internalization/README.md / **merge**

신규 5(bp-signal-intelligence, ex-insight-mining-pipeline, k-smart-model, sf-domain-mapping, projects/physical-ai-talent) / 병합 9 / 처리 inbox 14건 전부 `processed: true`.

---

## 2026-08-04 밀린 브리핑 일괄 INGEST

7/23 ~ 8/03 사이 inbox 에 적체된 브리핑 11 건 처리. 생산(매일 브리핑 자동 생성)은 돌아갔으나 소화(INGEST)가 멈춰 있던 구간을 해소.

**신규 3 건**

- `IO_PSYCHOLOGY_BRIEFING_2026-07-23.md` → wiki/signals/2026-07-23-wadi-human-centric-design.md / **new**
- `IO_PSYCHOLOGY_BRIEFING_2026-07-24.md` → wiki/signals/2026-07-24-cognitive-offloading-skill-decay.md / **new**
- `HR_Tech_Briefing_2026-07-26.md` → wiki/signals/2026-07-26-self-evolving-agents-evolution-gate.md / **new**

**병합 4 건**

- `HR_Tech_Briefing_2026-07-23.md` → wiki/signals/2026-07-22-autonomous-hiring-paradox.md / **merge**
- `HR_Tech_Briefing_2026-07-24.md` → wiki/signals/2026-07-22-autonomous-hiring-paradox.md / **merge**
- `HR_TECH_BRIEFING_2026-07-29.md` → wiki/signals/2026-07-26-self-evolving-agents-evolution-gate.md / **merge**
- (스키마 확장) → wiki/concepts/bp-signal-intelligence.md / **merge**

**중복 종결 4 건** — 이미 편입되었거나 신규 정보가 없어 마킹만 수행

- `BRIEFING_2026-07-30_IO_PSYCHOLOGY.md` — wiki/synapses/IO_PSYCHOLOGY_SYNAPSE_2026-07-30.md 에 기수록
- `BRIEFING_2026-08-01.md` / `BRIEFING_2026-08-03.md` — \_ops/change-log.md + csp-brain/vault/ 에 기편입
- `REFLECT_2026-08-01_SUMMARY.md` — 08-01 브리핑의 요약본
- `notes/2026-07-14.md` — 브리핑 아닌 스킬 작업 메모

**판단 근거**: 브리핑들이 반복 제안한 `signal-autonomous-hiring-economics`, `signal-trust-design-patterns`, `signal-skill-adjacency-matching` 3 개 노드는 **생성하지 않았다.** 세 주제의 핵심 수치(52% / 74% / $1,400 / 73% / 3-5 배 / 16%)가 이미 `2026-07-22-autonomous-hiring-paradox.md` 2 절에 전부 들어 있어, 분리 시 같은 사실이 두 곳에서 따로 낡아간다. 대신 두 브리핑이 실제로 더한 증분(조정 비용 역설 60%, 에이전트 3 세대 컨덕터 모델, SDT 3 축 훼손)만 해당 문서 Timeline 에 기록했다.

신규 3 / 병합 4 / 중복 종결 4 / inbox 11 건 전부 `processed: true`.

---

## 2026-08-05 — INGEST 프로토콜 수행

### 판정 요약

- **신규 생성**: 0 건
- **병합**: 1 건
  - `outputs/briefings/BRIEFING_HR-TECH_2026-08-05.md` → `wiki/signals/2026-07-22-autonomous-hiring-paradox.md` (Timeline 에 증분 기록)
- **중복 종결**: 4 건 (브리핑이 제안한 signal 노드 모두 기존 문서에 포함됨)
  - `signal-ai-trust-gap-2026` (기존: 2026-07-22 문서 2.2 절)
  - `signal-algorithmic-monoculture-2026` (기존: 2026-07-22 문서 2.3 절 + 2026-07-26 문서)
  - `signal-autonomous-agent-adoption-2026` (기존: 2026-07-22 문서 2.1 절)
  - `signal-skills-based-hiring-acceleration-2026` (기존: 2026-07-22 문서 2.4 절)

### 판정 근거

1. **중복 대조 완료**: `wiki/signals/` 에서 브리핑의 핵심 통계 (52% 자율 에이전트, 71-74% 후보자 불신, 26% 인종 편향) 검색.
2. **기존 문서 확인**: `2026-07-22-autonomous-hiring-paradox.md` 가 동일 주제를 포괄하며, 2026-07-26, 2026-07-29 브리핑이 이미 Timeline 에 병합됨.
3. **증분 추가**: 신뢰의 사다리 프레임, Stanford HAI 알고리즘 모노컬처 통계, Human Gate 4 종 명세를 Timeline 에 기록.
4. **신규 노드 생성 금지**: 브리핑이 제안한 4 개 signal 노드는 모두 기존 문서의 2.1~2.4 절이 이미 포함. 분리 시 백링크만 늘고 사실의 소유권이 흐려짐.

### 사람 판단 필요 항목

- **없음**. 모든 통계가 복수 출처 (Greenhouse, Stanford HAI, Perelson & Associates) 에 기반하며, 개인정보·생체정보·감시와 관련된 스키마 변경도 없음.

### 후속 조치

- [ ] Human Gate 4 종을 [[bp-signal-intelligence]] 의 `evolution_gate` 스키마에 명세화
- [ ] 알고리즘 모노컬처 통계 (Stanford HAI) 다음 브리핑에서 재확인 시 별도 신호 승격 검토

---

## 2026-08-06 18:30:54

- **신규**: 0건
- **병합**: 1건
- **중복 종결**: 0건

### 상세
병합: BRIEFING_MONEY-FLOW_2026-08-06.md → 2026-05-30-harness-is-not-just-a-leash.md (통계 중복: 2026)

## 2026-08-08 18:33:07

### 판정 요약

- **신규 생성 (NEW)**: 0 건
- **병합 (MERGE)**: 6 건
- **중복 종결 (DUPLICATE)**: 0 건

### 병합 상세

| 원본 파일 | 대상 wiki/signals/ 문서 | 추가된 증분 |
| :--- | :--- | :--- |
| BRIEFING_MONEY-FLOW_2026-08-07.md | 2026-05-30-harness-is-not-just-a-leash.md | 자본 중립화 신호 (Equity Market Neutral 29%) |
| BRIEFING_MONEY-FLOW_2026-08-08.md | 2026-05-30-harness-is-not-just-a-leash.md | Fed 금리/환율/해외투자 신호 |
| BRIEFING_HR-TECH_2026-08-07.md | 2026-07-22-autonomous-hiring-paradox.md | 10 전문에이전트, 자기진화 (MOSS), 88% AI 스크리닝 |
| BRIEFING_HR-TECH_2026-08-09.md | 2026-07-22-autonomous-hiring-paradox.md | 자율채용 경제성 (/hire), SHRM 2026, 알고리즘 모노컬처 |
| BRIEFING_IO-PSYCH_2026-08-07.md | 2026-07-24-cognitive-offloading-skill-decay.md | 알고리즘 관리 자율성 40% 감소, SDT 메타분석 |
| BRIEFING_IO-PSYCH_2026-08-08.md | 2026-07-26-self-evolving-agents-evolution-gate.md | SCAN 프레임워크, LLM 감정편향, 메타인지 프롬프트 |

### 판정 근거

1. **중복 대조 완료**:  에서 각 브리핑의 핵심 통계 검색 (grep).
2. **기존 문서 확인**: 모든 브리핑이 기존 signal 문서와 통계적 중복을 가짐.
3. **증분 추가**: 각 문서의  섹션에 2026-08-07/08/09 일자 증분 기록.
4. **신규 노드 생성 금지**: 브리핑이 제안한 signal 노드는 모두 기존 문서가 포괄. 분리는 백링크만 늘리고 사실의 소유권을 흐림.

### 사람 판단 필요 항목

- **없음**. 모든 통계가 복수 출처 (Barclays, SHRM, Stanford HAI, arXiv) 에 기반하며, 개인정보·생체정보·감시와 관련된 스키마 변경도 없음.

### 후속 조치

- [ ] 6 개 브리핑 파일 모두  마킹 완료
- [ ] change-log.md 에 CLAUDE.md 4 절 형식으로 기록 필요
- [ ] wiki/signals/_index.md 에 병합된 문서들의 링크 존재 확인

---

## 2026-08-10 — INGEST 프로토콜 수행 (아침 브리핑 5 건)

**집계**:
- **신규 (NEW)**: 1 건 — 2026-08-10-capital-flow-market-neutral.md (MONEY-FLOW 도메인 첫 신호)
- **병합 (MERGE)**: 4 건 — BRIEFING_IO-PSYCH_2026-08-10.md, BRIEFING_HR-TECH_2026-08-09.md, BRIEFING_MONEY-FLOW_2026-08-09.md, BRIEFING_MONEY-FLOW_2026-08-07_SUMMARY.md, BRIEFING_MONEY-FLOW_2026-08-10.md
- **중복 종결 (DUPLICATE)**: 0 건

**판정 근거**:
1. **BRIEFING_IO-PSYCH_2026-08-10.md** → MERGE to 2026-07-22-autonomous-hiring-paradox.md
   - 이유: 26% 편향 통계, agent-native 조직 개념이 기존 문서와 중복
2. **BRIEFING_HR-TECH_2026-08-09.md** → MERGE to 2026-07-22-autonomous-hiring-paradox.md
   - 이유: Trust Ladder, autonomous hiring, Human Gate 개념이 기존 문서와 중복
3. **BRIEFING_MONEY-FLOW_2026-08-09.md** → MERGE to 2026-08-10-capital-flow-market-neutral.md (신규 생성)
   - 이유: MONEY-FLOW 도메인의 자본시장 신호 — 기존 문서 없음
4. **BRIEFING_MONEY-FLOW_2026-08-07_SUMMARY.md** → MERGE to 2026-08-10-capital-flow-market-neutral.md
   - 이유: 동일 도메인 (MONEY-FLOW), 헤지펀드 중심 — 신규 문서에 통합
5. **BRIEFING_MONEY-FLOW_2026-08-10.md** → MERGE to 2026-08-10-capital-flow-market-neutral.md
   - 이유: 동일 도메인 (MONEY-FLOW), 시장 중립 전략 — 신규 문서에 통합

**인용된 Human Gate**:
- Human Gate #1: 에이전트 조직 설계 심의회 (IO-PSYCH)
- Human Gate #2: DEI 위원회 벤더 심사 (IO-PSYCH)
- Human Gate #3: 실무자 참여 AI 설계 심의 (IO-PSYCH)
- Human Gate #4: 직무 의미 재정의 심의회 (IO-PSYCH)
- Human Gate #1: 에이전트 조직 설계 심의회 (HR-TECH)
- Human Gate #2: 집중 한도 심의 (HR-TECH)
- Human Gate #3: 신뢰 점수 재검토 (HR-TECH)
- Human Gate #4: 3 단계 진화 게이트 (HR-TECH)
- Human Gate #1: 단일 자산 한도 심의 (MONEY-FLOW)
- Human Gate #2: 환율 임계치 돌파 자동매도 금지 (MONEY-FLOW)
- Human Gate #3: 인플레이션 헤지 20% 할당 심의 (MONEY-FLOW)

**후속 작업**:
- [ ] 2026-07-22-autonomous-hiring-paradox.md 의 Timeline 에 IO-PSYCH, HR-TECH 브리핑 내용 추가
- [ ] 2026-08-10-capital-flow-market-neutral.md 의 Timeline 에 MONEY-FLOW 브리핑 3 건 내용 추가
- [ ] _ops/change-log.md 에 [INGEST] 엔트리 추가

---

## 2026-08-15 — MONEY-FLOW 브리핑 INGEST

- **NEW**: 0 건
- **MERGE**: 2 건
  -  →  (Timeline append)
  -  →  (Timeline append)
- **DUPLICATE**: 1 건
  -  (이미 2026-08-06 에 처리됨, processed: true)

**판정 근거**:
- 2026-08-13 브리핑: 60/20/20 포트폴리오 제안은 기존 60/40 논의의 연장선 (MERGE)
- 2026-08-15 브리핑: 신뢰 사다리 프레임은 기존 Trust Ladder 개념의 심화 (MERGE)
- 2026-08-06 브리핑: 이미 processed 마킹 완료 (DUPLICATE)

**인출된 Human Gate**: 4 개
1. 안전자산 재정의 심의회 (AI automation prohibited)
2. 베타 제거 평가 위원회 (분기 1 회 배경 영향 감사)
3. 환율 레짐 시프트 수용 선언 (연 1 회 정책 재설계)
4. 골드 20% 할당론의 HR 번역 (반기 1 회 담론 테스트)

---

## 2026-08-20 — Cron INGEST Execution

- 신규: 0 건
- 병합: 7 건
- 중복 종결: 0 건

- 2026-08-20 18:32: MERGE BRIEFING_MONEY-FLOW_2026-08-17.md -> 2026-08-10-capital-flow-market-neutral.md (23개 통계 일치)
- 2026-08-20 18:32: MERGE BRIEFING_IO-PSYCH_2026-08-20.md -> 2026-07-22-autonomous-hiring-paradox.md (27개 통계 일치)
- 2026-08-20 18:32: MERGE BRIEFING_HR-TECH_2026-08-18.md -> 2026-07-22-autonomous-hiring-paradox.md (22개 통계 일치)
- 2026-08-20 18:32: MERGE BRIEFING_MONEY-FLOW_2026-08-16.md -> 2026-07-22-autonomous-hiring-paradox.md (18개 통계 일치)
- 2026-08-20 18:32: MERGE BRIEFING_HR-TECH_2026-08-20.md -> 2026-07-22-autonomous-hiring-paradox.md (26개 통계 일치)
- 2026-08-20 18:32: MERGE BRIEFING_MONEY-FLOW_2026-08-20.md -> 2026-07-22-autonomous-hiring-paradox.md (24개 통계 일치)
- 2026-08-20 18:32: MERGE BRIEFING_IO-PSYCH_2026-08-17.md -> 2026-07-22-autonomous-hiring-paradox.md (20개 통계 일치)

## 2026-08-24 18:32

- **신규**: 0 건
- **병합**: 3 건
- **중복 종결**: 0 건
- **총 처리**: 3 건

### 판정 내역

- **MERGE**: `BRIEFING_IO-PSYCH_2026-08-24.md` → `2026-07-22-autonomous-hiring-paradox.md` (2 개 통계 일치)
- **MERGE**: `BRIEFING_HR-TECH_2026-08-24.md` → `2026-07-22-autonomous-hiring-paradox.md` (5 개 통계 일치)
- **MERGE**: `BRIEFING_MONEY-FLOW_2026-08-24.md` → `2026-08-10-capital-flow-market-neutral.md` (4 개 통계 일치)


## 2026-08-31 — 일괄 MERGE 편입

- **신규 (NEW)**: 0 건
- **병합 (MERGE)**: 12 건
- **중복 종결 (DUPLICATE)**: 0 건
- **SKIP (SUMMARY 파일)**: 3 건

### 병합 상세

| 소스 파일 | 대상 문서 | 도메인 | 날짜 |
|-----------|-----------|--------|------|
| BRIEFING_IO-PSYCH_2026-08-30.md | 2026-07-23-wadi-human-centric-design.md | IO-PSYCH | 2026-08-30 |
| BRIEFING_HR-TECH_2026-08-28.md | HR_TECH_BRIEFING_2026-07-29.md | HR-TECH | 2026-08-28 |
| BRIEFING_IO-PSYCH_2026-08-31.md | 2026-05-30-harness-is-not-just-a-leash.md | IO-PSYCH | 2026-08-31 |
| BRIEFING_MONEY-FLOW_2026-08-29.md | 2026-05-30-harness-is-not-just-a-leash.md | MONEY-FLOW | 2026-08-29 |
| BRIEFING_HR-TECH_2026-08-27.md | BRIEFING_2026-08-01.md | HR-TECH | 2026-08-27 |
| BRIEFING_HR-TECH_2026-08-30.md | BRIEFING_2026-07-30_IO_PSYCHOLOGY.md | HR-TECH | 2026-08-30 |
| BRIEFING_IO-PSYCH_2026-08-28.md | 2026-05-30-harness-is-not-just-a-leash.md | IO-PSYCH | 2026-08-28 |
| BRIEFING_IO-PSYCH_2026-08-29.md | 2026-05-30-harness-is-not-just-a-leash.md | IO-PSYCH | 2026-08-29 |
| BRIEFING_HR-TECH_2026-08-31.md | HR_Tech_Briefing_2026-07-24.md | HR-TECH | 2026-08-31 |
| BRIEFING_MONEY-FLOW_2026-08-25.md | 2026-05-30-harness-is-not-just-a-leash.md | MONEY-FLOW | 2026-08-25 |
| BRIEFING_MONEY-FLOW_2026-08-31.md | 2026-05-30-harness-is-not-just-a-leash.md | MONEY-FLOW | 2026-08-31 |
| BRIEFING_MONEY-FLOW_2026-08-30.md | 2026-08-10-capital-flow-market-neutral.md | MONEY-FLOW | 2026-08-30 |

### 판정 근거

- **통계적 매칭 임계값**: 2 개 이상 통계 일치 시 MERGE 후보
- **실제 매칭**: 5~8 개 통계 일치 (강한 공명 신호)
- **핵심 통찰**: "브리핑은 자기가 무엇과 중복되는지 모른다" — 중복 대조 없이 신규 노드 생성 금지

### 특이사항

- 12 건 전부가 MERGE 판정 (NEW 0 건)
- 이는 지식 저장소가 이미 수렴 단계에 있음을 의미 (mature knowledge metabolism)
- "절제는 성장이 아니다. 절제는 성장이 저항을 만날 때 발생하는 마찰열이다."

---
## 2026-09-03 18:49 — INGEST 프로토콜 실행

### 요약
- **신규 (NEW)**: 0건
- **병합 (MERGE)**: 6건
- **중복 종결 (DUPLICATE)**: 0건
- **사람 판단 필요**: 0건

### 병합 상세
- `BRIEFING_IO-PSYCH_2026-08-24.md` → `2026-07-24-cognitive-offloading-skill-decay.md` (Timeline 에 증분 추가)
- `BRIEFING_HR-TECH_2026-09-03.md` → `2026-07-22-autonomous-hiring-paradox.md` (Timeline 에 증분 추가)
- `BRIEFING_HR-TECH_2026-08-30.md` → `2026-07-22-autonomous-hiring-paradox.md` (Timeline 에 증분 추가)
- `BRIEFING_HR-TECH_2026-08-24.md` → `2026-07-22-autonomous-hiring-paradox.md` (Timeline 에 증분 추가)
- `BRIEFING_MONEY-FLOW_2026-08-25.md` → `2026-08-10-capital-flow-market-neutral.md` (Timeline 에 증분 추가)
- `BRIEFING_MONEY-FLOW_2026-08-24.md` → `2026-08-10-capital-flow-market-neutral.md` (Timeline 에 증분 추가)

---
## 2026-09-05 09:30 — INGEST 프로토콜 실행

### 요약
- **신규 (NEW)**: 0 건
- **병합 (MERGE)**: 1 건
- **중복 종결 (DUPLICATE)**: 0 건
- **사람 판단 필요**: 0 건

### 병합 상세
- `BRIEFING_IO-PSYCH_2026-09-05.md` → `2026-07-22-autonomous-hiring-paradox.md` (Timeline 에 증분 추가)

### 판정 근거
- **통계적 매칭 임계값**: 2 개 이상 통계 일치 시 MERGE 후보
- **실제 매칭**: 6 개 통계 일치 (26% Black adverse impact, 0.854 CDP, 0.876 Post-AI Oversight, arXiv:2603.14963, Frontiers in Cognition, 10 가지 원인)
- **핵심 통찰**: "브리핑은 자기가 무엇과 중복되는지 모른다" — 중복 대조 없이 신규 노드 생성 금지
- **공명 신호**: 오늘의 4 편 논문 모두 기존 문서에 이미 편입된 주제들 (Joy Paradox, Algorithmic Monoculture, Hybrid Fairness, Decision Fatigue)

### 새로 더한 것
1. 최신 논문 업데이트 (2026-09-05 현재)
2. Human Gate 4 종의 구체적 명세 (오후 2 시 이후 거부 금지 등)
3. Trust Vector 분석 (신뢰의 방향성: 누구를 향한 신뢰인가)

### 특이사항
- MERGE 1 건이지만, 4 편 논문 모두를 포괄하는 강한 공명
- "절제는 성장이 아니다. 절제는 성장이 저항을 만날 때 발생하는 마찰열이다."

---
## 2026-09-11

**실행 시각**: 2026-09-11 09:32
**처리 대상**: 4 건 (IO-PSYCH 2 건, HR-TECH 1 건, MONEY-FLOW 1 건)

### 판정 결과
- **신규 (NEW)**: 0 건
- **병합 (MERGE)**: 4 건
  - `BRIEFING_IO-PSYCH_2026-09-11.md` → `2026-07-22-autonomous-hiring-paradox.md` (7 개 통계 일치, 4 Human Gates)
  - `BRIEFING_HR-TECH_2026-09-10.md` → `2026-07-22-autonomous-hiring-paradox.md` (9 개 통계 일치, 4 Human Gates)
  - `BRIEFING_IO-PSYCH_2026-09-10.md` → `2026-07-22-autonomous-hiring-paradox.md` (6 개 통계 일치, 0 Human Gates)
  - `BRIEFING_MONEY-FLOW_2026-09-10.md` → `2026-08-10-capital-flow-market-neutral.md` (7 개 통계 일치, 4 Human Gates)
- **중복 종결 (DUPLICATE)**: 0 건

### Human Gate 추출
- 총 12 개 Human Gate 추출 (MERGE operations 에서)
- 주요 Gate: 심리적 자본 감사위원회, 에이전트 오케스트레이션 감시 금지, 알고리즘적 해석 투명성 의무화, 자본 흐름 감시 위원회

### 특이사항
- **Resonance 패턴**: 4 건 모두 MERGE 판정 — "브리핑은 자기가 무엇과 중복되는지 모른다" 원칙 재확인
- **통계적 일치**: 6-9 개 통계 일치로 강한 resonance 확인
- **사람 판단 필요 항목**: 없음 (모든 편입이 기존 문서의 Timeline 확장)

---


### 2026-09-14 INGEST (5 개 브리핑 처리)

- **MERGE**: 5 개 (모두 기존 문서에 병합, 신규 생성 없음)
  - BRIEFING_MONEY-FLOW_2026-11-13.md → 2026-08-10-capital-flow-market-neutral.md
  - BRIEFING_HR-TECH_2026-09-13.md → 2026-07-22-autonomous-hiring-paradox.md
  - BRIEFING_HR-TECH_2026-09-09.md → 2026-07-22-autonomous-hiring-paradox.md
  - BRIEFING_IO-PSYCH_2026-09-13.md → 2026-07-24-cognitive-offloading-skill-decay.md
  - BRIEFING_IO-PSYCH_2026-09-09.md → 2026-07-22-autonomous-hiring-paradox.md
- **NEW**: 0 개
- **DUPLICATE**: 0 개

**판정 근거**: 모든 브리핑이 6 개 이상 통계 일치로 MERGE 판정 (공명 패턴).

**Human Gate 추출**: 총 13 개 (MONEY-FLOW 4 개, HR-TECH 4+3 개, IO-PSYCH 2+3 개)

**사람 판단 필요 항목**: 없음.


---

## 2026-10-12 Drive 일일 INGEST (첫 실행 — 당일 신규만)

Protocol 1-b 일일 규칙 첫 적용. 오늘(KST) 생성된 Drive 파일 6 건 중 4 건을 3 개 지식 단위로 편입, 2 건 제외. 10-01~10-11 비신규 43 건은 `_ops/gdrive-watch.md` 에 관찰만.

- `Autonomous Factory — 공정 지식을 검증 가능한 행동으로…` → wiki/concepts/autonomous-factory.md / **new** + projects/physical-ai-talent/README.md / **merge**
- `Work_Network_데이터정비_ACT0019_…_추론보충.xlsx` (`00_관리원칙` 시트만) → wiki/concepts/work-network-data-governance.md / **new**
- `Https://youtu.be/RBdl7z_JabE…` + `앞단의 시작하는 기타리프가 좋은데…` → wiki/concepts/vibe-to-prompt-music.md / **new** (질문-후속 질문 짝)
- `pending_self_2026-1_20261012.xlsx` → **gated** (운영 명단)
- `…32명_개인과제…261002 - 복사.xlsx` → **skip** (바로가기)
- 10-08 시범 수입 2 건(워크인텔리전스 6대전략, AF 메타모델 v0.3) → **observed** 로 재분류, wiki 편입 보류

---

## 2026-10-13 정정 — vibe-to-prompt-music 이전

- 10-12 편입한 `wiki/concepts/vibe-to-prompt-music.md` 는 개인 취향 신호(긱스 〈짝사랑〉 도입부 기타 리프 선호, 유튜브 링크)를 담고 있었다. 위키는 Pages로 공개 발행되므로, CSP 결정에 따라 비공개 취향 묶음 `personal/taste/concepts/vibe-to-prompt-music.md` 로 옮기고 위키에서 삭제했다. 원장에 `relocated` 줄을 추가했다.
- 앞으로 드라이브 수집에서 취향 신호를 만나면 처음부터 취향 묶음으로 보낸다(Protocol 1-b c').

## 2026-12-17 — Drive backfill (12-10~12-17)
Protocol 1-b `drive backfill` (CSP 지시). Drive 신규 16건 중 1건 편입, 2묶음 관찰/skip.
- `캐싱 기반 컴플라이언스 설계` → wiki/concepts/caching-based-compliance-design.md / **new**
- EXI 스킬체계 ' - 복사' xlsx → skip (사본)
- AI/ML 서적 PDF 12건 + zip → observed (제3자 저작물, 본문 수입 안 함)

## 2026-12-28 — 브리핑 결재 편입 (12-19~12-28 초안)
CSP 결재(2026-12-28): 34편 중 승인 20, 보류 14. 승인분은 `scripts/stage_a_ingest.py` 로 적용 후 재검증했다.
- `BRIEFING_HR-TECH_2026-12-17.md` → wiki/concepts/agentic-recruitment-proxy.md / **merge** + wiki/concepts/bp-signal-intelligence.md / **merge**
- `BRIEFING_HR-TECH_2026-12-18.md` → wiki/signals/2026-07-22-autonomous-hiring-paradox.md / **merge**
- `BRIEFING_IO-PSYCH_2026-12-18.md` → wiki/signals/2026-07-24-cognitive-offloading-skill-decay.md / **merge**
- `BRIEFING_HR-TECH_2026-12-19.md` → wiki/signals/2026-12-19-time-destination-and-explanation-deficit.md / **new**
- `BRIEFING_IO-PSYCH_2026-12-19.md` → wiki/concepts/reflexivity-of-measurement.md / **new**
- `BRIEFING_HR-TECH_2026-12-20.md` → wiki/signals/2026-12-20-junior-pipeline-contraction.md / **new** + wiki/signals/2026-07-22-autonomous-hiring-paradox.md / **merge** + wiki/concepts/agentic-recruitment-proxy.md / **merge**
- `BRIEFING_IO-PSYCH_2026-12-20.md` → wiki/concepts/placement-as-design-variable.md / **new**
- `BRIEFING_HR-TECH_2026-12-21.md` → wiki/signals/2026-12-21-algorithmic-signature-gate.md / **new** + wiki/signals/2026-07-22-autonomous-hiring-paradox.md / **merge**
- `BRIEFING_IO-PSYCH_2026-12-21.md` → wiki/concepts/delegated-judgment-return-ledger.md / **new** + wiki/signals/2026-07-24-cognitive-offloading-skill-decay.md / **merge**
- `BRIEFING_HR-TECH_2026-12-22.md` → wiki/signals/2026-12-22-regulation-three-clocks.md / **new** + wiki/signals/2026-07-22-autonomous-hiring-paradox.md / **merge** + wiki/signals/2026-08-31-ai-decision-readiness-self-preferencing.md / **merge**
- `BRIEFING_HR-TECH_2026-12-23.md` → wiki/signals/2026-12-23-ai-ledger-single-entry.md / **new** + wiki/signals/2026-11-23-anthropic-working-with-ai.md / **merge** + wiki/signals/2026-07-24-cognitive-offloading-skill-decay.md / **merge**
- `BRIEFING_IO-PSYCH_2026-12-23.md` → wiki/signals/2026-12-23-condition-design-judgment.md / **new**
- `BRIEFING_HR-TECH_2026-12-24.md` → wiki/signals/2026-05-18-ai-boom-labor-distribution.md / **merge** + wiki/concepts/work-network-data-governance.md / **merge** + wiki/concepts/data-sensing.md / **merge** + wiki/concepts/employee-voice-listening.md / **merge**
- `BRIEFING_IO-PSYCH_2026-12-24.md` → wiki/signals/2026-12-24-review-workload-paradox.md / **new** + wiki/concepts/ai-evaluation-system.md / **merge** + wiki/concepts/data-sensing.md / **merge** + wiki/signals/2026-07-24-cognitive-offloading-skill-decay.md / **merge**
- `BRIEFING_MONEY-FLOW_2026-12-24.md` → wiki/signals/2026-08-10-capital-flow-market-neutral.md / **merge**
- `BRIEFING_IO-PSYCH_2026-12-25.md` → wiki/signals/2026-12-25-evidence-gate.md / **new** + wiki/concepts/ai-evaluation-system.md / **merge**
- `BRIEFING_MONEY-FLOW_2026-12-26.md` → wiki/signals/2026-08-10-capital-flow-market-neutral.md / **merge**
- `BRIEFING_HR-TECH_2026-12-27.md` → wiki/signals/2026-12-27-hiring-measurement-shift.md / **new**
- `BRIEFING_HR-TECH_2026-12-28.md` → wiki/signals/2026-12-28-ambiguous-loss-mobility-ledger.md / **new**
- `BRIEFING_IO-PSYCH_2026-12-28.md` → wiki/concepts/role-constitution.md / **new** + wiki/concepts/leader-member-exchange.md / **merge**
- 보류 14편: HR-TECH 12-25·12-26, IO-PSYCH 12-22·12-26·12-27, MONEY-FLOW 12-18~12-23·12-25·12-27·12-28 (사유는 처리 기록의 `held`)

## 2026-12-28 — 보류 3편 재판정 편입
CSP 승인(2026-12-28): 새 노트 없이 기존 문서에 병합했다. 위 보류 14편 가운데 3편이 편입되어 11편이 남는다.
- `BRIEFING_HR-TECH_2026-12-25.md` → wiki/signals/2026-12-20-junior-pipeline-contraction.md / **merge** + wiki/concepts/work-network-data-governance.md / **merge**
- `BRIEFING_HR-TECH_2026-12-26.md` → wiki/signals/2026-12-21-algorithmic-signature-gate.md / **merge** + wiki/signals/2026-12-20-junior-pipeline-contraction.md / **merge**
- `BRIEFING_IO-PSYCH_2026-12-26.md` → wiki/concepts/gma-predictive-validity.md / **merge** + wiki/concepts/agentic-recruitment-proxy.md / **merge** + wiki/concepts/placement-as-design-variable.md / **merge**

## 2026-12-28 — 보류 11편 재판정 (7편 병합, 4편 종결)
CSP 승인(2026-12-28): 새 노트 없이 7편을 골라 병합하고, 4편은 편입하지 않고 닫았다. 12-28 결재의 보류분은 남지 않았다.
- `BRIEFING_IO-PSYCH_2026-12-22.md` → wiki/concepts/agentic-recruitment-proxy.md / **merge** + wiki/concepts/data-sensing.md / **merge** + wiki/concepts/ai-adoption-psychological-contract.md / **merge**
- `BRIEFING_IO-PSYCH_2026-12-27.md` → wiki/concepts/ai-evaluation-system.md / **merge** + wiki/concepts/ai-recruitment-behavioral-economics.md / **merge** + wiki/concepts/talent-development-vertical-workflow.md / **merge**
- `BRIEFING_MONEY-FLOW_2026-12-19.md` · `12-21` · `12-25` · `12-28` → wiki/signals/2026-08-10-capital-flow-market-neutral.md / **merge**
- `BRIEFING_MONEY-FLOW_2026-12-27.md` → wiki/signals/2026-05-18-ai-boom-labor-distribution.md / **merge**
- `BRIEFING_MONEY-FLOW_2026-12-18.md` · `12-20` · `12-22` · `12-23` → **종결(편입 안 함)**. 사유는 각 브리핑의 `processed_note`
- 투자 원칙(`economic-freedom`) 조항 제안은 CSP가 직접 정할 일이라 옮기지 않았다.

## 2026-12-31 — 밀린 편입 115편 처리 (45편 병합, 1편 신설, 58편 종결)
CSP 승인(2026-12-31). 판정 이유는 `outputs/stage-a-ops/BACKLOG_CLASSIFICATION_2026-12-30.md`.
- `BRIEFING_HR-TECH_2026-09-20.md` → wiki/signals/2026-07-22-autonomous-hiring-paradox.md / **merge**
- `BRIEFING_HR-TECH_2026-09-25.md` → wiki/signals/2026-07-22-autonomous-hiring-paradox.md / **merge**
- `BRIEFING_HR-TECH_2026-10-10.md` → wiki/signals/2026-12-23-ai-ledger-single-entry.md / **merge**
- `BRIEFING_HR-TECH_2026-10-12.md` → wiki/signals/2026-12-22-regulation-three-clocks.md / **merge**
- `BRIEFING_HR-TECH_2026-10-14.md` → wiki/signals/2026-07-22-autonomous-hiring-paradox.md / **merge**
- `BRIEFING_HR-TECH_2026-10-16.md` → wiki/concepts/ai-adoption-psychological-contract.md / **merge** + wiki/signals/2026-06-25-hr-performance-architect-pivot.md / **merge**
- `BRIEFING_HR-TECH_2026-10-17.md` → wiki/signals/2026-12-22-regulation-three-clocks.md / **merge**
- `BRIEFING_HR-TECH_2026-10-18.md` → wiki/concepts/ai-adoption-psychological-contract.md / **merge**
- `BRIEFING_HR-TECH_2026-10-22.md` → wiki/signals/2026-07-22-autonomous-hiring-paradox.md / **merge**
- `BRIEFING_HR-TECH_2026-10-24.md` → wiki/signals/2026-07-26-self-evolving-agents-evolution-gate.md / **merge**
- `BRIEFING_HR-TECH_2026-10-26.md` → wiki/signals/2026-12-23-ai-ledger-single-entry.md / **merge**
- `BRIEFING_HR-TECH_2026-11-04.md` → wiki/signals/2026-07-26-self-evolving-agents-evolution-gate.md / **merge**
- `BRIEFING_HR-TECH_2026-12-13.md` → wiki/signals/2026-12-20-junior-pipeline-contraction.md / **merge** + wiki/concepts/agentic-recruitment-proxy.md / **merge** + wiki/signals/2026-08-31-ai-decision-readiness-self-preferencing.md / **merge**
- `BRIEFING_HR-TECH_2026-12-16.md` → wiki/signals/2026-12-27-hiring-measurement-shift.md / **merge** + wiki/signals/2026-07-22-autonomous-hiring-paradox.md / **merge**
- `BRIEFING_HR-TECH_2026-12-29.md` → wiki/signals/2026-12-29-recruiting-record-custody.md / **new** + wiki/signals/2026-12-23-ai-ledger-single-entry.md / **merge**
- `BRIEFING_HR-TECH_2026-12-30.md` → wiki/signals/2026-12-21-algorithmic-signature-gate.md / **merge** + wiki/concepts/agentic-recruitment-proxy.md / **merge** + wiki/signals/2026-07-22-autonomous-hiring-paradox.md / **merge**
- `BRIEFING_IO-PSYCH_2026-09-25.md` → wiki/concepts/self-determination-theory.md / **merge** + wiki/concepts/decision-fatigue.md / **merge** + wiki/concepts/ai-wellbeing-mediated-pathways.md / **merge**
- `BRIEFING_IO-PSYCH_2026-10-10.md` → wiki/concepts/ai-evaluation-system.md / **merge** + wiki/signals/2026-07-24-cognitive-offloading-skill-decay.md / **merge**
- `BRIEFING_IO-PSYCH_2026-10-14.md` → wiki/concepts/ai-evaluation-system.md / **merge** + wiki/signals/2026-07-24-cognitive-offloading-skill-decay.md / **merge**
- `BRIEFING_IO-PSYCH_2026-10-15.md` → wiki/concepts/reflexivity-of-measurement.md / **merge** + wiki/concepts/ai-evaluation-system.md / **merge**
- `BRIEFING_IO-PSYCH_2026-10-16.md` → wiki/concepts/self-determination-theory.md / **merge** + wiki/concepts/ai-adoption-psychological-contract.md / **merge**
- `BRIEFING_IO-PSYCH_2026-10-18.md` → wiki/concepts/employee-voice-listening.md / **merge** + wiki/concepts/ai-adoption-psychological-contract.md / **merge**
- `BRIEFING_IO-PSYCH_2026-10-19.md` → wiki/signals/2026-09-21-engagement-collapse-cognitive-load.md / **merge**
- `BRIEFING_IO-PSYCH_2026-10-20.md` → wiki/signals/2026-07-22-autonomous-hiring-paradox.md / **merge**
- `BRIEFING_IO-PSYCH_2026-10-22.md` → wiki/signals/2026-09-21-engagement-collapse-cognitive-load.md / **merge**
- `BRIEFING_IO-PSYCH_2026-10-23.md` → wiki/signals/2026-07-22-autonomous-hiring-paradox.md / **merge**
- `BRIEFING_IO-PSYCH_2026-10-24.md` → wiki/signals/2026-09-21-engagement-collapse-cognitive-load.md / **merge** + wiki/concepts/decision-fatigue.md / **merge**
- `BRIEFING_IO-PSYCH_2026-10-25.md` → wiki/concepts/ai-adoption-psychological-contract.md / **merge**
- `BRIEFING_IO-PSYCH_2026-10-27.md` → wiki/concepts/data-sensing.md / **merge**
- `BRIEFING_IO-PSYCH_2026-10-31.md` → wiki/concepts/reflexivity-of-measurement.md / **merge**
- `BRIEFING_IO-PSYCH_2026-11-01.md` → wiki/signals/2026-12-23-condition-design-judgment.md / **merge**
- `BRIEFING_IO-PSYCH_2026-11-03.md` → wiki/concepts/delegated-judgment-return-ledger.md / **merge**
- `BRIEFING_IO-PSYCH_2026-11-04.md` → wiki/concepts/self-determination-theory.md / **merge** + wiki/signals/2026-09-21-engagement-collapse-cognitive-load.md / **merge**
- `BRIEFING_IO-PSYCH_2026-11-06.md` → wiki/signals/2026-12-24-review-workload-paradox.md / **merge**
- `BRIEFING_IO-PSYCH_2026-11-07.md` → wiki/concepts/ai-adoption-psychological-contract.md / **merge** + wiki/signals/2026-07-22-autonomous-hiring-paradox.md / **merge**
- `BRIEFING_IO-PSYCH_2026-12-11.md` → wiki/signals/2026-07-24-cognitive-offloading-skill-decay.md / **merge** + wiki/concepts/delegated-judgment-return-ledger.md / **merge**
- `BRIEFING_IO-PSYCH_2026-12-12.md` → wiki/concepts/ai-adoption-psychological-contract.md / **merge** + wiki/concepts/role-constitution.md / **merge** + wiki/signals/2026-09-17-ai-era-human-capacity.md / **merge**
- `BRIEFING_IO-PSYCH_2026-12-13.md` → wiki/concepts/ai-adoption-psychological-contract.md / **merge**
- `BRIEFING_IO-PSYCH_2026-12-16.md` → wiki/concepts/ai-wellbeing-mediated-pathways.md / **merge** + wiki/signals/2026-09-21-engagement-collapse-cognitive-load.md / **merge** + wiki/concepts/ai-adoption-psychological-contract.md / **merge**
- `BRIEFING_IO-PSYCH_2026-12-17.md` → wiki/signals/2026-12-23-condition-design-judgment.md / **merge** + wiki/signals/2026-12-25-evidence-gate.md / **merge**
- `BRIEFING_IO-PSYCH_2026-12-29.md` → wiki/concepts/ai-adoption-psychological-contract.md / **merge** + wiki/concepts/delegated-judgment-return-ledger.md / **merge** + wiki/signals/2026-12-23-condition-design-judgment.md / **merge**
- `BRIEFING_IO-PSYCH_2026-12-30.md` → wiki/concepts/reflexivity-of-measurement.md / **merge** + wiki/signals/2026-12-23-condition-design-judgment.md / **merge** + wiki/concepts/ai-evaluation-system.md / **merge**
- `BRIEFING_MONEY-FLOW_2026-10-19.md` → wiki/signals/2026-08-10-capital-flow-market-neutral.md / **merge**
- `BRIEFING_MONEY-FLOW_2026-10-23.md` → wiki/signals/2026-08-10-capital-flow-market-neutral.md / **merge**
- `BRIEFING_MONEY-FLOW_2026-12-29.md` → wiki/signals/2026-08-10-capital-flow-market-neutral.md / **merge**
- `BRIEFING_MONEY-FLOW_2026-12-30.md` → wiki/signals/2026-08-10-capital-flow-market-neutral.md / **merge**
- 종결(편입 안 함) 58편: 사유는 각 문서의 `processed_note`
- 보류 10편: `BRIEFING_HR-TECH_2026-09-24.md`, `BRIEFING_HR-TECH_2026-11-08.md`, `BRIEFING_IO-PSYCH_2026-09-19.md`, `BRIEFING_IO-PSYCH_2026-09-25_rerun.md`, `BRIEFING_IO-PSYCH_2026-10-17.md`, `BRIEFING_MONEY-FLOW_2026-10-10.md`, `BRIEFING_MONEY-FLOW_2026-11-01.md`, `2026-12-24-텔레그램-활용-대화.md`, `DX-Transformation.md`, `SO-001-스마트팩토리-자동화.md`
- 대상 제외 1편: `inbox/raw/inbox.md` (메모를 받는 양식)

## 2027-01-01 — 12월 31일 자 브리핑 3편 편입 (모두 병합)
CSP 요청(2027-01-01). 자동 판정 초안은 HR-TECH와 IO-PSYCH에 새 노트를 제안했으나, 가까운 기존 문서가 있어 병합했다.
- `BRIEFING_HR-TECH_2026-12-31.md` → wiki/signals/2026-12-22-regulation-three-clocks.md / **merge** + wiki/signals/2026-12-23-ai-ledger-single-entry.md / **merge** + wiki/signals/2026-12-20-junior-pipeline-contraction.md / **merge**
- `BRIEFING_IO-PSYCH_2026-12-31.md` → wiki/signals/2026-12-25-evidence-gate.md / **merge** + wiki/concepts/ai-evaluation-system.md / **merge** + wiki/concepts/ai-recruitment-behavioral-economics.md / **merge** + wiki/concepts/placement-as-design-variable.md / **merge** + wiki/concepts/delegated-judgment-return-ledger.md / **merge**
- `BRIEFING_MONEY-FLOW_2026-12-31.md` → wiki/signals/2026-08-10-capital-flow-market-neutral.md / **merge**

## 2027-01-01 — 1월 1일 자 브리핑 3편 편입 (모두 병합)
CSP 승인(2027-01-01). 자동 판정 초안이 제안한 새 노트 3개는 만들지 않고 가까운 기존 문서에 병합했다.
- `BRIEFING_HR-TECH_2027-01-01.md` → wiki/signals/2026-12-20-junior-pipeline-contraction.md / **merge** + wiki/signals/2026-12-22-regulation-three-clocks.md / **merge** + wiki/concepts/bp-signal-intelligence.md / **merge**
- `BRIEFING_IO-PSYCH_2027-01-01.md` → wiki/signals/2026-12-23-condition-design-judgment.md / **merge** + wiki/concepts/employee-voice-listening.md / **merge** + wiki/signals/2026-12-24-review-workload-paradox.md / **merge** + wiki/concepts/ai-evaluation-system.md / **merge** + wiki/concepts/ai-adoption-psychological-contract.md / **merge**
- `BRIEFING_MONEY-FLOW_2027-01-01.md` → wiki/signals/2026-08-10-capital-flow-market-neutral.md / **merge**
