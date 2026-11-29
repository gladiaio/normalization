import pytest

from normalization.constants.protectors import ordinal_placeholder
from normalization.languages.base import LanguageOperators
from normalization.languages.french import FrenchOperators
from normalization.languages.german import GermanOperators
from normalization.languages.norwegian import NorwegianOperators
from normalization.languages.spanish import SpanishOperators
from normalization.languages.swedish import SwedishOperators
from normalization.steps.text.fold_spelled_ordinals import FoldSpelledOrdinalsStep

from .conftest import assert_text_step_registered


def test_step_is_registered() -> None:
    assert_text_step_registered(FoldSpelledOrdinalsStep)


@pytest.mark.parametrize(
    ("operators_cls", "text", "before", "digits", "after"),
    [
        (FrenchOperators, "le Premier mai", "le ", "1", " mai"),
        (FrenchOperators, "la première fois", "la ", "1", " fois"),
        (GermanOperators, "am ersten Mai", "am ", "1", " Mai"),
        (SwedishOperators, "den tjugoförsta maj", "den ", "21", " maj"),
        (SwedishOperators, "den tjugoandra maj", "den ", "22", " maj"),
        (NorwegianOperators, "den tjueførste mai", "den ", "21", " mai"),
        (SpanishOperators, "el vigésimo primero", "el ", "21", ""),
        (SpanishOperators, "la vigésima primera edición", "la ", "21", " edición"),
        (SpanishOperators, "el vigesimoprimer piso", "el ", "21", " piso"),
        (SpanishOperators, "el vigésimo segundo piso", "el ", "22", " piso"),
        (SpanishOperators, "el décimo tercero", "el ", "13", ""),
        (SpanishOperators, "el trigesimo aniversario", "el ", "30", " aniversario"),
    ],
)
def test_ordinal_folded(
    operators_cls, text: str, before: str, digits: str, after: str
) -> None:
    expected = before + ordinal_placeholder(digits) + after
    assert FoldSpelledOrdinalsStep()(text, operators_cls()) == expected


@pytest.mark.parametrize(
    ("operators_cls", "text"),
    [
        (SwedishOperators, "de andra barnen"),  # "andra" is also "other"
        (NorwegianOperators, "de andre barna"),
        (FrenchOperators, "attendez une seconde"),  # the time unit
        (GermanOperators, "Erstens"),  # "firstly"
        (FrenchOperators, "premierement"),  # part of a longer word
    ],
)
def test_ambiguous_words_left_alone(operators_cls, text: str) -> None:
    assert FoldSpelledOrdinalsStep()(text, operators_cls()) == text


def test_no_op_without_table() -> None:
    assert FoldSpelledOrdinalsStep()("premier", LanguageOperators()) == "premier"
