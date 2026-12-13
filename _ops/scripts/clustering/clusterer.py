import numpy as np
from sklearn.metrics.pairwise import cosine_similarity


class InsightClusterer:
    """차원 축소 + 밀도 기반 클러스터링.

    UMAP / hdbscan 패키지가 설치되어 있으면 그것을 사용하고, 없으면
    scikit-learn(TruncatedSVD + sklearn.cluster.HDBSCAN)으로 폴백한다.
    어느 경로든 결과는 결정론적(random_state=42)이며 소표본(약 50건)에서도
    동작하도록 파라미터를 방어적으로 보정한다.
    """

    def __init__(self, n_neighbors=10, min_cluster_size=3, min_dist=0.0):
        self.n_neighbors = n_neighbors
        self.min_cluster_size = min_cluster_size
        self.min_dist = min_dist
        self.reducer = None
        self.clusterer = None
        self.reducer_backend = None
        self.cluster_backend = None

    def reduce_dimensions(self, embeddings):
        """설계서 2.2: 고차원 임베딩 -> 5차원(소표본 시 축소) 축소."""
        embeddings = np.asarray(embeddings, dtype=np.float64)
        n_samples = embeddings.shape[0]
        if n_samples <= 2:
            self.reducer_backend = "none"
            return embeddings

        n_components = min(5, n_samples - 1)
        # 임베딩 차원이 이미 목표 차원 이하면 축소 불필요(SVD 제약 위반 방지)
        if embeddings.shape[1] <= n_components:
            self.reducer_backend = "none"
            return embeddings

        try:
            import umap

            current_n_neighbors = max(2, min(self.n_neighbors, n_samples - 1))
            self.reducer = umap.UMAP(
                n_neighbors=current_n_neighbors,
                min_dist=self.min_dist,
                n_components=n_components,
                metric="cosine",
                random_state=42,
            )
            self.reducer_backend = "umap"
            return self.reducer.fit_transform(embeddings)
        except Exception:
            # UMAP 미설치 또는 실패 시 TruncatedSVD로 폴백
            from sklearn.decomposition import TruncatedSVD

            n_components = min(n_components, embeddings.shape[1] - 1)
            n_components = max(1, n_components)
            self.reducer = TruncatedSVD(n_components=n_components, random_state=42)
            self.reducer_backend = "truncated_svd"
            return self.reducer.fit_transform(embeddings)

    def cluster(self, reduced_embeddings):
        """설계서 2.2: HDBSCAN 밀도 기반 클러스터링(클러스터 수 미지정)."""
        reduced_embeddings = np.asarray(reduced_embeddings, dtype=np.float64)
        # 표본이 min_cluster_size보다 적으면 HDBSCAN이 크래시하므로 전부 노이즈 처리
        if reduced_embeddings.shape[0] < self.min_cluster_size:
            self.cluster_backend = "none"
            return np.full(reduced_embeddings.shape[0], -1, dtype=np.int32)

        try:
            import hdbscan

            self.clusterer = hdbscan.HDBSCAN(
                min_cluster_size=self.min_cluster_size,
                metric="euclidean",
                prediction_data=True,
            )
            self.cluster_backend = "hdbscan"
        except Exception:
            from sklearn.cluster import HDBSCAN as SkHDBSCAN

            self.clusterer = SkHDBSCAN(
                min_cluster_size=self.min_cluster_size,
                metric="euclidean",
            )
            self.cluster_backend = "sklearn_hdbscan"

        return self.clusterer.fit_predict(reduced_embeddings)

    def get_centroids(self, embeddings, labels):
        """각 클러스터의 대표 신호(centroid 최근접) 인덱스 추출."""
        embeddings = np.asarray(embeddings, dtype=np.float64)
        labels = np.asarray(labels)
        centroids = {}

        for label in set(labels.tolist()):
            if label == -1:
                continue  # 노이즈 제외

            cluster_indices = np.where(labels == label)[0]
            cluster_embeddings = embeddings[cluster_indices]
            centroid = np.mean(cluster_embeddings, axis=0)

            similarities = cosine_similarity([centroid], cluster_embeddings)[0]
            closest_idx = int(cluster_indices[np.argmax(similarities)])
            centroids[int(label)] = closest_idx

        return centroids
