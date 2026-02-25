"""GigaChat LLM provider implementation."""

from __future__ import annotations

from app.core.config import settings
from app.core.logging import get_logger
from app.llm.provider import LLMProvider, GenerateInput, GenerateOutput
from app.llm.prompts import build_system_prompt, build_user_prompt

logger = get_logger("llm.gigachat")

ESCALATE_MARKER = "[ESCALATE]"


class GigaChatProvider(LLMProvider):
    """GigaChat API provider.

    TODO: Integrate with actual GigaChat SDK when API key is available.
    """

    def __init__(self):
        self.api_key = settings.GIGACHAT_API_KEY
        self.model = settings.GIGACHAT_MODEL
        if not self.api_key:
            logger.warning("no_api_key", msg="GigaChat API key not configured — will return error on generate")

    async def generate_reply(self, inp: GenerateInput) -> GenerateOutput:
        if not self.api_key:
            return GenerateOutput(
                reply="[ERROR] GigaChat API key not configured",
                model_name=self.model,
                should_escalate=True,
            )

        system_prompt = build_system_prompt(inp)
        user_prompt = build_user_prompt(inp)

        try:
            # TODO: Replace with actual GigaChat SDK call
            # from gigachat import GigaChat
            # from gigachat.models import Chat as GigaChatMsg
            #
            # giga = GigaChat(credentials=self.api_key, verify_ssl_certs=False)
            # response = giga.chat(GigaChatMsg(
            #     messages=[
            #         {"role": "system", "content": system_prompt},
            #         {"role": "user", "content": user_prompt},
            #     ],
            #     model=self.model,
            # ))
            # reply = response.choices[0].message.content
            # tokens_in = response.usage.prompt_tokens
            # tokens_out = response.usage.completion_tokens

            # Stub response
            reply = f"[GigaChat STUB] Ответ на основе контекста чата"
            tokens_in = None
            tokens_out = None

            should_escalate = ESCALATE_MARKER in reply

            return GenerateOutput(
                reply=reply.replace(ESCALATE_MARKER, "").strip(),
                model_name=self.model,
                prompt_tokens=tokens_in,
                completion_tokens=tokens_out,
                should_escalate=should_escalate,
            )
        except Exception as exc:
            logger.error("gigachat_error", error=str(exc))
            return GenerateOutput(
                reply="",
                model_name=self.model,
                should_escalate=True,
            )
