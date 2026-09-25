"""
Embedding Provider Abstraction for RAGForge.
Ensures vector representation logic is isolated and swappable.
"""

from abc import ABC, abstractmethod
from typing import List


class EmbeddingProvider(ABC):
    @property
    @abstractmethod
    def dimension(self) -> int:
        """Returns the dimensionality of the embedding vectors."""
        pass

    @abstractmethod
    async def embed_text(self, text: str) -> List[float]:
        """Generates a normalized embedding vector for a single text chunk."""
        pass

    @abstractmethod
    async def embed_batch(self, texts: List[str]) -> List[List[float]]:
        """Generates normalized embedding vectors for a list of text chunks."""
        pass
