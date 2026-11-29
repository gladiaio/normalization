import pytest

from normalization.languages.base import LanguageOperators
from normalization.languages.spanish import SpanishOperators
from normalization.steps.text.expand_dotted_abbreviations import (
    ExpandDottedAbbreviationsStep,
)

from .conftest import assert_text_step_registered


def test_step_is_registered() -> None:
    assert_text_step_registered(ExpandDottedAbbreviationsStep)


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("D. Juan Pérez", "don Juan Pérez"),
        ("con Dña. María", "con doña María"),
        ("D.ª María", "doña María"),
        ("Tel. 912 345 678", "teléfono 912 345 678"),
        ("tel. 555", "teléfono 555"),
        ("la Av. de la Constitución", "la avenida de la Constitución"),
        ("el Ing. Pérez", "el ingeniero Pérez"),
    ],
)
def test_expands_with_the_dot(text: str, expected: str) -> None:
    assert ExpandDottedAbbreviationsStep()(text, SpanishOperators()) == expected


@pytest.mark.parametrize(
    "text",
    [
        "me da igual",
        "vitamina D",
        "la ciudad de Da Nang",
        "tel aviv",
        "vitamina D.",  # nothing follows the dot
        "es el tel.",
        "el DNI 12345678Z",
        "C.D. Juan",  # part of a longer dotted token
    ],
)
def test_leaves_words_without_the_dot(text: str) -> None:
    assert ExpandDottedAbbreviationsStep()(text, SpanishOperators()) == text


def test_no_op_without_config() -> None:
    assert ExpandDottedAbbreviationsStep()("D. Juan", LanguageOperators()) == (
        "D. Juan"
    )
