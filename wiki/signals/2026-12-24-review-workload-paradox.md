---
title: "검토 부하의 역설 — AI 초안이 정확해질수록 승인자의 일이 늘어난다"
summary: "AI 초안이 정확해질수록 승인자의 검증 부담이 늘어나는 역설"
type: signal
created: 2026-12-28
updated: 2027-01-01
status: seed
tags: ["ai-assisted-work", "review-workload", "verification-burden", "decision-fatigue", "human-in-the-loop"]
related_to:
  - "[[decision-fatigue]]"
  - "[[ai-evaluation-system]]"
  - "[[execution-surface]]"
source: "outputs/briefings/BRIEFING_IO-PSYCH_2026-12-24.md"
generated: {by: ai-assisted-ingest, at: 2026-12-28}
evidence: mixed
---
# 검토 부하의 역설 — AI 초안이 정확해질수록 승인자의 일이 늘어난다

## Compiled Truth

<!-- stage-a:begin id=39b6575ad7d74c25 source=outputs/briefings/BRIEFING_IO-PSYCH_2026-12-24.md rev=d36e90b508eb sha=6c07239330e4a0963875e5cd2745192366dad2676601d97968747c6faa3e128a -->
- **논문**: Qichuan Yin, Linwei Xin (2026), 'Better Reviews, Busier Area Chairs', arXiv:2612.31382v1. 베이지안 프레임워크(정리 3.3·4.1)와 PeerReview Bench(Kim et al., 2026a)를 결합한 반합성 실험으로, 모의 영역위원이 고정된 신뢰도 목표에 도달하기 위해 추가로 들여야 하는 최소 검증 비용을 작업량으로 정의한다. [confirmed]
- **역설**: AI 초안은 개별 리뷰의 정확도를 올린다. 그런데 같은 신뢰도 목표에 도달하는 데 필요한 상위 검토자의 추가 검증 노력은 **48% 더** 들었다(2속성 예시). 원인은 **오차의 상관**이다 — AI 초안들이 서로 비슷한 방식으로 틀리기 때문에 리포트 사이의 반복이 늘고, '세 사람이 같은 말을 한다'는 정보가 줄어든다. [confirmed]
- **해법은 10%**: 한 속성에 10% 무게의 독립적 인간 판단을 넣으면 작업량이 인간만 있을 때의 기준선보다 **14% 아래로** 내려가고 정확도 이득은 유지된다. 이론 문턱은 e_H = 1/10 이며, 검토자가 그 10%가 어디에 있는지 몰라도 '적어도 그만큼은 있다'는 사실만 알아도 증가를 피할 수 있다. [confirmed]
- **HR 옮김**: AI 가 성과 코멘트 초안을 쓰면 줄어드는 것은 초안을 읽는 일이고, 조직이 요구하는 것은 초안이 맞는지 판정하는 일이다. 그 판정은 사라지지 않고 원래 하던 사람(팀장)에서 그 사람을 관리하는 사람으로 이동하며, 상위 관리자는 판정에 필요한 맥락을 가장 적게 가진 사람이다. 절감 시간의 수취인과 검증 부하의 수취인이 다르다. [inferred]
- **처방**: 도입 승인 문서에 '초안 작성자 절감 시간'과 '승인자 검증 시간'을 분리해 적고, 승인 단계 인건비를 도입 예산에 넣는다. 승인자가 AI 가 손대지 않은 항목을 최소 1개(평가 항목 10개 중 1개) 직접 판단한다. [inferred]
- **주의**: 실제 학회 운영 실험이 아니라 이론과 반합성 실험이며, 완성된 판정 구성을 통째로 비교했으므로 인과 귀속은 저자도 유보했다. [confirmed]

- 출처: [[BRIEFING_IO-PSYCH_2026-12-24]] (`outputs/briefings/BRIEFING_IO-PSYCH_2026-12-24.md`)
<!-- stage-a:end id=39b6575ad7d74c25 -->

---

## Timeline

### 2026-12-28

- stage-a 편입으로 신규 생성 (원문: [[BRIEFING_IO-PSYCH_2026-12-24]])

<!-- stage-a:begin id=2f0b4ec8de9b195f source=outputs/briefings/BRIEFING_IO-PSYCH_2026-11-06.md rev=fe1290c94dac sha=11d4185d42e9b8e7fbc69e66aca806102855baf55892a48694ca16e7bfee31de -->
### 2026-11-06 — 생성형 AI를 쓰자 협업 시간이 늘었다 (arXiv:2610.32461)

- 지식근로자 12,040명을 13개월 본 준실험에서 생성형 AI를 쓴 직원은 협업 시간이 늘고 더 많은 동료와 교류했다. 늘어난 교류는 이미 신뢰가 쌓인 관계에 더 몰렸다. [confirmed]
- 검증과 정당화 때문에 협업이 늘었다는 설명은 저자들의 가설이다. [confirmed]

- 출처: [[BRIEFING_IO-PSYCH_2026-11-06]] (`outputs/briefings/BRIEFING_IO-PSYCH_2026-11-06.md`)
<!-- stage-a:end id=2f0b4ec8de9b195f -->

<!-- stage-a:begin id=33c3bb15b05faabf source=outputs/briefings/BRIEFING_IO-PSYCH_2027-01-01.md rev=829927712817 sha=78ea6b094aa60bb89deb0b641909b2eaeabb6cc717b53a68fb0b01f4fb2bba45 -->
### 2027-01-01 — 승인권은 남고 고칠 기회는 줄어든다 (arXiv:2612.48682)

- 사용자경험(UX) 디자이너 게시판 글 138건과 댓글을 분석한 연구에서, AI로 만든 시안은 논의를 여는 재료가 되기도 했지만 디자인 검토 전에 사실상 정해진 것으로 취급되기도 했다. [confirmed]
- 글쓴이들은 승인권을 가진 것과 제안의 전제를 바꾸거나 큰 수정을 얻어 낼 기회가 있는 것을 구별했다. 검토를 맡는 것과 결과에 책임지는 것도 구별됐다. [confirmed]
- 검토 역할을 만들 때는 전제를 바꿀 권한이 있는지, 그만한 시간이 주어지는지 함께 정해야 한다. [inferred]
- ⚠️ 한 온라인 게시판의 질적 분석이며, 이런 일이 얼마나 흔한지는 알 수 없다. [confirmed]

- 출처: [[BRIEFING_IO-PSYCH_2027-01-01]] (`outputs/briefings/BRIEFING_IO-PSYCH_2027-01-01.md`)
<!-- stage-a:end id=33c3bb15b05faabf -->
