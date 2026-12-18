---
title: "AIHR 설계 프레임워크: TOM과 SDM의 재정의"
type: Note
status: Active
source: LinkedIn
url: https://www.linkedin.com/posts/duckjungkim_aihr-또는-hr-ax을-설계할-때는-먼저-hr의-운영-구조를-어떻게-share-7480848867920457728-3NFx/
author: "[[duckjung-kim|김덕중]]"
tags: [AIHR, HR-AX, TOM, SDM, Framework]
related_to: ["AIHR", "HR-AX"]
---

# AIHR 설계 프레임워크: TOM과 SDM의 재정의

AIHR(또는 HR AX)을 설계할 때 가장 먼저 고려해야 할 요소는 HR의 운영 구조를 재정의하는 것이며, 이를 위해 **Target Operating Model(TOM)**과 **Service Delivery Model(SDM)**이라는 두 개의 축을 활용한다.

## 1. Target Operating Model (TOM)

TOM은 HR 기능(채용, 평가, 보상, 육성 등)이 내부적으로 작동하는 방식을 정의한다.

- **에이전트 기반 워크플로우**: 단순한 프로세스 나열이 아니라, AI 에이전트와 서브 에이전트의 역할 분담을 설계하는 과정이다.
- **주요 설계 요소**:
  - AI가 어떤 데이터를 읽고 처리하는가?
  - 어느 지점에서 AI가 판단을 지원하는가?
  - 어느 시점에 사람(HR 담당자)에게 업무를 넘기는가(Human-in-the-loop)?
- **전환**: '프로세스 설계'에서 '에이전트 중심의 미래 워크플로우 설계'로의 패러다임 전환이 필요하다.

## 2. Service Delivery Model (SDM)

SDM은 설계된 HR 기능이 임직원에게 어떤 경험과 경로로 전달되는지를 정의한다.

- **3계층 지원 구조 (Tiered Model)**:
  - **Tier 1 (AI Self-Service)**: 단순 문의 및 반복 요청을 AI 에이전트가 직접 해결하는 단계.
  - **Tier 2 (HRBP)**: 맥락 파악과 전문적인 판단이 필요한 시점에 HRBP가 개입하는 단계.
  - **Tier 3 (COE/Consulting)**: 고도의 전문성이 필요한 HR COE나 컨설팅 조직이 최종적으로 문제를 해결하는 단계.
- **핵심 가치**: 자동화 수준과 무관하게, 임직원이 느끼는 서비스 경험의 완결성을 설계하는 데 집중한다.

## 3. 핵심 인사이트

- **운영 vs 전달**: TOM이 '운영의 구조(내부)'를 설명한다면, SDM은 '서비스 전달의 구조(외부/경험)'를 설명한다.
- **AI 에이전트 배치**: 결국 기존 HRIS 위에 AI 에이전트를 어떻게 전략적으로 배치하고, 데이터와 판단의 흐름을 어떻게 제어할 것인가의 문제로 귀결된다.
- **재설계의 본질**: AIHR은 단순히 AI 기능을 추가하는 것이 아니라, HR의 작동 방식과 서비스 방식을 AI 네이티브하게 다시 설계하는 작업이다.
