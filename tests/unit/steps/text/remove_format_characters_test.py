import sys
import unicodedata

import pytest

from normalization.languages.base import LanguageOperators
from normalization.steps.text.remove_format_characters import (
    RemoveFormatCharactersStep,
)

from .conftest import assert_text_step_registered

_STEP = RemoveFormatCharactersStep()


def test_step_is_registered():
    assert_text_step_registered(RemoveFormatCharactersStep)


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("‏مرحبا", "مرحبا"),  # RLM
        ("مرحبا‎", "مرحبا"),  # LRM
        ("؜مرحبا", "مرحبا"),  # Arabic letter mark
        ("⁨مرحبا⁩", "مرحبا"),  # isolate
        ("‫مرحبا‬", "مرحبا"),  # embedding
        ("﻿مرحبا", "مرحبا"),  # byte order mark
        ("الكتاب۝", "الكتاب"),  # end of ayah
        ("مرحبا​بك", "مرحبابك"),  # zero-width space
        ("Silben­trennung", "Silbentrennung"),  # soft hyphen
        ("plain text 12", "plain text 12"),
    ],
)
def test_removes_format_characters(
    operators: LanguageOperators, text: str, expected: str
) -> None:
    assert _STEP(text, operators) == expected


def test_removes_every_format_character_of_this_python(
    operators: LanguageOperators,
) -> None:
    # The list is written out from Unicode 15.1; an older Unicode database has fewer.
    format_characters = "".join(
        chr(code)
        for code in range(sys.maxunicode + 1)
        if unicodedata.category(chr(code)) == "Cf"
    )
    assert _STEP(format_characters, operators) == ""
