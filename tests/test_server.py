"""Smoke tests for the Khmer text utilities."""

from khmer_text.server import (
    analyze_khmer_text,
    arabic_to_khmer_numerals,
    format_khmer_riel,
    khmer_to_arabic_numerals,
    normalize_khmer,
)


def test_khmer_to_arabic_numerals_pure():
    assert khmer_to_arabic_numerals("២០២៦") == "2026"


def test_khmer_to_arabic_numerals_mixed():
    assert khmer_to_arabic_numerals("ឆ្នាំ ២០២៦") == "ឆ្នាំ 2026"


def test_arabic_to_khmer_numerals_int():
    assert arabic_to_khmer_numerals(2026) == "២០២៦"


def test_arabic_to_khmer_numerals_passthrough():
    assert arabic_to_khmer_numerals("Order #42") == "Order #៤២"


def test_normalize_strips_zero_width():
    assert normalize_khmer("ខ្ញុំ\u200bឈ្មោះ") == "ខ្ញុំឈ្មោះ"


def test_normalize_collapses_double_coeng():
    out = normalize_khmer("ខ\u17D2\u17D2ញុំ")
    assert "\u17D2\u17D2" not in out


def test_analyze_mixed_script():
    result = analyze_khmer_text("ខ្ញុំឈ្មោះ Peter")
    assert result["dominant_script"] == "mixed"
    assert result["latin_chars"] == 5
    assert result["khmer_chars"] > 0


def test_analyze_pure_khmer():
    result = analyze_khmer_text("ខ្ញុំស្រលាញ់ខ្មែរ")
    assert result["dominant_script"] == "khmer"
    assert result["latin_chars"] == 0


def test_format_riel_arabic():
    assert format_khmer_riel(1000) == "៛ 1,000"


def test_format_riel_khmer_numerals():
    assert format_khmer_riel(1000, use_khmer_numerals=True) == "៛ ១,០០០"
