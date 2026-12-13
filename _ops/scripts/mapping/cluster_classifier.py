import os
import json
import logging
from dotenv import load_dotenv

from llm.manual_store import load_manual_store

load_dotenv()
logger = logging.getLogger(__name__)

# bp_signal seeds/ex_clusters.sql 의 통제어휘(8-클러스터, 3-레이어)와 정합.
# cluster_ref(=ex_clusters.code)로 적재되므로 코드 문자열을 정확히 일치시킨다.
EX_CLUSTERS = [
    ("energy_survival_01", "energy_survival", "물리적 작업 환경 및 처우", ["JD-R"]),
    ("energy_survival_02", "energy_survival", "업무 과중 및 번아웃 리스크", ["JD-R", "SDT"]),
    ("direction_meaning_01", "direction_meaning", "업무 가치 및 목적 의식", ["SDT"]),
    ("direction_meaning_02", "direction_meaning", "성장 기회 및 커리어 비전", ["SDT"]),
    ("direction_meaning_03", "direction_meaning", "전략 방향성 정렬(Alignment)", ["POS"]),
    ("relationship_trust_01", "relationship_trust", "직속 리더십 및 심리적 안전감", ["LMX", "SDT"]),
    ("relationship_trust_02", "relationship_trust", "동료 협업 및 조직 내 신뢰", ["POS"]),
    ("relationship_trust_03", "relationship_trust", "공정성 및 보상 신뢰도", ["POS"]),
]
EX_CLUSTER_CODES = {c[0] for c in EX_CLUSTERS}


class ClusterClassifier:
    """신호를 EX 8-클러스터 통제어휘 중 하나로 코딩한다.

    설계상 현 규모(약 50건)에서는 데이터 주도 HDBSCAN보다 LLM의 per-signal
    8-vocab 코딩이 안정적이다(INTEGRATION_PLAN §2). LLM이 없으면 코드를 날조하지
    않고 None을 반환한다.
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
            if store.count("cluster") > 0:
                self.store = store
                self.available = True
                self.mode = "manual"
            else:
                self.available = False
                self.mode = "off"

    @staticmethod
    def catalog():
        return "\n".join(
            f"- {code} ({layer}): {label}" for code, layer, label, _ in EX_CLUSTERS
        )

    @staticmethod
    def build_prompt(text):
        return f"""다음 BP 신호를 아래 EX 8-클러스터 통제어휘 중 가장 적합한 **하나**로 분류하십시오.
표면 현상이 아니라 근본 원인 차원으로 코딩하십시오.

[통제어휘]
{ClusterClassifier.catalog()}

[신호]
"{text}"

반드시 다음 JSON만 출력하십시오. code는 위 목록의 code와 정확히 일치해야 합니다.
{{ "cluster_ref": "<code>", "confidence": 0.0, "rationale": "선택 근거" }}
"""

    def _coerce(self, parsed):
        code = parsed.get("cluster_ref")
        if code not in EX_CLUSTER_CODES:  # 환각/미정의 코드 거부
            logger.warning("미정의 cluster_ref 무시: %r", code)
            return None
        conf = parsed.get("confidence")
        return {
            "cluster_ref": code,
            "confidence": conf if isinstance(conf, (int, float)) else None,
            "rationale": parsed.get("rationale", ""),
        }

    def classify(self, text, signal_id=None):
        """신호 텍스트 → (cluster_ref, confidence, rationale) 또는 None."""
        if not self.available or not text or not text.strip():
            return None

        if self.mode == "manual":
            ans = self.store.get("cluster", signal_id)
            return self._coerce(ans) if ans else None

        prompt = self.build_prompt(text)
        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=300,
                messages=[{"role": "user", "content": prompt}],
            )
            content = response.content[0].text
            parsed = json.loads(content[content.find("{"): content.rfind("}") + 1])
            return self._coerce(parsed)
        except (json.JSONDecodeError, IndexError) as e:
            logger.warning("클러스터 분류 파싱 실패: %s", e)
            return None
        except Exception as e:
            logger.warning("클러스터 분류 LLM 호출 실패: %s", e)
            return None
