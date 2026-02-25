"""Policy filter — sanitize LLM responses to block forbidden content."""

from __future__ import annotations

import re

from app.core.logging import get_logger

logger = get_logger("llm.policy")

# Patterns that should be blocked in bot responses
FORBIDDEN_PATTERNS = [
    # Telegram
    (r"@[\w]+", "telegram_username"),
    (r"t\.me/[\w]+", "telegram_link"),
    (r"telegram", "telegram_mention"),
    (r"телеграм", "telegram_mention_ru"),
    # Discord
    (r"discord\.gg/[\w]+", "discord_link"),
    (r"discord", "discord_mention"),
    (r"дискорд", "discord_mention_ru"),
    # Phone numbers
    (r"\+?\d[\d\-\s]{8,}\d", "phone_number"),
    (r"телефон\s*[:,]?\s*\+?\d", "phone_mention"),
    # Email
    (r"[\w.+-]+@[\w-]+\.[\w.-]+", "email_address"),
    # VK
    (r"vk\.com/[\w]+", "vk_link"),
    (r"вконтакте", "vk_mention"),
    # General "contact me outside"
    (r"напиши (мне )?(в|на)\s", "redirect_phrase"),
    (r"свяжись\s+со\s+мной", "redirect_phrase"),
    (r"мой (телефон|номер|контакт)", "contact_share"),
    # Payment outside FunPay
    (r"перевод на (карту|счёт|кошелёк)", "off_platform_payment"),
    (r"оплат[аи] (через|на|в)\s+(сбер|тинькофф|qiwi|юмани|webmoney)", "off_platform_payment"),
]

SAFE_REPLACEMENT = "Давайте общаться и проводить сделку здесь, в чате FunPay — это безопасно для обеих сторон."


def validate_and_sanitize(reply: str, extra_patterns: list[str] | None = None) -> tuple[str, dict]:
    """Validate and sanitize a bot reply.

    Args:
        reply: The raw LLM response.
        extra_patterns: Additional forbidden regex patterns from account settings.

    Returns:
        Tuple of (sanitized_reply, flags_dict).
        flags_dict contains detected violations: {"type": "description"}.
    """
    flags: dict[str, str] = {}

    if not reply or not reply.strip():
        return reply, flags

    # Check all forbidden patterns
    all_patterns = list(FORBIDDEN_PATTERNS)
    if extra_patterns:
        for pat in extra_patterns:
            all_patterns.append((pat, "custom_forbidden"))

    for pattern, flag_name in all_patterns:
        if re.search(pattern, reply, re.IGNORECASE):
            flags[flag_name] = f"Matched pattern: {pattern}"
            logger.warning("policy_violation", flag=flag_name, pattern=pattern)

    # If any violations found, replace the entire response with a safe message
    if flags:
        logger.info("sanitized_reply", flags=list(flags.keys()))
        return SAFE_REPLACEMENT, flags

    return reply, flags
