"""
Embedding Provider Factory.
Dispenses configured vector embedding provider.
"""

from backend.app.core.config import settings
from backend.app.rag.embeddings.base import EmbeddingProvider
from backend.app.rag.embeddings.local_embedding import LocalSemanticEmbedding

_provider_instance = None


def get_embedding_provider() -> EmbeddingProvider:
    global _provider_instance
    if _provider_instance is None:
        _provider_instance = LocalSemanticEmbedding(dimension=settings.EMBEDDING_DIMENSION)
    return _provider_instance
