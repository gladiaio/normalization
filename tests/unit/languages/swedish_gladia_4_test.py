"""The Swedish data and switches only gladia-4 reads; gladia-3's stay as they are."""

import pytest

from normalization.languages.swedish import SwedishOperators
from normalization.languages.swedish.number_normalizer import SwedishNumberNormalizer


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("nittonhundra", "1900"),
        ("nitton hundra", "1900"),
        ("nittonhundranittio", "1990"),
        ("tvåhundra", "200"),
        ("trehundrafemtio", "350"),
        ("etthundratjugoen", "121"),
        ("tiotusen", "10000"),
        ("tvåtusentjugotre", "2023"),
        ("hundra och fem", "105"),
        ("två tusen och tjugo", "2020"),
        # Only a whole word made of number parts is read.
        ("nittonhundratalet", "nittonhundratalet"),
        ("hundratals", "hundratals"),
        # "och" joins only a smaller number that no multiplier follows.
        ("två hundra och tre hundra", "200 och 300"),
        ("fem tusen och sex tusen", "5000 och 6000"),
        ("kaffe och fem bullar", "kaffe och 5 bullar"),
    ],
)
def test_read_compound_numbers(text, expected):
    assert SwedishNumberNormalizer(read_compound_numbers=True)(text) == expected


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("tvåhundra", "tvåhundra"),
        ("nitton hundra", "nitton 100"),
        ("hundra och fem", "100 och 5"),
    ],
)
def test_switch_is_off_by_default(text, expected):
    assert SwedishNumberNormalizer()(text) == expected


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("dom kommer snart", "de kommer snart"),
        ("jag pratade med dom", "jag pratade med de"),
        ("inte ens dom vet", "inte ens de vet"),
        ("tingsrättens dom", "tingsrättens dom"),
        ("hon fick en fällande dom", "hon fick en fällande dom"),
        ("dom i målet", "dom i målet"),
        ("dom mot honom", "dom mot honom"),
        ("domen", "domen"),
    ],
)
def test_pronoun_dom(text, expected):
    assert SwedishOperators().expand_contractions_and_short_forms(text) == expected


@pytest.mark.parametrize("word", ["dom", "krona"])
def test_word_table_keeps_standard_words(word):
    operators = SwedishOperators()
    assert word not in operators.get_word_replacements_keeping_standard_words()
    assert word in operators.get_word_replacements()
