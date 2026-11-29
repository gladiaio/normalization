"""protect_fractions, read_spoken_fractions and restore_fractions (gladia-5)."""

import pytest

from normalization.constants.protectors import fraction_placeholder
from normalization.languages.base import LanguageOperators
from normalization.languages.english import EnglishOperators
from normalization.languages.french import FrenchOperators
from normalization.steps.text.placeholders import (
    ProtectFractionsStep,
    RestoreFractionsStep,
)
from normalization.steps.text.read_spoken_fractions import ReadSpokenFractionsStep

from .conftest import assert_text_step_registered

_F34 = fraction_placeholder("3", "4")


@pytest.mark.parametrize(
    "step", [ProtectFractionsStep, ReadSpokenFractionsStep, RestoreFractionsStep]
)
def test_step_is_registered(step) -> None:
    assert_text_step_registered(step)


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("3/4 cup", f"{_F34} cup"),
        ("3 / 4 cup", f"{_F34} cup"),
        ("29 3/4", f"29 {_F34}"),
        ("18/20", fraction_placeholder("18", "20")),
        # A leading zero or a numerator not below the denominator: a date or a ratio.
        ("24/7", "24/7"),
        ("02/05", "02/05"),
        ("12/03", "12/03"),
        ("4/4", "4/4"),
        # A date, a longer number, a unit and a chain of slashes stay.
        ("03/05/2024", "03/05/2024"),
        ("2020/2021", "2020/2021"),
        ("5 l/100 km", "5 l/100 km"),
        ("1/2/3", "1/2/3"),
        ("5/5-2020", "5/5-2020"),
        ("3/4-inch", f"{_F34}-inch"),
        ("1 / 2 / 3", "1 / 2 / 3"),
        ("3/4.5", "3/4.5"),
    ],
)
def test_protects_typed_fractions(
    text: str, expected: str, operators: LanguageOperators
) -> None:
    assert ProtectFractionsStep()(text, operators) == expected


def test_restores_fractions(operators: LanguageOperators) -> None:
    text = f"29 {_F34} and {fraction_placeholder('7', '8')}"
    assert RestoreFractionsStep()(text, operators) == "29 3/4 and 7/8"


@pytest.mark.parametrize(
    ("operators", "text", "expected"),
    [
        (EnglishOperators(), "3 quarters of it", f"{_F34} of it"),
        (EnglishOperators(), "3 fourths", _F34),
        (EnglishOperators(), "29 and 3 quarters", f"29 {_F34}"),
        (FrenchOperators(), "29 et 3 quarts", f"29 {_F34}"),
        # No number, or a number not below the denominator.
        (EnglishOperators(), "a quarter past", "a quarter past"),
        (FrenchOperators(), "un quart d heure", "un quart d heure"),
        (EnglishOperators(), "5 quarters", "5 quarters"),
    ],
)
def test_reads_spoken_fractions(
    operators: LanguageOperators, text: str, expected: str
) -> None:
    assert ReadSpokenFractionsStep()(text, operators) == expected


def test_spoken_fractions_skipped_without_data(operators: LanguageOperators) -> None:
    assert ReadSpokenFractionsStep()("3 quarters", operators) == "3 quarters"
