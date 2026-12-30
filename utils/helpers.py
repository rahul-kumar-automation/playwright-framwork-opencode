"""Small, dependency-free helpers shared across the framework."""

from __future__ import annotations

import re

_PRICE_PATTERN = re.compile(r"-?\d[\d,]*\.\d{2}")


def parse_price(text: str) -> float:
    """Extract the first monetary amount from ``text``.

    Works for bare prices (``"$29.99"``) as well as summary labels
    (``"Item total: $47.97"``, ``"Total: $1,051.81"``).
    """
    match = _PRICE_PATTERN.search(text)
    if match is None:
        raise ValueError(f"No price found in text: {text!r}")
    return float(match.group().replace(",", ""))
