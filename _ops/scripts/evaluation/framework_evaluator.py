import os
import json
import logging
from dotenv import load_dotenv
from pydantic import BaseModel, Field, ValidationError
from typing import Dict

from llm.manual_store import load_manual_store

load_dotenv()
logger = logging.getLogger(__name__)


class FrameworkRating(BaseModel):
    sdt: Dict[str, float] = Field(..., description="Self-Determination Theory: autonomy, competence, relatedness")
    ldx: Dict[str, float] = Field(..., description="Leader-Member Exchange")
    pos: Dict[str, float] = Field(..., description="Perceived Organizational Support")
    jdr: Dict[str, float] = Field(..., description="Job Demand-Resources: demand, resource, burnout_risk")
    evidence: str = Field(..., description="Textual evidence from the signal")
    rationale: str = Field(..., description="Reasoning for the scores")


class FrameworkEvaluator:
    """설계서 2.3: LLM 기반 조직심리 프레임워크 평정.

    실행 모드(mode):
        'api'    ANTHROPIC_API_KEY 로 LLM 직접 호출
        'manual' 키가 없을 때, Claude Code 운영자가 수동 작성한 답안(out/llm_answers_*.json) 주입
        'off'    키도 수동 답안도 없음 → 평정 수행 안 함(가짜 점수 생성 금지)
    """

    def __init__(self, model="claude-3-5-sonnet-20240620"):
        self.model = model
        self.store = None
        api_key = os.getenv("ANTHROPIC_API_KEY")
        if api_key:
            from anthropic import Anthropic
            self.client = Anthropic(api_key=api_key)
            self.available = True
            self.mode = "api"
        else:
            self.client = None
            store = load_manual_store()
            if store.count("framework") > 0:
                self.store = store
                self.available = True
                self.mode = "manual"
            else:
                self.available = False
                self.mode = "off"

    @staticmethod
    def build_prompt(text):
        return f"""
        당신은 조직심리학자입니다. 다음의 BP 신호(텍스트)를 읽고 4가지 조직심리 프레임워크 차원에서 평정하십시오.
        모든 점수는 0.0에서 1.0 사이의 실수여야 합니다.

        프레임워크:
        1. SDT (자기결정이론): 자율성(autonomy), 유능성(competence), 관계성(relatedness)
        2. LMX (리더-구성원 교환관계): leader_member_exchange
        3. POS (지각된 조직지원): perceived_org_support
        4. JD-R (직무요구-자원 모델): 직무요구(demand), 자원(resource), 번아웃 위험(burnout_risk)

        텍스트:
        "{text}"

        반드시 다음 JSON 스키마를 준수하여 출력하십시오:
        {{
          "sdt": {{ "autonomy": 0.0, "competence": 0.0, "relatedness": 0.0 }},
          "ldx": {{ "leader_member_exchange": 0.0 }},
          "pos": {{ "perceived_org_support": 0.0 }},
          "jdr": {{ "demand": 0.0, "resource": 0.0, "burnout_risk": 0.0 }},
          "evidence": "본문 근거",
          "rationale": "평정 이유"
        }}
        """

    def _validate(self, parsed):
        try:
            return FrameworkRating(**parsed).model_dump()
        except ValidationError as e:
            logger.warning("프레임워크 평정 스키마 검증 실패: %s", e)
            return None

    def evaluate_signal(self, text, signal_id=None):
        if not self.available:
            return None

        if self.mode == "manual":
            ans = self.store.get("framework", signal_id)
            return self._validate(ans) if ans else None

        prompt = self.build_prompt(text)

        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=1000,
                messages=[{"role": "user", "content": prompt}],
            )
            content = response.content[0].text
            json_start = content.find("{")
            json_end = content.rfind("}") + 1
            parsed = json.loads(content[json_start:json_end])
            # Pydantic으로 스키마 검증(정의해 두고 쓰지 않던 모델을 실제 사용)
            return self._validate(parsed)
        except (json.JSONDecodeError, ValidationError) as e:
            logger.warning("프레임워크 평정 파싱/검증 실패: %s", e)
            return None
        except Exception as e:  # API/네트워크 오류
            logger.warning("프레임워크 평정 LLM 호출 실패: %s", e)
            return None
