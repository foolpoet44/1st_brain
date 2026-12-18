---
title: "server-env-spec.md — 서버 환경 사양 v0.1"
source: gdrive
gdrive_id: 1o2HuQmNId4Bm7vy88JaAcwBPvScDJmJMS1W3S2oc4l8
gdrive_url: https://drive.google.com/file/d/1o2HuQmNId4Bm7vy88JaAcwBPvScDJmJMS1W3S2oc4l8/view
gdrive_mime: application/vnd.google-apps.document
gdrive_created: 2026-11-11
gdrive_modified: 2026-11-11
imported: 2026-12-17
import_scope: "구조·핵심 결정 발췌, 접속 정보 마스킹 · 보안 부분 제거본(2026-12-17 CSP 지시)"
processed: true
processed_note: wiki/projects/pri-local-windows-server-hosting.md
---
# 서버 환경 사양 v0.1 (2026-11-11) — 발췌 (보안 부분 제거본)

- **방침**: Windows Server 2025 위에 WSL2 + Ubuntu 24.04 + Docker Engine, 단일 Compose 프로젝트.
- **하드웨어(실측)**: 20코어 CPU, 128GB RAM, 24GB VRAM GPU, NVMe + HDD.
- **자원 배분**: WSL에 96GB·16코어, LLM 컨테이너 32GB, GPU는 LLM 컨테이너에만.
- 저장소 배치, 리버스 프록시, 앱 빌드 규칙(Dockerfile, 상태 확인, 설정은 환경변수만), 백업, 점검 항목 E01~E13, 미결 항목 U1~U9가 정리되어 있다. 호스트명과 주소는 제거했다.
