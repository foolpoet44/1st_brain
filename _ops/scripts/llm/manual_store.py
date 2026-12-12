"""수동 LLM 운영(operation) 답안 저장소.

ANTHROPIC_API_KEY가 없을 때, LLM 평정/인과/PD 단계를 **Claude Code 운영자가 수동으로**
수행한 결과(answers)를 읽어 API 호출을 대체한다. 답안은 signal_id 기준으로 키잉되어
배치 run이 바뀌어도(=run_id가 달라도) 재사용된다(신호 id는 안정적).

흐름:
    1) python scripts/export_llm_tasks.py  → out/llm_tasks_<run_id>.json (할 일 + 프롬프트)
    2) Claude Code 운영자가 각 task를 수행해 out/llm_answers_<run_id>.json 작성
    3) run_batch.py 가 이 저장소를 통해 답안을 주입 → 평정/인과/PD가 채워진 페이로드 생성

답안 파일 형식:
    { "run_id": "...", "answers": { "<kind>:<signal_id|global>": {<결과 JSON>}, ... } }

키 규약: framework:<id> · cluster:<id> · causal:<id> · pd:global
경로 결정: 환경변수 EX_LLM_ANSWERS 우선, 없으면 out/llm_answers_*.json 중 최신.
"""

import os
import glob
import json
import logging

logger = logging.getLogger(__name__)

OUT_DIR = "out"


class ManualLLMStore:
    def __init__(self, answers=None, path=None):
        self._answers = answers or {}
        self.path = path

    @property
    def available(self):
        return len(self._answers) > 0

    def get(self, kind, signal_id=None):
        key = f"{kind}:{signal_id}" if signal_id is not None else f"{kind}:global"
        return self._answers.get(key)

    def count(self, kind):
        prefix = f"{kind}:"
        return sum(1 for k in self._answers if k.startswith(prefix))


def _discover_path():
    env = os.getenv("EX_LLM_ANSWERS")
    if env:
        return env if os.path.exists(env) else None
    files = sorted(glob.glob(os.path.join(OUT_DIR, "llm_answers_*.json")))
    return files[-1] if files else None


def load_manual_store(path=None):
    """답안 파일을 로드한다(없으면 빈 저장소). 매 호출 시 디스크에서 재로딩."""
    path = path or _discover_path()
    answers = {}
    if path and os.path.exists(path):
        try:
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
            answers = data.get("answers", {}) if isinstance(data, dict) else {}
        except (json.JSONDecodeError, OSError) as e:
            logger.warning("수동 LLM 답안 로드 실패(%s): %s", path, e)
    return ManualLLMStore(answers, path)
