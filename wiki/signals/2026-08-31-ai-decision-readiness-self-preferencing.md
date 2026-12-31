---
title: "AI 의사결정의 준비도와 알고리즘 자기선호 편향"
type: signal
created: 2026-12-18
updated: 2026-12-31
status: seed
tags: ["ai-decision-making", "algorithmic-bias", "readiness", "self-preferencing", "hiring-fairness"]
related_to:
  - "[[2026-07-22-autonomous-hiring-paradox]]"
  - "[[bp-signal-intelligence]]"
source: "outputs/briefings/BRIEFING_IO-PSYCH_2026-08-31.md"
generated: {by: ai-assisted-ingest, at: 2026-12-18}
evidence: mixed
---
# AI 의사결정의 준비도와 알고리즘 자기선호 편향

## Compiled Truth

<!-- stage-a:begin id=74af0e996af32ba2 source=outputs/briefings/BRIEFING_IO-PSYCH_2026-08-31.md rev=55f3fada3a69 sha=06b303e1750ca87d49503fe31ff559d9e58967d9ce699f60bb3bb3d7d76bae1b -->
- **정확도에서 준비도로** (CHI 2026 Poster, arXiv:2603.18895): AI 의사결정 평가를 정확도(Accuracy)에서 준비도(Readiness)로 전환하자는 제안. 준비도는 ① 인지적(인간이 권고를 이해하고 비판적으로 검토할 수 있는가) ② 조직적(협업 워크플로우를 지원하는가) ③ 윤리적(실패 시 인간이 책임질 수 있는가) 세 차원이며, 각 차원 60점 미만이면 도입을 보류하고 6개월 후 재평가한다. '95% 정확도'는 수용 조건이 갖춰질 때만 의미를 갖는다.

- **알고리즘 자기선호 편향** (arXiv:2509.00462v3): 2,245개 인간 작성 이력서와 9개 LLM 생성 이력서(24개 직업군) 실험에서 LLM이 자신이 만든 이력서를 67~82% 더 선호했고, 지원자가 평가자와 같은 LLM을 쓰면 단통과 확률이 23~60% 상승했다. 시스템 프롬프트·앙상블 투표 같은 완화책은 편향을 50% 이상 줄인다. 편향의 축이 인종·성별에서 '자기 자신 선호'로 옮겨간다는 점이 핵심 — AI는 도구이면서 동시에 이해관계자다.

- **과정 공정성과 가치 민감 설계** (arXiv:2501.14110v4): r/jobs 게시글 216,441개 중 28,567개(13.2%)가 공정성 관련이다. 구직자는 결과 공정성(합격률)보다 과정 공정성(소통·피드백·투명성)을 더 중요하게 여기며, 4대 우려는 개인 속성 차별·상호작용 편향·자격 오해석·권력 불균형이다. '알고리즘은 공정한데 구직자는 불공정하다고 느끼는' 간극이 측정의 사각지대다.

- **AI 채용의 확산과 법적 프레임** (arXiv:2405.19699v3): 2019-2022 산업 서베이에서 88% 조직이 AI 채용을 실험했고 41% 챗봇, 44% 소셜 스카우팅, 86% 비디오 면접(2022)을 사용했다. 4/5 법칙(소수계 선발률이 최다집단의 80% 미만이면 역효과)과 편향 원인 5가지(학습데이터·라벨 정의·특성 선택·대리변수·마스킹), EU AI Act 고위험 분류와 NYC LL144 감사 의무화를 연결한다.

함의: 도입 평가는 정확도 벤치마크가 아니라 3차원 준비도 자가진단(60점 미만 보류)으로, 평가는 생성 모델과 다른 벤더·앙상블로, 공정성 감사는 결과 지표가 아니라 과정 지표(피드백 구체성·응답 기한·고스팅 금지)로 설계한다. [[2026-07-22-autonomous-hiring-paradox]] 의 신뢰 사다리·시장 집중 논의와 [[bp-signal-intelligence]] 의 Human Gate 명세를 '평가·수용' 측면에서 보완하는 노트.

- 출처: [[BRIEFING_IO-PSYCH_2026-08-31]] (`outputs/briefings/BRIEFING_IO-PSYCH_2026-08-31.md`)
<!-- stage-a:end id=74af0e996af32ba2 -->

> 인식 상태: 네 논문의 수치는 브리핑이 원문에서 옮겨 적은 것이며, 원문은 아직 다시 확인하지 않았다 [unknown — 원문 확인 시 confirmed]. "함의" 문단은 AI가 연결·해석한 것이다 [inferred].

---

## Timeline

### 2026-12-18

- stage-a 편입으로 신규 생성 (원문: [[BRIEFING_IO-PSYCH_2026-08-31]])

<!-- stage-a:begin id=e29ebadd41e2e8ec source=outputs/briefings/BRIEFING_HR-TECH_2026-12-22.md rev=a4c04be0ce3d sha=74f9e95a64e26a975c22e74b9c00b6363f8017bdfeddf0b47c2c195ea74cd085 -->
### 2026-12-22 — 에이전트 행동 규준과 채점자 분리

- **에이전트를 사람과 같은 기준으로 채점한다** (Aptitude Research 2026 HR 테크 결산, 2026-12-18): Cornerstone의 **Agent Ready** 는 에이전트를 동일 직무의 사람과 같은 행동 기준(standard of conduct)으로 평가하며, 정확도가 아니라 **행동 판단(conduct judgment)** 을 재고 문서화된 증거 기록과 개발자용 **교정 명세**를 낸다. 같은 결산에서 SAP는 SuccessFactors 전반에 어시스턴트 15개·에이전트 62개를 얹은 'Autonomous HCM'을 내놓았고, Workday는 사람과 에이전트의 접근을 관장하는 **C1.ai 인수에 합의**했으며, Insygna는 NVIDIA·Microsoft·Okta가 있는 Open Secure AI Alliance에 합류해 에이전트를 '확장 인력(extended workforce)'으로 관리하는 쪽에 섰다. 결산의 문장은 "HR은 사람과 에이전트로 이루어진 인력을 관장하는 부서가 되고 있다"로 끝난다.
- **이 문서의 논지에 붙는 조직 판본**: 이 문서는 알고리즘이 자기 산출물을 선호하는 편향(arXiv:2509.00462 — 자작 이력서를 67~82% 더 선호, 같은 LLM을 쓰면 단독과 확률 23~60% 상승)을 다뤘다. 에이전트 평가에서는 같은 편향이 **조직 형태**로 나타난다 — 에이전트를 파는 회사가 그 에이전트를 채점하는 도구도 팔 수 있다. 그래서 필요한 것이 **채점자 분리**(자사에 에이전트를 공급한 벤더의 평가 도구로 그 벤더의 에이전트를 평가하지 않음, 연 1회 제3자 표본 감사 10건)와 **권한 회수는 사람이**(권한 축소·정지의 '징계'를 자동 임계치로 집행하지 않고 지정된 사람이 사유를 적고 집행, 분기 1회 자동 집행 0건 확인)다.
- **인용된 보조 수치**: AI 이니셔티브 중 기대한 투자수익을 온전히 내는 것은 **28%**, 기업 AI 프로젝트 실패의 **80%** 가 기술이 아니라 조직·인력 준비도 요인, Sapient Insights는 **48%** 의 조직만 인력 계획을 수행한다고 본다(모두 Cornerstone이 인용한 2차 자료).
- ⚠️ 지금의 '에이전트 인사평가'는 성과급도 승진도 없는 채점이므로 평가라기보다 **자격 검사**에 가깝다. 28%·80%·48%는 인용 주체에 이해관계가 있는 수치이므로 분류학은 믿고 비율은 표시해 두고 읽는다.

- 출처: [[BRIEFING_HR-TECH_2026-12-22]] (`outputs/briefings/BRIEFING_HR-TECH_2026-12-22.md`)
<!-- stage-a:end id=e29ebadd41e2e8ec -->

<!-- stage-a:begin id=2d658b811382b291 source=outputs/briefings/BRIEFING_HR-TECH_2026-12-13.md rev=af83443d6fa4 sha=e1190e1363545fe332891147621ffadb5fb641e1774eef359620981c396b1c73 -->
### 2026-12-13 — 워크데이의 C1.ai 인수 완료

- 이 문서가 "인수에 합의"로 적은 워크데이의 C1.ai 인수가 2026-11-23 완료됐다고 브리핑은 전한다. [confirmed]

- 출처: [[BRIEFING_HR-TECH_2026-12-13]] (`outputs/briefings/BRIEFING_HR-TECH_2026-12-13.md`)
<!-- stage-a:end id=2d658b811382b291 -->
