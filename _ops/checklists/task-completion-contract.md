---
type: Checklist
status: Active
category: AI-Ops
---

# Task Completion Contract (완료 정의 체크리스트)

- [ ] **Functional**: 요구된 기능이 물리적으로 구현되었는가? (파일 확인)
- [ ] **Structural**: 기존 시스템 아키텍처(8-Layer) 및 리졸버 규칙을 준수하는가?
- [ ] **Verifiable**: 테스트 코드가 포함되었거나, 실행 결과 로그가 명시적인가?
- [ ] **Clean**: 작업 환경이 정리되었고, 다음 작업을 위한 `Next Action`이 명시되었는가?

## 지식 문서 무결성 규칙 (csp-brain validate_brain 흡수)

원본 `scripts/validate_brain.py` 가 실제로 검사하던 것만 옮겼다. 이 스크립트는 `projects/`, `concepts/`, `people/` 아래의 `.md` (README.md 제외)를 훑는다. 허브에서 이 세 폴더에 문서를 만들거나 고친 작업에 적용한다.

- [ ] **필수 헤더 두 개**: `##` 헤더 중에 `Compiled Truth`(또는 `핵심 개념`, `아키텍처`)를 포함한 것과 `Timeline` 을 포함한 것이 각각 있는가? (대소문자 무시)
- [ ] **extracted 면제**: 파일명이 `extracted-` 로 시작하는 자동 추출 조각은 위 헤더 검사에서 제외하고, 링크 오류도 경고로만 취급했는가? (빌드 실패로 보지 않는다)
- [ ] **file:/// 링크 실존**: 본문의 `file:///...` 링크 대상이 실제 파일시스템에 있거나, 저장소 루트 기준 상대경로로 존재하는가? (CI·비Windows 에서는 `d:` 같은 드라이브 문자 경로를 무시하고, `\` 가 섞인 경로는 `/` 로 바꿔 한 번 더 확인)
- [ ] **CLAUDE.md 프로젝트 경로 동기화**: CLAUDE.md 안의 `` `projects/<이름>/` `` 형태 참조가 모두 실제 `projects/<이름>` 폴더로 존재하는가? (없으면 SYNC 오류)

### 이미 있어 추가하지 않은 규칙

- Compiled Truth + Timeline 이중 구조를 지킨다 → **이미 있음** (CLAUDE.md §5 문서 구조). 위의 "필수 헤더 두 개"는 이 규칙을 기계적으로 확인하는 기준일 뿐 새 규칙이 아니다.
- Timeline 은 append-only 다 → **이미 있음** (CLAUDE.md §5). validate_brain 은 이것을 검사하지 않았다.
