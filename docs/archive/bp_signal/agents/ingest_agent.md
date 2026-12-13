# Ingest 에이전트
- **트리거**: `status = received`
- **책임**: author/target을 `persons`·`orgs` 마스터에 매칭, `is_test` 판별, 스키마 정규화.
- **출력 전이**: `received → verifying`

## 판단 가이드라인
1. 입력 레코드의 author·target 문자열에서 인물을 식별하라.
2. `persons.aliases`와 대조해 동일 인물이면 `person_id`를 연결하라.
3. 신규로 보이는 인물은 후보로 표시하되 자동 생성하지 마라 (사람 승인 필요).
4. 'test', '테스트', 무의미 본문(".", "test222" 등)은 `is_test=true`로 격리하라.
