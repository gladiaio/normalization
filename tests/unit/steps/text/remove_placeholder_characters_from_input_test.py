import pytest

from normalization.constants.protectors import ProtectPlaceholder
from normalization.languages.base import LanguageOperators
from normalization.pipeline.loader import load_pipeline
from normalization.steps.text.remove_placeholder_characters_from_input import (
    RemovePlaceholderCharactersFromInputStep,
)

from .conftest import assert_text_step_registered


def test_step_is_registered():
    assert_text_step_registered(RemovePlaceholderCharactersFromInputStep)


def test_removes_the_symbol_placeholders(operators: LanguageOperators):
    step = RemovePlaceholderCharactersFromInputStep()
    assert step("§ 5 † 1832 ‡ ¤ ¶", operators).split() == ["5", "1832"]


def test_removes_the_word_placeholders_in_any_case(operators: LanguageOperators):
    step = RemovePlaceholderCharactersFromInputStep()
    assert step("a XPLUSX b xatx c XDecimalX d", operators).split() == list("abcd")


@pytest.mark.parametrize("placeholder", [p.value for p in ProtectPlaceholder])
@pytest.mark.parametrize("language", ["default", "en", "fr", "de"])
def test_a_placeholder_in_the_text_never_becomes_another_character(
    placeholder: str, language: str
):
    pipeline = load_pipeline("gladia-4", language)
    assert pipeline.normalize(f"10 {placeholder} 20") == "10 20"
