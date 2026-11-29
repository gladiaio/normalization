"""join_years_said_in_pairs: gladia-4's expansion reads a year said as two numbers."""

import pytest

from normalization.languages.danish import DanishOperators
from normalization.languages.dutch import DutchOperators
from normalization.languages.english import EnglishOperators
from normalization.languages.french import FrenchOperators
from normalization.languages.german import GermanOperators
from normalization.languages.norwegian import NorwegianOperators
from normalization.languages.swedish import SwedishOperators


@pytest.mark.parametrize(
    ("operators_cls", "text", "expected"),
    [
        (GermanOperators, "neunzehn vierundachtzig", "1984"),
        (GermanOperators, "zwanzig vierundzwanzig", "2024"),
        (DanishOperators, "nitten fireogfirs", "1984"),
        (DutchOperators, "negentien vierentachtig", "1984"),
        (SwedishOperators, "nitton åttiofyra", "1984"),
        (NorwegianOperators, "nitten åttifire", "1984"),
        # A round second number, or a word between the two: two numbers.
        (GermanOperators, "zwanzig dreißig Euro", "20 30 Euro"),
        (GermanOperators, "zwanzig bis dreißig", "20 bis 30"),
        (DutchOperators, "twintig tot dertig", "20 tot 30"),
    ],
)
def test_year_said_in_pairs(operators_cls, text: str, expected: str) -> None:
    operators = operators_cls()
    assert operators.expand_written_numbers_protecting_ordinals(text) == expected


@pytest.mark.parametrize(
    ("operators_cls", "text"),
    [
        (GermanOperators, "neunzehn vierundachtzig"),
        (FrenchOperators, "dix-neuf quatre-vingt-quatre"),
        (EnglishOperators, "twenty thirty"),
    ],
)
def test_earlier_expansion_unchanged(operators_cls, text: str) -> None:
    """expand_written_numbers (gladia-3) does not join the pair; only languages with
    reads_years_said_in_pairs join it in gladia-4's expansion."""
    operators = operators_cls()
    assert operators.join_years_said_in_pairs(text) == (
        text if not operators.config.reads_years_said_in_pairs else "1984"
    )


@pytest.mark.parametrize(
    ("text", "gladia_4", "gladia_3"),
    [
        # A 1 in a run of numbers stays a digit, typed or spoken.
        ("1, 2, 3", "1, 2, 3", "one, 2, 3"),
        ("one, two, three", "1, 2, 3", "1, 2, 3"),
        ("one to one", "1 to 1", "one to one"),
        # A lone 1 is written "one", typed or spoken, as in gladia-3.
        ("I have 1 dog", "I have one dog", "I have one dog"),
        ("I have one dog", "I have one dog", "I have one dog"),
        ("1 hundred", "100", "100"),
    ],
)
def test_english_one_in_number_runs(text: str, gladia_4: str, gladia_3: str) -> None:
    operators = EnglishOperators()
    assert operators.expand_written_numbers_protecting_ordinals(text) == gladia_4
    assert operators.expand_written_numbers(text) == gladia_3
