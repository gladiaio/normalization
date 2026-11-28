"""The Norwegian data and switches only gladia-4 reads; gladia-3's stay as they are."""

import pytest

from normalization.languages.norwegian import NorwegianOperators
from normalization.languages.norwegian.number_normalizer import (
    NorwegianNumberNormalizer,
)


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("nitten hundre", "1900"),
        ("nitten hundre og nitti", "1990"),
        ("nittenhundre og nitti", "1990"),
        ("tohundre", "200"),
        ("tohundre og femti", "250"),
        ("totusen", "2000"),
        ("titusen", "10000"),
        ("hundrevis", "hundrevis"),
        ("to tusen og tjue", "2020"),
        ("fem tusen og seks tusen", "5000 og 6000"),
        ("to hundre og tre hundre", "200 og 300"),
        ("to tusen og så videre", "2000 og så videre"),
        ("tito", "tito"),
    ],
)
def test_read_compound_numbers(text, expected):
    assert NorwegianNumberNormalizer(read_compound_numbers=True)(text) == expected


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("tohundre", "tohundre"),
        ("nitten hundre", "nitten 100"),
        ("fem tusen og seks tusen", "11000"),
    ],
)
def test_switch_is_off_by_default(text, expected):
    assert NorwegianNumberNormalizer()(text) == expected


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("dom kommer i morgen", "de kommer i morgen"),
        ("lagmannsrettens dom", "lagmannsrettens dom"),
        ("en fellende dom", "en fellende dom"),
        ("dom i saken", "dom i saken"),
    ],
)
def test_pronoun_dom(text, expected):
    assert NorwegianOperators().expand_contractions_and_short_forms(text) == expected


@pytest.mark.parametrize("word", ["dom", "kor", "krone"])
def test_word_table_keeps_standard_words(word):
    operators = NorwegianOperators()
    assert word not in operators.get_word_replacements_keeping_standard_words()
    assert word in operators.get_word_replacements()
