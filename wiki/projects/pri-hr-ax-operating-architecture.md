---
title: PRI HR AX 운영 아키텍처
created: 2026-12-17
updated: 2026-12-17
type: project
status: seed
tags: [AX, 아키텍처, Build-Borrow-Buy, 레지스트리, 데이터등급, PRI]
aliases: [PRI HR AX 운영 아키텍처 제안, HR AX operating architecture]
generated: {by: ai-assisted-ingest, at: 2026-12-17}
evidence: mixed
---

# PRI HR AX 운영 아키텍처

## Compiled Truth

### 설계 원칙: Build / Borrow / Buy [confirmed]
2026-11-07 제안 v0.1(CSP 작성 Drive 문서)은 직접 만드는 것을 네 가지로 한정한다: 레지스트리, 업무 원장, 카드·UAT 규율, 포털. 나머지는 오픈소스·기성 도구를 빌려 쓴다. 근거는 문서가 "만들 것"과 "빌릴 것"을 이 구분으로 나눈다는 점이다.

### 계층 구조 [confirmed]
경험 · 통제(신설) · 에이전트 · 워크플로우 · 컨텍스트 · 기반의 여섯 계층. 통제 계층의 레지스트리가 case, agent, asset, person, policy 다섯 객체를 Supabase 위에서 관리한다.

### 빌려 쓰는 도구 [confirmed]
Conductor OSS(워크플로우), LiteLLM(모델 게이트웨이), Langfuse(관측), Open WebUI(경험), Keycloak(인증), vLLM 위의 EXAONE(로컬 모델), 연결 규약으로 MCP·A2A.

### 데이터 등급 [confirmed]
1등급 개인 식별 데이터는 로컬 모델만 처리, 2등급 업무 구조 데이터, 3등급 공개 데이터. 이 구분은 [[work-network-data-governance]]의 데이터 거버넌스 문제의식과 같은 방향이다.

### 운영 규칙과 로드맵 [confirmed]
리더용 주간 질문, 승격·피드백 규칙, 게이트가 있는 90일 로드맵, 결정 요청 6건과 잔여 위험이 문서에 정리되어 있다. 6건의 구체 내용은 원본 사본에서 확인한다.

### 해석 [inferred]
"4가지만 직접 만든다"는 원칙은 [[ax-internalization]]에서 말하는 내재화의 범위를 '운영 규율'로 좁힌 선택으로 읽힌다. 통제 계층을 따로 두는 것은 [[agentic-engineering]]의 에이전트 거버넌스 요구와 맞닿는다. 이 연결은 AI의 해석이며 CSP 확인 전이다.

### 미확인 [unknown]
90일 로드맵의 현재 진행 상태, 6건의 결정 요청 처리 결과는 Drive 문서만으로 알 수 없다. 이 제안이 앞으로 서술되는 인프라([[pri-local-windows-server-hosting]])에서 어디까지 구현됐는지도 확인되지 않았다.

### 출처
- `inbox/drive/2026-11-07_PRI_HR_AX_운영_아키텍처_제안_v0.1.md` (Drive `1HqCN0t2ctU-JPifOuvXzdy0VBf51yZqKy3W97SntAoA`)
- 시각화 HTML `1CUuqQhsS4ikcvw8XLfV9G_6R6eZp9Tnp`: 같은 제안의 렌더링으로 `duplicate` 처리, 원본 id는 위 문서

---

## Timeline

### 2026-12-17
- Drive 수집(Protocol 1-b)으로 2026-11-07 제안 v0.1을 편입. 맵 HTML은 원본의 중복으로 제외.
