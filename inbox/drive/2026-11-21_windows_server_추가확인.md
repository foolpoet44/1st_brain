---
title: "Working Skeleton 구현을 위한 Windows Server 추가 확인 결과 (2026-11-21)"
source: gdrive
gdrive_id: 1f56ZRAEenqbIIw0L8xcZoTSsjIb6rN61
gdrive_url: https://drive.google.com/file/d/1f56ZRAEenqbIIw0L8xcZoTSsjIb6rN61/view
gdrive_mime: text/html
gdrive_created: 2026-11-21
gdrive_modified: 2026-11-21
imported: 2026-12-17
import_scope: "전문 변환 후 접속 정보 마스킹 · 보안 부분 제거본(2026-12-17 CSP 지시)"
processed: true
processed_note: wiki/projects/pri-local-windows-server-hosting.md
---
# Working Skeleton 구현을 위한 Windows Server 추가 확인 결과 (기준일 2026-11-21) — 보안 부분 제거본

> 주소, 계정, 방화벽·네트워크 상세는 이 사본에서 제거했다.

**종합 결론.** Windows Server 성능, Windows 전용 Outlook COM, Linux Container 실행환경, 서버에서 클라우드 VM의 앱까지의 HTTPS 경로에 인프라 차원의 blocker는 없다. 다음 단계는 장비 조사보다 사내 GitLab, 내부 DB, 파일 저장소, 메일 전송 방식, 운영 서비스 계정을 확정하는 것이다.

## 1. 확정 사양
Windows Server 2025 Standard · 20코어 · 메모리 약 127GB · C: 약 950GB · D: 약 11TB · 도메인 미가입(WORKGROUP). 점검은 점검용 계정으로 했고 운영 서비스 계정은 별도로 필요하다.

## 2. 개발·통합 실행환경
Node.js 24, npm, Git, Docker 29(Linux 컨테이너 엔진 정상). 별도 WSL 사용자 배포판 없이 Docker를 사용 중이라 Ubuntu 추가 설치는 불필요하다.

## 3. Windows 전용 어댑터 기반
Microsoft 365 설치, Outlook COM 객체 생성 성공(구현 후보). 무인 서비스 발송은 프로필·로그인 세션·실행 신원 영향을 별도 검증해야 한다.

## 4. 서버에서 클라우드 VM으로의 연결
DNS, TLS 협상, 앱의 인증 리다이렉트까지 성공했다. 도메인 이름 기반으로 호출해야 하며, 주소로 직접 호출하면 인증서 이름 불일치로 실패한다는 것이 정상 경로의 조건이다.

## 5. 구현 방향
채택 권고: 이 Windows Server를 **Corporate Integration Factory + Windows Gateway**로 쓰고, Outlook COM 같은 Windows 종속 어댑터는 네이티브로, 격리 빌드·테스트는 Docker Linux 컨테이너로, 운영 Web/API/Worker는 클라우드 VM에서 돌린다. 외부 공개는 기존 리버스 프록시 패턴을 재사용하고 신규 공개 경로는 만들지 않는다. 보류: WSL Ubuntu, NSSM, GitLab Runner, 신규 DB, IIS, 도메인 가입·AD·Kerberos 전제 설계.

## 6. 구조적 제약
WORKGROUP이라 통합 인증·도메인 그룹 권한·gMSA를 가정하지 않는다. 관리자 계정을 서비스 계정으로 쓰지 않고 최소권한 전용 계정과 비밀 보관 방식을 정한다. Outlook COM 무인 실행은 개념 검증 후 SMTP/API 방식과 비교해 서비스화를 정한다. D: 디스크는 복구 구성이 미확정이므로 운영 DB나 유일본 저장소로 바로 쓰지 않는다.

## 7. 남은 확인(우선순위)
P0: 사내 GitLab, 내부 DB, 내부 파일 저장소, 메일 전송 방식, 운영 서비스 신원. P1: 배포 자동화, Windows 서비스화 방식, D: 디스크 내구성.

## 8. 준비도 판정
구현 착수 가능, 인프라 blocker 없음, 미확정 연계는 어댑터별 개념 검증으로 해소한다.
