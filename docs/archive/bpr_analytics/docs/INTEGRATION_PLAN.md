# bp_signal × bpr_analytics 점진적 결합 계획

> 본 문서는 두 리포의 코드 레벨 분석(bp_signal 읽기 전용 클론 포함)을 바탕으로 작성된
> 통합 설계 계약 초안이다. `git merge`가 아니라 **계약 우선 · 단계별 결선**을 원칙으로 한다.

## 0. 두 리포의 관계

- **bp_signal** = 상위 플랫폼 본체. 신호 생애주기 상태기계(`received→verifying→triaged→acting→closed`),
  5개 Claude Code 서브에이전트(ingest/verifier/**triage**/graph/digest, `.md` 프롬프트),
  SQL 마이그레이션(`001~004`), pgvector 임베딩 컬럼, `status_transitions` 감사 로그, observability 대시보드.
- **bpr_analytics** = 그 Triage 모듈로 설계된 분석 엔진. 임베딩 → 클러스터링 → 정량 평정(SDT/JD-R/LMX/POS)
  → 인과 추출 → 신규성 → Positive Deviance.

bpr_analytics 설계서가 명시하듯 *"bp_signal Triage 에이전트(§4.3)가 호출하는 분석 엔진"* —
두 리포는 한 시스템의 본체와 하위 부품이다.

## 1. 코드 레벨 분석으로 확정된 사실

| 항목 | 확정 결과 |
|---|---|
| 데이터 정합 | bp_signal 49건이 bpr_analytics 52건에 **id 기준 완전 포함**(49 ⊂ 52). 누락 0, bpr_analytics에만 3건 추가. → **정본은 52건 superset** |
| signal_edges | 이미 `relation IN ('about','belongs_to','tagged','related_to','causal')` 지원. 신호→클러스터는 `'tagged'`, 인과는 `'causal'`. 신규 테이블 불필요 |
| 누락 스키마 | `bp_reports`에 `framework_meta`·`novelty_score`·`cluster_ref` **없음**. `ex_clusters`(8-vocab)·`status_transitions`·`embedding vector(1536)`·`is_test`는 존재 |
| triage 결선 | `triage_agent.md`는 순수 LLM 8-vocab 코딩. bpr_analytics 파이프라인 미참조 |
| bp_signal Python | `migrate_49.py`·`analyze_csv.py` 모두 스텁/통계 수준(supabase 적재 전부 주석) |

## 2. 핵심 판단 — 클러스터링은 현 규모에서 가치가 낮다

`ex_clusters`는 **고정 8-vocab**(LLM이 신호를 그중 하나로 코딩), bpr_analytics의 HDBSCAN은
**데이터 주도 비정형 군집**이다. n=52에서 HDBSCAN은 통계적으로 불안정한 반면, per-signal
8-vocab LLM 코딩은 안정적이다.

→ **현 규모에서 bpr_analytics의 즉시 가치는 클러스터링(①)이 아니라 정량 평정(②)·신규성(⑤)·
인과(④)·PD(⑥)다.** 클러스터링은 데이터가 수백 건으로 차면 켜는 **scale-gated 기능**으로 강등한다.

## 3. 산출물 → bp_signal 스키마 매핑

| bpr_analytics 산출 | 적재 위치 (bp_signal) | 신규 필요 |
|---|---|---|
| ② framework_meta (SDT/JD-R/LMX/POS) | `bp_reports.framework_meta jsonb` | 🆕 컬럼 |
| ⑤ novelty_score | `bp_reports.novelty_score real` | 🆕 컬럼 |
| ① 클러스터 → 8-vocab 코드 | `bp_reports.cluster_ref` FK→`ex_clusters(code)` + `signal_edges(relation='tagged')` | 🆕 컬럼(적재는 기존 그래프 재사용) |
| ④ 인과(신호-개념) | `ex_insights(kind='causal_pattern', payload jsonb)` | 🆕 테이블 |
| ④ 인과(신호-신호) | `signal_edges(relation='causal')` | ✅ 기존 |
| ⑥ PD 마커 | `ex_insights(kind='pd_marker')` | 🆕 테이블 |
| evidence·rationale | `status_transitions.reason` + JSONL | ✅ 기존 |
| tier 근거 | `bp_reports.tier` (action_tier enum) | ✅ 기존 |

> 인과 노드("인력공백"→"소진")는 uuid가 아니라 개념 문자열이므로 `signal_edges`(uuid 강제) 대신
> `ex_insights` jsonb에 적재한다. 신호↔신호 인과만 `signal_edges`를 사용한다.

## 4. 단계별 계획

### Phase 0 — 정렬 (코드 0줄, 합의가 산출물)
- 정본 = **52건 superset**으로 확정, bp_signal DB에 적재(bpr_analytics의 +3건 머지). bp_signal CSV(49)는 갱신/폐기.
- `is_test` 규약 통일: bp_signal `migrate_49.cleanup_dummies` ↔ bpr_analytics `TextProcessor` 노이즈 필터를 단일 규칙으로.
- 계약서 `docs/EX_PIPELINE_CONTRACT.md`: 입력=pgvector+bp_reports, 출력=§3 매핑표, 멱등키=`run_id`.

**Exit:** 정본 데이터 1개 + 계약서 확정.

### Phase 1 — 마이그레이션 005 (bp_signal, 기존 컨벤션 일치)
```sql
-- migrations/005_ex_insights.sql
ALTER TABLE bp_reports
  ADD COLUMN IF NOT EXISTS framework_meta jsonb,
  ADD COLUMN IF NOT EXISTS novelty_score  real,
  ADD COLUMN IF NOT EXISTS cluster_ref    text;

DO $$ BEGIN
  ALTER TABLE bp_reports ADD CONSTRAINT fk_bp_reports_cluster
    FOREIGN KEY (cluster_ref) REFERENCES ex_clusters(code);
EXCEPTION WHEN duplicate_object THEN null; END $$;

CREATE TABLE IF NOT EXISTS ex_insights (
  id uuid primary key default gen_random_uuid(),
  kind text not null,        -- 'pd_marker' | 'causal_pattern' | 'novelty'
  scope text,                -- org_id | 'cross-org'
  payload jsonb not null,
  confidence real,
  run_id uuid not null,      -- 배치 멱등 재적재
  created_at timestamptz default now()
);
CREATE INDEX IF NOT EXISTS idx_ex_insights_kind ON ex_insights (kind, run_id);
```

**Exit:** 빈 ex_insights/컬럼이 마이그레이션으로 존재(reversible 작성).

### Phase 2 — bpr_analytics 배치 리팩터 (우선순위 재조정)
1. **②⑤④⑥ 어댑터 먼저**(즉시 가치): `src/persistence/supabase_writer.py` — framework_meta/novelty를
   `bp_reports` UPDATE, causal/PD를 `ex_insights` insert(멱등 `run_id`).
2. **임베딩은 pgvector 읽기**로 전환. 오프라인 TF-IDF는 test-only로 격리.
3. **8-vocab 코딩**: 현 규모에선 HDBSCAN 대신 LLM이 신호를 8-vocab 중 하나로 코딩 → `cluster_ref`.
   (HDBSCAN은 `ENABLE_CLUSTERING` 플래그 뒤로, scale-gated)
4. 진입점 `run_batch.py` 신설, `src/agents/triage_agent.py` → `src/pipeline/insight_pipeline.py`로 개명(이름 충돌 해소).

**Exit:** `python run_batch.py`가 pgvector를 읽어 ex_insights/컬럼에 실제 적재.

> **진행 상황 (2026-08)** — 1·4는 완료(`run_batch.py`, `src/pipeline/insight_pipeline.py`).
> bp_signal 적재는 `src/persistence/signal_loader.py`가 `BP_SIGNAL_PATH` 경로 기반
> 런타임 임포트로 bp_signal `load()`를 직접 호출하도록 결선됐다(README §bp_signal 통합 참조).
> 다만 **2(pgvector 읽기 전환)는 미완**이며 임베딩은 여전히 CSV + 오프라인 TF-IDF다.
> 3(8-vocab LLM 코딩 → `cluster_ref`)도 미완이라 현재 `cluster_ref`는 비어 있고,
> 오프라인에서 실제 적재되는 것은 `novelty`뿐이다.

### Phase 3 — triage_agent.md 결선 (bp_signal)
- 프롬프트에 "해당 신호의 `framework_meta`·`novelty_score`·`cluster_ref`를 조회해 판단 근거로 사용" 추가.
- tier 규칙 정량화 예: `jdr.burnout_risk > 0.8 AND novelty_score > 0.4 → critical`.
- 배치 미완 신호는 기존 LLM-only 폴백(graceful).

**Exit:** triage 전이 시 배치 산출물이 실제 판단에 반영.

### Phase 4 — 감사·관측 통합
- 배치가 신호별 evidence/rationale/run_id를 bp_signal JSONL 포맷으로 기록.
- `observability/dashboard.html`에 "insight batch" 레인 추가.
- inter-rater reliability(평정 신뢰도) 측정 훅 자리 확보.

### Phase 5 — scale-gated
- 수백 건 시 HDBSCAN 활성화 → 데이터 주도 군집을 8-vocab에 매핑/검증(통제어휘 진화). BERTopic 합류.
- 수천 건 시 시계열 담론 진화, 조직 간 인과 비교(Graph 에이전트 연동).

## 5. 리스크 & 의존성

| 단계 | 선행 | 핵심 리스크 | 완화 |
|---|---|---|---|
| 0 | — | 데이터 정본 합의 지연 | 비-코드라 빠름. 먼저 처리 |
| 1 | 0 | 스키마 롤백 비용 | reversible 마이그레이션 |
| 2 | 1 | 임베딩 의존 전환 회귀 | 오프라인 폴백 test-only 유지 |
| 3 | 2 | 배치 지연 신호 triage 공백 | LLM-only 폴백 가드 |

**임계 경로:** bp_signal 쪽 **supabase 적재 구현**(현재 전부 주석)이 통합의 진짜 병목.
bpr_analytics는 이미 오프라인 실행 가능 상태.

## 6. 결론

- 시너지는 실재하고 상보적이나 **"클러스터링 통합"은 현 가치의 핵심이 아니다.**
  즉시 ROI는 framework_meta·novelty·causal·PD를 bp_signal 그래프에 적재하는 것 —
  신규 테이블 1개(`ex_insights`) + 컬럼 3개 + 어댑터 1개로 소규모 달성 가능.
- **첫 마일스톤: Phase 0 → 1 → Phase 2의 ②⑤④⑥ 어댑터까지.**
  ①클러스터링·③교차매핑은 데이터가 찰 때까지 보류.
