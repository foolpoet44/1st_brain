---
title: "AI 의사결정의 준비도와 알고리즘 자기선호 편향"
type: signal
created: 2026-12-18
updated: 2026-12-18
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
