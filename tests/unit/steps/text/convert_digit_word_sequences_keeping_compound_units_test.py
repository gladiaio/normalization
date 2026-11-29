import pytest

from normalization.languages.english import EnglishOperators
from normalization.languages.french import FrenchOperators
from normalization.languages.romanian import RomanianOperators
from normalization.languages.spanish import SpanishOperators
from normalization.steps.text.convert_digit_word_sequences_to_digits import (
    ConvertDigitWordSequencesToDigitsKeepingCompoundUnitsStep,
    ConvertDigitWordSequencesToDigitsStep,
)

from .conftest import assert_text_step_registered


def test_step_is_registered() -> None:
    assert_text_step_registered(
        ConvertDigitWordSequencesToDigitsKeepingCompoundUnitsStep
    )


@pytest.mark.parametrize(
    ("operators_cls", "text", "expected", "gladia_3"),
    [
        # The unit of a compound is read with its compound, the run's digits after it.
        (EnglishOperators, "fifty three zero zero", "5300", "fifty 300"),
        (FrenchOperators, "vingt trois zéro deux", "2302", "vingt 302"),
        (SpanishOperators, "cincuenta y tres cero cero", "5300", "cincuenta y 300"),
        (RomanianOperators, "douăzeci și trei zero zero", "2300", "douăzeci și 300"),
        (
            EnglishOperators,
            "call fifty three one two three",
            "call 53123",
            "call fifty 3123",
        ),
        # No compound before the run: converted whole, as before.
        (EnglishOperators, "call one two three four", "call 1234", "call 1234"),
        (EnglishOperators, "zero six one two", "0612", "0612"),
        (EnglishOperators, "seven zero", "seven zero", "seven zero"),
        (EnglishOperators, "the year one two three", "the year 123", "the year 123"),
    ],
)
def test_compound_unit_is_read_with_its_compound(
    operators_cls, text: str, expected: str, gladia_3: str
) -> None:
    operators = operators_cls()
    step = ConvertDigitWordSequencesToDigitsKeepingCompoundUnitsStep()
    assert step(text, operators) == expected
    assert ConvertDigitWordSequencesToDigitsStep()(text, operators) == gladia_3
