import pytest

from normalization.steps.text.remove_leading_zero_from_clock_times import (
    RemoveLeadingZeroFromClockTimesStep,
)

from .conftest import assert_text_step_registered


def test_step_is_registered():
    assert_text_step_registered(RemoveLeadingZeroFromClockTimesStep)


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("um 09:30 uhr", "um 9:30 uhr"),
        ("00:15", "0:15"),
        ("10:05", "10:05"),
        ("9:00", "9:00"),
        # Not a clock time.
        ("version 1.09:30", "version 1.09:30"),
        ("09:75", "09:75"),
    ],
)
def test_leading_zero_of_the_hour_is_removed(operators, text: str, expected: str):
    assert RemoveLeadingZeroFromClockTimesStep()(text, operators) == expected
