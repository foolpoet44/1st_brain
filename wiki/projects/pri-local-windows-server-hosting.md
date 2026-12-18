---
title: PRI 로컬 Windows 서버 호스팅과 빌드·배포 환경
created: 2026-12-17
updated: 2026-12-17
type: project
status: seed
tags: [인프라, Windows-Server, WSL2, Docker, Caddy, Azure, 호스팅, 빌드환경]
aliases: [PRI 로컬서버 호스팅, 로컬 Windows 서버, Azure VM 검증, BUILD-ENV-SPEC-001]
generated: {by: ai-assisted-ingest, at: 2026-12-17}
evidence: mixed
---

# PRI 로컬 Windows 서버 호스팅과 빌드·배포 환경

> 이 문서는 구조와 결정만 담는다. 접속 정보, 네트워크 구성, 보안 현황은 담지 않았다.

## Compiled Truth

### 현재 운영 중인 구조 [confirmed]
사내 Windows 서버의 `prihr-main` 서비스는 Windows 서비스 → NSSM → Node 서버 구조다. `D:\https` 감시 폴더에 단일 HTML을 두면 Azure 호스팅 API를 거쳐 Cloudflare Pages로 자동 게시된다. 운영 규칙은 그 위에 PM2를 얹지 않기, 새 파일명으로 게시하기, 재시작을 일반 해결책으로 쓰지 않기다. 

### 신규 앱 계약 [confirmed]
앱마다 별도 폴더·포트·NSSM 서비스를 두고, `/healthz`·`/readyz`를 제공하며, 설정은 환경변수로 받고, 방화벽은 앱 단위로 범위를 정한다. 이 계약의 실제 적용 사례가 `olaf-builders` 릴리스 20261116-01(수동 시작 서비스, 설치·업데이트·롤백·복원 스크립트, 릴리스 ID 재사용 금지)이다. 이 설치는 아직 운영 개통이 아니며 결정 B1~B5가 미결이다.

### 차세대 서버 사양(제안) [confirmed]
2026-11-11 사양 v0.1은 Windows Server 2025 위에 WSL2 + Ubuntu 24.04 + Docker Engine, 단일 Compose 프로젝트를 제안한다. 실측 하드웨어는 20코어, 128GB RAM, 24GB VRAM GPU, NVMe+HDD다. WSL에 96GB·16코어, LLM 컨테이너 32GB, GPU는 LLM 컨테이너에만 준다. 리버스 프록시는 Caddy, 백업은 매일 02:00 pg_dump, 점검은 `make check` E01~E13, 미결은 U1~U9다. `af_lab_community`는 이 방식(프록시·질문 카드 앱·캐시 컨테이너)의 설치 가이드다.

### 빌드 환경 사양 [confirmed]
BUILD-ENV-SPEC-001 v1.0(2026-11-01)은 프로젝트를 환경 프로파일(S0~U0 13종)로 분류하고, 공통 요구 ENV-01~12, 게이트 B0~B6, 시험 BE-01~08, 결정 기록 ADR-B01~06을 둔다. 2026-11-04 이관 가이드는 206행 레지스트리와 사례(CommonCost: FastAPI+SQLite, 다른 앱이 로컬 주소를 하드코딩해 호출하는 결합)를 다룬다. 결합을 환경변수로 푸는 것이 이관의 핵심이다.

### 2026-11-20/21 실측 결과 [confirmed]
- **Azure VM**: Ubuntu 24.04, 4 vCPU/16GiB, 128GB 디스크. PM2 앱 5개, 여러 서비스를 한 리버스 프록시(Caddy)가 받는 멀티서비스 구조, Dify는 Docker(호스트 bind mount, 약 76MB). 클라우드 제어면 권한이 없어 네트워크 구성은 미확정.
- **Windows Server**: Windows Server 2025, 20코어, 127GB RAM, 도메인 미가입(WORKGROUP). Node 24, Git, Docker 29(Linux 엔진 정상), Outlook COM 객체 생성 성공. Windows → Azure VM의 HTTPS 경로(도메인 이름 기반 호출)가 검증됨.
- **준비도 판정**: 인프라 blocker 없음. 채택 권고는 Windows Server를 연계 공장(Integration Factory)+게이트웨이로, 운영 웹/API는 Azure VM에서, 외부 공개는 기존 리버스 프록시 패턴으로.

### 미결 사항 [confirmed: 문서의 미결 목록]
P0: 사내 GitLab, 내부 DB, 파일 저장소, 메일 전송 방식(Outlook COM vs SMTP/API), 운영 서비스 계정. P1: 배포 자동화(Runner), 서비스화 방식(NSSM/예약 작업), D: 디스크 내구성. 개통 결정 B1~B5도 열려 있다.

### 해석 [inferred]
세 가지 인프라 층(기존 `prihr-main` 호스팅, WSL2/Docker 차세대 사양, Azure VM)이 시간 순으로 겹쳐 있어 "어느 것이 현행 표준인가"가 문서마다 다르다. 11월 20~21일 실측 문서는 WSL 배포판 없이 Docker를 쓰는 현 상태를 적고 있어 11월 11일 사양과 일부 어긋난다(WSL Ubuntu 추가 설치 보류). 어느 쪽을 표준으로 삼을지는 CSP 판단이 필요하다. 이 구조는 [[work-network-data-governance]]와 [[durable-execution]]의 관점(재시작 남용 금지, 롤백·복원 규율)에서 읽을 수 있다.

### 미확인 [unknown]
B1~B5 결정의 결과, 사내 GitLab·DB 확정 여부, 11월 21일 이후의 변경은 이번 수집 범위에서 알 수 없다.

### 관련
상위 설계는 [[pri-hr-ax-operating-architecture]], 도구 운영 측면은 [[claude-code-workflow]]·[[ax-internalization]]와 연결된다.

### 출처 (Drive id → inbox 사본)
- `1hXgOB922BrvWtwzfJjxMZkNJxudQlBij` 빌드 환경 사양 (docx 사본 `1NhU1UmT-4zzQyZaSIje11gPdJUPqerqO`는 중복)
- `1377H1uQogSgX1LyrIEAJDaJwyUj1pU6V` 빌드·이관 가이드
- `1o2HuQmNId4Bm7vy88JaAcwBPvScDJmJMS1W3S2oc4l8` 서버 환경 사양
- `17K6U2iPE3QUlgDVdIUPz8ygY2TJvRB6s` af_lab_community 설치 가이드
- `1n84uUCqh9SjdqLW-89IMiv61cdfN8s-E`, `1V0Oobt3963-Rk5plscMVdWHT_t25MB4b`, `1eUu6yS6NQv6lYU1wf1VIPxMW8zkEPUaL`, `1hdmCXYdfDavfjdlzYPSa6FD2ZLlpR-un` 호스팅 가이드·구성요소·매뉴얼·초기 이력
- `1qaHhgRQjBQHspdGBi4IguBaiTar6GbS6`, `1keEtcm9lXJ0ipa-LLdAJ8Ls8SrlAdapc` 웹앱 매뉴얼·배포 환경
- `1JQb-fwcii4hgrevrsy3E01uc7lzxC6wv` olaf-builders 설치 가이드
- `1-UzK3Cz4bOOHCnBcilckR6-Wi4R5_v98`, `16p8t9iQiOD0Gu4dANKBpybkZeLzpVkWK`, `1f56ZRAEenqbIIw0L8xcZoTSsjIb6rN61` Azure·Windows 실측

---

## Timeline

### 2026-12-17
- Drive 수집(Protocol 1-b)으로 14건을 한 문서로 병합. 2026-12-17 CSP 지시로 보안 관련 서술을 제거한 뒤 반영했다.
