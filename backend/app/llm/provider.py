"""LLM Provider interface — pluggable architecture for different LLM backends."""

from __future__ import annotations

from abc import ABC, abstractmethod

from pydantic import BaseModel


class ChatMessage(BaseModel):
    role: str  # "buyer" | "seller" | "system"
    text: str
    ts: str | None = None


class LotContext(BaseModel):
    title: str
    description: str | None = None
    price: float | None = None
    currency: str | None = None


class SimilarCase(BaseModel):
    buyer_text: str
    seller_reply: str


class GenerateInput(BaseModel):
    chat_history: list[ChatMessage]
    lot_context: LotContext | None = None
    similar_cases: list[SimilarCase] = []
    settings: dict = {}
    language: str = "ru"


class GenerateOutput(BaseModel):
    reply: str
    model_name: str
    prompt_tokens: int | None = None
    completion_tokens: int | None = None
    should_escalate: bool = False


class LLMProvider(ABC):
    """Abstract base class for LLM providers.

    Implementations: GigaChatProvider, MockProvider.
    Future: YandexGPTProvider, OpenAIProvider, etc.
    """

    @abstractmethod
    async def generate_reply(self, inp: GenerateInput) -> GenerateOutput:
        """Generate a seller reply based on input context."""
        ...
