---
title: "PRI_HR_Windows_Server_Web_Hosting_Guide.html"
source: gdrive
gdrive_id: 1n84uUCqh9SjdqLW-89IMiv61cdfN8s-E
gdrive_url: https://drive.google.com/file/d/1n84uUCqh9SjdqLW-89IMiv61cdfN8s-E/view
gdrive_mime: text/html
gdrive_created: 2026-11-12
gdrive_modified: 2026-11-12
imported: 2026-12-17
import_scope: "구조·핵심 결정 발췌, 접속 정보 마스킹 · 보안 부분 제거본(2026-12-17 CSP 지시)"
processed: true
processed_note: wiki/projects/pri-local-windows-server-hosting.md
---
# PRI HR Windows Server 웹 호스팅 가이드 — 발췌 (보안 부분 제거본)

기존 로컬 Windows 서버의 호스팅 운영을 설명한 문서.

- **구성**: Windows 서비스 아래에서 Node 서버가 돈다.
- **자동 게시**: 감시 폴더에 단일 HTML을 두면 클라우드 호스팅 API를 거쳐 정적 호스팅으로 자동 게시된다.
- **운영 규칙**: 그 위에 별도 프로세스 관리자를 얹지 않는다, 새 파일명으로 게시한다, 재시작을 일반적 해결책으로 쓰지 않는다.

주소, 포트, 인증 관련 서술은 이 사본에서 제거했다.
