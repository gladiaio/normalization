"""The gladia-5 steps that read a dotted ordinal, a unit spelling and a regional
spelling."""

import pytest

from normalization.constants.protectors import ordinal_placeholder
from normalization.languages.base import LanguageOperators
from normalization.languages.danish import DanishOperators
from normalization.languages.dutch import DutchOperators
from normalization.languages.german import GermanOperators
from normalization.languages.norwegian import NorwegianOperators
from normalization.languages.portuguese import PortugueseOperators
from normalization.steps.text.expand_contractions_and_short_forms_keeping_regional_spellings import (
    ExpandContractionsAndShortFormsKeepingRegionalSpellingsStep,
)
from normalization.steps.text.fold_unit_abbreviation_variants import (
    FoldUnitAbbreviationVariantsStep,
)
from normalization.steps.text.placeholders import (
    ProtectDigitOrdinalsReadingSentenceEndsStep,
)

from .conftest import assert_text_step_registered


@pytest.mark.parametrize(
    "step",
    [
        ExpandContractionsAndShortFormsKeepingRegionalSpellingsStep,
        FoldUnitAbbreviationVariantsStep,
        ProtectDigitOrdinalsReadingSentenceEndsStep,
    ],
)
def test_step_is_registered(step) -> None:
    assert_text_step_registered(step)


def _ordinal(digits: str) -> str:
    return ordinal_placeholder(digits)


@pytest.mark.parametrize(
    ("operators", "text", "expected"),
    [
        # A month or a listed noun, whatever its case.
        (GermanOperators(), "am 1. Mai", f"am {_ordinal('1')} Mai"),
        (GermanOperators(), "den 2. Platz", f"den {_ordinal('2')} Platz"),
        (DanishOperators(), "Den 2. Verdenskrig", f"Den {_ordinal('2')} Verdenskrig"),
        # An article or a contracted preposition before the number.
        (GermanOperators(), "die 2. Frau", f"die {_ordinal('2')} Frau"),
        (GermanOperators(), "im 20. Jahrhundert", f"im {_ordinal('20')} Jahrhundert"),
        (GermanOperators(), "eine 2. Chance", f"eine {_ordinal('2')} Chance"),
        (GermanOperators(), "jede 2. Woche", f"jede {_ordinal('2')} Woche"),
        (DanishOperators(), "den 5. Det var", f"den {_ordinal('5')} Det var"),
        # A small letter or a digit after the dot.
        (DanishOperators(), "på 11. pladsen", f"på {_ordinal('11')} pladsen"),
        (
            GermanOperators(),
            "am 1. 2. Mai",
            f"am {_ordinal('1')} {_ordinal('2')} Mai",
        ),
        # A suffix with letters, as protect_digit_ordinals reads it.
        (DanishOperators(), "den 1ste maj", f"den {_ordinal('1')} maj"),
        # A capitalised word that starts a sentence, and a year.
        (DanishOperators(), "i 1976. Det var godt", "i 1976. Det var godt"),
        (DanishOperators(), "i 1976. det var godt", "i 1976. det var godt"),
        (GermanOperators(), "Er wurde 25. Dann ging er", "Er wurde 25. Dann ging er"),
        (NorwegianOperators(), "i 1976. Det var bra", "i 1976. Det var bra"),
        (GermanOperators(), "Ich habe 3.", "Ich habe 3."),
        # A bare preposition also comes before a cardinal.
        (DanishOperators(), "fra 10 til 25. Det var", "fra 10 til 25. Det var"),
    ],
)
def test_reads_dotted_ordinals_and_sentence_ends(
    operators: LanguageOperators, text: str, expected: str
) -> None:
    assert ProtectDigitOrdinalsReadingSentenceEndsStep()(text, operators) == expected


def test_ordinals_skipped_without_suffixes(operators: LanguageOperators) -> None:
    assert ProtectDigitOrdinalsReadingSentenceEndsStep()("am 1. Mai", operators) == (
        "am 1. Mai"
    )


@pytest.mark.parametrize(
    ("operators", "text", "expected"),
    [
        (DanishOperators(), "70 km/h", "70 km/t"),
        (DanishOperators(), "70 KM/H", "70 km/t"),
        (DanishOperators(), "70 km/t", "70 km/t"),
        (NorwegianOperators(), "70 km/t", "70 km/h"),
        (NorwegianOperators(), "70 km/time", "70 km/time"),
    ],
)
def test_folds_unit_abbreviation_variants(
    operators: LanguageOperators, text: str, expected: str
) -> None:
    assert FoldUnitAbbreviationVariantsStep()(text, operators) == expected


def test_unit_variants_skipped_without_data(operators: LanguageOperators) -> None:
    assert FoldUnitAbbreviationVariantsStep()("70 km/h", operators) == "70 km/h"


@pytest.mark.parametrize(
    "text",
    ["a equipe", "era equipe", "o controle remoto", "que ele controle", "disse-me"],
)
def test_portuguese_keeps_regional_spellings(text: str) -> None:
    step = ExpandContractionsAndShortFormsKeepingRegionalSpellingsStep()
    assert step(text, PortugueseOperators()) == text


def test_other_languages_expand_as_before() -> None:
    operators = DutchOperators()
    step = ExpandContractionsAndShortFormsKeepingRegionalSpellingsStep()
    assert step("zo'n ding", operators) == (
        operators.expand_contractions_and_short_forms("zo'n ding")
    )
