"""Unit tests for the policy filter."""

import pytest

from app.llm.policy import validate_and_sanitize, SAFE_REPLACEMENT


class TestPolicyFilter:
    """Tests for validate_and_sanitize()."""

    def test_clean_message_passes(self):
        """Normal message with no violations passes through unchanged."""
        reply = "Здравствуйте! Товар доступен, можете оформить заказ через кнопку «Купить»."
        sanitized, flags = validate_and_sanitize(reply)
        assert sanitized == reply
        assert flags == {}

    def test_telegram_username_blocked(self):
        """Telegram @username is blocked."""
        reply = "Напишите мне @my_telegram_user"
        sanitized, flags = validate_and_sanitize(reply)
        assert sanitized == SAFE_REPLACEMENT
        assert "telegram_username" in flags

    def test_telegram_link_blocked(self):
        """t.me/ link is blocked."""
        reply = "Подробнее тут: t.me/myseller"
        sanitized, flags = validate_and_sanitize(reply)
        assert sanitized == SAFE_REPLACEMENT
        assert "telegram_link" in flags

    def test_telegram_mention_blocked(self):
        """Word 'telegram' is blocked."""
        reply = "Давайте перейдем в Telegram"
        sanitized, flags = validate_and_sanitize(reply)
        assert sanitized == SAFE_REPLACEMENT

    def test_discord_link_blocked(self):
        """Discord invite link is blocked."""
        reply = "Заходите на discord.gg/abc123"
        sanitized, flags = validate_and_sanitize(reply)
        assert sanitized == SAFE_REPLACEMENT
        assert "discord_link" in flags

    def test_phone_number_blocked(self):
        """Phone number pattern is blocked."""
        reply = "Мой номер: +7 999 123-45-67"
        sanitized, flags = validate_and_sanitize(reply)
        assert sanitized == SAFE_REPLACEMENT
        assert "phone_number" in flags

    def test_email_blocked(self):
        """Email address is blocked."""
        reply = "Пишите на seller@gmail.com"
        sanitized, flags = validate_and_sanitize(reply)
        assert sanitized == SAFE_REPLACEMENT
        assert "email_address" in flags

    def test_vk_link_blocked(self):
        """VK link is blocked."""
        reply = "Моя страница vk.com/seller123"
        sanitized, flags = validate_and_sanitize(reply)
        assert sanitized == SAFE_REPLACEMENT
        assert "vk_link" in flags

    def test_off_platform_payment_blocked(self):
        """Off-platform payment suggestion is blocked."""
        reply = "Можно сделать перевод на карту"
        sanitized, flags = validate_and_sanitize(reply)
        assert sanitized == SAFE_REPLACEMENT
        assert "off_platform_payment" in flags

    def test_empty_message_passes(self):
        """Empty message passes through."""
        sanitized, flags = validate_and_sanitize("")
        assert sanitized == ""
        assert flags == {}

    def test_safe_replacement_is_correct(self):
        """Safe replacement mentions FunPay."""
        assert "FunPay" in SAFE_REPLACEMENT

    def test_custom_pattern_blocked(self):
        """Custom forbidden patterns from settings are applied."""
        reply = "Промокод: СКИДКА50"
        sanitized, flags = validate_and_sanitize(reply, extra_patterns=[r"СКИДКА\d+"])
        assert sanitized == SAFE_REPLACEMENT
        assert "custom_forbidden" in flags

    def test_multiple_violations_all_flagged(self):
        """Multiple violations are all detected."""
        reply = "Пишите мне @seller или на seller@gmail.com"
        sanitized, flags = validate_and_sanitize(reply)
        assert sanitized == SAFE_REPLACEMENT
        assert len(flags) >= 2
