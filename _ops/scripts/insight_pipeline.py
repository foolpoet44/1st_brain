import numpy as np
import pandas as pd
from preprocessing.text_processor import TextProcessor
from clustering.embedder import TextEmbedder
from clustering.clusterer import InsightClusterer
from evaluation.framework_evaluator import FrameworkEvaluator
from mapping.cross_mapper import CrossMapper
from mapping.cluster_classifier import ClusterClassifier
from insights.insight_engine import InsightEngine


class InsightPipeline:
    """EX Insight Mining 분석 엔진 (단계 ①~⑥).

    bp_signal의 Triage 에이전트(프롬프트)가 호출하는 배치 분석 엔진. 산출물은
    InsightExporter가 bp_signal 적재 계약(run_id/insights/enrichments)으로 변환한다.
    (이전 명칭 TriageAgent — bp_signal/agents/triage_agent.md 와의 이름 충돌 해소를 위해 개명)
    """

    def __init__(self):
        self.processor = TextProcessor()
        self.embedder = TextEmbedder()
        self.clusterer = InsightClusterer()
        self.evaluator = FrameworkEvaluator()
        self.mapper = CrossMapper()
        self.classifier = ClusterClassifier()
        self.insight_engine = InsightEngine()

    def _backends(self):
        return {
            "embedder": self.embedder.mode,
            "reducer": self.clusterer.reducer_backend,
            "clusterer": self.clusterer.cluster_backend,
            "llm_available": self.evaluator.available,
            "llm_mode": getattr(self.evaluator, "mode", "off"),
        }

    def _empty_result(self):
        return {
            "processed_data": pd.DataFrame(columns=["id", "combined_text", "cluster_label"]),
            "cluster_labels": [],
            "cluster_mapping": {},
            "evaluations": [],
            "causal_chains": {},
            "centroids": {},
            "novelty": [],
            "positive_deviance": None,
            "backends": self._backends(),
        }

    def run_pipeline(self, signals_df):
        if signals_df.empty:
            return self._empty_result()

        print(f"Starting Insight Pipeline for {len(signals_df)} signals...")

        # 1. 전처리 — 인덱스를 0-based 연속으로 정렬해 이후 .loc 정합성 보장
        signals_df = signals_df.reset_index(drop=True)
        processed_data = signals_df.apply(
            self.processor.process_signal, axis=1, result_type="expand"
        ).reset_index(drop=True)
        texts = processed_data["combined_text"].tolist()
        ids = processed_data["id"].tolist()  # 수동 LLM 답안 주입 키(signal_id)
        # 적재 계약용 원천 메타 보존
        if "risk_level" in signals_df.columns:
            processed_data["risk_level"] = signals_df["risk_level"]

        # 2. 임베딩 및 클러스터링 (Step 1) — API 키 없으면 오프라인 임베딩
        embeddings = self.embedder.embed_texts(texts)
        embeddings_arr = np.asarray(embeddings)
        reduced = self.clusterer.reduce_dimensions(embeddings)
        labels = self.clusterer.cluster(reduced)
        processed_data["cluster_label"] = labels

        # 3. 프레임워크 평정 (Step 2) — LLM 필요. 미가용이면 건너뜀.
        evaluations = [None] * len(texts)
        if self.evaluator.available:
            for i, text in enumerate(texts):
                evaluations[i] = self.evaluator.evaluate_signal(text, signal_id=ids[i])
            for i, eval_res in enumerate(evaluations):
                if eval_res:
                    for framework, scores in eval_res.items():
                        if isinstance(scores, dict):
                            for dim, score in scores.items():
                                processed_data.loc[i, f"{framework}_{dim}"] = score

        # 3.5 8-vocab 코딩 (Step ① 보강) — LLM 필요. 현 규모에선 HDBSCAN보다 안정적.
        if self.classifier.available:
            refs = []
            for i, text in enumerate(texts):
                res = self.classifier.classify(text, signal_id=ids[i])
                refs.append(res["cluster_ref"] if res else None)
            processed_data["cluster_ref"] = refs

        # 4. 교차 매핑 (Step 3) — 평정 점수가 있을 때만 의미 있음
        mapping_info = {}
        if self.evaluator.available and any(evaluations):
            cluster_profile = self.mapper.aggregate_clusters(processed_data)
            mapping_info = self.mapper.map_to_layers(cluster_profile)

        # 5. 인과 추출 (Step 4) — 대표 신호별, LLM 필요
        centroids = self.clusterer.get_centroids(embeddings_arr, labels)
        causal_results = {}
        if self.insight_engine.available:
            for label, idx in centroids.items():
                causal_results[label] = self.insight_engine.extract_causal_chain(
                    texts[idx], signal_id=ids[idx]
                )

        # 6. 약신호 신규성 탐지 (Step 5) — LLM 불필요, leave-one-out 거리
        novelty_results = self._detect_novelty_all(embeddings_arr)

        # 7. Positive Deviance 대조 (Step 6) — risk_level 기반 군 대조, LLM 필요
        pd_result = None
        if self.insight_engine.available and "risk_level" in signals_df.columns:
            pd_result = self._run_positive_deviance(signals_df, texts)

        print("Insight Pipeline completed.")

        return {
            "processed_data": processed_data,
            "cluster_labels": labels,
            "cluster_mapping": mapping_info,
            "evaluations": evaluations,
            "causal_chains": causal_results,
            "centroids": centroids,
            "novelty": novelty_results,
            "positive_deviance": pd_result,
            "backends": self._backends(),
        }

    def _detect_novelty_all(self, embeddings_arr):
        """각 신호를 나머지 전체와 비교한 leave-one-out 신규성 점수."""
        results = []
        n = embeddings_arr.shape[0]
        for i in range(n):
            others = np.delete(embeddings_arr, i, axis=0)
            results.append(self.insight_engine.detect_novelty(embeddings_arr[i], others))
        return results

    def _run_positive_deviance(self, signals_df, texts):
        risk = signals_df["risk_level"].astype(str).str.upper()
        pd_idx = signals_df.index[risk.isin(["LOW"])].tolist()
        risk_idx = signals_df.index[risk.isin(["HIGH", "CRITICAL"])].tolist()
        if not pd_idx or not risk_idx:
            return None
        pd_texts = [texts[i] for i in pd_idx[:5]]
        risk_texts = [texts[i] for i in risk_idx[:5]]
        return self.insight_engine.analyze_positive_deviance(pd_texts, risk_texts)
