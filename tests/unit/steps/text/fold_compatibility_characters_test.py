import pytest

from normalization.languages.base import LanguageOperators
from normalization.steps.text.fold_compatibility_characters import (
    FoldCompatibilityCharactersStep,
)

from .conftest import assert_text_step_registered


def test_step_is_registered():
    assert_text_step_registered(FoldCompatibilityCharactersStep)


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("１４：３０", "14:30"),
        ("№ 5", "No 5"),
        ("ﬁve", "five"),
        ("m²", "m2"),
        ("CO₂", "CO2"),
        ("20 ℃", "20 °C"),
        ("plain text", "plain text"),
    ],
)
def test_folds_compatibility_characters(
    text: str, expected: str, operators: LanguageOperators
):
    assert FoldCompatibilityCharactersStep()(text, operators) == expected


def test_keeps_the_ordinal_indicators(operators: LanguageOperators):
    assert (
        FoldCompatibilityCharactersStep()("el 1º y la 2ª", operators) == "el 1º y la 2ª"
    )
