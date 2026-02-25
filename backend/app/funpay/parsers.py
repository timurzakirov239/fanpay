"""Parsers — extract lot IDs from FunPay links."""

from __future__ import annotations

import re


def parse_lot_id(looking_link: str | None) -> str | None:
    """Extract lot ID from a FunPay looking link.

    Example: https://funpay.com/lots/offer?id=12345 -> "12345"

    TODO: Implement actual parsing once FunPay URL patterns are confirmed.
    """
    if not looking_link:
        return None

    # Attempt to extract numeric ID from URL
    match = re.search(r"[?&]id=(\d+)", looking_link)
    if match:
        return match.group(1)

    # Fallback: try to find /lots/XXXX pattern
    match = re.search(r"/lots/(\d+)", looking_link)
    if match:
        return match.group(1)

    return None
