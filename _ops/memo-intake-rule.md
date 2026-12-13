---
type: ops
status: active
---

# /memo 수신 규칙 — 1단계 캡처

> 입구는 빠르게, 출구는 신중하게. `/memo`는 메모를 **사설 저장소에 저장**할 뿐, 위키에 반영하거나 외부에 공유하지 않는다.

## 한눈에

- **저장 위치**: `/Users/dkmac/Desktop/@26/csp-private/memos/YYYY-MM/YYYY-MM-DD-HHMMSS-<id>.md`
  — 공개 저장소(`foolpoet44/1st_brain`) 밖의 사설 디렉터리다.
- **응답**: `id`, `path`, `public: false`, `status: inbox`, `pending: N`을 포함한다.
- **중복**: 같은 내용(정규화 후 해시)이면 기존 ID·경로만 돌려주고 새 파일을 만들지 않는다.
- **대기 건수**: `status: inbox`인 메모 수. 새 메모에서만 증가하고, 중복·재전송에서는 유지된다.
- **하지 않는 일**: INGEST 계획/적용, 위키 편집, 공개 게시, 대시보드 실시간 반영(3단계).

```text
Telegram /memo (또는 대화에서 /memo)
        │  명령 접두사만 제거, 본문은 그대로
        ▼
memo_handler.py  ── 약 1~2 ms ──▶ csp-private/memos/2026-12/<id>.md
        │                              (원자적 쓰기: temp → fsync → rename)
        ├─ content hash 일치 → 기존 id/path 반환, 파일 추가 없음
        ├─ 같은 client id + 다른 내용 → 409 충돌, 쓰기 없음
        └─ _log/captures.jsonl 에 메타데이터만 append (본문 없음)
                                     │
                                     │ 2단계에서 별도 판단
                                     ▼
                          (아직 아님) wiki/ 승격 또는 공개 배포
```

## 1. 문법

- 기본형: `/memo <내용>`
- 봇 이름과 함께 쓸 때: `/memo@SomeBot <내용>`
- 여러 줄도 그대로 저장한다. 줄바꿈과 서식은 캡처 단계에서 다듬지 않는다.
- `/memo`만 있고 내용이 없으면 저장하지 않고 `empty_memo` 오류를 돌려준다.
- `/memo`로 시작하지 않은 일반 대화는 저장하지 않는다. `/memo`는 명시적인 입구다.
- 제목 자동 추출은 하지 않는다. 제목이 필요하면 CLI에서 `--title`을 주거나 2단계 승격 때 붙인다.
  (자동 제목은 원문을 요약해버릴 수 있어, 원본 보존을 우선한다.)

예시:

```text
/memo 이번 주 회고에서 남길 것: 회의는 짧게, 결론은 오래.
```

응답 예(값 형식):

```json
{
  "ok": true,
  "duplicate": false,
  "id": "20261213T102033+0900-fbe80013ffbe",
  "path": "/Users/dkmac/Desktop/@26/csp-private/memos/2026-12/2026-12-13-102033-fbe80013.md",
  "status": "inbox",
  "visibility": "private",
  "public": false,
  "shared": false,
  "published": false,
  "pending": 1,
  "latency_ms": 1.77
}
```

## 2. 저장 형식

메모 하나 = 파일 하나. 주간 파일에 이어 붙이지 않는다. 검색·링크·승격이 각각 하나의 파일을 가리키게 하기 위해서다.

```text
csp-private/memos/
├── 2026-12/
│   └── 2026-12-13-102033-fbe80013.md
├── _log/
│   └── captures.jsonl
└── .lock
```

파일 앞부분(frontmatter)은 다음을 담는다.

| 키 | 의미 |
| :--- | :--- |
| `id` | 고유 ID. 타임스탬프 + 짧은 무작위 값 |
| `created` / `updated` | ISO-8601, 로컬 오프셋 포함 |
| `source` | `telegram`, `manual`, `web` 등 |
| `source_ref` | Telegram `message_id` 같은 클라이언트 멱등 키 |
| `status` | 1단계에서는 항상 `inbox` (2단계에서 처리 상태로 변경) |
| `visibility` | 기본 `private`. `private-hold`는 민감 보류, `public-candidate`는 명시적 승격 후보 |
| `type` | `memo` (수집 레코드. 2단계에서 vault 타입으로 승격 가능) |
| `content_hash` | 정규화된 본문의 SHA-256. 중복 검사용 |
| `processed` / `promoted_to` | 2단계에서 처리 결과/대상 노트를 기록 |

본문은 사용자가 보낸 원문이다. 제목이나 요약을 앞에 붙이지 않는다. 파일명에도 사용자 텍스트를 넣지 않는다(경로에 민감 내용이 새는 것을 막기 위해).

## 3. 중복과 충돌

- **중복 판정**: 줄바꿈 정규화(CRLF→LF), 각 줄 끝 공백 제거, 앞뒤 빈 줄 제거 후 SHA-256.
  같은 내용이 새 `message_id`로 다시 와도 중복이다. 파일은 늘지 않고, `pending`도 그대로다.
- **멱등 충돌**: 같은 `source_ref`(예: 같은 message_id)로 다른 내용이 오면 409로 거절한다.
  클라이언트가 같은 키에 다른 내용을 보내는 것은 재시도 오류일 수 있으므로, 조용히 새 파일을 만들지 않는다.
- **원자적 쓰기**: 같은 디렉터리에 임시 파일 → `fsync` → `os.replace`. 중간 실패 시 최종 파일이 반쯤 쓰이지 않는다.
- **검증**: 쓰기 후 파일을 다시 읽어 ID·해시·본문이 맞는지 확인하고, 맞지 않으면 저장 성공으로 응답하지 않는다.
- **로그**: `_log/captures.jsonl`에 시각, ID, 경로, source, visibility, 해시, 크기만 남긴다. 본문은 남기지 않는다.

## 4. 응답과 대기 건수

응답은 "저장됐다"와 "공유됐다"를 분리한다. `public: false`, `shared: false`, `published: false`는 같은 말을 세 번 반복하는 것이 아니라, 각각 **공유 대상 없음 / 외부 공유 없음 / 공개 게시 없음**을 나타내는 상태다. 1단계에서는 항상 `false`다.

`pending`은 처리 대기 수다. 품질 지표가 아니라 큐 길이이다. 새 메모에서 1 증가하고, 중복·충돌·무시된 메시지에서는 증가하지 않는다. 2단계에서 INGEST를 적용하면 해당 메모가 처리 상태로 바뀌며 대기에서 빠진다.

확인:

```bash
python3 scripts/memo_handler.py --pending
```

```json
{
  "ok": true,
  "pending": 1,
  "oldest": "2026-12-13T10:20:33.939426+09:00",
  "outdir": "/Users/dkmac/Desktop/@26/csp-private/memos"
}
```

## 5. 프라이버시와 공개 경계

- 기본은 **private**이다. `public-candidate`는 사용자가 공개적으로 올리자고 명시적으로 말할 때만 쓰고, 1단계 경로에서는 기본값으로도 자동 선택되지 않는다.
- 이 Vault의 원격은 `foolpoet44/1st_brain`이며, GitHub API로 확인한 결과 **public**이다. 따라서 메모 원문을 이 저장소 안에 두지 않는다. 캡처 정본은 `/Users/dkmac/Desktop/@26/csp-private/memos`에 있고, 이 경로는 어떤 git 저장소에도 속하지 않는다.
- 디렉터리 `700`, 파일 `600`. 로그도 `600`. 본문을 로그에 남기지 않는다.
- 자동 싱크가 저장소 전체를 커밋하더라도, 이 경로는 공개 repo 밖이므로 함께 올라가지 않는다. 다만 나중에 사설 git 원격을 붙일 때는 원격 주소를 반드시 확인한다.
- "GitHub Pages 빌드에서 제외"는 "공개 git 저장소에서 비공개"와 같지 않다. 과거 커밋에 남은 내용은 히스토리로 남는다. 민감한 HR/인물 정보는 공개 위키에 올리지 않고, 필요하면 `private-hold`로 두고 사람 검토 후에만 승격한다.
- 공개 승격은 별도 결정이다. 익명화·최소화·삭제 검토가 끝난 뒤에만 수행한다. **저장됐다 ≠ 공유됐다.**

## 6. 1단계 성공 기준과 실제 검증

| 기준 | 결과 | 증거 |
| :--- | :--- | :--- |
| 1초 이내 로컬 저장 | 통과 | 실제 메시지: 핸들러 1.77 ms, 벽시계 12.2 ms |
| 응답에 ID·경로·공개 여부 | 통과 | `id`, `path`, `public: false`, `visibility: private`, `status: inbox` |
| 재전송 시 중복 파일 없음 | 통과 | 같은 내용 + 새 `message_id` → `duplicate: true`, 같은 `id`/`path`, 파일 수 불변 |
| 대기 건수 증가 | 통과 | 실제 저장소 0 → 1; 격리 테스트 0 → 1 → 2 |
| 중복/충돌/무시에서 대기 유지 | 통과 | 중복 후 1 유지, 충돌 후 2 유지, `/memo` 없는 메시지 무시 후 2 유지 |
| 자동 테스트 | 통과 | 격리 20/20, 실제 사설 저장소 7/7 |

실제 검증에 쓴 메시지는 이 대화의 문장에서 가져온 1단계 스모크 테스트다. 민감 정보는 포함하지 않았다.

- 저장소: `/Users/dkmac/Desktop/@26/csp-private/memos`
- 파일: `2026-12/2026-12-13-102033-fbe80013.md`
- ID: `20261213T102033+0900-fbe80013ffbe`
- 응답 요약: `duplicate: false`, `pending: 1`, `public: false`, `latency_ms: 1.77`

**전송 경로에 대한 정직한 한계**: 이 환경에는 텔레그램 봇 토큰이 설정되어 있지 않아, 봇이 직접 수신한 실제 업데이트는 아직 흘려보내지 못했다. 대신 실제 텔레그램 업데이트 JSON(`chat_id: 8432145059`, `message_id: 900001`)을 핸들러 HTTP 엔드포인트에 주입해 엔드투엔드로 검증했다. 즉 **핸들러·저장·중복·대기 카운트**는 실제 검증됐고, **텔레그램 봇 수신 배선**은 다음 단계다. 이 대화에서는 사용자가 `/memo`를 보내면 에이전트가 이 핸들러를 호출해 같은 방식으로 즉시 저장하는 것을 기본으로 한다.

## 7. 운영 명령

```bash
# 대기 건수
python3 scripts/memo_handler.py --pending

# HTTP 엔드포인트 (로컬 전용)
CSP_MEMO_TOKEN='...' python3 scripts/memo_handler.py serve --host 127.0.0.1 --port 8765

# 텔레그램 업데이트 JSON으로 저장
python3 scripts/memo_handler.py --update update.json

# 수락 테스트 (격리 저장소)
python3 scripts/test_memo_handler.py

# 실제 사설 저장소에 스모크 메시지 1건 + 재전송 중복 확인
python3 scripts/test_memo_handler.py --live
```

환경 변수:

- `CSP_MEMO_DIR`: 캡처 루트. 기본 `/Users/dkmac/Desktop/@26/csp-private/memos`.
- `CSP_MEMO_TOKEN`: 설정하면 HTTP 쓰기에 `X-Memo-Token` 헤더가 필요하다. 서버는 기본적으로 `127.0.0.1`에만 바인딩한다.

## 8. 다음 단계 (지금은 하지 않음)

- **2단계**: INGEST 계획과 적용. `NEW`(새 개념) / 기존 문서 보강 / `HOLD`(저널 보류) / `SENSITIVE`(민감 보류) 네 사례로 처리하고, 원본에는 `processed`, `promoted_to`, `processed_at`을 남긴다. 원본은 삭제하지 않는다.
- **3단계**: 대시보드 위젯에서 "저장됨/색인됨/게시됨"을 구분. 기존 `inbox/notes`, `inbox/short_memo`는 바로 지우지 않고 한동안 읽기 전용으로 둔다.

지금은 1단계 캡처만 끝난다. 2단계의 네 사례 시험은 이 메모를 처리 대상으로 삼지 않고 별도 샘플로 진행할 수 있다.
