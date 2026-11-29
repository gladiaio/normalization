import pytest

from normalization.languages.danish import DanishOperators
from normalization.languages.french import FrenchOperators
from normalization.steps.text.apply_folded_word_replacements_across_words import (
    ApplyFoldedWordReplacementsAcrossWordsStep,
)

from .conftest import assert_text_step_registered

_STEP = ApplyFoldedWordReplacementsAcrossWordsStep()


def test_step_is_registered():
    assert_text_step_registered(ApplyFoldedWordReplacementsAcrossWordsStep)


@pytest.mark.parametrize(
    "operators_cls, text, expected",
    [
        (FrenchOperators, "ce week end", "ce weekend"),  # key "week-end"
        (FrenchOperators, "un e mail", "un email"),  # key "e-mail"
        (FrenchOperators, "les week ends", "les weekends"),
        (DanishOperators, "50 km t", "50 kilometer i timen"),  # key "km/t"
        (DanishOperators, "et check in", "et checkin"),
    ],
)
def test_keys_folding_to_several_words(operators_cls, text, expected):
    assert _STEP(text, operators_cls()) == expected


def test_only_whole_words_match():
    assert _STEP("le week endroit", FrenchOperators()) == "le week endroit"
    assert _STEP("un tee mail", FrenchOperators()) == "un tee mail"
