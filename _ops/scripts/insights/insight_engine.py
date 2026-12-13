import os
import json
import logging
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from dotenv import load_dotenv

from llm.manual_store import load_manual_store

load_dotenv()
logger = logging.getLogger(__name__)


class InsightEngine:
    """설계서 2.5~2.7: 인과 추출 / 신규성 탐지 / Positive Deviance 대조.

    신규성 탐지(detect_novelty)는 임베딩 거리 계산이라 API 키 없이 동작한다.
    인과 추출/PD 대조는 LLM이 필요하므로 ANTHROPIC_API_KEY가 없으면 None을
    반환한다(가짜 결과를 만들지 않는다).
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
            if store.count("causal") > 0 or store.count("pd") > 0:
                self.store = store
                self.available = True
                self.mode = "manual"
            else:
                self.available = False
                self.mode = "off"

    @staticmethod
    def build_causal_prompt(text):
        return f"""
        다음 BP 신호에서 사건의 인과 관계를 추출하십시오.
        결과는 'chain' (순차적 리스트)과 'edges' (노드 간 연결)로 구성된 JSON이어야 합니다.

        텍스트:
        "{text}"

        예시 출력:
        {{
          "chain": ["인력 공백", "과부하", "이탈"],
          "edges": [
            {{"src": "인력 공백", "dst": "과부하", "relation": "causal", "weight": 0.9}},
            {{"src": "과부하", "dst": "이탈", "relation": "causal", "weight": 0.8}}
          ]
        }}
        """

    @staticmethod
    def build_pd_prompt(pd_signals, risk_signals):
        return f"""
        다음 두 그룹의 텍스트를 대조 분석하십시오.
        그룹 A (Positive Deviance): 건강한 조직의 언어
        그룹 B (Risk): 위험 징후가 있는 조직의 언어

        무엇이 부족한가가 아니라, 그룹 A에서 '무엇이 작동하고 있는지'를 마커(pd_marker)로 추출하십시오.

        그룹 A:
        {pd_signals}

        그룹 B:
        {risk_signals}

        출력 형식:
        {{
          "pd_markers": ["특징1", "특징2"],
          "contrast_summary": "대조 요약",
          "actionable_hypothesis": "처방 가설"
        }}
        """

    def extract_causal_chain(self, text, signal_id=None):
        """설계서 2.5: LLM 인과 사슬 추출."""
        if not self.available:
            return None

        if self.mode == "manual":
            return self.store.get("causal", signal_id)

        prompt = self.build_causal_prompt(text)
        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=1000,
                messages=[{"role": "user", "content": prompt}],
            )
            content = response.content[0].text
            json_start = content.find("{")
            json_end = content.rfind("}") + 1
            return json.loads(content[json_start:json_end])
        except (json.JSONDecodeError, IndexError) as e:
            logger.warning("인과 추출 파싱 실패: %s", e)
            return None
        except Exception as e:
            logger.warning("인과 추출 LLM 호출 실패: %s", e)
            return None

    def detect_novelty(self, new_embedding, historical_embeddings, threshold=0.3):
        """설계서 2.6: 약신호 신규성 탐지(임베딩 거리 기반, LLM 불필요)."""
        historical = np.asarray(historical_embeddings)
        if historical.size == 0:
            return {"novelty_score": 1.0, "is_novel": True}

        similarities = cosine_similarity([new_embedding], historical)[0]
        max_sim = float(np.max(similarities))
        novelty_score = 1.0 - max_sim

        return {
            "novelty_score": float(novelty_score),
            "is_novel": bool(novelty_score > threshold),
        }

    def analyze_positive_deviance(self, pd_signals, risk_signals):
        """설계서 2.7: Positive Deviance 대조 분석."""
        if not self.available:
            return None

        if self.mode == "manual":
            return self.store.get("pd")

        prompt = self.build_pd_prompt(pd_signals, risk_signals)
        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=1500,
                messages=[{"role": "user", "content": prompt}],
            )
            content = response.content[0].text
            json_start = content.find("{")
            json_end = content.rfind("}") + 1
            return json.loads(content[json_start:json_end])
        except (json.JSONDecodeError, IndexError) as e:
            logger.warning("PD 대조 분석 파싱 실패: %s", e)
            return None
        except Exception as e:
            logger.warning("PD 대조 분석 LLM 호출 실패: %s", e)
            return None
