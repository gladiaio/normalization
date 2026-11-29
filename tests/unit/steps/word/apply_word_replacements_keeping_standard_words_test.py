import pytest

from normalization.languages.dutch import DutchOperators
from normalization.languages.italian import ItalianOperators
from normalization.steps import get_step_registry
from normalization.steps.word.apply_word_replacements import ApplyWordReplacementsStep
from normalization.steps.word.apply_word_replacements_keeping_standard_words import (
    ApplyWordReplacementsKeepingStandardWordsStep,
)

_STEP = ApplyWordReplacementsKeepingStandardWordsStep()


def test_step_is_registered():
    registry = get_step_registry()
    name = ApplyWordReplacementsKeepingStandardWordsStep.name
    assert registry["word"][name] is ApplyWordReplacementsKeepingStandardWordsStep


@pytest.mark.parametrize(
    "word", ["k", "t", "s", "r", "u", "uw", "zij", "den", "mijne", "zijne"]
)
def test_dutch_keeps_letters_and_standard_words(word: str):
    assert _STEP(word, DutchOperators()) == word


@pytest.mark.parametrize(
    "word, expected",
    [
        ("ge", "je"),
        ("da", "dat"),
        ("efkes", "even"),
        ("euro", "euros"),
        ("ponden", "pond"),
    ],
)
def test_dutch_folds_regional_forms_and_units(word: str, expected: str):
    assert _STEP(word, DutchOperators()) == expected


def test_dutch_table_of_apply_word_replacements_is_unchanged():
    """apply_word_replacements, which gladia-3 runs, keeps its table and its cache."""
    operators = DutchOperators()
    assert _STEP("k", operators) == "k"
    assert ApplyWordReplacementsStep()("k", operators) == "ik"
    assert ApplyWordReplacementsStep()("ponden", operators) == "ponden"


def test_language_without_such_entries_reads_its_usual_table():
    # Italian has a word table and no entry that rewrites a standard word.
    operators = ItalianOperators()
    assert (
        operators.get_word_replacements_keeping_standard_words()
        == operators.get_word_replacements()
    )
