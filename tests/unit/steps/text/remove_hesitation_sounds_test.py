import pytest

from normalization.languages.base import LanguageConfig, LanguageOperators
from normalization.languages.danish import DanishOperators
from normalization.languages.english import EnglishOperators
from normalization.languages.german import GermanOperators
from normalization.languages.norwegian import NorwegianOperators
from normalization.languages.polish import PolishOperators
from normalization.languages.romanian import RomanianOperators
from normalization.languages.spanish import SpanishOperators
from normalization.pipeline.loader import load_pipeline
from normalization.steps.text.remove_hesitation_sounds import (
    RemoveHesitationSoundsStep,
)

from .conftest import assert_text_step_registered

step = RemoveHesitationSoundsStep()


def test_step_is_registered() -> None:
    assert_text_step_registered(RemoveHesitationSoundsStep)


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("um i think so", "i think so"),
        ("ummm i think so", "i think so"),
        ("uhhh hmmmm maybe", "maybe"),
        ("erm well", "well"),
        ("yeah yep yup huh", "yeah yep yup huh"),
        ("summer album", "summer album"),
    ],
)
def test_english_sounds_and_their_lengthened_forms(text: str, expected: str) -> None:
    assert step(text, EnglishOperators()) == expected


def test_never_matches_a_form_shorter_than_the_sound() -> None:
    ops = LanguageOperators(LanguageConfig(code="xx", hesitation_sounds=["mm", "eee"]))
    assert step("m ee mm eeee", ops) == "m ee "


@pytest.mark.parametrize("text", ["a 5 mm screw", "5mm", "10 mm"])
def test_unit_after_a_number_is_kept(text: str) -> None:
    assert step(text, EnglishOperators()) == text


def test_unit_sound_without_a_number_is_removed() -> None:
    assert step("mm i see", EnglishOperators()) == "i see"
    assert step("mmm 5 people", EnglishOperators()) == "5 people"


def test_other_sounds_after_a_number_are_removed() -> None:
    assert step("it costs 50 uh dollars", EnglishOperators()) == "it costs 50 dollars"


@pytest.mark.parametrize(
    ("operators", "text", "expected"),
    [
        (DanishOperators(), "øh jeg ved det ikke", "jeg ved det ikke"),
        (DanishOperators(), "10 ohm", "10 ohm"),
        (DanishOperators(), "jeg kan ikke nå det", "jeg kan ikke nå det"),
        (NorwegianOperators(), "for å gå", "for å gå"),
        (SpanishOperators(), "ella está en casa", "ella está en casa"),
        (GermanOperators(), "ähhh das ist halt so", "das ist halt so"),
        (RomanianOperators(), "ăăă deci", "deci"),
        (RomanianOperators(), "baterii aa", "baterii aa"),
    ],
)
def test_matches_the_speakers_spelling(
    operators: LanguageOperators, text: str, expected: str
) -> None:
    assert step(text, operators) == expected


def test_falls_back_to_filler_words() -> None:
    ops = LanguageOperators(LanguageConfig(code="xx", filler_words=["euh"]))
    assert step("euhhh oui", ops) == "oui"


def test_no_sounds_leaves_text_alone() -> None:
    ops = LanguageOperators(LanguageConfig(code="xx"))
    assert step("um yes", ops) == "um yes"


def test_default_language_removes_only_non_words() -> None:
    assert step("yyy no eee tak hmm mhm", LanguageOperators()) == "no tak "
    assert step("e ee a aa m mm", LanguageOperators()) == "e ee a aa m mm"


@pytest.mark.parametrize(
    ("language", "text"),
    [
        ("en", "yeah"),
        ("de", "Das ist halt so."),
        ("es", "ella está en casa"),
        ("no", "jeg vil bare si det"),
    ],
)
def test_gladia_3_keeps_its_filler_lists(language: str, text: str) -> None:
    gladia_3 = load_pipeline("gladia-3", language).normalize(text)
    gladia_4 = load_pipeline("gladia-4", language).normalize(text)
    assert gladia_3 != gladia_4


def test_english_gladia_4_word_table_keeps_the_millimetre() -> None:
    from normalization.languages.english import ENGLISH_REPLACEMENTS

    assert "mm" not in EnglishOperators().get_word_replacements_keeping_standard_words()
    assert ENGLISH_REPLACEMENTS["mm"] == "hmm"


@pytest.mark.parametrize(
    ("language", "text", "gladia_3", "gladia_4"),
    [
        ("en", "a 5 mm screw", "a 5 screw", "a 5 mm screw"),
        ("en", "mm I see", "i see", "i see"),
    ],
)
def test_mm_by_preset(language: str, text: str, gladia_3: str, gladia_4: str) -> None:
    assert load_pipeline("gladia-3", language).normalize(text) == gladia_3
    assert load_pipeline("gladia-4", language).normalize(text) == gladia_4


def test_language_without_a_list_of_its_own_removes_the_neutral_sounds() -> None:
    # Polish has a module (its letters) but no list: "yyy" is still a hesitation.
    assert step("no yyy nie wiem", PolishOperators()) == "no nie wiem"
