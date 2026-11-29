from normalization.languages.english import EnglishOperators
from normalization.steps.text.expand_written_numbers_to_digits_keeping_emails import (
    ExpandWrittenNumbersToDigitsKeepingEmailsStep,
)

from .conftest import assert_text_step_registered


def test_step_is_registered():
    assert_text_step_registered(ExpandWrittenNumbersToDigitsKeepingEmailsStep)


def test_held_address_is_left_whole(english_operators: EnglishOperators):
    step = ExpandWrittenNumbersToDigitsKeepingEmailsStep()
    text = "write two lines to john123XATXexampleXDOTXcom by five"
    assert step(text, english_operators) == (
        "write 2 lines to john123XATXexampleXDOTXcom by 5"
    )


def test_text_without_address_is_expanded_as_before(
    english_operators: EnglishOperators,
):
    step = ExpandWrittenNumbersToDigitsKeepingEmailsStep()
    assert step("twenty three", english_operators) == "23"
