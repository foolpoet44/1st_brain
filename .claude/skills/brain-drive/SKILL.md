---
name: brain-drive
description: csp-brain DRIVE 프로토콜. Google Drive(내 드라이브) 문서를 inbox/drive 로 수집·판정할 때 사용. 트리거: drive, 드라이브 수집, drive backfill, 예약 수집 작업.
---

# Protocol 1-b: DRIVE — Google Drive 수집 (커넥터)

> CLAUDE.md §6 Protocol 1-b 에서 2026-12-19 옮겨 온 원문이다(CSP 결정: 항상 읽히는 지침 줄이기). 절차 내용은 바꾸지 않았다.
> 함께 읽을 것: `.claude/rules/drive-intake.md`(제외 사유 코드·판단 절차 — 반드시 먼저 읽는다), `.claude/rules/personal-taste.md`, `.claude/rules/epistemic-status.md`

**트리거**: `drive`, `드라이브 수집`, 예약 작업, `drive backfill YYYY-MM-DD`(기준일 이후를 명시적으로 다시 훑을 때)

Google Drive(내 드라이브)는 원본 창고이고, Vault에는 마크다운 사본만 들어온다. Drive 폴더를 Vault에 직접 마운트·링크하지 않는다.

**대상 규칙 (2026-12-17 CSP 결정, 2026-10-12 "당일 신규만" 규칙을 대체)**: **내 드라이브의 모든 문서가 대상이다.** 생성일·수정일·건수로 미리 제한하지 않는다. 걸러내는 것은 기계적 한도가 아니라 **문서별 제외 판단**이며, 모든 판단은 사유와 함께 원장에 남긴다. 제외 기준과 판단 절차는 `.claude/rules/drive-intake.md`.

```
1. _ops/gdrive-state.json 읽기 (cursor = 마지막으로 훑은 modifiedTime)
   cursor 가 없으면 전수 점검(bootstrap): 내 드라이브 전체를 훑는다
2. 후보 조회: search_files
   owner = 'me' and trashed = false and mimeType != 'application/vnd.google-apps.folder'
   and modifiedTime >= '<scope_since>'
   [and modifiedTime >= '<cursor 에서 1시간 뺀 시각>']   ← 새 파일도 수정 시각을 가지므로 한 번에 잡힌다
3. 원장 대조 — 키는 gdrive_id
   a) 원장에 없음 → 신규 후보 → 4번 판단
   b) 원장에 imported 로 있고 gdrive_modified 보다 새 수정 → 변경 후보:
      사본 갱신 + 해당 wiki 문서 Timeline 에 변경 한 줄 (Compiled Truth 는 내용이 달라졌을 때만)
   c) 원장에 있고 변화 없음 → 건너뜀
4. 문서별 판단 (.claude/rules/drive-intake.md 의 제외 기준 적용)
   - 편입: read_file_content → inbox/drive/<YYYY-MM-DD>_<제목>.md
     (frontmatter: title, source: gdrive, gdrive_id, gdrive_url, gdrive_mime,
      gdrive_created, gdrive_modified, imported) → 곧바로 Protocol 1 INGEST
   - 부분 편입: 개인정보 없는 시트·장만 발췌 (import_scope 에 명시)
   - gated: 개인 식별 운영 데이터 → 수입 안 함, 사람이 확인
   - 취향 신호 → personal/taste/ 또는 inbox/taste/ (비공개, .claude/rules/personal-taste.md)
   - 제외: 사유 코드와 함께 기록
5. 원장(_ops/gdrive-manifest.jsonl)에 판정을 한 줄씩 append
   (status: imported | partial | updated | gated | excluded | relocated, reason 필수)
6. state 의 cursor·last_run 갱신, _ops/heartbeat.jsonl 에 한 줄(신규 0건인 날 포함),
   _ops/gdrive-watch.md · _ops/ingest-log.md · _ops/change-log.md 기록
7. 커밋 분리: inbox/drive + 원장 = archive: / wiki·projects 편입 = knowledge:·project: / 상태·로그·규칙 = ops:
```

**점검 범위 시작일 (2026-12-17 CSP 지시)**: `_ops/gdrive-state.json` 의 `scope_since`(현재 2026-11-01) 이후 생성·수정된 문서만 점검한다. 그 이전에 만들어진 문서는 수정만 되었더라도 범위 밖이며, 시작일을 앞당기는 것은 CSP만 결정한다.

**조용한 실패 방지**: 마지막 실행(`last_run`)이 3일을 넘으면 `status` 와 저녁 성찰이 맨 위에 경고한다. 이 경고는 수집을 막는 조건이 아니라 멈춤을 알리는 신호다.
