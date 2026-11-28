"""The Danish data and switches only gladia-4 reads; gladia-3's stay as they are."""

import pytest

from normalization.languages.danish import DanishOperators
from normalization.languages.danish.number_normalizer import DanishNumberNormalizer
from normalization.languages.danish.operators import DANISH_CONFIG
from normalization.steps.text.apply_sentence_level_replacements import (
    ApplySentenceLevelReplacementsStep,
)
from normalization.steps.text.apply_sentence_level_replacements_keeping_standard_words import (
    ApplySentenceLevelReplacementsKeepingStandardWordsStep,
)


@pytest.fixture
def compound() -> DanishNumberNormalizer:
    return DanishNumberNormalizer(
        DANISH_CONFIG.currency_symbol_to_word, read_compound_numbers=True
    )


@pytest.fixture
def default() -> DanishNumberNormalizer:
    return DanishNumberNormalizer(DANISH_CONFIG.currency_symbol_to_word)


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("nitten hundrede og halvfems", "1990"),
        ("nitten hundrede fem og firs", "1985"),
        ("to tusind og tyve", "2020"),
        ("to tusinde og treogtyve", "2023"),
        ("tusind og fem", "1005"),
        ("tusind og et par", "1000 og et par"),
        ("én og tyve", "21"),
        ("ét hundrede", "100"),
        ("tyve, tredive personer", "20, 30 personer"),
        ("tyve, tredive, fyrre", "20, 30, 40"),
        ("fem, ti minutter", "fem, 10 minutter"),
        # "og" is a number's only when 1-999 follows with no multiplier after it.
        ("fem tusind og seks tusind", "5000 og 6000"),
        ("to tusind og så videre", "2000 og så videre"),
        ("han og hun", "han og hun"),
        # The period marks an ordinal: it is not split off.
        ("det var tyve.", "det var tyve."),
    ],
)
def test_read_compound_numbers(compound: DanishNumberNormalizer, text, expected):
    assert compound(text) == expected


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("nitten hundrede og halvfems", "nitten 190"),
        ("to tusind og tyve", "2000 og 20"),
        ("én og tyve", "én og 20"),
        ("tyve, tredive personer", "tyve, 30 personer"),
    ],
)
def test_switch_is_off_by_default(default: DanishNumberNormalizer, text, expected):
    assert default(text) == expected


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("gården er på 5 ha", "gården er på 5 hektar"),
        ("fem ha jord", "fem hektar jord"),
        ("det koster 3 mia. kroner", "det koster 3 milliard kroner"),
        ("maks 50 km", "maksimum 50 km"),
        ("bl.a. fordi", "blandt andet fordi"),
        ("jeg vil ha det", "jeg vil ha det"),
        ("en ha", "en ha"),
        ("mia er min søster", "mia er min søster"),
        ("min ven Maks", "min ven Maks"),
        ("bla bla bla", "bla bla bla"),
    ],
)
def test_short_forms(text, expected):
    assert DanishOperators().expand_contractions_and_short_forms(text) == expected


@pytest.mark.parametrize(
    "word", ["ha", "mia", "maks", "bla", "medium", "kikker", "krone"]
)
def test_word_table_keeps_standard_words(word):
    operators = DanishOperators()
    assert word not in operators.get_word_replacements_keeping_standard_words()
    assert word in operators.get_word_replacements()


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("forresten er det koldt", "for resten er det koldt"),
        ("han er stadigvæk syg", "han er stadig væk syg"),
        ("selvom det regner", "selv om det regner"),
        ("for resten af året", "for resten af året"),
        ("herre gud", "herregud"),
    ],
)
def test_sentence_table_splits_instead_of_gluing(text, expected):
    step = ApplySentenceLevelReplacementsKeepingStandardWordsStep()
    assert step(text, DanishOperators()) == expected


def test_sentence_table_of_gladia_3_is_unchanged():
    step = ApplySentenceLevelReplacementsStep()
    assert step("for resten af året", DanishOperators()) == "forresten af året"
