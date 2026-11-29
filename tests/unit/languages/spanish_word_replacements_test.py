import pytest

from normalization.languages.spanish import SpanishOperators
from normalization.pipeline.loader import load_pipeline
from normalization.steps.word.apply_word_replacements import (
    ApplyWordReplacementsStep,
)
from normalization.steps.word.apply_word_replacements_keeping_standard_words import (
    ApplyWordReplacementsKeepingStandardWordsStep,
)


@pytest.mark.parametrize("word", ["da", "d", "doc", "tel", "ing", "av"])
def test_keeps_words_that_are_also_abbreviations(word: str) -> None:
    operators = SpanishOperators()
    assert ApplyWordReplacementsKeepingStandardWordsStep()(word, operators) == word
    # apply_word_replacements (gladia-3) still applies them.
    assert ApplyWordReplacementsStep()(word, operators) != word


@pytest.mark.parametrize(
    ("word", "expected"),
    [("dr", "doctor"), ("etc", "etcétera"), ("ahorita", "ahora")],
)
def test_applies_other_keys(word: str, expected: str) -> None:
    step = ApplyWordReplacementsKeepingStandardWordsStep()
    assert step(word, SpanishOperators()) == expected


@pytest.mark.parametrize("first", ["gladia-3", "gladia-4"])
def test_presets_keep_their_own_table(first: str) -> None:
    """Both word steps cache a table per language: one preset never gets the other's."""
    expected = {"gladia-3": "me doña igual", "gladia-4": "me da igual"}
    for preset in [first, *(p for p in expected if p != first)]:
        assert load_pipeline(preset, "es").normalize("me da igual") == expected[preset]
