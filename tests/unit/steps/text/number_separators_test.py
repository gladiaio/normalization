"""protect_number_separators_keeping_numbers_apart, remove_spaces_within_digit_sequences,
expand_alphanumeric_codes_keeping_digit_runs and
fix_one_word_in_numeric_contexts_across_number_separators: the gladia-4 steps that keep
two numbers apart and join the groups of one number."""

import pytest

from normalization.constants.protectors import ProtectPlaceholder
from normalization.languages.english import EnglishOperators
from normalization.languages.french import FrenchOperators
from normalization.languages.portuguese import PortugueseOperators
from normalization.steps.text.expand_alphanumeric_codes import (
    ExpandAlphanumericCodesKeepingDigitRunsStep,
    ExpandAlphanumericCodesStep,
)
from normalization.steps.text.fix_one_word_in_numeric_contexts import (
    FixOneWordInNumericContextsAcrossNumberSeparatorsStep,
)
from normalization.steps.text.normalize_punctuation_between_number_words import (
    NormalizePunctuationBetweenNumberWordsKeepingListsStep,
    NormalizePunctuationBetweenNumberWordsStep,
)
from normalization.steps.text.placeholders import (
    ProtectNumberSeparatorsKeepingNumbersApartStep,
)
from normalization.steps.text.remove_spaces_within_digit_sequences import (
    RemoveSpacesWithinDigitSequencesStep,
)

from .conftest import assert_text_step_registered

M = ProtectPlaceholder.NUMBER_LIST_COMMA.value


@pytest.mark.parametrize(
    "step_cls",
    [
        ProtectNumberSeparatorsKeepingNumbersApartStep,
        RemoveSpacesWithinDigitSequencesStep,
        ExpandAlphanumericCodesKeepingDigitRunsStep,
        FixOneWordInNumericContextsAcrossNumberSeparatorsStep,
    ],
)
def test_steps_are_registered(step_cls) -> None:
    assert_text_step_registered(step_cls)


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("July 4, 1976", f"July 4 {M} 1976"),
        ("in 1984. 19 people", f"in 1984 {M} 19 people"),
        ("2-3 days", f"2 {M}3 days"),
        ("5 – 10", f"5 {M}10"),
        ("3/4", f"3 {M}4"),
        ("05/02/2024", f"05 {M}02 {M}2024"),
        ("2024-05-02", f"2024 {M}05 {M}02"),
        ("02-05-2024", f"02 {M}05 {M}2024"),
        ("2:1", f"2 {M}1"),
        ("5'10", f"5 {M}10"),
        ("1990-2000", f"1990 {M}2000"),
        # One number written with hyphens or apostrophes: joined.
        ("555-123-4567", "5551234567"),
        ("06-12-34-56-78", "0612345678"),
        ("555-1234", f"555 {M}1234"),
        ("(619) 981-0181", "(619) 9810181"),
        ("3-0", f"3 {M}0"),
        ("500-1000", f"500 {M}1000"),
        ("1'000'000", "1000000"),
        # Nothing between two numbers, or a decimal: left alone.
        ("in 2020 50 people", "in 2020 50 people"),
        ("3,5 kg", "3,5 kg"),
        ("version 2.0", "version 2.0"),
    ],
)
def test_protect_number_separators(text: str, expected: str) -> None:
    step = ProtectNumberSeparatorsKeepingNumbersApartStep()
    assert step(text, EnglishOperators()) == expected


@pytest.mark.parametrize(
    ("operators_cls", "text", "expected"),
    [
        # Three groups or more: one dictated sequence.
        (EnglishOperators, "1 2 3", "123"),
        (EnglishOperators, "call 06 12 34 56 78", "call 0612345678"),
        # Two numbers side by side stay apart.
        (EnglishOperators, "in 2020 50 people", "in 2020 50 people"),
        (EnglishOperators, "2 3 days", "2 3 days"),
        (EnglishOperators, "july 4 1976", "july 4 1976"),
        # A leading zero or a phone plus: a code.
        (EnglishOperators, "0 6", "06"),
        (EnglishOperators, "+33 612345678", "+33612345678"),
        (EnglishOperators, "score 3 0", "score 3 0"),
        # Two numbers read in pairs stay apart: a year and a range look the same.
        (EnglishOperators, "20 30 people", "20 30 people"),
        # A thousands space, only where the language writes one.
        (FrenchOperators, "10 000 personnes", "10000 personnes"),
        (EnglishOperators, "10 000 people", "10 000 people"),
        # Never across a marker, nor into a word.
        (EnglishOperators, f"1 2 3 {M}4 5 6", f"123 {M}456"),
        (EnglishOperators, f"1 {M} 2 {M} 3", f"1 {M} 2 {M} 3"),
        (EnglishOperators, "the 2 3rd", "the 2 3rd"),
    ],
)
def test_remove_spaces_within_digit_sequences(
    operators_cls, text: str, expected: str
) -> None:
    step = RemoveSpacesWithinDigitSequencesStep()
    assert step(text, operators_cls()) == expected


@pytest.mark.parametrize(
    ("text", "expected", "gladia_3"),
    [
        ("80kg", "80 kg", "8 0 K G"),
        ("ABC123", "ABC 123", "A B C 1 2 3"),
        ("A1B22", "A 1 B 22", "A 1 B 2 2"),
        ("the 1990s", "the 1990 s", "the 1 9 9 0 S"),
        ("1min30", "1 min 30", "1 M I N 3 0"),
        ("iPhone15", "iPhone 15", "I P H O N E 1 5"),
        # A word is left whole, in capitals too.
        ("NASA and Nasa", "NASA and Nasa", "N A S A and Nasa"),
        ("WARSZAWA i KRAKÓW", "WARSZAWA i KRAKÓW", "W A R S Z A W A i KRAKÓW"),
        # Letters of any spaced script; never a script written without spaces.
        ("5år", "5 år", "5år"),
        ("70кг", "70 кг", "70кг"),
        ("iPhone15を買った", "iPhone15を買った", "iPhone15を買った"),
        # Ordinals, fractions and e-mail addresses are left whole.
        ("the 1st", "the 1st", "the 1st"),
        ("2½ years", "2½ years", "2½ years"),
        ("jan123@example.com", "jan123@example.com", "J A N 1 2 3@example.com"),
    ],
)
def test_expand_alphanumeric_codes_keeping_digit_runs(
    text: str, expected: str, gladia_3: str
) -> None:
    operators = EnglishOperators()
    assert ExpandAlphanumericCodesKeepingDigitRunsStep()(text, operators) == expected
    assert ExpandAlphanumericCodesStep()(text, operators) == gladia_3


@pytest.mark.parametrize(
    ("operators_cls", "text", "expected"),
    [
        (EnglishOperators, f"the score was 2 {M}one", f"the score was 2 {M}1"),
        (EnglishOperators, f"one {M}2 cup", f"1 {M}2 cup"),
        (EnglishOperators, "2 one", "2 1"),
        # A spaced marker (a comma) stays a boundary.
        (PortugueseOperators, f"em 2023 {M} uma pessoa", f"em 2023 {M} uma pessoa"),
    ],
)
def test_fix_one_word_across_number_separators(
    operators_cls, text: str, expected: str
) -> None:
    step = FixOneWordInNumericContextsAcrossNumberSeparatorsStep()
    assert step(text, operators_cls()) == expected


@pytest.mark.parametrize(
    ("text", "gladia_4", "gladia_3"),
    [
        ("one, two, three", "one , two , three", "one two three"),
        ("seven... zero", "seven zero", "seven zero"),
        ("ninety-nine", "ninety nine", "ninety nine"),
    ],
)
def test_normalize_punctuation_keeping_lists(
    text: str, gladia_4: str, gladia_3: str
) -> None:
    operators = EnglishOperators()
    assert (
        NormalizePunctuationBetweenNumberWordsKeepingListsStep()(text, operators)
        == gladia_4
    )
    assert NormalizePunctuationBetweenNumberWordsStep()(text, operators) == gladia_3


def test_normalize_punctuation_keeping_lists_is_registered() -> None:
    assert_text_step_registered(NormalizePunctuationBetweenNumberWordsKeepingListsStep)
