---
title: "build-environment-spec (BUILD-ENV-SPEC-001 v1.0)"
source: gdrive
gdrive_id: 1hXgOB922BrvWtwzfJjxMZkNJxudQlBij
gdrive_url: https://drive.google.com/file/d/1hXgOB922BrvWtwzfJjxMZkNJxudQlBij/view
gdrive_mime: text/html
gdrive_created: 2026-11-01
gdrive_modified: 2026-11-01
imported: 2026-12-17
import_scope: "구조·핵심 결정 발췌(§1~11 요약표). 206행 프로젝트 카드 부록은 메타데이터라 건수만 요약. docx 사본(1NhU1UmT-4zzQyZaSIje11gPdJUPqerqO)과 동일 문서"
processed: true
processed_note: wiki/projects/pri-local-windows-server-hosting.md
---

# BUILD-ENV-SPEC-001 v1.0 (2026-11-01) — 구조·핵심 결정 발췌

로컬 서버에서 여러 사내 프로젝트를 재현 가능하게 빌드·구동하기 위한 **빌드 환경 사양**. 같은 문서의 HTML과 DOCX가 Drive에 있으며(DOCX는 24초 뒤 생성) 내용이 같아 DOCX는 중복으로 판정했다.

## 구성
- **환경 프로파일**: 프로젝트를 런타임·의존 형태에 따라 S0/S1/N1/N2/N3/P1/P2/W1/F1/E1/H1/D0/U0 등으로 분류(정적 HTML, Node 서버, Python 서비스, Windows 전용, 프런트엔드 빌드 등).
- **환경 요구 ENV-01~12**: 런타임 버전 고정, 의존성 잠금, 설정은 환경변수, 포트·폴더 분리, 헬스 체크, 로그 위치, 비밀 분리 등 빌드·구동 공통 규칙.
- **게이트 B0~B6**: 프로파일 분류 → 빌드 재현 → 기동 → 헬스 → 수용 시험 순의 단계별 통과 기준.
- **시험 BE-01~08**, **ADR-B01~06**(결정 기록: 프로파일 기반 분류, 포트·서비스 분리 원칙 등).
- **프로젝트 카드 부록**: 206개 행의 프로젝트별 프로파일·포트·의존 메타데이터(본 사본에는 옮기지 않고 건수만 기록).

접속 정보·계정 값은 원문 본문에서 확인되지 않았다.
