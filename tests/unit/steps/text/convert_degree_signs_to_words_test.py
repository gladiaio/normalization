import pytest

from normalization.languages.arabic import ArabicOperators
from normalization.languages.base import LanguageOperators
from normalization.languages.english import EnglishOperators
from normalization.languages.french import FrenchOperators
from normalization.languages.italian import ItalianOperators
from normalization.steps.text.convert_degree_signs_to_words import (
    ConvertDegreeSignsToWordsStep,
)

from .conftest import assert_text_step_registered


def test_step_is_registered():
    assert_text_step_registered(ConvertDegreeSignsToWordsStep)


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("20°C", "20 degrés celsius"),
        ("20 °C", "20 degrés celsius"),
        ("20 ºC", "20 degrés celsius"),
        ("20° C", "20 degrés celsius"),
        ("20 °F", "20 degrés fahrenheit"),
        ("1 °C", "1 degré celsius"),
        ("20°", "20 degrés"),
        ("1°", "1 degré"),
        ("12,5 °C", "12,5 degrés celsius"),
    ],
)
def test_any_spacing_gives_the_same_words(
    text: str, expected: str, french_operators: FrenchOperators
):
    assert ConvertDegreeSignsToWordsStep()(text, french_operators) == expected


def test_english_plural(english_operators: EnglishOperators):
    step = ConvertDegreeSignsToWordsStep()
    assert step("25°C", english_operators) == "25 degrees celsius"
    assert step("1 °F", english_operators) == "1 degree fahrenheit"


def test_degree_sign_before_a_word_is_an_ordinal_in_italian():
    step = ConvertDegreeSignsToWordsStep()
    operators = ItalianOperators()
    assert step("il 1° maggio", operators) == "il 1º maggio"
    assert step("25 °C", operators) == "25 gradi celsius"
    assert step("fa 30°.", operators) == "fa 30 gradi."


def test_falls_back_to_symbols_to_words():
    assert (
        ConvertDegreeSignsToWordsStep()("25 °C", ArabicOperators()) == "25 درجه ميويه"
    )


def test_is_a_no_op_without_words(operators: LanguageOperators):
    assert ConvertDegreeSignsToWordsStep()("20 °C", operators) == "20 °C"
