import pytest

from normalization.languages.base import LanguageOperators
from normalization.steps.text.join_words_at_apostrophes import (
    JoinWordsAtApostrophesStep,
)

from .conftest import assert_text_step_registered


def test_step_is_registered():
    assert_text_step_registered(JoinWordsAtApostrophesStep)


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("Ankara'da", "Ankarada"),
        ("п'ять", "пять"),
        ("пʼять", "пять"),
        ("п’ять", "пять"),
        ("п‘ять", "пять"),
        ("п`ять", "пять"),
        ("geht's", "gehts"),
        ("l'OTAN", "lOTAN"),
    ],
)
def test_joins_the_word(text: str, expected: str, operators: LanguageOperators):
    assert JoinWordsAtApostrophesStep()(text, operators) == expected


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("he said 'yes'", "he said 'yes'"),
        ("he said ’yes’", "he said 'yes'"),
        ("5'10", "5'10"),
        ("2024'te", "2024'te"),
        ("the students' books", "the students' books"),
    ],
)
def test_leaves_other_apostrophes_to_remove_symbols(
    text: str, expected: str, operators: LanguageOperators
):
    assert JoinWordsAtApostrophesStep()(text, operators) == expected
