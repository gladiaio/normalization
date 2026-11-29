"""The gladia-5 steps that read thousands spaces, vulgar fractions and dotted codes."""

import pytest

from normalization.languages.base import LanguageOperators
from normalization.steps.text.join_thousands_groups_written_with_spaces import (
    JoinThousandsGroupsWrittenWithSpacesStep,
)
from normalization.steps.text.split_dotted_codes_glued_to_letters import (
    SplitDottedCodesGluedToLettersStep,
)
from normalization.steps.text.split_vulgar_fractions_from_whole_numbers import (
    SplitVulgarFractionsFromWholeNumbersStep,
)

from .conftest import assert_text_step_registered


@pytest.mark.parametrize(
    "step",
    [
        JoinThousandsGroupsWrittenWithSpacesStep,
        SplitDottedCodesGluedToLettersStep,
        SplitVulgarFractionsFromWholeNumbersStep,
    ],
)
def test_step_is_registered(step) -> None:
    assert_text_step_registered(step)


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("unos 40 000 habitantes", "unos 40000 habitantes"),
        ("1 234 567 people", "1234567 people"),
        ("1 234,56 euros", "1234,56 euros"),
        ("40 000km", "40000km"),
        # A year then a number, and two numbers that are not one with thousands.
        ("in 2020 50 people", "in 2020 50 people"),
        ("en 1976 300 personas", "en 1976 300 personas"),
        ("2 30 days", "2 30 days"),
        # A run is joined whole or not at all.
        ("call 620 911 3040", "call 620 911 3040"),
        ("06 123 456", "06 123 456"),
        ("1,5 000", "1,5 000"),
        # A year before a number with thousands stays apart from it.
        ("en 2019 40 000 personas", "en 2019 40000 personas"),
        ("in 2020 50 people", "in 2020 50 people"),
    ],
)
def test_joins_thousands_groups(
    text: str, expected: str, operators: LanguageOperators
) -> None:
    assert JoinThousandsGroupsWrittenWithSpacesStep()(text, operators) == expected


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("29¾ inches", "29 3/4 inches"),
        ("29 ¾ inches", "29 3/4 inches"),
        ("½ cup", "1/2 cup"),
        ("29⅞", "29 7/8"),
        ("29 3⁄4", "29 3/4"),
        ("29 3/4", "29 3/4"),
    ],
)
def test_splits_vulgar_fractions(
    text: str, expected: str, operators: LanguageOperators
) -> None:
    assert SplitVulgarFractionsFromWholeNumbersStep()(text, operators) == expected


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("el 802.11n estándar", "el 802 11n estándar"),
        ("802.11a, 802.11b", "802 11a, 802 11b"),
        ("802.11ac.", "802 11ac."),
        # Decimals with a unit, and a dotted number with no letter.
        ("2.4GHz", "2.4GHz"),
        ("3.5m", "3.5m"),
        ("12.5kg", "12.5kg"),
        ("433.92MHz", "433.92MHz"),
        ("802.11", "802.11"),
        ("v1.2.3a", "v1.2.3a"),
        # A dot between thousands, glued to a unit.
        ("100.000km", "100.000km"),
        ("1.000.000kg", "1.000.000kg"),
    ],
)
def test_splits_dotted_codes(
    text: str, expected: str, operators: LanguageOperators
) -> None:
    assert SplitDottedCodesGluedToLettersStep()(text, operators) == expected
