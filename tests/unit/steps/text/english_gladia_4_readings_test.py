"""The gladia-4 steps and switches of the English tables and contractions (#145, #146)."""

import pytest

from normalization.languages.base import LanguageOperators
from normalization.languages.english import EnglishOperators
from normalization.steps.text.apply_sentence_level_replacements_keeping_standard_words import (
    ApplySentenceLevelReplacementsKeepingStandardWordsStep,
)
from normalization.steps.text.expand_abbreviations_around_names import (
    ExpandAbbreviationsAroundNamesStep,
)
from normalization.steps.text.expand_contractions import (
    ExpandContractionsStep,
    ExpandContractionsWithoutSlangStep,
)
from normalization.steps.text.replace_currency import (
    ReplaceCurrencyStep,
    ReplaceCurrencyWithSingularAfterOneStep,
)
from normalization.steps.text.spell_oclock_word_as_written import (
    SpellOclockWordAsWrittenStep,
)
from normalization.steps.word.apply_word_replacements import ApplyWordReplacementsStep
from normalization.steps.word.apply_word_replacements_keeping_standard_words import (
    ApplyWordReplacementsKeepingStandardWordsStep,
)

from .conftest import assert_text_step_registered

_EN = EnglishOperators()


@pytest.mark.parametrize(
    "step_cls",
    [
        ApplySentenceLevelReplacementsKeepingStandardWordsStep,
        ExpandAbbreviationsAroundNamesStep,
        ReplaceCurrencyWithSingularAfterOneStep,
        SpellOclockWordAsWrittenStep,
    ],
)
def test_steps_are_registered(step_cls) -> None:
    assert_text_step_registered(step_cls)


@pytest.mark.parametrize(
    "text, expected",
    [
        ("it's been a long day", "it has been a long day"),
        ("he’s never been there", "he has never been there"),
        ("she's got a car", "she has got a car"),
        ("it's called a ferry", "it is called a ferry"),
        ("he'd gone home", "he had gone home"),
        ("she'd already finished", "she had already finished"),
        ("you'd better go", "you had better go"),
        ("I'd need a hand", "I would need a hand"),
        ("he'd come along", "he would come along"),
    ],
)
def test_contractions_read_has_and_had_before_their_participles(
    text: str, expected: str
) -> None:
    assert ExpandContractionsWithoutSlangStep()(text, _EN) == expected


def test_gladia_3_contractions_keep_is_and_would() -> None:
    assert ExpandContractionsStep()("it's been", _EN) == "it is been"
    assert ExpandContractionsStep()("he'd gone", _EN) == "he would gone"


@pytest.mark.parametrize(
    "text, expected",
    [
        ("on Main St.", "on Main street"),
        ("10 Downing St", "10 Downing street"),
        ("42nd St", "42nd street"),
        ("St. Paul", "saint Paul"),
        ("St.Louis", "saint Louis"),
        ("Gen. Patton", "general Patton"),
        ("Rep Smith voted", "representative Smith voted"),
        ("Gen Z", "Gen Z"),
        ("gen z", "gen z"),
        ("a rep from sales", "a rep from sales"),
        ("the .gov site", "the .gov site"),
        ("No. 1 in the charts", "number 1 in the charts"),
        ("no. 5", "number 5"),
        ("say no. Then go", "say no. Then go"),
    ],
)
def test_abbreviations_are_read_from_the_capitals_around_them(
    text: str, expected: str
) -> None:
    assert ExpandAbbreviationsAroundNamesStep()(text, _EN) == expected


def test_abbreviations_step_is_a_no_op_by_default() -> None:
    assert ExpandAbbreviationsAroundNamesStep()("St. Paul", LanguageOperators()) == (
        "St. Paul"
    )


@pytest.mark.parametrize(
    "word, expected",
    [
        ("talk", "talk"),
        ("cannot", "cannot"),
        ("solution", "solution"),
        ("peoples", "peoples"),
        ("tonnes", "tonnes"),
        ("because", "because"),
        ("pound", "pound"),
        ("st", "st"),
        ("gen", "gen"),
        ("alright", "all right"),
        ("colour", "color"),
        ("mr", "mister"),
    ],
)
def test_english_word_table_keeps_different_words_apart(
    word: str, expected: str
) -> None:
    assert ApplyWordReplacementsKeepingStandardWordsStep()(word, _EN) == expected


def test_gladia_3_word_table_is_unchanged() -> None:
    step = ApplyWordReplacementsStep()
    assert step("talk", _EN) == "talked"
    assert step("st", _EN) == "saint"
    assert step("cannot", _EN) == "could not"


@pytest.mark.parametrize(
    "text, expected",
    [
        ("fire fire", "fire fire"),
        ("all right-handed", "all right-handed"),
        ("good bye", "goodbye"),
    ],
)
def test_english_phrase_table_drops_one_off_entries(text: str, expected: str) -> None:
    step = ApplySentenceLevelReplacementsKeepingStandardWordsStep()
    assert step(text, _EN) == expected


def test_oclock_is_spelled_with_its_apostrophe() -> None:
    step = SpellOclockWordAsWrittenStep()
    assert step("five oclock", _EN) == "five o'clock"
    assert step("five OClock", _EN) == "five o'clock"
    assert step("five o'clock", _EN) == "five o'clock"
    assert step("five oclock", LanguageOperators()) == "five oclock"


@pytest.mark.parametrize(
    "text, expected",
    [
        ("$1", "1 dollar"),
        ("£1", "1 pound"),
        ("1€", "1 euro"),
        ("$2", "2 dollars"),
        ("$10", "10 dollars"),
        ("$1XDECIMALX50", "1XDECIMALX50 dollars"),
    ],
)
def test_currency_is_singular_after_one(text: str, expected: str) -> None:
    assert ReplaceCurrencyWithSingularAfterOneStep()(text, _EN) == expected


def test_gladia_3_currency_keeps_the_plural_after_one() -> None:
    assert ReplaceCurrencyStep()("$1", _EN) == "1 dollars"
