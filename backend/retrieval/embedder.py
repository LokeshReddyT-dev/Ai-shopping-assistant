"""Pluggable offline embedding engine for TrustCart (SentenceTransformer or TF-IDF + SVD)."""

from __future__ import annotations

from pathlib import Path
from typing import Sequence

import numpy as np
from sklearn.decomposition import TruncatedSVD
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import normalize


class OfflineEmbedder:
    """Produces L2-normalized float32 dense embeddings for FAISS IndexFlatIP."""

    def __init__(self, model_path: str | Path | None = None, dim: int = 128) -> None:
        self.model_path = Path(model_path) if model_path else None
        self.dim = dim
        self._st_model = None
        self._vectorizer: TfidfVectorizer | None = None
        self._svd: TruncatedSVD | None = None
        self.backend_name = "TF-IDF + LSA Dense Embedder (Offline)"

        if self.model_path and self.model_path.exists():
            try:
                from sentence_transformers import SentenceTransformer  # type: ignore

                self._st_model = SentenceTransformer(str(self.model_path), local_files_only=True)
                self.backend_name = f"SentenceTransformer ({self.model_path.name})"
            except Exception:
                self._st_model = None

    def fit(self, corpus: Sequence[str]) -> None:
        if self._st_model is not None:
            return
        self._vectorizer = TfidfVectorizer(
            lowercase=True,
            ngram_range=(1, 2),
            sublinear_tf=True,
            max_features=8000,
        )
        tfidf_matrix = self._vectorizer.fit_transform(corpus)
        n_components = min(self.dim, max(2, tfidf_matrix.shape[1] - 1), max(2, tfidf_matrix.shape[0] - 1))
        self._svd = TruncatedSVD(n_components=n_components, n_iter=2, random_state=42)
        self._svd.fit(tfidf_matrix)

    def encode(self, texts: Sequence[str]) -> np.ndarray:
        if self._st_model is not None:
            vecs = self._st_model.encode(list(texts), normalize_embeddings=True, convert_to_numpy=True)
            return np.asarray(vecs, dtype=np.float32)

        if self._vectorizer is None or self._svd is None:
            raise RuntimeError("OfflineEmbedder must be fitted on corpus before encoding.")

        tfidf = self._vectorizer.transform(texts)
        dense = self._svd.transform(tfidf)
        normed = normalize(dense, norm="l2")
        return np.asarray(normed, dtype=np.float32)
