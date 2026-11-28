"""The Finnish data and switches only gladia-4 reads; gladia-3's stay as they are."""

import pytest

from normalization.languages.finnish import FinnishOperators
from normalization.languages.finnish.number_normalizer import FinnishNumberNormalizer


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("kaksisataa", "200"),
        ("kolmesataaviisikymmentä", "350"),
        ("kaksituhatta", "2000"),
        ("kaksituhattakaksikymmentä", "2020"),
        ("tuhatyhdeksänsataayhdeksänkymmentä", "1990"),
        ("kaksikymmentä viisi", "25"),
        ("kaksikymmentä viisi tuhatta", "25000"),
        ("viisikymmentä kuusikymmentä", "50 60"),
        ("kahden viikon loma", "2 viikon loma"),
        ("kahdenkymmenen euron", "20 euron"),
        ("kahdentoista", "12"),
        ("sadan metrin", "100 metrin"),
        ("tuhannen", "1000"),
        ("viidellä", "5 llä"),
        ("kahdessa", "2 ssa"),
        # "yhdessä" is "together"; words that only begin like a number stay words.
        ("yhdessä", "yhdessä"),
        ("Satakunta", "Satakunta"),
        ("kahdesti", "kahdesti"),
    ],
)
def test_read_compound_numbers(text, expected):
    assert FinnishNumberNormalizer(read_compound_numbers=True)(text) == expected


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("kaksisataa", "kaksisataa"),
        ("kaksikymmentä viisi", "20 5"),
        ("kahden viikon loma", "kahden viikon loma"),
    ],
)
def test_switch_is_off_by_default(text, expected):
    assert FinnishNumberNormalizer()(text) == expected


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("mää oon kotona", "minä oon kotona"),
        ("sä oot", "sinä oot"),
        ("maa on kaunis", "maa on kaunis"),
        ("sää on hyvä", "sää on hyvä"),
    ],
)
def test_spoken_pronouns(text, expected):
    assert FinnishOperators().expand_contractions_and_short_forms(text) == expected


@pytest.mark.parametrize("word", ["maa", "et", "toi", "sa", "ton", "sit"])
def test_word_table_keeps_standard_words(word):
    operators = FinnishOperators()
    assert word not in operators.get_word_replacements_keeping_standard_words()
    assert word in operators.get_word_replacements()


def test_word_table_folds_every_person_of_olla():
    table = FinnishOperators().get_word_replacements_keeping_standard_words()
    assert (table["oon"], table["oot"], table["oo"]) == ("olen", "olet", "ole")
