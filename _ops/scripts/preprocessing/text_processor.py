import re
import pandas as pd

class TextProcessor:
    def __init__(self):
        pass

    def clean_text(self, text):
        if not text or pd.isna(text):
            return ""
        # 무의미한 값 제거 (설계서 2.1 참고)
        if text.strip() in [".", "test222", "test"]:
            return ""
        return text.strip()

    def process_signal(self, row):
        """
        설계서 2.1: 화자 분리 및 전처리
        - summary: 현장 진술
        - opinions: BP의 해석층
        """
        summary = self.clean_text(row.get('summary', ''))
        opinions = self.clean_text(row.get('opinions', ''))

        # bp_reports.id 보존 → 적재 시 enrichment.report_id로 사용(없으면 None)
        processed = {
            'id': row.get('id'),
            'summary': summary,
            'opinions': opinions,
            'combined_text': f"{summary} {opinions}".strip()
        }
        return processed

    def split_sentences(self, text):
        """
        설계서 2.1: 한 신호에 복수 주제가 섞이면 문장군 단위로 분할
        (추후 정교화 예정)
        """
        if not text:
            return []
        sentences = re.split(r'(?<=[.!?])\s+', text)
        return [s.strip() for s in sentences if len(s.strip()) > 5]
