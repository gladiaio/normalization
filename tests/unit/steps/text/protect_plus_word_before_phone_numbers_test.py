import pytest

from normalization.constants.protectors import ProtectPlaceholder
from normalization.languages.base import LanguageOperators
from normalization.languages.english import EnglishOperators
from normalization.languages.french import FrenchOperators
from normalization.steps.text.protect_plus_word_before_phone_numbers import (
    ProtectPlusWordBeforePhoneNumbersStep,
)

from .conftest import assert_text_step_registered

_PLUS = ProtectPlaceholder.PHONE_PLUS.value


def test_step_is_registered():
    assert_text_step_registered(ProtectPlusWordBeforePhoneNumbersStep)


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("call plus three three one", f"call {_PLUS} three three one"),
        ("plus 33 6 12 34 56 78", f"{_PLUS} 33 6 12 34 56 78"),
        ("plus 1 555 0100", f"{_PLUS} 1 555 0100"),
        ("plus 33612345678", f"{_PLUS} 33612345678"),
    ],
)
def test_protects_the_plus_of_a_phone_number(
    text: str, expected: str, english_operators: EnglishOperators
):
    assert ProtectPlusWordBeforePhoneNumbersStep()(text, english_operators) == expected


@pytest.mark.parametrize(
    "text",
    ["two plus two is four", "bring a plus one", "C plus plus", "5 plus 5 plus 500"],
)
def test_leaves_the_word_elsewhere(text: str, english_operators: EnglishOperators):
    assert ProtectPlusWordBeforePhoneNumbersStep()(text, english_operators) == text


@pytest.mark.parametrize(
    "text", ["en plus cinq personnes", "en plus 500 euros", "de plus un sondage"]
)
def test_leaves_the_french_adverb(text: str, french_operators: FrenchOperators):
    assert ProtectPlusWordBeforePhoneNumbersStep()(text, french_operators) == text


def test_is_a_no_op_without_plus_word(operators: LanguageOperators):
    text = "plus three three one"
    assert ProtectPlusWordBeforePhoneNumbersStep()(text, operators) == text
