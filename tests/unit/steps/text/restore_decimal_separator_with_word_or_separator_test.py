import pytest

from normalization.constants import ProtectPlaceholder
from normalization.languages.base import LanguageConfig, LanguageOperators
from normalization.languages.registry import get_language_registry
from normalization.pipeline.loader import load_pipeline
from normalization.steps.text.placeholders import (
    RestoreDecimalSeparatorWithWordOrSeparatorStep,
    RestoreUnitDecimalWithWordOrSeparatorStep,
)

_DECIMAL = ProtectPlaceholder.DECIMAL_SEPARATOR.value
_STEP = RestoreDecimalSeparatorWithWordOrSeparatorStep()


@pytest.mark.parametrize(
    ("language", "expected"),
    [
        ("pl", "6.5"),  # no decimal word: the separator
        ("en", "6 point 5"),  # a decimal word: as restore_decimal_separator_with_word
        ("fr", "6 virgule 5"),
    ],
)
def test_restores_word_or_separator(language: str, expected: str) -> None:
    operators = get_language_registry()[language]()
    assert _STEP(f"6{_DECIMAL}5", operators) == expected


def test_restores_the_language_separator() -> None:
    operators = LanguageOperators(LanguageConfig(code="xx", decimal_separator=","))
    assert _STEP(f"6{_DECIMAL}5", operators) == "6,5"


def test_gladia_5_pipeline_validates_with_the_new_restore() -> None:
    pipeline = load_pipeline("gladia-5", "default")
    assert (
        "restore_decimal_separator_with_word_or_separator"
        in (pipeline.describe()["text_post_steps"])
    )


def test_unit_decimal_restores_word_or_separator() -> None:
    step = RestoreUnitDecimalWithWordOrSeparatorStep()
    unit_decimal = ProtectPlaceholder.UNIT_DECIMAL.value
    assert step(f"9{unit_decimal}8 m/s", get_language_registry()["pl"]()) == "9.8 m/s"
    assert step(f"9{unit_decimal}8 m/s", get_language_registry()["en"]()) == (
        "9 point 8 m/s"
    )
