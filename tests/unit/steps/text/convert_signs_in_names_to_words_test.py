import pytest

from normalization.languages.base import LanguageOperators
from normalization.languages.english import EnglishOperators
from normalization.languages.french import FrenchOperators
from normalization.steps.text.convert_signs_in_names_to_words import (
    ConvertSignsInNamesToWordsStep,
)

from .conftest import assert_text_step_registered


def test_step_is_registered():
    assert_text_step_registered(ConvertSignsInNamesToWordsStep)


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("R&D", "R and D"),
        ("rock & roll", "rock and roll"),
        ("C++", "C plus plus"),
        ("C#", "C sharp"),
        ("A+ grade", "A plus grade"),
        ("+and", "plus and"),
        ("#1 hit", "#1 hit"),
        ("+33 6", "+33 6"),
    ],
)
def test_reads_the_signs(text: str, expected: str, english_operators: EnglishOperators):
    assert ConvertSignsInNamesToWordsStep()(text, english_operators) == expected


def test_uses_the_words_of_the_language(french_operators: FrenchOperators):
    step = ConvertSignsInNamesToWordsStep()
    assert step("Canal+ et Pierre & Marie", french_operators) == (
        "Canal plus et Pierre et Marie"
    )
    # French has no word for "#": it is left to remove_symbols.
    assert step("C#", french_operators) == "C#"


def test_is_a_no_op_without_spoken_symbols(operators: LanguageOperators):
    assert ConvertSignsInNamesToWordsStep()("R&D C++", operators) == "R&D C++"
