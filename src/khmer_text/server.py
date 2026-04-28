"""Khmer text utilities exposed as an MCP server.

All tools are pure functions of their inputs — no I/O, no network, no state.
Run with `python -m khmer_text.server` (stdio transport).
"""

from __future__ import annotations

import re
import unicodedata
from typing import Any

from mcp.server.fastmcp import FastMCP

# --- Unicode constants ------------------------------------------------------

# Khmer block: U+1780..U+17FF
KHMER_BLOCK_START = 0x1780
KHMER_BLOCK_END = 0x17FF

# Khmer digits ០..៩ at U+17E0..U+17E9
KHMER_DIGIT_TO_ARABIC = str.maketrans("០១២៣៤៥៦៧៨៩", "0123456789")
ARABIC_DIGIT_TO_KHMER = str.maketrans("0123456789", "០១២៣៤៥៦៧៨៩")

# Coeng (subscript marker) — U+17D2. Always followed by a consonant.
COENG = "\u17D2"

# Zero-width characters that frequently sneak in via copy-paste from
# messaging apps and corrupt Khmer cluster boundaries.
ZERO_WIDTH = re.compile(r"[\u200B-\u200D\uFEFF]")

# --- Server -----------------------------------------------------------------

mcp = FastMCP("khmer-text")


def _is_khmer(c: str) -> bool:
    return KHMER_BLOCK_START <= ord(c) <= KHMER_BLOCK_END


@mcp.tool()
def khmer_to_arabic_numerals(text: str) -> str:
    """Convert Khmer numerals (០-៩) to Arabic numerals (0-9).

    Use this when extracting numeric values from Khmer-language documents
    (invoices, forms, OCR output) before parsing them as numbers.
    Non-digit characters pass through unchanged.
    """
    return text.translate(KHMER_DIGIT_TO_ARABIC)


@mcp.tool()
def arabic_to_khmer_numerals(value: int | str) -> str:
    """Convert Arabic numerals (0-9) to Khmer numerals (០-៩).

    Accepts an integer or a string. For strings, only digit characters
    are converted; everything else passes through. Use when rendering
    numbers for a Khmer-language UI or document.
    """
    return str(value).translate(ARABIC_DIGIT_TO_KHMER)


@mcp.tool()
def normalize_khmer(text: str) -> str:
    """Normalize Khmer text: NFC + zero-width cleanup + Coeng deduplication.

    Khmer Unicode is order-sensitive and notoriously fragile under
    copy-paste, OCR, and naive concatenation. This applies the cheap,
    safe normalizations that should run on every piece of Khmer input
    before storing, indexing, or matching it:

    - Unicode NFC normalization
    - Strip zero-width joiners/non-joiners/BOM
    - Collapse repeated Coeng markers (a common typing artifact)
    """
    text = unicodedata.normalize("NFC", text)
    text = ZERO_WIDTH.sub("", text)
    text = re.sub(f"{COENG}{COENG}+", COENG, text)
    return text


@mcp.tool()
def analyze_khmer_text(text: str) -> dict[str, Any]:
    """Return character-class statistics and dominant-script detection.

    Useful for routing mixed-language input: you can decide whether to
    send a string to a Khmer-specific pipeline, a multilingual one, or
    treat it as Latin-only based on the dominant script.
    """
    khmer_chars = sum(1 for c in text if _is_khmer(c))
    latin_chars = sum(1 for c in text if c.isascii() and c.isalpha())
    arabic_digits = sum(1 for c in text if c.isascii() and c.isdigit())
    khmer_digits = sum(1 for c in text if "\u17E0" <= c <= "\u17E9")
    coeng_markers = text.count(COENG)

    if khmer_chars > 0 and latin_chars > 0:
        dominant = "mixed"
    elif khmer_chars > 0:
        dominant = "khmer"
    elif latin_chars > 0:
        dominant = "latin"
    else:
        dominant = "none"

    return {
        "length": len(text),
        "khmer_chars": khmer_chars,
        "latin_chars": latin_chars,
        "arabic_digits": arabic_digits,
        "khmer_digits": khmer_digits,
        "coeng_markers": coeng_markers,
        "dominant_script": dominant,
    }


@mcp.tool()
def format_khmer_riel(amount: float, use_khmer_numerals: bool = False) -> str:
    """Format a numeric amount as Cambodian Riel (KHR).

    Returns a string with the ៛ symbol and comma thousands separators.
    Set use_khmer_numerals=True to render digits in Khmer script
    (e.g. ៛ ១,០០០ instead of ៛ 1,000).
    """
    formatted = f"{amount:,.0f}"
    if use_khmer_numerals:
        formatted = formatted.translate(ARABIC_DIGIT_TO_KHMER)
    return f"៛ {formatted}"


def main() -> None:
    """Entry point for `python -m khmer_text.server` and the console script."""
    mcp.run()


if __name__ == "__main__":
    main()
