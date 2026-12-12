# EX 파이프라인 적재 계약 (EX Pipeline Contract)

`bpr_analytics`(EX 분석 엔진) → `bp_signal`(상위 플랫폼) 통합 1단계의 데이터 계약을 정의한다.
이 문서는 `scripts/load_insights.py` 어댑터와 `migrations/005_ex_insights.sql` 스키마가
서로 어긋나지 않도록 하는 단일 진실 공급원(SSOT)이다.

## 1. 호출 모델 — 배치(Batch), 스트리밍 아님

EX 엔진은 **주기적 배치 처리** 시점에 본 어댑터를 호출한다. 신호 1건마다 실시간으로
호출되는 스트리밍 경로가 아니다.

- 하나의 배치 실행은 단일 `run_id`로 식별된다 (예: `ex-2026-06-15T03:00Z`).
- 어댑터는 멱등하다: 동일 `run_id` 페이로드를 재전송해도 결과 상태는 동일하다.
- 호출 주체는 추후 `bpr_analytics` 영속 계층에서 본 `load()` 함수를 호출하도록 배선된다.

## 2. 입력 스키마 (EX 엔진 → 어댑터)

`load(payload)`의 최상위 페이로드:

```json
{
  "run_id": "ex-2026-06-15T03:00Z",
  "insights":    [ /* §2.1 */ ],
  "enrichments": [ /* §2.2 */ ]
}
```

`run_id`는 필수. `insights`/`enrichments`는 각각 선택(없으면 빈 배열).

### 2.1 insight (→ `ex_insights` 테이블)

```json
{
  "kind":       "cluster_assignment",
  "scope":      "report:9d1c...-uuid",
  "payload":    { "cluster_ref": "energy_survival_02", "rationale": "..." },
  "confidence": 0.82
}
```

| 필드 | 타입 | 필수 | 설명 |
|------|------|------|------|
| `kind` | text | ✅ | 인사이트 종류. `cluster_assignment` \| `novelty` \| `framework_meta` \| `amplification` 등 |
| `scope` | text | ✅ | 적용 범위. `report:<uuid>` \| `person:<uuid>` \| `org:<uuid>` \| `cluster:<code>` \| `global` |
| `payload` | jsonb | ✅ | kind별 본문 |
| `confidence` | real | ⬜ | 엔진 신뢰도 0.0~1.0 |

`run_id`는 인자로 주입되므로 개별 insight에 포함하지 않는다.

### 2.2 enrichment (→ `bp_reports` 보강 컬럼)

```json
{
  "report_id":      "9d1c...-uuid",
  "framework_meta": { "JD-R": 0.7, "SDT": 0.3 },
  "novelty_score":  0.88,
  "cluster_ref":    "energy_survival_02"
}
```

| 필드 | 타입 | 필수 | 설명 |
|------|------|------|------|
| `report_id` | uuid | ✅ | 대상 `bp_reports.id` |
| `framework_meta` | jsonb | ⬜ | 심리 프레임워크 코딩 메타 |
| `novelty_score` | real | ⬜ | Weak Signal 신규성 점수 0.0~1.0 |
| `cluster_ref` | text | ⬜ | EX 8-클러스터 코드 (`ex_clusters.code`) |

> 부분 갱신 규칙: 키가 **명시된** 필드만 갱신된다. 부분 배치에서 누락된 필드를
> `NULL`로 덮어쓰지 않기 위함이다.

## 3. 출력 매핑 (어댑터 → bp_signal 스키마)

| 입력 | 대상 테이블 | 대상 컬럼 | 변환 |
|------|------------|----------|------|
| `insights[].kind` | `ex_insights` | `kind` | 그대로 |
| `insights[].scope` | `ex_insights` | `scope` | 그대로 |
| `insights[].payload` | `ex_insights` | `payload` | jsonb |
| `insights[].confidence` | `ex_insights` | `confidence` | 0.0~1.0 가드 |
| `run_id` | `ex_insights` | `run_id` | 일괄 부여 |
| (자동) | `ex_insights` | `updated_at` | upsert 시각 |
| `enrichments[].framework_meta` | `bp_reports` | `framework_meta` | jsonb |
| `enrichments[].novelty_score` | `bp_reports` | `novelty_score` | 0.0~1.0 가드 |
| `enrichments[].cluster_ref` | `bp_reports` | `cluster_ref` | FK → `ex_clusters.code` |

## 4. 멱등 키 구조 (Idempotent Key)

| 적재 대상 | 멱등 키 | 충돌 동작 |
|-----------|---------|-----------|
| `ex_insights` | `UNIQUE (run_id, kind, scope)` | `on_conflict` upsert → 갱신 |
| `bp_reports` | `id` (PK) 기준 `update` | 자연 멱등 |

동일 배치 내에서 같은 `(kind, scope)`는 1행으로 수렴한다. 예를 들어 `run_id` 한 번에
대해 `report:X`의 `cluster_assignment`는 단 하나만 존재한다. 배치를 재실행하면 같은
행이 갱신될 뿐 중복이 쌓이지 않는다.

## 5. 출력

`load()`는 다음을 반환한다:

```json
{ "run_id": "ex-...", "insights_upserted": 12, "reports_enriched": 8 }
```

## 6. 환경 변수

| 변수 | 설명 |
|------|------|
| `SUPABASE_URL` | 프로젝트 URL |
| `SUPABASE_SERVICE_KEY` | service role 키 (서버사이드 적재) |

## 7. 호출 예시

```bash
# 파일 입력
python scripts/load_insights.py batch_2026-06-15.json
# stdin 입력
cat batch.json | python scripts/load_insights.py -
```
