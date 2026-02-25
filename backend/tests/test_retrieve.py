"""Unit tests for RAG embeddings + retrieve (mock)."""

import pytest

from app.rag.embeddings import MockEmbeddingProvider, get_embedding_provider
from app.core.config import settings


class TestMockEmbeddings:
    """Tests for MockEmbeddingProvider."""

    @pytest.mark.asyncio
    async def test_embed_returns_correct_dimension(self):
        """Embedding vector has correct dimensionality."""
        provider = MockEmbeddingProvider(dim=384)
        vec = await provider.embed("тестовое сообщение")
        assert len(vec) == 384

    @pytest.mark.asyncio
    async def test_embed_deterministic(self):
        """Same input always produces the same embedding."""
        provider = MockEmbeddingProvider(dim=384)
        vec1 = await provider.embed("hello world")
        vec2 = await provider.embed("hello world")
        assert vec1 == vec2

    @pytest.mark.asyncio
    async def test_embed_different_for_different_text(self):
        """Different texts produce different embeddings."""
        provider = MockEmbeddingProvider(dim=384)
        vec1 = await provider.embed("hello world")
        vec2 = await provider.embed("goodbye world")
        assert vec1 != vec2

    @pytest.mark.asyncio
    async def test_embed_batch(self):
        """Batch embedding produces correct number of results."""
        provider = MockEmbeddingProvider(dim=384)
        texts = ["текст 1", "текст 2", "текст 3"]
        vecs = await provider.embed_batch(texts)
        assert len(vecs) == 3
        assert all(len(v) == 384 for v in vecs)

    @pytest.mark.asyncio
    async def test_embed_values_in_range(self):
        """Embedding values are within [-1, 1] range."""
        provider = MockEmbeddingProvider(dim=384)
        vec = await provider.embed("тест")
        assert all(-1 <= v <= 1 for v in vec)

    def test_factory_returns_mock_by_default(self):
        """get_embedding_provider returns MockEmbeddingProvider when config is 'mock'."""
        provider = get_embedding_provider()
        assert isinstance(provider, MockEmbeddingProvider)
