import pytest

from normalization.languages.base import LanguageOperators
from normalization.languages.english import EnglishOperators
from normalization.languages.french import FrenchOperators
from normalization.steps.text.convert_math_signs_to_words import (
    ConvertMathSignsToWordsStep,
)

from .conftest import assert_text_step_registered


def test_step_is_registered():
    assert_text_step_registered(ConvertMathSignsToWordsStep)


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("5 + 5", "5 plus 5"),
        ("2+2", "2 plus 2"),
        ("6 × 7", "6 times 7"),
        ("10 ÷ 2", "10 divided by 2"),
        ("10 − 3", "10 minus 3"),
        ("it is -5 degrees", "it is minus 5 degrees"),
        ("(-5)", "(minus 5)"),
        ("−5", "minus 5"),
        (">50 people", "greater than 50 people"),
        ("~5 minutes", "about 5 minutes"),
        ("≥ 18", "greater than or equal to 18"),
        ("± 0.5", "plus or minus 0.5"),
    ],
)
def test_reads_the_signs(text: str, expected: str, english_operators: EnglishOperators):
    assert ConvertMathSignsToWordsStep()(text, english_operators) == expected


@pytest.mark.parametrize(
    "text",
    ["pages 10-12", "10 -12", "2024-05-02", "+33 6 12 34 56 78", "3 > 2", "a-5"],
)
def test_leaves_ranges_phone_numbers_and_comparisons(
    text: str, english_operators: EnglishOperators
):
    assert ConvertMathSignsToWordsStep()(text, english_operators) == text


def test_uses_the_words_of_the_language(french_operators: FrenchOperators):
    assert ConvertMathSignsToWordsStep()("-5 et 2 + 2", french_operators) == (
        "moins 5 et 2 plus 2"
    )


def test_is_a_no_op_without_spoken_symbols(operators: LanguageOperators):
    assert ConvertMathSignsToWordsStep()("-5 + 2", operators) == "-5 + 2"
