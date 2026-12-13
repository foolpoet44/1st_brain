# 사고 기록 — 기존 서비스 정지 (2026-08-28)

운영 DB 를 정리하는 과정에서 **그 DB 를 함께 쓰던 기존 서비스를 멈춰 세웠다.**
두 변경이 각각 하나씩 원인이 됐고, 둘 다 이 저장소의 작업이다.

## 무엇이 멈췄나

| # | 변경 | 기존 서비스에 일어난 일 |
|---|---|---|
| 1 | `006_status_text_to_enum` 이 `bp_reports.status` 를 text→enum 으로 **제자리 전환** | `'접수'`/`'완료'` 를 쓰면 `22P02 invalid input value for enum signal_status` |
| 2 | `bp_reports` 의 `Allow public access` 정책 제거 | anon 키 경로가 전면 거부 — 읽기 0행 |

## 왜 놓쳤나

**1번 — 남의 컬럼을 제자리에서 바꿨다.** `status` 는 기존 서비스가 읽고 쓰는
컬럼이었는데, 상태기계를 그 자리에 얹었다. 새 컬럼을 쓰고 기존 컬럼은 그대로
뒀어야 했다. 전환 자체는 감사 로그까지 남기며 조심스럽게 했지만, **조심스럽게
한 일이 애초에 하지 말았어야 할 일**이었다.

**2번 — 확인 범위를 좁게 잡고 단언했다.** 정책을 지우기 전에 `bpr_analytics/frontend`
한 곳만 확인하고 "지워도 아무것도 안 깨진다"고 말했다. 그 저장소에 anon 키를 쓰는
코드가 없는 것은 사실이었지만, **그 저장소가 이 DB 를 쓰는 전부라는 근거는 없었다.**
"이 DB 에 붙는 다른 서비스가 있는가"를 묻지 않았다.

두 실수의 성질이 같다. 이 저장소 안에서 보이는 것만 보고 시스템 전체를 판단했다.

## 어떻게 고쳤나

`scripts/restore_legacy_service.sql` — 단일 트랜잭션 · 멱등 · 데이터 무손실.

1. `status` 를 text(`접수`/`완료`)로 되돌린다. 원래 값은 `status_transitions` 의
   감사 기록 126건에 남아 있어 완전 복원된다.
2. 상태기계는 **새 컬럼 `state signal_status`** 로 옮긴다. 헌장 §1 은 그대로 성립한다.
3. 트리거가 `status` 쓰기를 `state` 로 동기화한다. 두 컬럼을 사람이 맞춰 넣게 두면
   반드시 어긋난다.
4. RLS 는 **읽기 + 쓰기**로 확정했다(사람이 고름). SELECT·INSERT·UPDATE 정책 셋만
   만들고 **DELETE 정책은 만들지 않는다**. 여기에 더해 `REVOKE DELETE` 로 권한
   자체를 회수했다 — 정책만 없으면 DELETE 는 오류가 아니라 0행 처리라 서비스가
   결과를 확인하지 않으면 조용히 실패한다. 권한을 회수하면 명시적 오류가 난다.
   지웠던 `Allow public access` 는 되살리지 않았다.
   `cmd=ALL` 이라 DELETE 까지 열리고 `roles={public}` 이라 anon 을 넘어 모든 역할에
   적용됐기 때문이다.
5. `state` 는 트리거가 지킨다. **컬럼 단위 `REVOKE` 로는 못 막는다** — 테이블 단위로
   준 UPDATE 권한은 컬럼 단위 회수가 듣지 않는다(로컬에서 확인). 그래서 트리거가
   `status` 를 안 바꾼 anon 의 쓰기에서 `state` 를 되돌린다.

PG16 복제본에서 증상 재현 → 복구 → 재검증까지 돌렸다.

| 확인 | 결과 |
|---|---|
| 데이터 보존 | 126행 · `접수/received 40` · `완료/closed 86` |
| anon SELECT | 126행 |
| anon INSERT (status 생략) | 기본값 `접수` → `state=received` |
| anon UPDATE status | `접수→완료` → `state` 가 `closed` 로 따라옴 |
| anon DELETE | 권한 없음 오류 (데이터 무변화) |
| anon 이 `state` 직접 수정 | 막힘 — 트리거가 되돌림 |
| anon 이 INSERT 로 `state` 주입 | 막힘 — `status` 에서 파생 |
| anon 이 다른 테이블 읽기 | 차단 |
| 상태기계가 `state` 진행 | `received→triaged` 정상 |
| 그 뒤 anon 이 딴 컬럼 수정 | `state=triaged` 유지 |
| 그 뒤 anon 이 `status` 변경 | `완료/closed` — status 변경이 권위를 가짐 |
| 재실행 멱등 | 행 수·정책 수 유지 |

## 남긴 교훈

- **다른 시스템이 소유한 컬럼은 제자리에서 바꾸지 않는다.** 새 컬럼을 만들고
  필요하면 트리거로 잇는다.
- **"안 깨진다"는 이 저장소를 봐서는 말할 수 없다.** 공유 자원(운영 DB·공용 테이블)에
  손대기 전에 "여기에 붙는 다른 것이 있는가"를 사람에게 묻는다. 코드 검색으로는
  없다는 것을 증명할 수 없다.
- 되돌릴 수 있게 만들어 둔 것이 이번을 구했다. 감사 로그(`status_transitions`)가
  없었다면 원래 값 126건을 복원할 방법이 없었다.

## 운영 적용 결과 (2026-08-28)

사람이 1단계를 SQL Editor 에서 실행했고, 운영 DB 를 직접 조회해 확인했다.

| 확인 | 결과 |
|---|---|
| `status` 타입 | text — `접수 40` / `완료 86` |
| `state` | `received 40` / `closed 86` · NULL 0건 |
| 데이터 | **126행 무손실** |
| 한국어 값 쓰기 | `status='완료'` → HTTP 204 — **장애 원인 해소** |
| 트리거 동기화 | `완료` → `state=closed` |
| 상태기계 진행 | `state='triaged'` 반영 |
| 그 뒤 status 변경 | `접수 / received` — status 변경이 권위를 가짐 |
| 적재 파이프라인 | `insights_upserted=103 reports_enriched=126` |
| 생성기 | 신호 126 · 고위험 47 · 미종결 40 (전과 동일) |

## 뒤따른 코드 변경

`status` 는 기존 서비스의 컬럼이고 `state` 가 상태기계의 컬럼이 됐다. 둘은 트리거로
이어져 있지만 **권위는 `state` 에 있다** — 에이전트가 `status` 를 건드리지 않고
`state` 만 진행시킬 수 있기 때문이다. 종결 판정을 `state` 우선으로 바꿨다.

- `scripts/layers_data.py` `is_closed()`
- `scripts/dashboard_data.py` `is_closed()`
- `bpr_analytics` `frontend/src/lib/diagnosis.ts` `isClosed()`

셋은 같은 판정을 하는 짝이다. 한쪽만 고치면 화면마다 다른 숫자가 나온다.
`state` 가 없는 스냅샷(컬럼이 생기기 전 JSON)에서는 `status` 로 떨어진다.

## 점검 쿼리

`scripts/check_anon_access.sql` 는 상태가 어떻든 **항상 9행**을 돌려준다.
DDL 스크립트가 성공했을 때 나오는 `Success. No rows returned` 와 헷갈리지 않게
하기 위한 것이다 — 판정 칸이 전부 `✅ OK` 면 정상이다.
