# 인계 문서 — bp_signal 세션 킥오프 (통합 1단계)

> bpr_analytics(EX 분석 엔진)와 bp_signal(상위 플랫폼)의 점진적 결합 **첫 마일스톤**을
> bp_signal 측에서 구현하기 위한 인계 브리프. 전체 설계는 [`INTEGRATION_PLAN.md`](./INTEGRATION_PLAN.md) 참조.

## 0. 세션 시작 방법

1. claude.ai/code → **New session**
2. 리포지토리에서 **`foolpoet44/bp_signal`** 선택
3. (선택) Auto-fix/PR 웹훅까지 원하면 bp_signal에 Claude GitHub App 설치 — 구현·push 자체엔 불필요

## 1. 새 세션에 붙여넣을 첫 작업 프롬프트

```text
첫 마일스톤: bpr_analytics(EX 분석 엔진)와의 통합 1단계를 구현한다.
통합 계약은 자매 리포 bpr_analytics PR #1의 docs/INTEGRATION_PLAN.md 에 있다
(읽기: https://raw.githubusercontent.com/foolpoet44/bpr_analytics/claude/epic-carson-j9nshz/docs/INTEGRATION_PLAN.md).
개발 브랜치를 새로 만들고, 아래를 구현 후 draft PR 생성.

[작업 1] migrations/005_ex_insights.sql 작성
- bp_reports에 framework_meta(jsonb), novelty_score(real), cluster_ref(text, FK→ex_clusters(code)) 추가
- ex_insights 테이블 신설 (id, kind, scope, payload jsonb, confidence, run_id, created_at)
- 기존 컨벤션 준수: 대문자 SQL, IF NOT EXISTS, FK는 DO $$ ... duplicate_object 가드
- reversible 하도록 별도 down 주석 또는 005_down.sql 포함

[작업 2] scripts/load_insights.py — 적재 어댑터 (스텁 금지, 실동작)
- ex_insights/컬럼에 run_id 기준 멱등 upsert (supabase-py)
- migrate_49.py처럼 주석 처리하지 말고 실제 supabase create_client 사용,
  키는 환경변수 SUPABASE_URL/SUPABASE_SERVICE_KEY 에서

[작업 3] docs/EX_PIPELINE_CONTRACT.md 작성
- 입력: bp_reports + embedding(pgvector 1536d)
- 출력 매핑표: framework_meta→컬럼, novelty_score→컬럼,
  cluster_ref→ex_clusters(code), causal→ex_insights(kind='causal_pattern') 및
  signal_edges(relation='causal'), pd_marker→ex_insights(kind='pd_marker')
- 멱등키 run_id, 호출 시점=주기 배치(스트리밍 inline 아님)

[작업 4] agents/triage_agent.md 개정
- 신호 triage 시 framework_meta·novelty_score·cluster_ref 조회해 근거로 사용
- tier 규칙 정량화 예: jdr.burnout_risk>0.8 AND novelty_score>0.4 → critical
- 배치 미완 신호는 기존 LLM-only 폴백 유지

수락 기준: 005가 기존 001~004 위에서 깨끗이 적용되고, load_insights.py가
샘플 payload를 ex_insights에 멱등 적재(2회 실행해도 중복 없음)하는 것을 보여줄 것.
```

## 2. 참조용 migration 005 초안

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

## 3. 이 세션(bpr_analytics)과의 연계

- bp_signal 세션이 위를 끝내면 **bpr_analytics 세션으로 돌아와** Phase 2를 진행:
  `src/persistence/supabase_writer.py`가 위 스키마/`load_insights`를 호출하도록 결선.
- 양쪽 PR을 교차 링크해 추적.
- PR #1 머지 후에는 위 raw URL의 브랜치명을 `claude/epic-carson-j9nshz` → `main`으로 변경.

## 4. 주의 — 통합의 진짜 병목

bp_signal의 supabase 적재가 현재 전부 주석 처리된 스텁이다(`migrate_49.py` 등).
**[작업 2]의 실제 적재 구현**이 통합 전체의 임계 경로다. 여기에 가장 공들일 것.
