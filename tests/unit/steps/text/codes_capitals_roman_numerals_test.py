"""convert_uppercase_roman_numerals_to_digits, remove_acronym_periods_any_length,
fix_version_number_v_prefix_before_dotted_numbers and expand_contractions_without_slang:
the gladia-4 steps that read Roman numerals in capitals only, keep acronyms whole, glue
'v' to a version only and leave acronyms out of the English slang expansion."""

import pytest

from normalization.constants.protectors import ProtectPlaceholder, ordinal_placeholder
from normalization.languages.base import LanguageOperators
from normalization.languages.dutch import DutchOperators
from normalization.languages.english import EnglishOperators
from normalization.languages.finnish import FinnishOperators
from normalization.languages.french import FrenchOperators
from normalization.languages.german import GermanOperators
from normalization.languages.italian import ItalianOperators
from normalization.languages.spanish import SpanishOperators
from normalization.steps.text.convert_roman_numerals_to_digits import (
    ConvertRomanNumeralsToDigitsStep,
    ConvertUppercaseRomanNumeralsToDigitsStep,
)
from normalization.steps.text.expand_contractions import (
    ExpandContractionsStep,
    ExpandContractionsWithoutSlangStep,
)
from normalization.steps.text.fix_version_number_v_prefix import (
    FixVersionNumberVPrefixBeforeDottedNumbersStep,
    FixVersionNumberVPrefixStep,
)
from normalization.steps.text.read_regnal_ordinals import ReadRegnalOrdinalsStep
from normalization.steps.text.remove_acronym_periods import (
    RemoveAcronymPeriodsAnyLengthStep,
    RemoveAcronymPeriodsStep,
)

from .conftest import assert_text_step_registered

DECIMAL = ProtectPlaceholder.DECIMAL_SEPARATOR.value


@pytest.mark.parametrize(
    "step_cls",
    [
        ConvertUppercaseRomanNumeralsToDigitsStep,
        RemoveAcronymPeriodsAnyLengthStep,
        FixVersionNumberVPrefixBeforeDottedNumbersStep,
        ExpandContractionsWithoutSlangStep,
        ReadRegnalOrdinalsStep,
    ],
)
def test_steps_are_registered(step_cls) -> None:
    assert_text_step_registered(step_cls)


@pytest.mark.parametrize(
    ("text", "expected", "gladia_3"),
    [
        # Any well-formed numeral in capitals, up to MMMCMXCIX.
        ("Louis XIV", "Louis 14", "Louis XIV"),
        ("el siglo XXI", "el siglo 21", "el siglo XXI"),
        ("Super Bowl LVIII", "Super Bowl 58", "Super Bowl LVIII"),
        ("born in MCMLXXXIV", "born in 1984", "born in MCMLXXXIV"),
        ("Jan Pavel II", "Jan Pavel 2", "Jan Pavel 2"),
        ("Ludwig XIV.", "Ludwig 14.", "Ludwig XIV."),
        ("secolul al XX-lea", "secolul al 20-lea", "secolul al XX-lea"),
        # A word is never a numeral: small letters, a dotless i.
        ("vi går hjem", "vi går hjem", "6 går hjem"),
        ("Bydlím v Praze", "Bydlím v Praze", "Bydlím 5 Praze"),
        ("şey ııı", "şey ııı", "şey 3"),
        ("chapitre ii", "chapitre ii", "chapitre 2"),
        # One letter: after a numeral noun or a regnal name of the language, or with
        # an ordinal suffix; LanguageOperators has no list, so it stays a letter.
        ("under Louis V", "under Louis V", "under Louis 5"),
        ("Malcolm X", "Malcolm X", "Malcolm X"),
        ("the V sign", "the V sign", "the 5 sign"),
        ("V-am spus", "V-am spus", "5-am spus"),
        ("Then I went", "Then I went", "Then I went"),
        ("Marco. I ragazzi", "Marco. I ragazzi", "Marco. I ragazzi"),
        # Short numerals holding L, C, D or M are acronyms.
        ("send me your CV", "send me your CV", "send me your CV"),
        ("Washington DC", "Washington DC", "Washington DC"),
        ("the MIX", "the MIX", "the MIX"),
        # A two-letter numeral in a text in capitals is a word.
        ("VI GÅR HJEM", "VI GÅR HJEM", "6 GÅR HJEM"),
        ("VI A TU HERMANO", "VI A TU HERMANO", "6 A TU HERMANO"),
        ("LOUIS XIV", "LOUIS 14", "LOUIS XIV"),
        ("WORLD WAR XII", "WORLD WAR 12", "WORLD WAR XII"),
        # Placeholders in capitals are not numerals.
        (f"2{DECIMAL}5", f"2{DECIMAL}5", f"2{DECIMAL}5"),
    ],
)
def test_convert_uppercase_roman_numerals_to_digits(
    text: str, expected: str, gladia_3: str
) -> None:
    operators = LanguageOperators()
    assert ConvertUppercaseRomanNumeralsToDigitsStep()(text, operators) == expected
    assert ConvertRomanNumeralsToDigitsStep()(text, operators) == gladia_3


@pytest.mark.parametrize(
    ("operators_cls", "text", "expected"),
    [
        # After a numeral noun or a regnal name of the language, one letter too.
        (FrenchOperators, "chapitre V", "chapitre 5"),
        (FrenchOperators, "CHAPITRE V", "CHAPITRE 5"),
        (FrenchOperators, "Henri V", "Henri 5"),
        (FrenchOperators, "Jean-Paul II", "Jean-Paul 2"),
        (FrenchOperators, "Jean Paul II", "Jean Paul 2"),
        (EnglishOperators, "World War I", "World War 1"),
        (EnglishOperators, "WORLD WAR II", "WORLD WAR 2"),
        # After a regnal name, up to the language's highest regnal ordinal, the
        # numeral is written as an ordinal placeholder.
        (SpanishOperators, "Fernando VI", f"Fernando {ordinal_placeholder('6')}"),
        (SpanishOperators, "Alfonso XIII", "Alfonso 13"),
        (FrenchOperators, "Louis XIV", "Louis 14"),
        (EnglishOperators, "Louis XIV", f"Louis {ordinal_placeholder('14')}"),
        # Anything else stays a letter.
        (FrenchOperators, "Malcolm X", "Malcolm X"),
        (EnglishOperators, "vitamin C", "vitamin C"),
        (EnglishOperators, "plan B", "plan B"),
        (EnglishOperators, "An X-ray", "An X-ray"),
        # A word of the language stays a word in capitals.
        (SpanishOperators, "VI A TU HERMANO", "VI A TU HERMANO"),
        (ItalianOperators, "VI HO VISTO", "VI HO VISTO"),
        (EnglishOperators, "the XX century", "the 20 century"),
    ],
)
def test_convert_uppercase_roman_numerals_reads_language_words(
    operators_cls, text: str, expected: str
) -> None:
    step = ConvertUppercaseRomanNumeralsToDigitsStep()
    assert step(text, operators_cls()) == expected


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("au XXe siècle", "au 20e siècle"),
        ("le roi François Ier", f"le roi François {ordinal_placeholder('1')}"),
        ("le Ve siècle", "le 5e siècle"),
        # A letter suffix after one letter counts after a name only.
        ("Ver de terre", "Ver de terre"),
        ("Marine Le Pen", "Marine Le Pen"),
    ],
)
def test_convert_uppercase_roman_numerals_reads_ordinal_suffixes(
    text: str, expected: str
) -> None:
    step = ConvertUppercaseRomanNumeralsToDigitsStep()
    assert step(text, FrenchOperators()) == expected


@pytest.mark.parametrize(
    ("text", "expected", "gladia_3"),
    [
        ("S.N.C.F.", "SNCF", "SNCF."),
        ("the U.S.A. and the U.S.", "the USA and the US", "the USA and the US"),
        ("Ł.K.S. Łódź", "ŁKS Łódź", "Ł.KS Łódź"),
        ("e.g. this", "e.g. this", "e.g. this"),
        ("Karl V. und", "Karl V. und", "Karl V. und"),
    ],
)
def test_remove_acronym_periods_any_length(
    text: str, expected: str, gladia_3: str
) -> None:
    operators = LanguageOperators()
    assert RemoveAcronymPeriodsAnyLengthStep()(text, operators) == expected
    assert RemoveAcronymPeriodsStep()(text, operators) == gladia_3


@pytest.mark.parametrize(
    ("text", "expected", "gladia_3"),
    [
        (f"version v 2{DECIMAL.lower()}0", f"version v2{DECIMAL.lower()}0", None),
        ("v 1 dot 2 dot 3", "v1 dot 2 dot 3", "v1 dot 2 dot 3"),
        ("v 5 hodin", "v 5 hodin", "v5 hodin"),
        ("a 2 v 2 game", "a 2 v 2 game", "a 2 v2 game"),
        ("v 2024", "v 2024", "v2024"),
    ],
)
def test_fix_version_number_v_prefix_before_dotted_numbers(
    text: str, expected: str, gladia_3: str | None
) -> None:
    operators = EnglishOperators()
    assert FixVersionNumberVPrefixBeforeDottedNumbersStep()(text, operators) == expected
    if gladia_3 is not None:
        assert FixVersionNumberVPrefixStep()(text, operators) == gladia_3


@pytest.mark.parametrize(
    ("text", "expected", "gladia_3"),
    [
        ("500 BC", "500 BC", "500 BECAUSE"),
        ("they sent an SOS", "they sent an SOS", "they sent an SO IS"),
        ("she is an RN", "she is an RN", "she is an RIGHT NOW"),
        ("the letter U", "the letter U", "the letter YOU"),
        ("the garden shed", "the garden shed", "the garden she would"),
        ("he lets me", "he lets me", "he let us me"),
        # Slang that cannot be a word, and contractions, are still expanded.
        ("i dont know", "i do not know", "i do not know"),
        ("lemme see", "let me see", "let me see"),
        ("gonna go", "going to go", "going to go"),
        ("it's fine", "it is fine", "it is fine"),
    ],
)
def test_expand_contractions_without_slang(
    text: str, expected: str, gladia_3: str
) -> None:
    operators = EnglishOperators()
    assert ExpandContractionsWithoutSlangStep()(text, operators) == expected
    assert ExpandContractionsStep()(text, operators) == gladia_3


@pytest.mark.parametrize(
    ("operators_cls", "text", "expected"),
    [
        # The article between a regnal name and its ordinal is dropped.
        (EnglishOperators, "Henry the 5th", "Henry 5th"),
        (DutchOperators, "Willem de 3e", "Willem 3e"),
        (
            GermanOperators,
            f"Ludwig der {ordinal_placeholder('14')}",
            f"Ludwig {ordinal_placeholder('14')}",
        ),
        # Spelled ordinals the expansion leaves as words, after a regnal name only.
        (SpanishOperators, "Felipe segundo", f"Felipe {ordinal_placeholder('2')}"),
        (SpanishOperators, "un segundo", "un segundo"),
        (FinnishOperators, "Kaarle kahdestoista", "Kaarle 12"),
        # Not after a regnal name.
        (EnglishOperators, "chapter the 5th", "chapter the 5th"),
        (EnglishOperators, "Malcolm the 5th", "Malcolm the 5th"),
    ],
)
def test_read_regnal_ordinals(operators_cls, text: str, expected: str) -> None:
    assert ReadRegnalOrdinalsStep()(text, operators_cls()) == expected
