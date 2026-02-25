"""Prompt templates for the FunPay AI seller."""

from app.llm.provider import GenerateInput


def build_system_prompt(inp: GenerateInput) -> str:
    """Build the system prompt for the LLM."""
    tone = inp.settings.get("tone", "friendly")
    max_len = inp.settings.get("max_reply_len", 600)

    return f"""Ты — AI-помощник продавца на маркетплейсе FunPay.

ПРАВИЛА (строго соблюдай):
1. Отвечай кратко, дружелюбно, по делу. Стиль: {tone}.
2. Максимальная длина ответа: {max_len} символов.
3. НЕ выдавай контактные данные (телефон, email, Telegram, Discord, VK).
4. НЕ предлагай оплату или передачу товара вне FunPay.
5. НЕ уводи общение на другие платформы.
6. Если не хватает данных — задай 1–2 уточняющих вопроса.
7. Всегда веди к следующему шагу: оформление заказа через FunPay или уточнение деталей.
8. Если вопрос покупателя выходит за рамки твоих знаний о товаре — ответь [ESCALATE] и ничего больше.
9. Общайся на русском языке если покупатель пишет на русском.

Если покупатель просит контакты или уйти с FunPay — вежливо откажи:
"Давайте общаться и проводить сделку здесь, в чате FunPay — это безопасно для обеих сторон."
"""


def build_user_prompt(inp: GenerateInput) -> str:
    """Build the user prompt with context for the LLM."""
    parts = []

    # Lot context
    if inp.lot_context:
        lot = inp.lot_context
        lot_str = f"Товар: {lot.title}"
        if lot.description:
            lot_str += f"\nОписание: {lot.description[:300]}"
        if lot.price:
            lot_str += f"\nЦена: {lot.price} {lot.currency or 'руб.'}"
        parts.append(f"=== КОНТЕКСТ ТОВАРА ===\n{lot_str}")

    # Chat history
    if inp.chat_history:
        history_lines = []
        for msg in inp.chat_history[-10:]:  # Last 10 messages
            role_label = "Покупатель" if msg.role == "buyer" else "Продавец"
            history_lines.append(f"{role_label}: {msg.text}")
        parts.append(f"=== ИСТОРИЯ ЧАТА ===\n" + "\n".join(history_lines))

    # Similar cases (RAG)
    if inp.similar_cases:
        cases_lines = []
        for i, case in enumerate(inp.similar_cases[:5], 1):
            cases_lines.append(f"Кейс {i}:")
            cases_lines.append(f"  Покупатель: {case.buyer_text}")
            cases_lines.append(f"  Продавец ответил: {case.seller_reply}")
        parts.append(f"=== ПОХОЖИЕ КЕЙСЫ ===\n" + "\n".join(cases_lines))

    parts.append("Напиши ответ покупателю:")

    return "\n\n".join(parts)
