import pytest

from normalization.languages.english import EnglishOperators
from normalization.steps.text.convert_dots_to_words_in_technical_contexts_keeping_dates_and_sentences import (  # noqa: E501
    ConvertDotsToWordsInTechnicalContextsKeepingDatesAndSentencesStep,
)

from .conftest import assert_text_step_registered

_STEP = ConvertDotsToWordsInTechnicalContextsKeepingDatesAndSentencesStep


def test_step_is_registered():
    assert_text_step_registered(_STEP)


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        # Dates: kept apart with the list marker, like a slashed date.
        ("24.12.2023", "24 ¶12 ¶2023"),
        ("5.5.2020", "5 ¶5 ¶2020"),
        ("24.12.23", "24 ¶12 ¶23"),
        # A phone number: joined.
        ("06.12.34.56.78", "0612345678"),
        # Abbreviations and sentence ends.
        ("a.k.a. Bob", "a k a  Bob"),
        ("I went home.Then I slept", "I went home. Then I slept"),
        ("vino a casa.luego", "vino a casa. luego"),
        # Technical names keep the dot word.
        ("example.com", "example dot com"),
        ("report.pdf", "report dot pdf"),
        ("example.de", "example dot de"),
        ("192.168.1.1", "192 dot 168 dot 1 dot 1"),
        ("1.2.3", "1 dot 2 dot 3"),
        ("1.2.30", "1 dot 2 dot 30"),
        ("32.12.2023", "32 dot 12 dot 2023"),
    ],
)
def test_dots(english_operators: EnglishOperators, text: str, expected: str):
    assert _STEP()(text, english_operators) == expected


def test_language_without_dot_word_still_reads_dates(operators):
    assert _STEP()("am 24.12.2023", operators) == "am 24 ¶12 ¶2023"
