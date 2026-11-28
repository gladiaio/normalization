import unicodedata

import pytest

from normalization.languages.base import LanguageOperators
from normalization.steps.text.remove_diacritics_keeping_letters import (
    RemoveDiacriticsKeepingLettersStep,
)

from .conftest import assert_text_step_registered


def test_step_is_registered():
    assert_text_step_registered(RemoveDiacriticsKeepingLettersStep)


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("café", "cafe"),
        ("Héllò, wørld!", "Hello, world!"),
        ("ёлка", "елка"),
        ("i̇stanbul", "istanbul"),
    ],
)
def test_removes_accents_of_latin_greek_cyrillic(
    text: str, expected: str, operators: LanguageOperators
):
    assert RemoveDiacriticsKeepingLettersStep()(text, operators) == expected


@pytest.mark.parametrize("text", ["йод", "です", "लूना", "বাংলা"])
def test_keeps_letters_of_other_scripts(text: str, operators: LanguageOperators):
    assert RemoveDiacriticsKeepingLettersStep()(text, operators) == text


@pytest.mark.parametrize("text", ["한국", "안녕하세요", "서울 2024"])
def test_hangul_stays_composed(text: str, operators: LanguageOperators):
    result = RemoveDiacriticsKeepingLettersStep()(text, operators)
    assert result == text
    assert len(result) == len(text)
    assert unicodedata.is_normalized("NFC", result)
