import pandas as pd
import numpy as np

class CrossMapper:
    def __init__(self):
        # 설계서 2.4: 3-레이어 후보
        self.layers = {
            'Energy & Survival': ['demand', 'resource', 'burnout_risk', 'perceived_org_support'],
            'Direction & Meaning': ['autonomy', 'competence', 'growth_stagnation'], # growth 등은 확장 가능
            'Relationship & Trust': ['relatedness', 'leader_member_exchange']
        }

    def aggregate_clusters(self, df):
        """
        클러스터별 프레임워크 점수 집계 (평균)
        df는 'cluster_label'과 프레임워크 점수 컬럼들을 포함해야 함
        """
        # 프레임워크 점수 컬럼 리스트 추출 (flattened keys)
        score_cols = [col for col in df.columns if any(p in col for p in ['sdt_', 'ldx_', 'pos_', 'jdr_'])]

        cluster_profile = df.groupby('cluster_label')[score_cols].mean()
        return cluster_profile

    def map_to_layers(self, cluster_profile):
        """
        설계서 2.4: 귀납 클러스터를 3-레이어에 귀속
        """
        mapping_result = {}

        for cluster_id, scores in cluster_profile.iterrows():
            # 각 레이어별 대표 점수 계산
            layer_scores = {
                'Energy & Survival': scores.get('jdr_demand', 0) * 0.5 + scores.get('jdr_burnout_risk', 0) * 0.5,
                'Direction & Meaning': 1.0 - scores.get('sdt_autonomy', 0.5), # 결핍 관점
                'Relationship & Trust': 1.0 - scores.get('ldx_leader_member_exchange', 0.5)
            }

            # 가장 점수가 높은(결핍이나 부하가 심한) 레이어를 주 레이어로 선정
            primary_layer = max(layer_scores, key=layer_scores.get)
            mapping_result[cluster_id] = {
                'primary_layer': primary_layer,
                'profile': layer_scores
            }

        return mapping_result

    def interpret_cluster(self, cluster_id, layer_info, top_keywords):
        """
        클러스터에 대한 최종 해석 생성
        """
        layer = layer_info['primary_layer']
        interpretation = f"이 클러스터는 '{layer}' 레이어에 주로 속하며, "
        if layer == 'Energy & Survival':
            interpretation += "과부하 및 소진 위험이 관찰됩니다."
        elif layer == 'Direction & Meaning':
            interpretation += "업무의 의미 상실이나 성장 정체가 핵심입니다."
        else:
            interpretation += "리더십이나 팀 내 신뢰 관계 이슈가 지배적입니다."

        return interpretation
