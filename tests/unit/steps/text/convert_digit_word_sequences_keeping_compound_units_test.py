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
        # The unit of a compound stays with it; the rest is too short to convert.
        (
            EnglishOperators,
            "fifty three zero zero",
            "fifty three zero zero",
            "fifty 300",
        ),
        (
            FrenchOperators,
            "vingt trois zéro deux",
            "vingt trois zéro deux",
            "vingt 302",
        ),
        (
            SpanishOperators,
            "cincuenta y tres cero cero",
            "cincuenta y tres cero cero",
            "cincuenta y 300",
        ),
        (
            RomanianOperators,
            "douăzeci și trei zero zero",
            "douăzeci și trei zero zero",
            "douăzeci și 300",
        ),
        # The unit of a compound stays with it; the rest is converted.
        (
            EnglishOperators,
            "fifty three one two three",
            "fifty three 123",
            "fifty 3123",
        ),
        # No compound before the run: converted whole, as before.
        (EnglishOperators, "call one two three four", "call 1234", "call 1234"),
        (EnglishOperators, "zero six one two", "0612", "0612"),
        (EnglishOperators, "seven zero", "seven zero", "seven zero"),
    ],
)
def test_compound_unit_is_left_out(
    operators_cls, text: str, expected: str, gladia_3: str
) -> None:
    operators = operators_cls()
    step = ConvertDigitWordSequencesToDigitsKeepingCompoundUnitsStep()
    assert step(text, operators) == expected
    assert ConvertDigitWordSequencesToDigitsStep()(text, operators) == gladia_3
