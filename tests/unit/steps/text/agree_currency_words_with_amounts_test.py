import pytest

from normalization.languages.arabic import ArabicOperators
from normalization.languages.base import LanguageOperators
from normalization.languages.danish import DanishOperators
from normalization.languages.english import EnglishOperators
from normalization.languages.french import FrenchOperators
from normalization.languages.italian import ItalianOperators
from normalization.languages.spanish import SpanishOperators
from normalization.steps.text.agree_currency_words_with_amounts import (
    AgreeCurrencyWordsWithAmountsStep,
)

from .conftest import assert_text_step_registered

_STEP = AgreeCurrencyWordsWithAmountsStep()


def test_step_is_registered():
    assert_text_step_registered(AgreeCurrencyWordsWithAmountsStep)


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("15 euro", "15 euros"),
        ("1 euros", "1 euro"),
        ("one dollar", "1 dollar"),
        ("10 yens", "10 yen"),
        ("2 dollars", "2 dollars"),
    ],
)
def test_word_agrees_with_the_amount(
    text: str, expected: str, english_operators: EnglishOperators
):
    assert _STEP(text, english_operators) == expected


@pytest.mark.parametrize(
    "text",
    [
        "5xdecimalx50 euros",
        "5 euros 50",
        "5 euros et 50 centimes",
        "5 euros 50 centimes",
    ],
)
def test_subunits_in_one_form(text: str, french_operators: FrenchOperators):
    assert _STEP(text, french_operators) == "5 euros 50"


def test_subunits_agree_with_the_units(french_operators: FrenchOperators):
    assert _STEP("1xdecimalx50 euros", french_operators) == "1 euro 50"
    assert _STEP("5xdecimalx05 euros", french_operators) == "5 euros 5"
    assert _STEP("5xdecimalx00 euros", french_operators) == "5 euros"


def test_amount_under_one_is_said_in_subunits(french_operators: FrenchOperators):
    assert _STEP("0xdecimalx50 euros", french_operators) == "50 centimes"


def test_other_decimals_stay_a_decimal(french_operators: FrenchOperators):
    assert _STEP("1xdecimalx5 euros", french_operators) == "1xdecimalx5 euros"


def test_linker_is_left_out(french_operators: FrenchOperators):
    assert _STEP("3000000 d euros", french_operators) == "3000000 euros"


def test_joiner_reads_subunits_without_their_word(
    spanish_operators: SpanishOperators, italian_operators: ItalianOperators
):
    assert _STEP("5 euros con 50", spanish_operators) == "5 euros 50"
    assert _STEP("5 euro e 50", italian_operators) == "5 euro 50"


def test_joiner_before_another_amount_is_kept(italian_operators: ItalianOperators):
    assert (
        _STEP("5 dollari e 10 dollari", italian_operators) == "5 dollari e 10 dollari"
    )


def test_and_word_needs_the_subunit_word(french_operators: FrenchOperators):
    assert _STEP("5 euros et 3 enfants", french_operators) == "5 euros et 3 enfants"


def test_variants_fold_to_the_table_word(
    danish_operators: DanishOperators, arabic_operators: ArabicOperators
):
    assert _STEP("5 dollars", danish_operators) == "5 dollar"
    assert _STEP("5 دولارات", arabic_operators) == "5 دولار"


def test_homograph_spelled_is_left(english_operators: EnglishOperators):
    assert _STEP("the 3 real problems", english_operators) == "the 3 real problems"
    assert _STEP("no one won", english_operators) == "no one won"


def test_word_is_written_like_the_spoken_word(spanish_operators: SpanishOperators):
    assert _STEP("5 dólar", spanish_operators) == "5 dolares"


def test_word_without_an_amount_is_left(french_operators: FrenchOperators):
    assert _STEP("des euros", french_operators) == "des euros"


def test_skipped_without_currency_words(operators: LanguageOperators):
    assert _STEP("1 euros", operators) == "1 euros"
