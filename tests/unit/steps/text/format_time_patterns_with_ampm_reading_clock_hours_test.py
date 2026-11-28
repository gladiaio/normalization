import pytest

from normalization.languages.english import EnglishOperators
from normalization.steps.text.format_time_patterns_with_ampm import (
    FormatTimePatternsWithAmpmReadingClockHoursStep,
)

from .conftest import assert_text_step_registered


def test_step_is_registered():
    assert_text_step_registered(FormatTimePatternsWithAmpmReadingClockHoursStep)


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("5 45 p m", "5:45 pm"),
        ("545 pm", "5:45 pm"),
        ("1130 am", "11:30 am"),
        ("in 2020 am i right", "in 2020 am i right"),
        ("the 1950 am radio", "the 1950 am radio"),
        ("875 pm", "875 pm"),
        ("13 30 p m", "13 30 p m"),
    ],
)
def test_only_valid_clock_times_are_formatted(
    english_operators: EnglishOperators, text: str, expected: str
):
    step = FormatTimePatternsWithAmpmReadingClockHoursStep()
    assert step(text, english_operators) == expected


def test_language_without_am_pm_is_unchanged(operators):
    step = FormatTimePatternsWithAmpmReadingClockHoursStep()
    assert step("545 pm", operators) == "545 pm"
