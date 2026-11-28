import pytest

from normalization.languages.english import EnglishOperators
from normalization.languages.french import FrenchOperators
from normalization.languages.german import GermanOperators
from normalization.languages.spanish import SpanishOperators
from normalization.steps.text.remove_thousand_separators import (
    RemoveThousandSeparatorsInEitherConventionStep,
    RemoveThousandSeparatorsStep,
)

from .conftest import assert_text_step_registered


def test_step_is_registered() -> None:
    assert_text_step_registered(RemoveThousandSeparatorsInEitherConventionStep)


@pytest.mark.parametrize(
    ("operators_cls", "text", "expected"),
    [
        # Both separators: the last one is the decimal separator.
        (EnglishOperators, "1,234.56", "1234.56"),
        (EnglishOperators, "1.234,56", "1234.56"),
        (SpanishOperators, "$1,234.56", "$1234,56"),
        (SpanishOperators, "1.234.567,89", "1234567,89"),
        # One separator repeated between groups of three digits.
        (EnglishOperators, "$1,200,000,000", "$1200000000"),
        (EnglishOperators, "1.000.000", "1000000"),
        (SpanishOperators, "1,000,000", "1000000"),
        # A lone comma before three digits, in any language.
        (SpanishOperators, "cuesta 1,000 pesos", "cuesta 1000 pesos"),
        (GermanOperators, "10,000 Menschen", "10000 Menschen"),
        (SpanishOperators, "0,125 litros", "0,125 litros"),
        # The language's own thousands separator.
        (SpanishOperators, "1.000 pesos", "1000 pesos"),
        (FrenchOperators, "15 000 personnes", "15000 personnes"),
        (FrenchOperators, "le 12 15 000 personnes", "le 12 15000 personnes"),
        (FrenchOperators, "en 2020 500 personnes", "en 2020 500 personnes"),
        # A list written without spaces.
        (SpanishOperators, "1,2,3", "1, 2, 3"),
        # Left to the decimal and technical steps.
        (EnglishOperators, "1.234", "1.234"),
        (SpanishOperators, "3,5", "3,5"),
        (SpanishOperators, "192.168.1.1", "192.168.1.1"),
        (GermanOperators, "die IP 192.168.0.1", "die IP 192.168.0.1"),
        (EnglishOperators, "version 1.2.3", "version 1.2.3"),
    ],
)
def test_thousands_read_in_either_convention(
    operators_cls, text: str, expected: str
) -> None:
    step = RemoveThousandSeparatorsInEitherConventionStep()
    assert step(text, operators_cls()) == expected


@pytest.mark.parametrize(
    ("operators_cls", "text", "gladia_3"),
    [
        (EnglishOperators, "$1,200,000,000", "$1200000,000"),
        (SpanishOperators, "192.168.1.1", "192168.1.1"),
        (SpanishOperators, "cuesta 1,000 pesos", "cuesta 1,000 pesos"),
    ],
)
def test_gladia_3_step_is_unchanged(operators_cls, text: str, gladia_3: str) -> None:
    assert RemoveThousandSeparatorsStep()(text, operators_cls()) == gladia_3
