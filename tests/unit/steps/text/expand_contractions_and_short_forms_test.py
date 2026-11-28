import pytest

from normalization.languages.base import LanguageOperators
from normalization.languages.dutch import DutchOperators
from normalization.languages.english import EnglishOperators
from normalization.steps.text.expand_contractions import ExpandContractionsStep
from normalization.steps.text.expand_contractions_and_short_forms import (
    ExpandContractionsAndShortFormsStep,
)

from .conftest import assert_text_step_registered


def test_step_is_registered():
    assert_text_step_registered(ExpandContractionsAndShortFormsStep)


@pytest.mark.parametrize(
    "operators_cls", [LanguageOperators, EnglishOperators], ids=["default", "en"]
)
def test_without_short_forms_it_is_expand_contractions(operators_cls):
    operators = operators_cls()
    text = "it's John's car, isn't it? 14u30"
    assert ExpandContractionsAndShortFormsStep()(
        text, operators
    ) == ExpandContractionsStep()(text, operators)


@pytest.mark.parametrize(
    "text, expected",
    [
        ("foto's", "fotos"),
        ("de foto’s van Jan's zus", "de fotos van Jans zus"),
        ("dat's goed", "dat is goed"),
        ("da's waar", "da is waar"),
        ("'s zomers", "des zomers"),
        ("ik doe dat 's avonds", "ik doe dat des avonds"),
        ("'s-Hertogenbosch", "des Hertogenbosch"),
        ("dat 's goed", "dat is goed"),
        ("zo'n ding", "zo een ding"),
        ("Zo'n ding", "zo een ding"),
        ("m'n boek en z'n auto", "mijn boek en zijn auto"),
        ("om 14u30", "om 14 uur 30"),
        ("om 8u", "om 8 uur"),
        ("'k zeg 't", "ik zeg het"),
        ("da'k het weet", "da ik het weet"),
        ("is't goed", "is het goed"),
        ("heb'm gezien", "heb hem gezien"),
        ("hij 's thuis", "hij is thuis"),
        ("d'r huis", "d'r huis"),
        ("100 km/u", "100 km/u"),
        ("vitamine K", "vitamine K"),
    ],
)
def test_dutch_short_forms(dutch_operators: DutchOperators, text: str, expected: str):
    assert ExpandContractionsAndShortFormsStep()(text, dutch_operators) == expected


def test_dutch_expand_contractions_is_unchanged(dutch_operators: DutchOperators):
    """expand_contractions, which gladia-3 runs, keeps its output."""
    assert dutch_operators.expand_contractions("foto's") == "foto's"
    assert dutch_operators.expand_contractions("'s zomers") == "is zomers"
    assert dutch_operators.expand_contractions("om 14u30") == "om 14u30"
