"""Mock LLM provider — returns template responses for testing."""

from app.llm.provider import LLMProvider, GenerateInput, GenerateOutput


class MockProvider(LLMProvider):
    """Always returns a friendly template response. Useful for pipeline testing."""

    async def generate_reply(self, inp: GenerateInput) -> GenerateOutput:
        # Build a context-aware mock reply
        lot_info = ""
        if inp.lot_context:
            lot_info = f" по товару «{inp.lot_context.title}»"

        last_buyer_msg = ""
        for msg in reversed(inp.chat_history):
            if msg.role == "buyer":
                last_buyer_msg = msg.text
                break

        reply = (
            f"Здравствуйте! Спасибо за интерес{lot_info}. "
            f"Я готов помочь вам с вашим вопросом. "
            f"Для оформления заказа, пожалуйста, нажмите кнопку «Купить» на странице товара. "
            f"Если есть дополнительные вопросы — пишите!"
        )

        # Truncate to max_reply_len if set
        max_len = inp.settings.get("max_reply_len", 600)
        if len(reply) > max_len:
            reply = reply[:max_len - 3] + "..."

        return GenerateOutput(
            reply=reply,
            model_name="mock",
            prompt_tokens=0,
            completion_tokens=len(reply.split()),
            should_escalate=False,
        )
