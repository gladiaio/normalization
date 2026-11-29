import unicodedata

import pytest

from normalization.languages.base import LanguageOperators
from normalization.languages.registry import get_language_registry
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


@pytest.mark.parametrize(
    ("language", "text", "expected"),
    [
        ("vi", "bán bạn bàn ban đi", "bán bạn bàn ban đi"),
        ("da", "hår café", "hår cafe"),
        ("de", "schön müde", "schön müde"),
        ("tr", "ışık kâr", "ışık kar"),
        ("ro", "fată ţară şi", "fată țară și"),
        ("pl", "łaska", "łaska"),
        ("fr", "mangé", "mange"),
        ("es", "el año, él habló", "el año, el hablo"),
    ],
)
def test_keeps_the_letters_of_the_language(language: str, text: str, expected: str):
    operators = get_language_registry()[language]()
    assert RemoveDiacriticsKeepingLettersStep()(text, operators) == expected
