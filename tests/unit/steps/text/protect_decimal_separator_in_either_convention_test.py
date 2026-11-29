import pytest

from normalization.languages.registry import get_language_registry
from normalization.steps.text.placeholders import (
    ProtectDecimalSeparatorInEitherConventionStep,
)

from .conftest import assert_text_step_registered


def test_step_is_registered():
    assert_text_step_registered(ProtectDecimalSeparatorInEitherConventionStep)


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("3,5 Prozent", "3XDECIMALX5 Prozent"),
        ("3.5 Prozent", "3XDECIMALX5 Prozent"),
        ("19.90 Franken", "19XDECIMALX90 Franken"),
        # Three digits: a thousands group, left to the thousands steps.
        ("1.500", "1.500"),
        # More groups, a letter before, a day and a month: left alone.
        ("1.2.3", "1.2.3"),
        ("v1.5", "v1.5"),
        ("am 3.5.", "am 3.5."),
    ],
)
def test_other_separator_before_one_or_two_digits(text: str, expected: str):
    german = get_language_registry()["de"]()
    step = ProtectDecimalSeparatorInEitherConventionStep()
    assert step(text, german) == expected
