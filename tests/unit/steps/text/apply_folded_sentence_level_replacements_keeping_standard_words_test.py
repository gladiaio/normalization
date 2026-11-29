import pytest

from normalization.languages.base import LanguageConfig, LanguageOperators
from normalization.languages.danish import DanishOperators
from normalization.languages.french import FrenchOperators
from normalization.steps.text.apply_folded_sentence_level_replacements_keeping_standard_words import (
    ApplyFoldedSentenceLevelReplacementsKeepingStandardWordsStep,
)

from .conftest import assert_text_step_registered

_STEP = ApplyFoldedSentenceLevelReplacementsKeepingStandardWordsStep()


def test_step_is_registered():
    assert_text_step_registered(
        ApplyFoldedSentenceLevelReplacementsKeepingStandardWordsStep
    )


@pytest.mark.parametrize(
    "text, expected",
    [
        ("un super prédateur", "un superprédateur"),
        ("un Super Prédateur", "un superprédateur"),
        ("un super predateur", "un superprédateur"),
        ("mètres carrés", "m2"),
        ("Metres Carres", "m2"),
        ("un relevé d heure", "un releve d heures"),
        # the text around a match keeps its accents
        ("la pièce fait 20 mètres carrés à côté", "la pièce fait 20 m2 à côté"),
    ],
)
def test_phrases_match_whatever_their_case_and_accents(text, expected):
    assert _STEP(text, FrenchOperators()) == expected


def test_the_letters_of_the_language_are_kept():
    # Danish keeps "æ": "immer væk" matches as written, not in its folded form.
    assert _STEP("han er immer væk", DanishOperators()) == "han er immervæk"
    assert _STEP("han er immer vaek", DanishOperators()) == "han er immer vaek"


def test_decomposed_accents_are_replaced_with_their_letter():
    assert _STEP("un super prédateur", FrenchOperators()) == "un superprédateur"


def test_only_whole_characters_match():
    # "ß" folds to "ss" and "½" to "1⁄2": a key matches them whole, never part of one.
    operators = LanguageOperators(
        LanguageConfig(code="test-ss", sentence_replacements={"ss a": "x", "2 b": "y"})
    )
    assert _STEP("ß a", operators) == "x"
    assert _STEP("2 b", operators) == "y"
    assert _STEP("½ b", operators) == "½ b"


def test_no_table_leaves_the_text_alone():
    assert _STEP("un super prédateur", LanguageOperators()) == "un super prédateur"
