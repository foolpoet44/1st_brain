# 수동 LLM 운영 (Claude Code Operator)

> `ANTHROPIC_API_KEY`가 없을 때, LLM이 필요한 파이프라인 단계
> (② 프레임워크 평정 · ①보강 8-vocab 클러스터 · ④ 인과 사슬 · ⑥ Positive Deviance)를
> **Claude Code 운영자가 수동으로** 수행해 주입하는 구조. 자동 API 호출과 동일한 산출 계약을 따른다.

## 왜 이 구조인가
- API 키가 없어도 LLM 단계의 결과를 채울 수 있다(키 도입 전까지의 운영 공백 해소).
- 답안은 **signal_id 기준**으로 키잉되어 배치 run이 바뀌어도(=run_id가 달라도) 재사용된다.
- 가짜값을 만들지 않는다: 답안이 없는 신호/단계는 그대로 비워진다(`off`).

## 모드 (각 평정기 `.mode`)
| mode | 조건 | 동작 |
|---|---|---|
| `api` | `ANTHROPIC_API_KEY` 있음 | Anthropic API 직접 호출 |
| `manual` | 키 없음 + 답안 파일 존재 | `out/llm_answers_*.json` 답안 주입 |
| `off` | 키도 답안도 없음 | 해당 단계 미수행(빈 값) |

## 운영 절차 (3-step)

```bash
# 1) 할 일(worklist) 생성 — 실제 평정 프롬프트가 task마다 포함됨
python scripts/export_llm_tasks.py --source supabase
#   → out/llm_tasks_<run_id>.json  (framework/cluster/causal/pd tasks)

# 2) Claude Code 운영자가 각 task.prompt를 수행해 답안 파일 작성
#   → out/llm_answers_<run_id>.json
#   { "run_id": "...", "answers": { "<task_id>": { ...결과 JSON... }, ... } }

# 3) 배치 재실행 — 답안이 자동 주입되어 평정/인과/PD가 채워진 페이로드 생성
python run_batch.py --source supabase
#   backends: ... llm=True(manual)
```

> 답안 파일 경로는 환경변수 `EX_LLM_ANSWERS`로 고정할 수 있다(미지정 시 `out/llm_answers_*.json` 중 최신).

## 답안 키 규약
`answers`의 키는 worklist의 `task_id`와 정확히 일치해야 한다.

| kind | task_id / 키 | 결과 스키마(요약) |
|---|---|---|
| framework | `framework:<signal_id>` | `{sdt{autonomy,competence,relatedness}, ldx{leader_member_exchange}, pos{perceived_org_support}, jdr{demand,resource,burnout_risk}, evidence, rationale}` |
| cluster | `cluster:<signal_id>` | `{cluster_ref:<ex_clusters code>, confidence, rationale}` |
| causal | `causal:<signal_id>` | `{chain:[...], edges:[{src,dst,relation,weight}]}` |
| pd | `pd:global` | `{pd_markers:[...], contrast_summary, actionable_hypothesis}` |

- `framework` 답안은 Pydantic(`FrameworkRating`)으로 검증된다 — 필수 필드 누락 시 해당 신호는 `None`(무시).
- `cluster_ref`는 `ex_clusters` 통제어휘 8개 code 중 하나여야 한다(환각 코드 거부).
- 인과 task는 클러스터 대표(centroid) 신호에 대해서만 생성된다.

예시: [`examples/llm_answers.example.json`](examples/llm_answers.example.json)

## 산출 → 프론트엔드
배치가 만든 `out/ex_payload_<run_id>.json`을 프론트엔드(`frontend/`)가 읽어
**Framework Lens**(레이더·히트맵)·**Causal Map**(react-flow)·Weak Signals를 렌더한다.
즉 수동 답안 → 배치 → 화면까지 그대로 이어진다.

## 운영 위생
- 답안은 **본문 근거에 충실**하게. 근거가 약하면 비워둔다(추측 금지) — 설계서의 evidence/rationale·감사 가능성 원칙.
- 소표본(n≈55)에서 클러스터·평정은 '확정'이 아니라 '가설'. 사람 검토 게이트와 함께 다룬다.
- 운영자가 일부 신호만 답해도 안전하다(부분 적재). 답 없는 신호는 그 단계만 비워진다.
