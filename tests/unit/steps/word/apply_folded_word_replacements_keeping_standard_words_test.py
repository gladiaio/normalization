import pytest

from normalization.languages.base import LanguageOperators
from normalization.languages.danish import DanishOperators
from normalization.languages.finnish import FinnishOperators
from normalization.languages.registry import get_language_registry
from normalization.languages.spanish import SpanishOperators
from normalization.languages.swedish import SwedishOperators
from normalization.steps import get_step_registry
from normalization.steps.text.remove_diacritics_keeping_letters import (
    RemoveDiacriticsKeepingLettersStep,
)
from normalization.steps.word.apply_folded_word_replacements_keeping_standard_words import (
    ApplyFoldedWordReplacementsKeepingStandardWordsStep,
    compile_folded_word_table,
    fold_like_text,
)

_STEP = ApplyFoldedWordReplacementsKeepingStandardWordsStep()
_LANGUAGES = sorted(get_language_registry().items())


def test_step_is_registered():
    registry = get_step_registry()
    assert (
        registry["word"][_STEP.name]
        is ApplyFoldedWordReplacementsKeepingStandardWordsStep
    )


@pytest.mark.parametrize(
    "operators_cls, word, expected",
    [
        (SpanishOperators, "num", "numero"),  # key "núm"
        (SpanishOperators, "etc", "etcetera"),  # value "etcétera"
        (SpanishOperators, "pag", "pagina"),  # value "página"
        (DanishOperators, "grøntsager", "grønsager"),  # da keeps "ø"
        (DanishOperators, "grontsager", "grønsager"),  # matched fully folded
        (DanishOperators, "osv", "og så videre"),  # value "og så videre"
        (DanishOperators, "db", "decibel"),  # key "dB"
        (DanishOperators, "m2", "kvadratmeter"),  # key "m²"
        (SwedishOperators, "någonting", "någonting"),  # a value, not a key
        (SwedishOperators, "nånting", "någonting"),  # key "nånting"
        (SwedishOperators, "nanting", "någonting"),  # matched fully folded
        (FinnishOperators, "mä", "minä"),  # key "ma", written folded
    ],
)
def test_keys_and_values_are_folded_like_the_text(operators_cls, word, expected):
    assert _STEP(word, operators_cls()) == expected


def test_a_key_folding_onto_a_standard_word_is_left_out():
    # sv "sånt" folds to "sant" (true), "nåt" to "nat" (the folded "nät").
    operators = SwedishOperators()
    assert _STEP("sant", operators) == "sant"
    assert _STEP("nat", operators) == "nat"


def test_a_key_written_with_a_dot_is_left_out():
    table = compile_folded_word_table(
        {"u.": "unter", "st.": "sankt"}, LanguageOperators()
    )
    assert table.single == {}
    assert table.multi == []


def test_a_key_folding_to_several_words_goes_to_the_multi_word_table():
    table = compile_folded_word_table({"week-end": "weekend"}, LanguageOperators())
    assert table.single == {}
    [(pattern, value)] = table.multi
    assert pattern.sub(value, "ce week end") == "ce weekend"
    assert pattern.sub(value, "ce week endroit") == "ce week endroit"


def test_email_tokens_are_left_alone():
    assert _STEP("a@b.com", SpanishOperators()) == "a@b.com"


@pytest.mark.parametrize("code, operators_cls", _LANGUAGES)
def test_every_key_of_every_table_can_match(code, operators_cls):
    """Every key folds to a non-empty spelling, and keys folding alike agree."""
    operators = operators_cls()
    seen: dict[str, tuple[str, str]] = {}
    for key, value in operators.get_word_replacements_keeping_standard_words().items():
        if "." in key:
            continue
        folded_key = fold_like_text(key, operators)
        assert folded_key, f"{code}: key {key!r} folds to nothing"
        folded_value = fold_like_text(value, operators)
        if folded_key in seen:
            other_key, other_value = seen[folded_key]
            assert other_value == folded_value, (
                f"{code}: keys {other_key!r} and {key!r} fold to {folded_key!r} "
                f"with different values ({other_value!r}, {folded_value!r})"
            )
        seen[folded_key] = (key, folded_value)


@pytest.mark.parametrize("code, operators_cls", _LANGUAGES)
def test_no_value_brings_back_a_character_the_text_lost(code, operators_cls):
    operators = operators_cls()
    table = compile_folded_word_table(
        operators.get_word_replacements_keeping_standard_words(), operators
    )
    remove_diacritics = RemoveDiacriticsKeepingLettersStep()
    values = list(table.single.values()) + [value for _, value in table.multi]
    for value in values:
        assert remove_diacritics(value, operators) == value
        assert value == value.casefold()
