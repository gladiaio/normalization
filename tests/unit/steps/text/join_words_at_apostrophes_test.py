import pytest

from normalization.languages.base import LanguageOperators
from normalization.languages.registry import get_language_registry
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


@pytest.mark.parametrize(
    ("language", "text", "expected"),
    [
        ("fr", "l'ordinateur", "l ordinateur"),
        ("fr", "jusqu'à demain", "jusqu à demain"),
        ("fr", "aujourd'hui", "aujourdhui"),
        ("fr", "un p'tit café", "un ptit café"),
        ("it", "dell'anno", "dell anno"),
        ("it", "L’otto", "L otto"),
        ("ca", "l'home", "l home"),
        ("pt", "copo d'água", "copo d água"),
        ("en", "John's", "Johns"),
    ],
)
def test_an_elided_word_stays_a_word(language: str, text: str, expected: str):
    operators = get_language_registry()[language]()
    assert JoinWordsAtApostrophesStep()(text, operators) == expected
