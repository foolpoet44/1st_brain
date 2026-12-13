import os
from dotenv import load_dotenv

load_dotenv()


class TextEmbedder:
    """텍스트 임베딩 생성기.

    OPENAI_API_KEY가 설정되어 있으면 OpenAI 임베딩(1536d)을 사용하고,
    없으면 오프라인 TF-IDF(char n-gram) + SVD 기반 결정론적 임베딩으로
    폴백한다. 폴백 모드는 의미 정밀도는 낮지만 API 키 없이도 파이프라인이
    실제 데이터로 끝까지 돌아가게 한다(소표본 PoC 목적).
    """

    def __init__(self, model="text-embedding-3-small"):
        self.model = model
        api_key = os.getenv("OPENAI_API_KEY")
        if api_key:
            from openai import OpenAI
            self.client = OpenAI(api_key=api_key)
            self.mode = "openai"
        else:
            self.client = None
            self.mode = "offline-tfidf"

    def embed_texts(self, texts):
        if not texts:
            return []

        # 빈 문자열 처리
        texts = [t if t and t.strip() else " " for t in texts]

        if self.mode == "openai":
            return self._embed_openai(texts)
        return self._embed_offline(texts)

    def _embed_openai(self, texts):
        response = self.client.embeddings.create(input=texts, model=self.model)
        return [data.embedding for data in response.data]

    def _embed_offline(self, texts):
        """한국어에 강건하도록 문자 n-gram TF-IDF 후 SVD로 밀집 벡터화."""
        import numpy as np
        from sklearn.feature_extraction.text import TfidfVectorizer
        from sklearn.decomposition import TruncatedSVD

        n = len(texts)
        vectorizer = TfidfVectorizer(
            analyzer="char_wb", ngram_range=(2, 4), min_df=1
        )
        tfidf = vectorizer.fit_transform(texts)

        # SVD 목표 차원은 표본/어휘 크기에 맞춰 안전하게 제한.
        # 차원이 부족하면(표본 1건 또는 어휘 1개) TF-IDF 밀집 행렬을 그대로 반환.
        max_components = min(100, n - 1, tfidf.shape[1] - 1)
        if max_components < 1:
            return tfidf.toarray().tolist()

        svd = TruncatedSVD(n_components=max_components, random_state=42)
        dense = svd.fit_transform(tfidf)
        return dense.astype(np.float32).tolist()
