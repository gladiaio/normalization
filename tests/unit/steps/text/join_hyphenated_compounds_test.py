import pytest

from normalization.languages.base import LanguageOperators
from normalization.languages.english import EnglishOperators
from normalization.languages.french import FrenchOperators
from normalization.languages.german import GermanOperators
from normalization.steps.text.join_hyphenated_compounds import (
    JoinHyphenatedCompoundsStep,
)

from .conftest import assert_text_step_registered


def test_step_is_registered():
    assert_text_step_registered(JoinHyphenatedCompoundsStep)


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("an e-mail", "an email"),
        ("E-mail", "Email"),
        ("a non-profit", "a nonprofit"),
        ("good-bye", "goodbye"),
        ("a T-shirt", "a Tshirt"),
        ("a well-known fact", "a well-known fact"),
        ("one-way", "one-way"),
    ],
)
def test_english(text: str, expected: str, english_operators: EnglishOperators):
    assert JoinHyphenatedCompoundsStep()(text, english_operators) == expected


def test_french(french_operators: FrenchOperators):
    step = JoinHyphenatedCompoundsStep()
    assert step("le week-end, un micro-ondes", french_operators) == (
        "le weekend, un microondes"
    )
    assert step("peut-être", french_operators) == "peut-être"


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("Kund*innen", "Kundinnen"),
        ("Kund:innen", "Kundinnen"),
        ("Kund_in", "Kundin"),
        ("E-Mail", "EMail"),
        ("Make-up", "Makeup"),
        ("Karl-Heinz", "Karl-Heinz"),
        ("Hinweis:in", "Hinweisin"),
        ("Zeit: in", "Zeit: in"),
    ],
)
def test_german(text: str, expected: str):
    assert JoinHyphenatedCompoundsStep()(text, GermanOperators()) == expected


def test_is_a_no_op_without_lists(operators: LanguageOperators):
    assert JoinHyphenatedCompoundsStep()("e-mail week-end", operators) == (
        "e-mail week-end"
    )
