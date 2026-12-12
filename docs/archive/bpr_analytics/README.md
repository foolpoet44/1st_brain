# EX Insight Mining Pipeline

BP 신호의 자연어 데이터(summary·opinions)에서 의미·구조·인과를 도출하는 텍스트 인사이트 발굴 엔진. 설계 철학과 단계별 상세는 [`EX_Insight_Mining_Pipeline_설계서.md`](EX_Insight_Mining_Pipeline_설계서.md) 참고.

## 현재 구현 상태

| 단계 | 내용 | 상태 |
|---|---|---|
| 전처리 | 정제·화자 분리·노이즈 제거 | ✅ 동작 |
| ① 귀납 클러스터링 | 임베딩 → 차원축소 → HDBSCAN | ✅ 동작 (API 키 없으면 오프라인 폴백) |
| ⑤ 약신호 신규성 | leave-one-out 코사인 거리 | ✅ 동작 (LLM 불필요) |
| ② 프레임워크 평정 | SDT/LMX/POS/JD-R LLM 평정 | 🔑 `ANTHROPIC_API_KEY` 필요 |
| ③ 교차 매핑 | 클러스터 × 프레임워크 집계 | 🔑 평정 결과에 의존 |
| ④ 인과 사슬 추출 | LLM 인과 관계 추출 | 🔑 `ANTHROPIC_API_KEY` 필요 |
| ⑥ Positive Deviance | risk_level 군 대조 | 🔑 `ANTHROPIC_API_KEY` 필요 |

> **API 키 없이도** 전처리 → 클러스터링 → 신규성 탐지는 실제 데이터로 끝까지 동작한다(오프라인 TF-IDF 임베딩 + scikit-learn HDBSCAN 폴백). LLM이 필요한 단계는 키가 없으면 **건너뛰고 리포트에 '미수행'으로 표기**한다 — 가짜 수치를 만들지 않는다.
>
> 키가 없어도 LLM 단계(②④⑥·①보강)를 **Claude Code 운영자가 수동으로** 채울 수 있다(`manual` 모드).
> 절차: [`docs/MANUAL_LLM_OPERATION.md`](docs/MANUAL_LLM_OPERATION.md). 요약:
> `python scripts/export_llm_tasks.py` → 답안(`out/llm_answers_*.json`) 작성 → `python run_batch.py` 재실행.

## 실행 방법

```bash
# 1. 의존성 설치
pip install -r requirements.txt

# 2. (선택) API 키 설정 — 없으면 오프라인 모드로 동작
cp .env.example .env   # OPENAI_API_KEY / ANTHROPIC_API_KEY 입력

# 3. 실제 데이터(bp_reports_rows_260615.csv)로 리포트 생성
python run_analysis.py
#   → EX_Insight_Mining_Report_260615.md 가 실행 시점 계산값으로 갱신됨

# 4. 원문 읽기 + bp_signal 적재 (통합 Phase 2)
export SUPABASE_URL=... SUPABASE_SERVICE_KEY=...   # 원문 소스 겸 적재 대상
export BP_SIGNAL_PATH=/path/to/bp_signal            # bp_signal 체크아웃(PR #1 커밋 포함)
pip install supabase

python run_batch.py                           # 원문 auto + 결선돼 있으면 적재
python run_batch.py --source supabase --load  # 라이브 원문(bp_reports) · 적재 필수
python run_batch.py --source csv --no-load    # 오프라인 · 페이로드만
#   → out/ex_payload_<run_id>.json 은 적재 성공 여부와 무관하게 항상 남는다

# 5. (선택) 소규모 예시로 파이프라인 스모크 실행
python main.py

# 6. 테스트
pytest tests/
```

## 원문 데이터 소스 (Supabase / CSV)
원문 신호는 Supabase의 `bp_reports` 테이블에 아카이빙된다. `src/ingestion/data_source.py`가
이를 읽어 파이프라인에 주입하며, 자격증명이 없으면 로컬 CSV로 폴백한다(오프라인 유지).

```bash
# .env 또는 환경변수
SUPABASE_URL=https://<ref>.supabase.co
SUPABASE_SERVICE_KEY=<service_role 키>   # 풀권한 — 외부 노출 금지
SUPABASE_BP_TABLE=bp_reports             # 선택, 기본값

python run_batch.py --source supabase    # 라이브 원문으로 실행
```
> 원격 실행 환경에서는 Supabase 호스트(`<ref>.supabase.co`)를 **네트워크 egress 허용 목록**에
> 추가해야 접속된다(환경 설정 → Network access → Custom).

## bp_signal 통합 (Phase 2)
상위 플랫폼 `bp_signal`과의 결합은 [`docs/INTEGRATION_PLAN.md`](docs/INTEGRATION_PLAN.md) 참조.
호출 모델은 **주기 배치**(스트리밍 아님)다.

bpr_analytics는 Supabase에 **직접 쓰지 않는다**. 적재 계약과 실제 DB 접근은 bp_signal이
단독으로 소유한다(SSOT: `bp_signal/docs/EX_PIPELINE_CONTRACT.md`).

```
InsightPipeline  →  insight_exporter.build_payload()  →  signal_loader.push_payload()
                    {run_id, insights[], enrichments[]}   ↓
                                        bp_signal scripts/load_insights.py :: load()
                                                          ↓
                                        ex_insights (upsert) · bp_reports (부분 update)
```

### 참조 방식 — 경로 기반 런타임 임포트
두 저장소는 물리적으로 분리된 채 유지한다. bp_signal은 설치 가능한 패키지가 아니라 평면
`scripts/` 디렉터리라 의존성 선언으로 끌어올 수 없고, 코드 복제는 계약 SSOT를 두 곳으로
갈라놓는다. 대신 `BP_SIGNAL_PATH`가 가리키는 체크아웃에서 `scripts/load_insights.py`를
importlib으로 로드해 `load()`를 호출한다 — **bp_signal 쪽 변경은 0줄**이다.

미설정·`supabase` 미설치는 오류가 아니라 **기능 부재**(`LoaderUnavailable`)로 다룬다.
기본 모드(`auto`)에서는 페이로드 export만 하고 정상 종료하며, `--load`를 주면 실패로 끝난다.
반면 적재 자체가 실패하면(자격증명 부재·DB 오류) 그건 진짜 실패이므로 예외가 그대로 올라간다.

### run_id 생성 규칙
`insight_exporter.make_run_id()` → `ex-<UTC ISO8601 분 단위>` (예: `ex-2026-06-15T03:00Z`).
`--run-id`로 명시 지정할 수 있다.

> ⚠️ 분 단위이므로 **같은 분에 서로 다른 배치를 두 번 돌리면 같은 run_id로 합쳐진다**.
> 주기 배치(시간/일 단위)에서는 문제되지 않지만, 수동 재실행이 겹칠 여지가 있으면
> `--run-id`로 구분하라.

### 실패 시 재시도 정책
`ex_insights`는 `UNIQUE(run_id, kind, scope)` upsert, `bp_reports`는 PK 기준 부분 update이므로
**동일 `run_id` 재전송은 멱등하다**. 따라서 부분 실패한 배치의 복구는 **통째로 재전송**이다:

```bash
python run_batch.py --run-id <run_id> --load                       # 배치 재실행
cat out/ex_payload_<run_id>.json | python scripts/load_insights.py -   # (bp_signal 쪽에서)
```

`enrichments`는 **명시된 키만** 갱신하므로 부분 배치가 기존 값을 `NULL`로 덮어쓰지 않는다.

## 산출물
- `EX_Insight_Mining_Report_260615.md` — `run_analysis.py`가 **실제 데이터로 자동 생성**하는 리포트(하드코딩 아님).
- `EX_Insight_Mining_Report_260615.html` — 발표용 시각화 대시보드. ⚠️ 내부 수치/인용은 **예시(mock) 데이터**이며 파이프라인 실시간 출력이 아니다.

## 알려진 한계
- 표본(52건)이 소규모라 클러스터는 '확정'이 아닌 '가설'이다(설계서 §0.4, §7).
- 오프라인 임베딩은 의미 정밀도가 OpenAI 임베딩보다 낮다.
- LLM 평정의 inter-rater reliability(평정 신뢰도) 검증은 미구현이다.
- 실제 Supabase 인스턴스 대상 end-to-end 적재는 미검증이다(자격증명 부재). 결선 로직은
  가짜 supabase 모듈 + 실제 `load_insights.py`로 검증했다(`tests/test_signal_loader.py`).
- `signal_edges` 연동(신호↔신호 인과)은 아직 계획 단계다 — 현재 인과는 `ex_insights`로만 적재된다.
