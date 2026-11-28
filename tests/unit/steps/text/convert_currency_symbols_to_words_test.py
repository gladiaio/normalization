import pytest

from normalization.languages.base import LanguageOperators
from normalization.languages.danish import DanishOperators
from normalization.languages.english import EnglishOperators
from normalization.languages.finnish import FinnishOperators
from normalization.languages.french import FrenchOperators
from normalization.languages.portuguese import PortugueseOperators
from normalization.languages.romanian import RomanianOperators
from normalization.steps.text.convert_currency_symbols_to_words import (
    ConvertCurrencySymbolsToWordsStep,
)

from .conftest import assert_text_step_registered

_STEP = ConvertCurrencySymbolsToWordsStep()


def test_step_is_registered():
    assert_text_step_registered(ConvertCurrencySymbolsToWordsStep)


@pytest.mark.parametrize("text", ["15 €", "15€", "€ 15", "€15", "15 EUR", "EUR 15"])
def test_any_spacing_and_the_code_give_the_word(
    text: str, french_operators: FrenchOperators
):
    assert _STEP(text, french_operators) == "15 euros"


def test_singular_after_one(french_operators: FrenchOperators):
    assert _STEP("1 €", french_operators) == "1 euro"


def test_cents_go_after_the_word(french_operators: FrenchOperators):
    assert _STEP("€ 5XDECIMALX50", french_operators) == "5 euros 50"
    assert _STEP("1XDECIMALX50 €", french_operators) == "1 euro 50"
    assert _STEP("0XDECIMALX50 €", french_operators) == "50 centimes"
    assert _STEP("£1XDECIMALX50", french_operators) == "1 livre 50"


def test_other_decimals_go_before_the_word(french_operators: FrenchOperators):
    assert _STEP("€ 1XDECIMALX5", french_operators) == "1XDECIMALX5 euros"


def test_symbol_between_two_numbers_stays_between_them(
    french_operators: FrenchOperators,
):
    assert _STEP("15€50", french_operators) == "15 euros 50"


def test_decimal_times_its_scale(english_operators: EnglishOperators):
    assert _STEP("$1XDECIMALX2 1000000000", english_operators) == "1200000000 dollars"
    assert _STEP("1XDECIMALX2 $1000000000", english_operators) == "1200000000 dollars"
    assert _STEP("$5 1000000", english_operators) == "5 1000000 dollars"


def test_digit_word_of_the_english_expansion(english_operators: EnglishOperators):
    assert _STEP("$one", english_operators) == "1 dollar"
    assert _STEP("one $", english_operators) == "1 dollar"
    assert _STEP("$one.01", english_operators) == "1 dollar 1"


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("₹500", "500 rupees"),
        ("Rs. 500", "500 rupees"),
        ("A$50", "50 dollars"),
        ("US$ 100", "100 dollars"),
        ("100 USD", "100 dollars"),
    ],
)
def test_other_symbols_and_codes(
    text: str, expected: str, english_operators: EnglishOperators
):
    assert _STEP(text, english_operators) == expected


def test_language_symbols(
    danish_operators: DanishOperators,
    portuguese_operators: PortugueseOperators,
):
    assert _STEP("kr. 20", danish_operators) == "20 kroner"
    assert _STEP("20 kr.", danish_operators) == "20 kroner"
    assert _STEP("R$100", portuguese_operators) == "100 reais"


def test_language_word_for_the_number(finnish_operators: FinnishOperators):
    assert _STEP("€5", finnish_operators) == "5 euroa"
    assert _STEP("€1", finnish_operators) == "1 euro"


def test_linker_between_amount_and_symbol(romanian_operators: RomanianOperators):
    assert _STEP("20 de €", romanian_operators) == "20 euro"


def test_code_in_lowercase_without_a_word(operators: LanguageOperators):
    assert _STEP("500 ₽", operators) == "500 rub"
    assert _STEP("€5", operators) == "5 eur"


@pytest.mark.parametrize("text", ["€", "le € est fort", "EUR", "the USD rate", "kr"])
def test_symbol_or_code_without_an_amount_is_left(
    text: str, french_operators: FrenchOperators
):
    assert _STEP(text, french_operators) == text
