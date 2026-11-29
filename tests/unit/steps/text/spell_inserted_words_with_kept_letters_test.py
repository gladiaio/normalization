from normalization.languages.base import LanguageOperators
from normalization.languages.romanian import RomanianOperators
from normalization.steps.text.spell_inserted_words_with_kept_letters import (
    SpellInsertedWordsWithKeptLettersStep,
)

from .conftest import assert_text_step_registered


def test_step_is_registered():
    assert_text_step_registered(SpellInsertedWordsWithKeptLettersStep)


def test_romanian_decimal_word():
    step = SpellInsertedWordsWithKeptLettersStep()
    assert step("3 virgula 5 kg", RomanianOperators()) == "3 virgulă 5 kg"
    assert step("virgulaxyz", RomanianOperators()) == "virgulaxyz"


def test_is_a_no_op_without_spellings(operators: LanguageOperators):
    assert SpellInsertedWordsWithKeptLettersStep()("3 virgula 5", operators) == (
        "3 virgula 5"
    )
