# 운영 Supabase 마이그레이션 런북 (001 → 006)

운영 프로젝트에 상태기계·마스터 테이블·EX 적재 스키마를 적용하는 절차다.
**운영 데이터 126건이 들어 있는 DB에 DDL을 거는 작업**이므로 순서와 트랜잭션을 지켜야 한다.

> **세 줄 요약**
> 1. Database → Extensions 에서 `vector` 를 켠다
> 2. `scripts/apply_live_migrations.sql` **전체**를 SQL Editor 에 붙여넣고 Run
> 3. §5 의 확인 쿼리로 `status` 가 `signal_status` 가 됐는지 본다
>
> 단일 트랜잭션이라 실패하면 전부 롤백되고, 성공한 뒤 다시 돌려도 무해하다. 상세는 §3.

---

## 0. 왜 필요한가

운영 DB에는 `bp_reports` 테이블 **하나만** 존재하고 마이그레이션 `001~005`가 하나도
적용되어 있지 않다. PostgREST 로 확인한 현재 상태다:

```
bp_reports          200      <- 유일하게 존재
orgs                404
persons             404
ex_clusters         404
signal_edges        404
status_transitions  404
ex_insights         404

bp_reports.status = {'완료': 86, '접수': 40}   총 126행 · 아직 text
```

그 결과:

- `status`가 enum이 아니라 `text`(`접수`/`완료`)라서 헌장 1원칙(status = work queue)이 성립하지 않는다
- `status_transitions`가 없어 헌장 3원칙(감사 가능성)의 기록처가 없다
- `ex_insights`·보강 3컬럼이 없어 `scripts/load_insights.py`의 `load()`가 적재할 대상이 없다

## 1. ⚠️ 먼저 알아야 할 함정

`002_extend_bp_reports.sql`은 다음과 같이 되어 있다:

```sql
ADD COLUMN IF NOT EXISTS status signal_status not null default 'received'
```

운영 DB에는 `status`가 **이미 `text`로 존재**한다. 따라서 이 구문은 **오류도 경고도 없이
조용히 건너뛴다**. `001~005`를 전부 적용해도 전부 "성공"으로 보이지만 `status`는 text로
남고 상태기계는 생성되지 않는다.

`006_status_text_to_enum.sql`이 이 전환을 명시적으로 수행한다.
**004 이후에 실행해야 한다** — 전환 근거를 `status_transitions`에 남기기 때문이다.

## 2. 적용 순서

아래는 **참고용 내역**이다. 실제로는 이 순서대로 묶인 단일 파일
`scripts/apply_live_migrations.sql` 하나만 실행하면 된다(§3).

| 순서 | 파일 | 내용 |
|---|---|---|
| 0 | `CREATE EXTENSION IF NOT EXISTS vector;` | 002의 `embedding vector(1536)`에 필요 |
| 1 | `migrations/001_status_enum.sql` | `signal_status`·`reliability_grade`·`action_tier` enum |
| 2 | `migrations/002_extend_bp_reports.sql` | `is_test`·`tier`·`reliability`·`embedding`·`person_id`·`org_id` |
| 3 | `migrations/003_master_tables.sql` | `orgs`·`persons`·`ex_clusters` + FK |
| 4 | `migrations/004_signal_edges.sql` | `signal_edges` + `status_transitions` |
| 5 | `migrations/005_ex_insights.sql` | `ex_insights` + `framework_meta`·`novelty_score`·`cluster_ref` |
| 6 | `seeds/ex_clusters.sql` | EX 8-클러스터 통제어휘 (005의 `cluster_ref` FK 대상) |
| 7 | `migrations/006_status_text_to_enum.sql` | `status` text → `signal_status` 전환 |

## 3. 실행 방법 (상세)

운영 Supabase는 대시보드 **SQL Editor**로만 DDL을 받는다. Management API 와 5432 직결은
이 환경의 egress 정책에서 차단되어 있어 **에이전트가 대신 실행할 수 없다** — 사람이 한 번
붙여넣어야 하는 유일한 단계다.

소요 시간은 붙여넣기 포함 5분 안쪽이다.

### 3-0. 준비 — pgvector 를 먼저 켠다 (30초)

가장 흔한 실패 원인이다. `002` 의 `embedding vector(1536)` 이 이 확장을 요구한다.

1. 대시보드 → **Database** → **Extensions**
2. 검색창에 `vector`
3. `vector` 행의 토글을 **ON** (이미 켜져 있으면 그대로 둔다)

스크립트 안에도 `CREATE EXTENSION IF NOT EXISTS vector;` 가 들어 있어 대개는 이 단계
없이도 통과한다. 다만 프로젝트 플랜·리전에 따라 트랜잭션 안에서의 확장 생성이 거부되는
경우가 있고, 그때는 **전체가 롤백**되므로 미리 켜 두는 편이 확실하다.

### 3-1. SQL 파일 가져오기

`scripts/apply_live_migrations.sql` 한 파일이 전부다(354줄 · 16 KB). 조각을 이어붙일
필요는 없다 — `scripts/build_deploy_sql.py` 가 001→006 + 시드를 올바른 순서로 이미
묶어 두었다.

GitHub 에서 파일을 열고 우측 상단 **Copy raw file** 버튼을 누른다.

```
github.com/foolpoet44/bp_signal/blob/<branch>/scripts/apply_live_migrations.sql
```

로컬 체크아웃이 있다면 그냥 `cat scripts/apply_live_migrations.sql | pbcopy` 도 된다.

> **파일을 열어 보지 않고 실행하지 말 것.** 운영 데이터 126행에 DDL 을 거는
> 스크립트다. 최소한 맨 앞의 `BEGIN;`, 맨 끝의 `COMMIT;`, 그리고 §4 의 status 매핑
> 규칙이 의도한 대로인지는 눈으로 확인하고 넘어간다.

### 3-2. SQL Editor 에서 실행

1. 대시보드 → 좌측 **SQL Editor** → **New query**
2. 편집기를 비우고 복사한 내용 **전체**를 붙여넣는다 (`BEGIN;` 부터 마지막 주석까지)
3. **Run** (`Ctrl/Cmd + Enter`)

몇 초 안에 끝난다. 성공하면 결과 패널에 `Success. No rows returned` 가 뜬다.

> **주의 — 부분 선택 실행 금지.** SQL Editor 는 드래그로 블록을 잡으면 그 부분만
> 실행한다. `BEGIN` 없이 중간만 돌리면 트랜잭션 보호가 사라진다. 아무것도 선택하지
> 않은 상태에서 Run 을 눌러 전체를 보낸다.

> **`RAISE NOTICE` 메시지는 대시보드에 표시되지 않는다.** 스크립트가 남기는
> `006: status → signal_status 전환 완료` 같은 줄은 보이지 않는 것이 정상이다.
> 실제 확인은 §5 의 SELECT 로 한다.

### 3-3. 결과 읽기

| 결과 패널 | 의미 | 다음 행동 |
|---|---|---|
| `Success. No rows returned` | 001~006 + 시드 전부 적용됨 | §5 검증으로 |
| 빨간 에러 메시지 | **전부 롤백됨.** DB 는 실행 전과 동일 | §3-4 로 |

단일 트랜잭션이라 **중간 상태가 남지 않는다.** 실패했다면 고친 뒤 처음부터 다시
붙여넣으면 되고, 성공한 뒤 다시 실행해도 멱등이라 무해하다(감사 로그 중복도 없음 —
복제본에서 확인).

### 3-4. 실패 시 대처

에러 메시지의 첫 줄만 보면 원인이 갈린다.

**`extension "vector" is not available`**
→ 3-0 을 건너뛴 경우다. Extensions 에서 토글을 켜고 다시 Run.

**`006: 매핑 규칙에 없는 status 값이 있다: 보류`**
→ 의도된 중단이다. `접수`/`완료` 외의 값이 생겼다는 뜻이며, 스크립트가
운영 데이터를 임의로 추정해 덮는 대신 멈춘 것이다. 그 값을 어느 상태로 보낼지
확정한 뒤 `migrations/006_status_text_to_enum.sql` 의 `CASE` 에 추가하고
`python3 scripts/build_deploy_sql.py` 로 재생성해서 다시 실행한다.

**`bp_reports.status 컬럼이 없다`**
→ 대상 프로젝트를 잘못 골랐을 가능성이 높다. 상단 프로젝트 선택기를 확인한다.

**`permission denied`**
→ SQL Editor 는 소유자 권한으로 돌아야 한다. 프로젝트 Owner/Admin 계정으로
로그인했는지 확인한다.

그 밖의 에러는 메시지 전문을 그대로 전달해 주면 원인을 짚겠다.

## 4. status 매핑 규칙

006이 적용하는 매핑이다. **사람이 확정해야 하는 판단**이며, 규칙 밖의 값이 하나라도
있으면 006은 예외로 **중단**한다(임의 추정으로 운영 데이터를 덮지 않는다).

| 기존 (text) | 전환 후 (signal_status) | 건수 |
|---|---|---|
| `접수` | `received` | 40 |
| `완료` | `closed` | 86 |

전환 근거는 `status_transitions`에 126건 기록된다
(`actor = 'migration:006_status_text_to_enum'`).

> 현재 운영 DB에는 위 2종 외의 값이 없음을 확인했다. 새로운 값이 추가된 뒤라면
> 006이 중단시키므로, 매핑을 갱신한 뒤 재실행하면 된다.

## 5. 적용 후 확인

SQL Editor 에서 **COMMIT 이후 별도 쿼리로** 실행한다. 위 스크립트에 이어 붙이면
같은 트랜잭션이 되어 의미가 없다.

```sql
-- 상태기계가 실제로 생성됐는가 (가장 중요)
select data_type, udt_name from information_schema.columns
 where table_name='bp_reports' and column_name='status';
--> USER-DEFINED / signal_status

-- 데이터가 보존됐는가
select status, count(*) from bp_reports group by status;
--> received 40 / closed 86

-- 감사 로그
select to_status, count(*) from status_transitions
 where actor='migration:006_status_text_to_enum' group by 1;

select count(*) from ex_clusters;   --> 8
select count(*) from ex_insights;   --> 0 (적재 전)

select column_name from information_schema.columns
 where table_name='bp_reports'
   and column_name in ('framework_meta','novelty_score','cluster_ref','is_test');
--> 4개 모두
```

### 명령줄로 한 번에 확인하기

service_role 키가 있으면 PostgREST 로도 확인된다. 적용 전에는 `bp_reports` 만 200 이고
나머지 6개가 404 다 — 적용 후에는 전부 200 이어야 한다.

```bash
for t in bp_reports orgs persons ex_clusters signal_edges status_transitions ex_insights; do
  printf '%-20s %s\n' "$t" \
    "$(curl -s -o /dev/null -w '%{http_code}' \
        "$SB_URL/rest/v1/$t?select=*&limit=1" \
        -H "apikey: $SB_KEY" -H "Authorization: Bearer $SB_KEY")"
done
```

status 가 실제로 전환됐는지는 값으로 확인한다 — `접수`/`완료` 가 아니라
`received`/`closed` 가 나와야 한다.

```bash
curl -s "$SB_URL/rest/v1/bp_reports?select=status" \
  -H "apikey: $SB_KEY" -H "Authorization: Bearer $SB_KEY" \
  | python3 -c "import sys,json,collections; print(collections.Counter(r['status'] for r in json.load(sys.stdin)))"
# --> Counter({'closed': 86, 'received': 40})
```


## 5-1. ⚠️ 적용 직후 — 새 테이블의 RLS

이 스크립트는 **RLS 를 켜지 않는다.** 스키마 적용과 접근 정책은 서로 다른 판단이라
한 파일에 섞지 않았다. 다만 새로 생기는 `persons` 는 **실명과 alias 를 담을 테이블**이고,
Supabase 는 `public` 스키마의 새 테이블에 `anon`·`authenticated` 롤 권한을 기본으로
부여한다. RLS 가 꺼져 있으면 anon 키만으로 읽힌다.

적재를 시작하기 전에 켜 둘 것을 권한다. 아래는 정책 없이 RLS 만 거는 형태이며,
`service_role` 은 RLS 를 우회하므로 에이전트 파이프라인은 영향을 받지 않는다.
`bp_reports` 도 포함한다 — 실명(`author`/`target`/`tags`/`details`)이 붙은 126행이
이미 들어 있어 새 테이블보다 급하다.

```sql
alter table bp_reports         enable row level security;
alter table orgs               enable row level security;
alter table persons            enable row level security;
alter table ex_clusters        enable row level security;
alter table signal_edges       enable row level security;
alter table status_transitions enable row level security;
alter table ex_insights        enable row level security;
```

### ⚠️ 켜는 것으로 끝나지 않는다 — 정책을 반드시 확인하라

**RLS 를 켜는 것과 잠기는 것은 다르다.** RLS 가 켜져 있어도 허용 정책이 하나 붙어 있으면
그 테이블은 여전히 전부 열려 있고, 대시보드에는 "RLS 켜짐"으로 표시되어 **잠긴 것처럼
보인다.** 이게 RLS 를 아예 끈 것보다 나쁘다 — 잘못된 안심을 준다.

두 값을 따로 확인해야 한다.

```sql
-- (1) RLS 스위치
select relname, relrowsecurity, relforcerowsecurity
  from pg_class
 where relnamespace = 'public'::regnamespace and relkind = 'r'
 order by relrowsecurity, relname;

-- (2) 정책 — 전면 거부를 원한다면 결과가 0행이어야 한다
select tablename, policyname, cmd, roles, qual
  from pg_policies where schemaname = 'public';
```

`relforcerowsecurity = false` 는 **정상 기본값**이다. 테이블 소유자(`postgres`)가 RLS 를
건너뛴다는 뜻이고 대시보드의 SQL Editor·Table Editor 가 그 권한으로 돈다. `true` 로
바꾸면 대시보드에서 데이터가 안 보이기 시작한다. 건드릴 이유가 없다.

**실제로 발견된 사례 (2026-08-28).** 7개 테이블 전부 `relrowsecurity = true` 였는데
`pg_policies` 에 이 한 줄이 남아 있었다:

```
bp_reports | Allow public access | ALL | {public} | true
```

세 칸을 같이 읽어야 한다. `roles = {public}` 은 특정 역할이 아니라 **모든 역할**을 뜻하는
의사 역할이라 `anon` 을 포함한다. `qual = true` 는 행 조건이 없다는 뜻이다. `cmd = ALL` 은
SELECT 만이 아니라 **INSERT·UPDATE·DELETE 까지**다 — `ALL` 정책은 `with_check` 가 비면
`qual` 을 쓰기 검사에도 그대로 쓰므로, anon 키를 가진 누구든 126행을 고치거나 지울 수
있었다. `drop policy "Allow public access" on bp_reports;` 로 제거했고, 제거 후
파이프라인(적재 멱등 재실행 · 생성기 라이브 재생성)은 그대로 통과했다.

이 구문은 Supabase 예제와 튜토리얼에 흔히 나온다 — "RLS 를 켰더니 아무것도 안 보인다 →
예제 복사 → 해결" 의 결과로 붙는다. **RLS 를 켠 직후에는 반드시 (2) 를 돌려 0행을
확인할 것.**

### 나중에 anon 경로가 필요해지면

프런트엔드가 anon 키로 직접 읽어야 하는 테이블이 생기면 그때 **그 테이블에만** 정책을
설계한다. `using (true)` 가 아니라 "본인 조직 것만" 같은 조건이어야 하고, 읽기만 필요하면
`for select` 로 한정한다. "일단 다 열어 두고 나중에 좁힌다"는 순서는 사람 데이터에서
되돌릴 수 없다 — 이미 읽어 간 것은 회수가 안 된다.

anon 키가 밖으로 나갔을 가능성이 있으면 Dashboard → Settings → API 에서 회전(rotate)
한다. anon 키를 쓰는 코드가 없는 동안은 회전 비용이 0 이다.

## 6. 검증 이력

운영 스키마·데이터를 복제한 PostgreSQL 16 인스턴스(126행, `완료` 86 / `접수` 40)에서
실제로 실행해 확인했다:

- ✅ 원본 `001~005`만 적용 시 **status가 text로 남는 결함 재현** — 5개 파일 모두 "성공" 보고
- ✅ 006 포함 전체 체인 적용 → `signal_status` enum 전환, `closed 86 / received 40` 보존
- ✅ 감사 로그 126건 기록, `reason`에 원래 값 명시
- ✅ **전체 체인 재실행 멱등** — 중복 감사 로그 없음(126건 유지)
- ✅ `003`의 `ADD CONSTRAINT` 중복 실패를 `DO` 블록으로 수정(원본은 재실행 불가였음)
- ✅ 적재 대상 동작: `ex_insights` 멱등 upsert(동일 키 2회 → 1행), `confidence`/`novelty_score`
  범위 CHECK 거부, `cluster_ref` FK가 없는 코드 거부 / 유효 코드 승인
- ✅ 매핑 규칙 밖 값(`보류`) 주입 시 → 예외 중단 + **전체 롤백**, `bp_reports` 126행 무손실

> pgvector는 로컬에 없어 검증 시 `embedding` 컬럼만 `text`로 치환했다.
> 운영 Supabase에는 확장이 제공되므로 `CREATE EXTENSION`으로 활성화한다.

## 7. 다음 단계

마이그레이션 적용 후 EX 적재를 실제로 검증한다:

```bash
# bpr_analytics 에서
export BP_SIGNAL_PATH=/path/to/bp_signal      # 본 저장소 체크아웃
export SUPABASE_URL=... SUPABASE_SERVICE_KEY=...
pip install supabase
python run_batch.py --load
```

별건으로, 분석 파이프라인이 아직 CSV(52행)를 읽고 있어 운영 126행의 41%만 보고 있다.
DB를 원문 소스로 전환하는 작업은 `bpr_analytics` PR #2가 다룬다.
