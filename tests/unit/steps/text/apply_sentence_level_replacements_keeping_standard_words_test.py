from normalization.languages.base import LanguageOperators
from normalization.languages.dutch import DutchOperators
from normalization.languages.german import GermanOperators
from normalization.steps.text.apply_sentence_level_replacements import (
    ApplySentenceLevelReplacementsStep,
)
from normalization.steps.text.apply_sentence_level_replacements_keeping_standard_words import (
    ApplySentenceLevelReplacementsKeepingStandardWordsStep,
)

from .conftest import assert_text_step_registered

_STEP = ApplySentenceLevelReplacementsKeepingStandardWordsStep()


def test_step_is_registered():
    assert_text_step_registered(ApplySentenceLevelReplacementsKeepingStandardWordsStep)


def test_dutch_keeps_checks(dutch_operators: DutchOperators):
    assert _STEP("check de checks", dutch_operators) == "check de checks"
    assert (
        ApplySentenceLevelReplacementsStep()("check de checks", dutch_operators)
        == "check de cheques"
    )


def test_dutch_keeps_the_other_phrases(dutch_operators: DutchOperators):
    assert _STEP("goeiemiddag kollega", dutch_operators) == "goedemiddag collega"


def test_falls_back_to_sentence_replacements():
    # German has a phrase table and no gladia-4 table of its own.
    operators = GermanOperators()
    text = "eine wild card"
    assert _STEP(text, operators) == "eine wildcard"
    assert _STEP(text, operators) == ApplySentenceLevelReplacementsStep()(
        text, operators
    )


def test_no_table_is_a_no_op(operators: LanguageOperators):
    assert _STEP("check de checks", operators) == "check de checks"
