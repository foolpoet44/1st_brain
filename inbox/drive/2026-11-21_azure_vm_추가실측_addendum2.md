---
title: "PRIHR Azure VM 추가 실측 결과 (2026-11-20, addendum 2)"
source: gdrive
gdrive_id: 16p8t9iQiOD0Gu4dANKBpybkZeLzpVkWK
gdrive_url: https://drive.google.com/file/d/16p8t9iQiOD0Gu4dANKBpybkZeLzpVkWK/view
gdrive_mime: text/html
gdrive_created: 2026-11-21
gdrive_modified: 2026-11-21
imported: 2026-12-17
import_scope: "전문 변환 후 접속 정보 마스킹 · 보안 부분 제거본(2026-12-17 CSP 지시)"
processed: true
processed_note: wiki/projects/pri-local-windows-server-hosting.md
---
# PRIHR Azure VM 추가 실측 결과 (2026-11-20) — 보안 부분 제거본

> 포트 지도, 노출·방화벽 상태, 저장공간·패치 현황은 이 사본에서 제거했다.

## 요약
VM 위에서 동작하는 서비스의 구조를 실측으로 확인했다. 네트워크 계층의 전달 방식은 제어면 권한 확보 전까지 미확정이다.

## 서비스 구조
리버스 프록시(Caddy), 컨테이너 런타임, 프로세스 관리자(PM2)가 모두 상시 서비스로 등록되어 있고, 컨테이너(Dify)는 항상 재시작 정책이다. 리버스 프록시는 메인 설정이 별도 설정 폴더를 import하는 멀티서비스 구조다.

## 앱 구성 (역할만)
PRIHR 업데이트 서버(현재 실행 경로이므로 단순 백업 폴더로 취급 금지), 조직건강도(OrgHealth) 웹, 데스크톱판, 데스크톱 업데이트 서버, HR 에이전트(gunicorn)가 PM2로 운영된다.

## 컨테이너 영속 데이터
Dify 데이터는 named volume이 아니라 호스트 bind mount에 있다. 전체 크기는 약 76MB로 대부분 PostgreSQL이며, 이전의 "다른 폴더 33GB가 Dify 데이터 중심"이라는 추정은 실측과 맞지 않았다. 추정을 실측으로 정정한 사례다.

## 확정과 미확정의 경계
확정: 서비스 매핑, 컨테이너 데이터 위치. 미확정: 네트워크 계층의 전달 방식과 규칙. 다음 단계는 구독 접근 확인 후 제어면 리소스를 위에서 아래로 조회하는 것이다.
