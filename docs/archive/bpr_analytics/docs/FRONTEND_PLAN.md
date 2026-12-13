# EX Insight — 프론트엔드 기획서

> 목적: `bpr_analytics`(EX Insight Mining Pipeline)를 **내부에서 실제로 쓰이는 제품**으로
> 전환하기 위한 프론트엔드 기획. 파이프라인 산출물(`bp_reports` 보강 + `ex_insights`)을
> HR/People 리더·BP(Business Partner)·경영진이 **탐색·해석·의사결정**할 수 있는 화면으로 만든다.
>
> 근거 문서: `EX_Insight_Mining_Pipeline_설계서.md`, `docs/INTEGRATION_PLAN.md`,
> 라이브 스키마(`bp_reports` 55행/16컬럼), 적재 계약(`src/persistence/insight_exporter.py`).

---

## 0. 한 줄 정의

> "위험 신호를 세는 대시보드"가 아니라, **직원의 언어에 굳어 있는 경험을 의미·구조·인과로 풀어
> 보여주고, 사람이 검토해 처방으로 잇는 의사결정 도구."**

현재 산출물(`EX_..._Report.html`)은 **발표용 mock**이다. 제품은 라이브 데이터에 연결되고,
LLM 미수행 단계는 가짜값 없이 '미수행'으로 정직하게 표기한다(파이프라인 철학과 동일).

---

## 1. 사용자 & 핵심 과업 (Jobs-to-be-done)

| 페르소나 | 핵심 질문 | 프론트가 답하는 방식 |
|---|---|---|
| **People/EX 리더** | "지금 조직에서 무슨 일이 일어나고 있나? 어디가 급한가?" | 개요 대시보드(tier 분포·risk·클러스터·신규성 급증) |
| **BP (현장 파트너)** | "내 담당 조직(org/func)의 신호는?" | 조직/직능 드릴다운 + 신호 탐색기 |
| **분석가 / 검토자** | "이 클러스터·인과가 맞나? 적재해도 되나?" | 검토 게이트(evidence/rationale 확인 → 승인/반려) |
| **경영진** | "구조적 병리는? 무엇이 작동하나?" | 인과 그래프 + Positive Deviance 처방 카드 |

> 설계서 §0.4·§7이 명시: **n=55 소표본 → 클러스터는 '가설'. 사람 검토 게이트가 필수.**
> 따라서 프론트의 1급 시민은 "자동 결론"이 아니라 **"검토 가능한 근거"** 다.

---

## 2. 정보구조 (IA) — 화면 목록

```
EX Insight
├─ ① Overview (홈 대시보드)
│     tier/risk 분포 · 클러스터 요약 · 신규성 Top · 최근 run 상태
├─ ② Signal Explorer (신호 탐색기)
│     필터(org/func/risk/tier/cluster/날짜) · 테이블+상세 패널
│     상세: summary/opinions/details · framework_meta 레이더 · novelty · 인과
├─ ③ Cluster View (귀납 클러스터)
│     클러스터별 크기·대표신호·프레임워크 프로파일(③ 교차 매핑) · 3-레이어 귀속
├─ ④ Framework Lens (연역 평정)
│     SDT/LMX/POS/JD-R 차원별 조직/직능 히트맵 · 분포
├─ ⑤ Weak Signals (약신호)
│     novelty_score 순위 · 시간축 증가 추세 · "임계 돌파 직전의 떨림" 경보
├─ ⑥ Causal Map (인과 지도)
│     인과 사슬 그래프(개념 노드 → 간선) · 조직 간 반복 구조(시스템 병리)
├─ ⑦ Positive Deviance (처방)
│     건강군 vs 위험군 언어 대조 · pd_marker 이식 가설 카드
├─ ⑧ Review Queue (검토 게이트)
│     run별 산출 → evidence/rationale 검토 → 승인/반려(적재 트리거)
└─ ⑨ Runs & Admin
      배치 실행 이력(run_id) · 소스(supabase/csv) · 백엔드(LLM on/off) · 재실행
```

**MVP 우선순위**: ① ② ③ ⑤ (LLM 키 없이도 동작하는 영역) → 이후 ④ ⑥ ⑦ ⑧(LLM 의존).

---

## 3. 화면별 상세 (와이어 수준)

### ① Overview
- 상단 KPI 카드: 총 신호 수, risk_level 분포(도넛), tier(watch/alert/critical) 분포, 최신 run_id/시각.
- "주목 신호" 위젯: novelty_score 상위 5 + risk=high 교집합.
- "오프라인 모드" 배지: `backends.llm_available=false`면 ④⑥⑦이 '미수행'임을 명시.

### ② Signal Explorer (핵심 화면)
- 좌: 필터(org, func, target, risk_level, tier, cluster_ref, 기간) + 검색(summary/opinions full-text).
- 중: 가상 스크롤 테이블(id, subject, org/func, risk, tier, novelty, cluster).
- 우(상세 패널): 화자 분리 표시(**summary=현장 진술 / opinions=BP 해석**), `details` 타임라인,
  `framework_meta` 레이더, `novelty_score` 게이지, 이 신호의 인과 간선.
- evidence/rationale를 항상 함께 노출 → 신뢰·감사 가능성.

### ③ Cluster View
- 클러스터 카드 그리드: 크기, 대표(centroid) 신호, 평균 프레임워크 프로파일 막대.
- 3-레이어(Energy&Survival / Direction&Meaning / Relationship&Trust) 귀속 태그.
- 노이즈(-1)는 "약신호 후보"로 별도 표기(⑤로 링크).

### ④ Framework Lens
- org×dimension 히트맵(SDT autonomy/competence/relatedness, JD-R demand/resource/burnout 등).
- 셀 클릭 → 해당 조직·차원의 근거 신호 목록.

### ⑤ Weak Signals
- novelty_score 내림차순 리스트 + 분포 히스토그램 + 임계선.
- (데이터 누적 시) 동일 org/person 신규성 반복 추세선 → 증폭 경보.

### ⑥ Causal Map
- `react-flow` 기반 방향 그래프: 개념 노드("인력 공백"→"소진"→"이탈"), 간선 weight.
- 여러 조직에서 반복되는 동일 구조 하이라이트 → 'system pathology' 라벨.

### ⑦ Positive Deviance
- 좌/우 대조 패널(건강군 언어 vs 위험군 언어) + 변별 어휘.
- pd_marker → "이식 가설" 카드(다른 조직 적용 제안).

### ⑧ Review Queue
- run 산출물을 카드 스택으로: 근거 보고 승인/반려.
- 승인 시 bp_signal 적재 계약(`ex_payload`) 트리거(주기 배치 모델과 정합).

---

## 4. 데이터 연동 (스키마 ↔ UI 매핑)

| UI 영역 | 소스 | 필드 |
|---|---|---|
| 신호 테이블/상세 | `bp_reports` | id, author, date, org, func, target, subject, tags, summary, opinions, details, source_desc, risk_level, status, created_at |
| 프레임워크 레이더 | `bp_reports.framework_meta`(jsonb, 보강) | sdt/lmx/pos/jdr |
| 신규성 | `bp_reports.novelty_score`(real, 보강) | novelty_score |
| 클러스터 | `bp_reports.cluster_ref` + `ex_insights(kind='cluster_assignment')` | cluster_ref |
| 인과 지도 | `ex_insights(kind='causal_pattern')` | payload.chain/edges |
| Positive Deviance | `ex_insights(kind='pd_marker')` | payload |
| run 이력 | `ex_insights.run_id` / 배치 산출 `out/ex_payload_*.json` | run_id, backends |

> 보강 컬럼(`framework_meta`/`novelty_score`/`cluster_ref`)·`ex_insights`는
> `docs/INTEGRATION_PLAN.md` §3 매핑대로 bp_signal 측 스키마에 적재된다. 프론트는 그 적재 결과를 읽는다.

---

## 5. 기술 스택 — 추천 & 대안

### 추천 (제품용): **Next.js(App Router) + TypeScript + Tailwind + shadcn/ui**
- 데이터: **Supabase JS 클라이언트 + 읽기 전용 RLS/뷰**(anon 키). 차트: Recharts(레이더·분포),
  react-flow(인과 그래프), TanStack Table+Virtual(대용량 신호 테이블).
- 배치 트리거/관리: 얇은 **FastAPI**(또는 Supabase Edge Function)가 `run_batch.py`를 호출.
- 배포: Vercel(프론트) + 컨테이너(FastAPI 배치 러너). 인증: Supabase Auth(사내 SSO 연계).
- 장점: 제품 완성도·인증·모바일 대응·확장성. 단점: JS 스택이 Python 파이프라인과 분리.

### 빠른 MVP 대안: **Streamlit (Python 단일 스택)**
- `src/` 파이프라인·`data_source.load_signals()`를 **그대로 재사용**, 1~2일 내 ①②③⑤ 가동.
- 장점: 최단 시간, 동일 언어, 배치 실행 버튼까지 한 화면. 단점: 디자인·인증·다중 사용자 한계 → 외부 제품엔 부적합.

> **권장 경로**: Streamlit로 **MVP를 즉시** 띄워 내부 검증 → 가치 확인 후 Next.js 제품으로 이관.
> (파이프라인 계약이 JSON이라 백엔드 재사용이 쉬워 이관 비용이 낮다.)

---

## 6. 아키텍처 (데이터 흐름)

```
[Supabase bp_reports] ──(read)──┐
        │                       ▼
   run_batch.py ──► ex_payload.json ──► bp_signal load_insights ──► bp_reports(보강)+ex_insights
        ▲                                                                  │
        │ (배치 트리거 API)                                                  │(read-only)
   ┌────┴───────────────┐                                          ┌───────▼────────┐
   │  FastAPI 러너        │                                          │  Frontend(웹)   │
   │  /runs, /trigger    │◄────────────────────────────────────────│  대시보드/탐색  │
   └─────────────────────┘            (run 이력·상태)                └────────────────┘
```

- 읽기 경로: 프론트 → (RLS read-only) → Supabase. 쓰기/배치는 백엔드 API만.
- 실시간성: 배치 모델(주기). 프론트는 최신 run 기준 스냅샷 + run 선택 토글.

---

## 7. 권한 & 보안 (필수)

- ⚠️ **`SUPABASE_SERVICE_KEY`(service_role)는 프론트에 절대 노출 금지.** 풀권한·RLS 우회 키.
  - 프론트는 **anon 키 + 읽기 전용 RLS 정책**(또는 안전한 read view)만 사용.
  - 배치/쓰기는 서버사이드(FastAPI/Edge)에서만 service_role 사용.
- 인증: 사내 SSO(Supabase Auth). 신호 본문은 민감 → 역할 기반 접근(BP는 담당 org만).
- 감사: 검토 승인/반려를 `status_transitions`/로그에 기록(설계서 감사 가능성 원칙).
- (별건) 기존 커밋 히스토리의 service_role 키 노출 → **키 회전 권장**(이전 보고 반복).

---

## 8. 단계별 로드맵

| 단계 | 범위 | 산출 | LLM 의존 |
|---|---|---|---|
| **M0 MVP (Streamlit)** | ① 개요 · ② 탐색기 · ③ 클러스터 · ⑤ 약신호 | 내부 검증용 라이브 대시보드 | ✗ (오프라인 동작) |
| **M1 제품 골격 (Next.js)** | 인증 · IA · ①②③⑤ 이관 · read-only RLS | 사내 배포 가능 웹 | ✗ |
| **M2 해석 레이어** | ④ Framework Lens · ⑥ Causal Map | LLM 키 연결 후 평정/인과 시각화 | ✓ |
| **M3 의사결정 레이어** | ⑦ PD 처방 · ⑧ 검토 게이트 · 적재 트리거 | review→적재 루프 완성 | ✓ |
| **M4 시간축** | 신규성 추세·토픽 드리프트(데이터 수백 건 시) | scale-gated 기능 | ✓ |

---

## 9. 열린 결정사항 (기획 확정 전 합의 필요)

1. **대상**: 사내 내부 도구 vs 외부 제품(SaaS) — 스택/인증/디자인 깊이를 가른다.
2. **MVP 경로**: Streamlit 선(先)검증 후 Next.js 이관 vs 처음부터 Next.js.
3. **배치 트리거 위치**: 프론트에서 실행 버튼 제공 vs 백엔드 스케줄 전용(프론트는 읽기만).
4. **검토 게이트 권한 모델**: 누가 승인/반려? (분석가 단독 vs 2인 검토).
5. **bp_signal 적재 결합 시점**: 프론트가 bp_signal 적재 결과를 읽을지, bpr_analytics 산출 JSON을 직접 읽을지.
```
