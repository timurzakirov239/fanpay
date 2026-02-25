"""Embedding provider interface and implementations."""

from __future__ import annotations

import random
from abc import ABC, abstractmethod

from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger("rag.embeddings")


class EmbeddingProvider(ABC):
    """Abstract base class for embedding providers."""

    @abstractmethod
    async def embed(self, text: str) -> list[float]:
        """Generate embedding vector for a text string."""
        ...

    @abstractmethod
    async def embed_batch(self, texts: list[str]) -> list[list[float]]:
        """Generate embedding vectors for a batch of texts."""
        ...


class MockEmbeddingProvider(EmbeddingProvider):
    """Returns deterministic pseudo-random vectors for testing the pipeline."""

    def __init__(self, dim: int = settings.EMBEDDINGS_DIM):
        self.dim = dim

    async def embed(self, text: str) -> list[float]:
        # Use text hash as seed for deterministic output
        rng = random.Random(hash(text))
        return [rng.uniform(-1, 1) for _ in range(self.dim)]

    async def embed_batch(self, texts: list[str]) -> list[list[float]]:
        return [await self.embed(t) for t in texts]


# TODO: Implement LocalEmbeddingProvider using sentence-transformers
# class LocalEmbeddingProvider(EmbeddingProvider):
#     def __init__(self, model_name="all-MiniLM-L6-v2"):
#         from sentence_transformers import SentenceTransformer
#         self.model = SentenceTransformer(model_name)
#
#     async def embed(self, text: str) -> list[float]:
#         return self.model.encode(text).tolist()
#
#     async def embed_batch(self, texts: list[str]) -> list[list[float]]:
#         return self.model.encode(texts).tolist()


def get_embedding_provider() -> EmbeddingProvider:
    """Factory: return the configured embedding provider."""
    if settings.EMBEDDINGS_PROVIDER == "mock":
        logger.info("using_mock_embeddings", dim=settings.EMBEDDINGS_DIM)
        return MockEmbeddingProvider(dim=settings.EMBEDDINGS_DIM)
    # elif settings.EMBEDDINGS_PROVIDER == "local":
    #     return LocalEmbeddingProvider()
    else:
        logger.warning("unknown_provider", provider=settings.EMBEDDINGS_PROVIDER, msg="Falling back to mock")
        return MockEmbeddingProvider(dim=settings.EMBEDDINGS_DIM)
