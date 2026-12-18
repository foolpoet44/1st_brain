---
title: "17. 설치 가이드 — 릴리스 20261116-01 (Windows 로컬서버, olaf-builders)"
source: gdrive
gdrive_id: 1JQb-fwcii4hgrevrsy3E01uc7lzxC6wv
gdrive_url: https://drive.google.com/file/d/1JQb-fwcii4hgrevrsy3E01uc7lzxC6wv/view
gdrive_mime: text/markdown
gdrive_created: 2026-11-16
gdrive_modified: 2026-11-16
imported: 2026-12-17
import_scope: "전문(개인 이름·계정 없음, 서버 경로는 구조 정보로 유지, 접속 정보 없음) · 보안 부분 제거본(2026-12-17 CSP 지시)"
processed: true
processed_note: wiki/projects/pri-local-windows-server-hosting.md
---
# 17. 설치 가이드 — 릴리스 20261116-01 (Windows 로컬서버, olaf-builders) — 보안 부분 제거본

설치하는 사람을 위한 순서표의 요지. **아직 운영 개통이 아니다.** 결정 B1~B5(Node 반입, 포트·대역, HTTP 개통, 서비스 계정, 백업 위치)가 미결이며 시범 설치 범위까지만 승인되어 있다.

- **꾸러미**: 앱 코드, 운영 의존성, DB 스키마 001~004, 사무국 CLI, 콘텐츠 스냅샷, 배포 스크립트, 문서. 해시 파일로 반입 중 변조·손상을 검사한다. 비밀번호·DB·설정 비밀은 꾸러미에 없고 서버에서 처음 기동할 때 생성된다.
- **개발 PC 검증**: 스키마 적용·무결성, 스냅샷 복원, 금지 파일 없음을 확인했다. 확인하지 못한 것은 Windows 쪽 설치 스크립트, 서비스 등록·종료, 서비스 계정 권한, 재부팅 복구다.
- **설치 흐름**: 설치 전 조회만 → 반입과 사전 점검(DryRun) → 실제 설치 → 수동 단계(서비스 계정 지정, 점검 후 자동 시작) → 다른 PC 접속은 승인 후.
- **업데이트·롤백·복원**: 모두 DryRun 먼저, 릴리스 ID는 재사용하지 않는다.
- **장애 시 원칙**: 다른 프로세스 일괄 종료 금지, 실행 중 DB 파일 복사 금지, DB·업로드 삭제로 문제를 감추지 않는다. 확인 순서는 로그 → 준비 상태 → 서비스 상태 → 포트 소유 프로세스.
- **개통 전 남은 일**: 결정 B1~B5 회신, 백업 저장소 복사·복원 시험, 재부팅 후 자동 시작 시험, 승인된 HTTPS 종단 또는 운영 위험 수용 기록.

포트, 경로, 방화벽, 계정 관련 상세는 이 사본에서 제거했다.
