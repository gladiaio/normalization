from normalization.constants.protectors import ProtectPlaceholder
from normalization.languages.base import LanguageOperators
from normalization.languages.turkish import TurkishOperators
from normalization.steps.text.casefold_text_with_language_letters import (
    CasefoldTextWithLanguageLettersStep,
)

from .conftest import assert_text_step_registered


def test_step_is_registered():
    assert_text_step_registered(CasefoldTextWithLanguageLettersStep)


def test_turkish_capital_i():
    step = CasefoldTextWithLanguageLettersStep()
    assert step("Irak İstanbul IŞIK", TurkishOperators()) == "ırak istanbul ışık"


def test_placeholders_are_lowered_by_casefold_alone():
    text = f"14{ProtectPlaceholder.DECIMAL_SEPARATOR.value}30"
    step = CasefoldTextWithLanguageLettersStep()
    assert step(text, TurkishOperators()) == text.casefold()


def test_without_letters_it_is_casefold(operators: LanguageOperators):
    assert CasefoldTextWithLanguageLettersStep()("Irak ÉTÉ", operators) == "irak été"
