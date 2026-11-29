from normalization.languages.base import LanguageOperators
from normalization.languages.danish import DanishOperators
from normalization.languages.english import EnglishOperators
from normalization.languages.norwegian import NorwegianOperators
from normalization.steps.text.remove_filler_words import RemoveFillerWordsStep
from normalization.steps.text.remove_filler_words_matching_folded_words import (
    RemoveFillerWordsMatchingFoldedWordsStep,
)

from .conftest import assert_text_step_registered


def test_step_is_registered():
    assert_text_step_registered(RemoveFillerWordsMatchingFoldedWordsStep)


def test_matches_a_filler_written_folded():
    # The Danish list writes "øh" as "oh".
    step = RemoveFillerWordsMatchingFoldedWordsStep()
    assert step("øh jeg kommer på mandag", DanishOperators()) == "jeg kommer på mandag"


def test_an_entry_written_with_a_kept_letter_still_matches_nothing():
    # As after remove_diacritics: "nå" is folded to "na" before the list is read.
    step = RemoveFillerWordsMatchingFoldedWordsStep()
    assert step("jeg kommer nå", NorwegianOperators()) == "jeg kommer nå"


def test_without_kept_letters_it_is_remove_filler_words(
    english_operators: EnglishOperators, operators: LanguageOperators
):
    text = "um so uh yes"
    assert RemoveFillerWordsMatchingFoldedWordsStep()(text, english_operators) == (
        RemoveFillerWordsStep()(text, english_operators)
    )
    assert RemoveFillerWordsMatchingFoldedWordsStep()(text, operators) == text
