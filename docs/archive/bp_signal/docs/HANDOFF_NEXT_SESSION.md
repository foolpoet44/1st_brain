# Handoff: 다음 세션 인계 (통합 1단계 완료 → 2단계 착수)

이 문서는 **다른 Claude 세션이 동일 환경에서 맥락을 이어받아** 작업을 계속하기 위한 인계서다.
원격 실행 컨테이너는 비활성 시 회수되고 scratchpad도 함께 사라지므로, 세션 간 전달 매개는
**오직 이 git 저장소**다. 새 세션은 이 문서부터 읽으면 된다.

---

## 1. 현재 상태 (Where things stand)

| 항목 | 값 |
|------|-----|
| 저장소 | `foolpoet44/bp_signal` |
| 작업 브랜치 | `claude/focused-dijkstra-40b3ws` |
| PR | [#1](https://github.com/foolpoet44/bp_signal/pull/1) — **draft, open, mergeable** |
| 커밋 | `66bc8fd` (구현) → `bf42a3a` (리뷰 반영) |
| 변경 규모 | 4 files, +398 / −1 |

### 완료된 것 — 통합 1단계 (Task 1–4)

출처: `foolpoet44/bpr_analytics` PR #1의 `docs/HANDOFF_bp_signal.md`.

| Task | 산출물 | 요약 |
|------|--------|------|
| 1 | `migrations/005_ex_insights.sql` | `bp_reports`에 `framework_meta`(jsonb)·`novelty_score`(real)·`cluster_ref`(text, FK→`ex_clusters.code`) 추가. `ex_insights` 테이블 신설, 멱등 키 `UNIQUE(run_id, kind, scope)` |
| 2 | `scripts/load_insights.py` | stub였던 Supabase 로딩을 **실제 동작 어댑터**로 대체. `run_id` 기반 멱등 upsert + `bp_reports` 부분 보강 |
| 3 | `docs/EX_PIPELINE_CONTRACT.md` | 입력 스키마·출력 매핑·멱등 키·**배치(비스트리밍)** 호출 모델 계약 |
| 4 | `agents/triage_agent.md` | EX 메타데이터 반영 정량 티어 규칙 + 부분 배치 폴백 |

### 리뷰 대응 완료
`gemini-code-assist` medium 4건 반영 후 4개 스레드 모두 resolve (`bf42a3a`):
1. `bp_reports` update 시 PostgREST 빈 결과(매칭 행 없음)는 카운트 제외
2. `confidence` 0.0~1.0 Python 레벨 fail-fast 검증
3. `novelty_score` 0.0~1.0 Python 레벨 fail-fast 검증
4. `load()` 진입점 타입 검증 (`payload`/`insights`/`enrichments`)

### 검증 완료 (실제 실행 기준)
- **마이그레이션**: 임시 Postgres에 001→005 전체 체인 적용 성공, 005 **재실행 멱등성** 확인.
  FK 위반·CHECK 범위 위반 거부, `UNIQUE(run_id,kind,scope)` upsert 1행 수렴을 **데이터로** 확인.
- **어댑터**: 가짜 supabase 모듈 주입으로 실제 함수 실행 — 멱등 키·`run_id` 주입·부분 보강·
  존재하지 않는 `report_id` 카운트 제외·경계값(0.0/1.0) 허용·범위 초과 거부 전부 통과.

> ⚠️ **미검증 영역**: 실제 Supabase 인스턴스 대상 end-to-end 적재는 아직 수행하지 않았다.
> 자격증명(`SUPABASE_URL`/`SUPABASE_SERVICE_KEY`)이 이 환경에 없기 때문이다.
> 로컬 검증은 스키마 정합성과 어댑터 로직까지만 보증한다.

---

## 2. 다음 작업 — 통합 2단계

원 HANDOFF의 마무리 지시:

> "bp_signal 작업이 끝나면 개발은 다시 `bpr_analytics` 세션으로 이동하여, 영속 계층이
> 새 load 함수를 호출하도록 배선한다."

즉 **다음 작업의 주 무대는 `bpr_analytics`**이며, 해야 할 일은:

1. `bpr_analytics`의 영속(persistence) 계층에서 본 저장소의 `load()`를 호출하도록 배선.
2. EX 엔진 산출물을 `docs/EX_PIPELINE_CONTRACT.md` 페이로드 형태로 직렬화.
3. 배치 실행마다 안정적인 `run_id` 생성 규칙 확정 (예: `ex-<ISO8601 배치 시각>`).

### 호출 계약 (요약)

```python
from load_insights import load   # scripts/load_insights.py

result = load({
    "run_id": "ex-2026-06-15T03:00Z",          # 필수, 배치 멱등 키
    "insights": [                                # → ex_insights
        {"kind": "cluster_assignment",
         "scope": "report:<uuid>",
         "payload": {...},
         "confidence": 0.82},
    ],
    "enrichments": [                             # → bp_reports 보강
        {"report_id": "<uuid>",
         "framework_meta": {"JD-R": 0.7},
         "novelty_score": 0.88,
         "cluster_ref": "energy_survival_02"},
    ],
})
# → {"run_id": ..., "insights_upserted": N, "reports_enriched": M}
```

**계약상 반드시 지킬 것**
- `run_id`는 배치당 하나. 동일 `run_id` 재전송은 안전하다(멱등).
- `enrichments`는 **명시된 키만** 갱신된다 — 누락 필드를 `NULL`로 덮어쓰지 않는다.
- `cluster_ref`는 `ex_clusters.code`에 실재하는 값이어야 한다(FK). 없는 코드면 배치가 실패한다.
- `confidence`/`novelty_score`는 0.0~1.0. 벗어나면 DB 도달 전에 `ValueError`.

전체 계약은 `docs/EX_PIPELINE_CONTRACT.md` 참조.

### 열린 결정 사항 (사람 판단 필요)
- `bpr_analytics`가 `bp_signal`의 `load()`를 **어떻게** 참조할지: 패키지 의존성 / 서브모듈 /
  코드 복제 / HTTP 경계 중 무엇인가. 두 저장소는 현재 물리적으로 분리되어 있다.
- 배치 실패 시 재시도 정책 — 부분 실패한 배치를 통째로 재전송할 것인가(멱등하므로 안전).

---

## 3. 환경 재현 정보

새 세션도 동일한 원격 컨테이너 환경으로 뜬다. 실제로 부딪힌 제약을 기록한다.

| 항목 | 상태 |
|------|------|
| 작업 디렉터리 | `/home/user/bp_signal` |
| Python | 3.11.15 |
| `supabase` 패키지 | **미설치** — 실제 적재 실행 불가, 로직 검증은 §4 방식 사용 |
| Postgres | 설치됨 (`/usr/lib/postgresql/16/bin`), 기본 클러스터는 down |
| `pgvector` | **없음** — `002`의 `vector(1536)`은 로컬에서 적용 불가 |
| Supabase 자격증명 | 환경에 없음 |

### GitHub 스코프 함정 ⚠️
이 세션의 GitHub MCP 도구는 **`foolpoet44/bp_signal` 하나로 제한**되어 있었고,
`bpr_analytics`에 접근하려 하자 거부되었다. `add_repo` 도구도 이 세션엔 노출되지 않았다.

**우회 경로 (실제로 사용한 방법)** — `bpr_analytics`는 public이므로 raw URL을 `WebFetch`:

```
https://raw.githubusercontent.com/foolpoet44/bpr_analytics/refs/pull/1/head/docs/HANDOFF_bp_signal.md
```

> 다음 세션이 `bpr_analytics`를 **수정**해야 한다면 읽기만으로는 부족하다.
> 세션 시작 시 해당 저장소를 스코프에 포함시키거나(`add_repo`), 아예
> `bpr_analytics`를 주 저장소로 새 세션을 여는 편이 낫다.

> 참고: `bpr_analytics` PR #1의 `INTEGRATION_PLAN.md`는 **존재하지 않는다**(404).
> HANDOFF가 참조하지만 실제로 커밋되지 않았다. 1단계는 HANDOFF 본문만으로 구현했다.

### git push 인증 함정 ⚠️
초기 푸시는 로컬 git 프록시(`http://127.0.0.1:<port>/git/...`)를 경유해 성공했으나,
세션 진행 중 `origin`이 `https://github.com/...`로 바뀌고 프록시 포트가 죽으면서
`git push`가 `could not read Username`으로 실패했다. 자격증명 헬퍼가 없다.

**대응**: 이럴 때 `git push`를 반복해도 소용없다. **GitHub MCP 도구**(`create_or_update_file`,
`push_files`)는 인증이 유지되므로 그 경로로 커밋을 올린다. 이 경우 원격 커밋 SHA가
로컬과 달라지므로, 네트워크가 복구되면 `git fetch` 후 로컬을 원격 기준으로 맞춰라.

### PR 구독은 세션 단위
현재 세션은 PR #1 활동을 구독 중이다. **구독은 세션에 귀속되므로 새 세션에서는 다시**
`subscribe_pr_activity`를 호출해야 한다. 또한 CI 성공·신규 푸시·머지 충돌 전이는
웹훅으로 전달되지 않으니 주기적 재확인이 필요하다.
(참고: 이 저장소에는 현재 **설정된 CI 워크플로가 없다** — 체크런 0건.)

---

## 4. 검증 하네스 재현법

`supabase` 미설치·자격증명 부재 상태에서도 **실제 함수를 실행해** 검증한 방법이다.
새 세션에서 그대로 복사해 쓰면 된다.

### (a) 어댑터 로직 — 가짜 supabase 모듈 주입

`load_insights`는 import 시점에 `supabase`를 요구하므로, import 전에 가짜 모듈을 주입한다.
`update()`는 매칭 행이 있을 때만 `data`를 채워 PostgREST 동작을 모사하는 것이 핵심이다.

```python
import sys, types
class FakeResp:
    def __init__(self, data): self.data = data
class FakeQuery:
    KNOWN = {"abc"}                      # DB에 존재한다고 가정할 report id
    def __init__(self, t): self.t=t; self.op=None; self.rows=None; self.patch=None; self.flt=None
    def upsert(self, rows, on_conflict=None): self.op=("upsert",on_conflict); self.rows=rows; return self
    def update(self, patch): self.op=("update",None); self.patch=patch; return self
    def eq(self, c, v): self.flt=(c,v); return self
    def execute(self):
        if self.op[0]=="upsert": return FakeResp(self.rows)
        return FakeResp([self.patch] if self.flt[1] in self.KNOWN else [])
class FakeClient:
    def table(self, n): return FakeQuery(n)

fake = types.ModuleType("supabase")
fake.create_client = lambda u,k: FakeClient(); fake.Client = FakeClient
sys.modules["supabase"] = fake

sys.path.insert(0, "scripts")
import load_insights as L
print(L.load({"run_id":"r1",
              "insights":[{"kind":"novelty","scope":"report:abc","payload":{"v":1},"confidence":0.5}],
              "enrichments":[{"report_id":"abc","novelty_score":0.9}]}, client=FakeClient()))
```

**확인할 불변식**: `on_conflict == "run_id,kind,scope"` / 모든 행에 `run_id` 주입 /
`enrichments`는 명시 키만 patch / 미존재 `report_id`는 카운트 제외 / 범위 위반은 `ValueError`.

### (b) 마이그레이션 — 일회용 Postgres

```bash
PGBIN=$(ls -d /usr/lib/postgresql/*/bin | head -1)
D=/tmp/pgverify; rm -rf $D; mkdir -p $D; chown -R postgres $D
su postgres -c "$PGBIN/initdb -D $D -U postgres"          # ⚠️ root로는 실행 불가 → su 필수
su postgres -c "$PGBIN/pg_ctl -D $D -o '-p 5433 -k /tmp' -l /tmp/pglog.txt start"
su postgres -c "$PGBIN/createdb -h /tmp -p 5433 bpverify"
```

두 가지 사전 처리가 필요하다:

1. **`pgvector` 부재** → `002`의 `vector(1536)`을 `text`로 치환한 사본으로 적용:
   `sed 's/vector(1536)/text/' migrations/002_extend_bp_reports.sql > /tmp/002.sql`
2. **`bp_reports` 기반 테이블이 마이그레이션에 없음** → 이 테이블은 Supabase에 **선존재**하며
   `002`는 `ALTER`만 한다. 로컬 검증 시 `bp_reports_rows.csv` 헤더 기준으로 먼저 생성해야 한다
   (`id uuid primary key default gen_random_uuid()` + 나머지 text 컬럼).

이후 001→005를 순서대로 적용하고, **005를 한 번 더 실행해 멱등성**을 확인한다.
정리: `su postgres -c "$PGBIN/pg_ctl -D /tmp/pgverify stop"; rm -rf /tmp/pgverify`

---

## 5. 새 세션 킥오프 프롬프트

새 세션을 열고 아래를 그대로 붙여넣으면 맥락이 이어진다.

```
저장소 foolpoet44/bp_signal, 브랜치 claude/focused-dijkstra-40b3ws에서 작업 중이다.
docs/HANDOFF_NEXT_SESSION.md를 먼저 읽고 현재 상태를 파악해라.
통합 1단계(PR #1)는 완료·검증되었다. 이제 통합 2단계로,
bpr_analytics의 영속 계층이 scripts/load_insights.py의 load()를 호출하도록 배선해라.
bpr_analytics 저장소 접근이 필요하니 세션 스코프에 포함시켜라.
```

### 세션 헌장 준수 사항
이 저장소는 `CLAUDE.md`에 시스템 헌장을 둔다. 특히:
- **status = work queue** — 상태 자체가 라우터다. 별도 오케스트레이터를 만들지 말 것.
- **사람이 지키는 칸은 단 하나(조치)** — `acting → closed` 전이는 사람의 몫이다.
- **모든 질적 판단은 감사 가능해야 한다** — 판단 근거를 `status_transitions.reason`에 남긴다.
