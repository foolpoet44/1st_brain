---
title: OLAF 질문 카드 (question30_261022) — 주제별 요약
source: gdrive
gdrive_id: 1NocyPH6oFxQLKHVg0q8lv2TLOCBMZMo8
gdrive_url: https://drive.google.com/file/d/1NocyPH6oFxQLKHVg0q8lv2TLOCBMZMo8/view
gdrive_mime: text/csv
gdrive_created: 2026-11-14T02:03:37.317Z
gdrive_modified: 2026-11-14T02:02:18.547Z
imported: 2026-12-17
import_scope: "부분 편입(partial). 원문은 질문 카드 43행(JSON 열 1개)이며 각 행에 작성자 실명·직위·케이스ID 가 들어 있어 human-gate 에 해당. 이 사본에는 카드 구조(필드명)와 질문 주제 유형·대표 질문의 일반화된 요지만 옮기고, 작성자 이름·직위·케이스ID·카드 UID·작성 시각·과제 식별이 가능한 세부는 모두 제외함."
processed: true
processed_note: "wiki/projects/olaf-portal.md 에 질문 카드 운영 요지만 반영"
---

# OLAF 질문 카드 — 2026-10-22 W/S 사전·현장 질문 (주제 요약)

## 카드 구조

질문 카드는 JSON 한 건: session(DT 또는 AA — 해당 세션 강의에 던진 질문), case_id, writer_name·writer_title, question_format(template | free), situation·constraint·ask(template 형식은 "상황 + 제약 + 질문" 세 칸, free 는 ask 한 칸), slide_no, skill_ids(스킬 태그, 이 시점 모두 비어 있음), written_at, received_at. 약 절반은 template(고정 문장 틀 "이 현실 이슈를 해결한 방법론이나 사례가 있나?"를 그대로 둔 것이 여러 건), 나머지는 자유 서술.

## 질문 주제 (일반화)

**Digital Twin 세션**
- 구축 비용·일정: 신규 라인 DT 구축의 3D 모델링 리소스, 현장 레이아웃이 자주 바뀔 때 초기 구축 DT 를 유지하는 비용.
- 충실도 vs 일반화: Sim2Real gap 을 줄이려면 물리 모델이 복잡해지고 시뮬레이션 시간이 늘어나는데 어디까지 고려하나, 일반화가 되는 Virtual Commissioning 은 Fidelity 가 낮아지지 않나.
- 신뢰성: 가상시운전 결과를 실설비에 반영할 때 안정성, 현장 이상현상·돌발변수 반영 방안.
- 데이터: 설비에서 뽑을 수 있는 데이터가 한계일 때 가상환경 구성용 데이터 선정 기준, 구축 초기에 정의할 Logging Architecture·Data Schema·Event 정의.
- 평가·투자: DT 시뮬레이션 평가 KPI, 투자 승인을 위한 경영진 설득용 정량 효과.
- 아키텍처: 특정 라인 Twin vs 제품·협력사별로 다른 General Factory Twin 아키텍처, 2D 도면의 USD 변환·Omniverse 직접 설계, CAD 모델 수령 시 문제 지점, 물리정보 활용 선진 사례, DT 입문 시 베이스 학문.

**Agentic AI 세션**
- 안전·책임: 설비 정지·품질 불량·안전 문제에 대한 Agent 의사결정을 신뢰하기 위한 최소 가드레일.
- 보안·규정: 사내 보안 기록·설비 데이터를 쓰는 Agent 제작 시 규정 제약, 접근 불가 기반 데이터(회로도·부품리스트·도면) 환경에서의 타 제조사 활용 사례, 핵심 기술자료·노하우를 외부에 노출하지 않으면서 Trouble-Shooting 이력을 최신화하는 법.
- 설계: Workflow·Tool 을 나중에 범용으로 쓰도록 정의하는 법, "Agentic AI 가 학습한다"의 정확한 의미(가중치 갱신인가 In-Context Learning 인가), 도메인 특화 LLM 연구 동향, 설비·사이트별 지식그래프 구축 인프라, 현장 데이터 수집 방법(특히 Physical AI 연계).
- 현장 적용: 주조 공정처럼 도메인 지식이 부족할 때 시계열 라벨링 품질 확보, 외관 비전 검사의 과검출·미검출을 부품 정보·불량 이력까지 종합해 원인 분석하는 Agent, 로봇 티칭을 쉽게 하는 Agent 사례, 3D 프린팅 업무 사이클 자동화 Agent 구성, 여러 전문가가 필요한 소재 개발을 AI 설계로 어디까지 대체하나, 생산관리 스케줄 작성 시간 단축.
- 도구·학습: Claude·GPT 모델 비교, Computer Use 의 장래, AI 도구 활용 팁·질문 잘하는 요령, 현 Agent 의 부족한 점과 앞으로 사람이 할 일.

## 관찰 (AI 해석)

질문은 특정 기술의 사용법보다 세 군데로 몰려 있다. 현장 데이터 접근이 막히는 보안·규정 제약, 시뮬레이션·Agent 결과를 실설비에 반영할 때의 신뢰·안전, 투자 효과를 경영진에게 정량으로 설명하는 문제. 이는 W/S 의 "현장 질문 → 구조화 → 최소 실험" 흐름이 기술 교육이 아니라 제약 조건 해소 지원으로 읽혀야 함을 시사한다.
