from normalization.languages.english import EnglishOperators
from normalization.languages.norwegian import NorwegianOperators
from normalization.steps.text.convert_comparison_operators_to_words import (
    ConvertComparisonOperatorsToWordsStep,
)
from normalization.steps.text.convert_comparison_operators_to_words_with_spelled_words import (  # noqa: E501
    ConvertComparisonOperatorsToWordsWithSpelledWordsStep,
)
from normalization.steps.text.convert_math_signs_to_words import (
    ConvertMathSignsToWordsStep,
)

from .conftest import assert_text_step_registered


def test_step_is_registered():
    assert_text_step_registered(ConvertComparisonOperatorsToWordsWithSpelledWordsStep)


def test_reads_the_spelled_word_first():
    step = ConvertComparisonOperatorsToWordsWithSpelledWordsStep()
    assert step("5 > 3", NorwegianOperators()) == "5 større enn 3"
    assert step("5 < 3", NorwegianOperators()) == "5 mindre enn 3"
    assert ConvertMathSignsToWordsStep()(">50", NorwegianOperators()) == (
        "større enn 50"
    )


def test_without_spelled_words_it_is_the_gladia_3_step(
    english_operators: EnglishOperators,
):
    for text in ["5 > 3", "2 < 5", "x = 5"]:
        assert ConvertComparisonOperatorsToWordsWithSpelledWordsStep()(
            text, english_operators
        ) == ConvertComparisonOperatorsToWordsStep()(text, english_operators)
