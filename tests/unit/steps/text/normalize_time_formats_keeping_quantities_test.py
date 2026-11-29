import pytest

from normalization.languages.base import LanguageOperators
from normalization.languages.english import EnglishOperators
from normalization.languages.romanian import RomanianOperators
from normalization.steps.text.normalize_numeric_time_formats import (
    NormalizeNumericTimeFormatsStep,
)
from normalization.steps.text.normalize_time_formats_keeping_quantities import (
    NormalizeTimeFormatsKeepingQuantitiesStep,
)

from .conftest import assert_text_step_registered


def test_step_is_registered() -> None:
    assert_text_step_registered(NormalizeTimeFormatsKeepingQuantitiesStep)


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("la opt zece oameni", "la opt zece oameni"),
        ("după trei și jumătate de ani", "după trei și jumătate de ani"),
        ("la opt și treizeci", "la 8:30"),
        ("la 8:00", "la 8"),
    ],
)
def test_romanian_keeps_quantities(text: str, expected: str) -> None:
    step = NormalizeTimeFormatsKeepingQuantitiesStep()
    assert step(text, RomanianOperators()) == expected


@pytest.mark.parametrize(
    "operators", [LanguageOperators(), EnglishOperators()], ids=["default", "en"]
)
@pytest.mark.parametrize("text", ["at 5:45pm", "05:45 PM", "la opt zece"])
def test_other_languages_normalize_as_usual(operators, text: str) -> None:
    assert NormalizeTimeFormatsKeepingQuantitiesStep()(
        text, operators
    ) == NormalizeNumericTimeFormatsStep()(text, operators)
