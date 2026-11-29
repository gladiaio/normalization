import pytest

from normalization.languages.english import EnglishOperators
from normalization.languages.french import FrenchOperators
from normalization.steps.text.fix_dot_adjacent_number_words import (
    FixDotAdjacentNumberWordsStep,
)
from normalization.steps.text.fix_dot_adjacent_number_words_matching_folded_words import (
    FixDotAdjacentNumberWordsMatchingFoldedWordsStep,
)

from .conftest import assert_text_step_registered

_STEP = FixDotAdjacentNumberWordsMatchingFoldedWordsStep()


def test_step_is_registered():
    assert_text_step_registered(FixDotAdjacentNumberWordsMatchingFoldedWordsStep)


@pytest.mark.parametrize(
    "text, expected",
    [
        ("2 point zero", "2 point 0"),  # digit word "zéro"
        ("zero point 5", "0 point 5"),
        ("un point zero point un", "1 point 0 point 1"),
    ],
)
def test_french_digit_words_match_folded(text, expected):
    assert _STEP(text, FrenchOperators()) == expected


@pytest.mark.parametrize("text", ["zero dot one dot two", "version two dot oh", "one"])
def test_same_as_fix_dot_adjacent_number_words_without_accents(text):
    operators = EnglishOperators()
    assert _STEP(text, operators) == FixDotAdjacentNumberWordsStep()(text, operators)
