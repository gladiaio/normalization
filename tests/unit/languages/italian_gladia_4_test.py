"""The Italian switch only gladia-4 turns on; gladia-3's number expansion stays as it is."""

import pytest

from normalization.languages.italian import ItalianOperators
from normalization.languages.italian.number_normalizer import ItalianNumberNormalizer

_DIGIT_WORDS = ItalianOperators().config.digit_words or {}


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("l'otto marzo", "l' 8 marzo"),
        ("nell’ottantadue", "nell’ 82"),
        ("vent'anni fa", "20 anni fa"),
        ("duecent'anni", "200 anni"),
        ("25 mila euro", "25000 euro"),
        ("12 miliardi", "12000000000"),
        ("3 mila", "3000"),
        ("a quattr'occhi", "a quattr'occhi"),
        ("nell'ottobre", "nell'ottobre"),
        ("un'ora", "un'ora"),
    ],
)
def test_read_elided_numbers(text: str, expected: str) -> None:
    normalizer = ItalianNumberNormalizer(_DIGIT_WORDS, read_elided_numbers=True)
    assert normalizer(text) == expected


@pytest.mark.parametrize(
    ("text", "expected"),
    [("l'otto marzo", "l'otto marzo"), ("25 mila", "25 mila")],
)
def test_switch_is_off_by_default(text: str, expected: str) -> None:
    assert ItalianNumberNormalizer(_DIGIT_WORDS)(text) == expected
