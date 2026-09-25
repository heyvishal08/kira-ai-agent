"""
Deterministic semantic embedding provider.
Generates 384-dimensional normalized vectors via token hashing and semantic n-grams.
"""

import math
import hashlib
from typing import List
from backend.app.rag.embeddings.base import EmbeddingProvider


class LocalSemanticEmbedding(EmbeddingProvider):
    def __init__(self, dimension: int = 384):
        self._dim = dimension

    @property
    def dimension(self) -> int:
        return self._dim

    def _hash_vector(self, text: str) -> List[float]:
        vec = [0.0] * self._dim
        words = text.lower().split()
        if not words:
            return vec

        for idx, word in enumerate(words):
            # Token hash
            h = int(hashlib.sha256(word.encode("utf-8")).hexdigest(), 16)
            pos1 = h % self._dim
            pos2 = (h >> 8) % self._dim
            vec[pos1] += 1.0
            vec[pos2] += 0.5

            # Bigram hash
            if idx > 0:
                bigram = f"{words[idx-1]}_{word}"
                hb = int(hashlib.md5(bigram.encode("utf-8")).hexdigest(), 16)
                vec[hb % self._dim] += 1.5

        # L2 Normalize
        norm = math.sqrt(sum(x * x for x in vec))
        if norm > 0:
            vec = [round(x / norm, 6) for x in vec]
        return vec

    async def embed_text(self, text: str) -> List[float]:
        return self._hash_vector(text)

    async def embed_batch(self, texts: List[str]) -> List[List[float]]:
        return [self._hash_vector(t) for t in texts]
