---
title: HR_Talent_Development_Vertical_Workflow.docx (육성 Vertical Workflow 심층 설계)
source: gdrive
gdrive_id: 1kg6NQKAoCo9Y3aCf9bFeZLsPhQf3gvTR
gdrive_url: https://drive.google.com/file/d/1kg6NQKAoCo9Y3aCf9bFeZLsPhQf3gvTR/view
gdrive_mime: application/vnd.openxmlformats-officedocument.wordprocessingml.document
gdrive_created: 2026-12-01
gdrive_modified: 2026-12-01
imported: 2026-12-17
import_scope: 전체 구조 정리 사본. 위 HR 버티컬 구성 사례 문서의 '육성' 절을 심화한 별개 문서이므로 duplicate 아님.
processed: true
processed_note: wiki/concepts/talent-development-vertical-workflow.md 로 편입. AI 설계 제안 → [inferred]
---

# 육성 — 성장 및 역량개발 Vertical Workflow 심층 설계

Talent & Capability Intelligence — 개인의 성장을 조직의 역량으로 전환하는 지능형 육성 운영체계. 핵심 전환: Learning → Experience → Capability → Opportunity. 기존 HRD가 교육과정·이수·진단·계획을 관리했다면 Agentic HRD는 경험→역량→기회의 흐름을 설계한다.

## 1. 여섯 워크플로우
Growth Coach(성장·커리어 코칭) / Skill Intelligence(스킬 진단·Gap 분석) / Learning Curator(학습·경험 추천) / Expert Knowledge(전문가 지식화) / Talent Intelligence(조직 역량·Talent Pool) / Career Mobility(사내 이동·경력경로). 공통 스킬·경험 데이터를 공유하는 독립 모듈.

## 2. 상세
- **Growth Coach**: Experience Intake → Experience-to-Skill Mapping → Career Gap Analysis → Growth Path Recommendation → Leader Alignment → Growth Tracking. 원칙: AI는 경험 근거의 스킬 후보와 검증 필요 부분을 구분하고 숙련도를 확정하지 않는다. 산출물: Growth Profile + Skill Gap + 로드맵 + 리더 협의안(IDP 초안).
- **Skill Intelligence**: 직무·역할 정의 → Skill Ontology 매핑 → Skill Evidence 수집 → Profiling → Gap Analysis → Capability Insight. 데이터 객체: Job, Role, Skill, Proficiency, Experience, Skill Evidence, Learning. 숙련도 L1 Awareness / L2 Practitioner / L3 Advanced / L4 Expert / L5 Authority, 행동 증거와 연결. ESCO 등 외부 분류체계를 출발점으로 사내 전문성 반영해 확장.
- **Learning Curator**: 3E 추천 — Education(교육·콘텐츠), Experience(프로젝트·직무과제), Exposure(멘토링·전문가 교류).
- **Expert Knowledge**: Discovery → Interview → Decision Extraction → Structuring → Validation → Deployment. 지식 구조: Situation, Signal, Criteria, Decision, Exception, Action, Outcome.
- **Talent Intelligence**: 구성원 스킬 통합 → Organization Skill Map, Talent Pool, 조직 Gap, Strategic Skill List, Capability Plan. AI는 후보와 근거를 제시하고 최종 인재 결정은 정해진 평가·승인 절차.
- **Career Mobility**: 희망 역할 → Role Matching → 전이 가능 스킬 → Gap → 내부 기회 → 이동 준비계획.

## 3. 플라이휠
경험 축적 → 스킬 발견 → 학습·실무로 개발 → 새 업무에 활용 → 새 경험이 다시 개인·조직 역량 데이터.

## 4. 공통 데이터
People / Job / Skill / Experience / Learning / Talent / Knowledge / Career 영역. **Skill Evidence**: 어떤 프로젝트·역할·스킬·결과·검증자·생성 시점을 기록해 AI의 스킬 추정을 출처와 함께 추적. **Skill Ontology**: Job Family → Job/Role → Skill Cluster → Individual Skills → Proficiency & Evidence, 버전 관리.

## 5. 실행 구조
Orchestrator, Context Builder, Knowledge Retriever, Reasoning Agent, Tool Executor, Validation Layer, Human Approval, Audit Logger. 자율성 원칙: 경험 추출은 자동, 스킬 후보는 근거와 함께 제시, 숙련도 확정은 검증 절차, 성장계획은 AI 초안 후 구성원·리더 협의, 인사이동은 기존 승인 절차 유지.

## 6. 로드맵
Phase 1 Personal Growth(Growth Coach + Skill Intelligence 기초, MVP) → Phase 2 Organizational Capability(온톨로지 확장, Learning Curator, Expert Knowledge, Evidence 누적) → Phase 3 Talent Intelligence(Talent Intelligence, Career Mobility). 각 단계 검증 질문: 성장계획 수립에 쓸 수 있는가 / 개인 성장이 조직 자산으로 쌓이는가 / 미래 역량 확보와 인재 활용에 기여하는가. MVP 필수: 경험 입력·구조화, 스킬 추출, 목표 역할 Gap, 성장계획 추천, 리더 협의안. 후속: LMS·인사정보 연동, 자동 매칭, 조직 전체 분석.

## 7. KPI
성장계획 수립률, 성장과제 실행률, 검증된 Skill Evidence 수, Skill Gap 개선율, 학습-실무 적용률, 전문가 지식화 건수, 핵심 스킬 Pool 충족률, 내부 기회 매칭률. 선행(계획·학습 실행)/중간(Evidence·숙련도 검증)/후행(직무 수행능력·인재 활용). 교육 이수와 역량 향상은 구분 측정.

## 8~9. 포트폴리오와 설계 원칙
우선순위: P1 Growth Coach·Skill Intelligence / P2 Learning Curator·Expert Knowledge / P3 Talent Intelligence·Career Mobility. 세 축: Individual Growth(경험 중심 성장), Capability Intelligence(스킬 중심 조직 역량), Knowledge Capitalization(판단·노하우의 자산화). 권장 구축 순서: Growth Coach → Skill Intelligence → Expert Knowledge.
