import unicodedata

from normalization.languages.base import LanguageOperators
from normalization.steps.text.remove_symbols import RemoveSymbolsStep
from normalization.steps.text.remove_symbols_keeping_combining_marks import (
    RemoveSymbolsKeepingCombiningMarksStep,
)

from .conftest import assert_text_step_registered


def test_step_is_registered():
    assert_text_step_registered(RemoveSymbolsKeepingCombiningMarksStep)


def test_keeps_combining_marks_on_their_letter(operators: LanguageOperators):
    step = RemoveSymbolsKeepingCombiningMarksStep()
    dotted_i = "i̇stanbul"
    assert step(f"{dotted_i}!", operators) == f"{dotted_i} "
    hindi = "लूना को साथी"
    assert step(hindi, operators) == hindi


def test_joins_a_hebrew_word_at_its_geresh(operators: LanguageOperators):
    assert RemoveSymbolsKeepingCombiningMarksStep()('צה"ל', operators) == "צהל"


def test_otherwise_it_is_remove_symbols(operators: LanguageOperators):
    text = "Hello, world! 50% (yes) — ok?"
    assert all(unicodedata.category(c)[0] != "M" for c in text)
    assert RemoveSymbolsKeepingCombiningMarksStep()(text, operators) == (
        RemoveSymbolsStep()(text, operators)
    )
