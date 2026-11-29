from normalization.languages.danish import DanishOperators
from normalization.languages.english import EnglishOperators
from normalization.steps import get_step_registry
from normalization.steps.word.apply_word_replacements_keeping_standard_words import (
    ApplyWordReplacementsKeepingStandardWordsStep,
)
from normalization.steps.word.apply_word_replacements_matching_folded_words import (
    ApplyWordReplacementsMatchingFoldedWordsStep,
)


def test_step_is_registered():
    registry = get_step_registry()["word"]
    step = ApplyWordReplacementsMatchingFoldedWordsStep
    assert registry[step.name] is step


def test_a_word_no_entry_matches_keeps_its_letters():
    step = ApplyWordReplacementsMatchingFoldedWordsStep()
    assert step("hår", DanishOperators()) == "hår"


def test_a_word_is_matched_in_its_folded_form():
    # The Danish table maps "bjerge" (written folded) to "bjærge".
    step = ApplyWordReplacementsMatchingFoldedWordsStep()
    operators = DanishOperators()
    assert step("bjerge", operators) == ApplyWordReplacementsKeepingStandardWordsStep()(
        "bjerge", operators
    )


def test_without_kept_letters_it_is_apply_word_replacements_keeping_standard_words():
    operators = EnglishOperators()
    for word in ["vs", "mr", "colour", "hello", "talk", "cannot"]:
        assert ApplyWordReplacementsMatchingFoldedWordsStep()(word, operators) == (
            ApplyWordReplacementsKeepingStandardWordsStep()(word, operators)
        )
