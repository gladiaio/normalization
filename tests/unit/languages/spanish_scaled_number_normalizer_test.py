import pytest

from normalization.constants import ProtectPlaceholder
from normalization.languages.spanish import SpanishOperators
from normalization.languages.spanish.scaled_number_normalizer import (
    SpanishScaledNumberNormalizer,
)

_LIST = ProtectPlaceholder.NUMBER_LIST_COMMA.value


@pytest.fixture
def normalizer():
    return SpanishScaledNumberNormalizer()


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        # What gladia-3's SpanishNumberNormalizer reads, read the same way.
        ("cero errores", "0 errores"),
        ("veintitres", "23"),
        ("veinte tres", "23"),
        ("noventa y nueve items", "99 items"),
        ("doscientos cincuenta mil", "250000"),
        ("ciento cincuenta mil", "150000"),
        ("dos mil items", "2000 items"),
        ("uno dos tres", "1 2 3"),
        # A leading "mil".
        ("mil novecientos noventa y dos", "1992"),
        ("mil quinientos", "1500"),
        ("mil euros", "1000 euros"),
        # Scales above "mil", spelled or digit multipliers.
        ("un millón de habitantes", "1000000 de habitantes"),
        ("dos millones quinientos mil", "2500000"),
        ("un millón doscientos mil", "1200000"),
        ("mil millones", "1000000000"),
        ("tres mil millones", "3000000000"),
        ("2 millones de euros", "2000000 de euros"),
        ("2 mil millones", "2000000000"),
        ("10 mil personas", "10000 personas"),
        ("un billón", "1000000000000"),
        ("dos billones tres millones", "2000003000000"),
        # Apocopated and feminine forms.
        ("veintiún años", "21 años"),
        ("veintiuna personas", "21 personas"),
        ("treinta y un días", "31 días"),
        ("treinta y una personas", "31 personas"),
        ("ciento un dálmatas", "101 dálmatas"),
        ("doscientas personas", "200 personas"),
        ("trescientas mil personas", "300000 personas"),
        # Punctuation attached to a number word ends the number and stays.
        ("tengo veinte, creo", "tengo 20, creo"),
        ("tengo veinte.", "tengo 20."),
        ("¿tienes veinte?", "¿tienes 20?"),
        ("cuarenta y cinco.", "45."),
        ("sesenta, setenta", "60, 70"),
        ("dos coma cinco millones", "2 coma 5 millones"),
        # "cien" takes no "un"/"una": "una vez" is "once".
        ("pagué cien una vez", "pagué 100 una vez"),
    ],
)
def test_reads_numbers(normalizer, text: str, expected: str) -> None:
    assert normalizer(text) == expected


@pytest.mark.parametrize(
    "text",
    [
        "un perro",
        "una casa",
        "me da igual",
        "2 coma 5",
        # A decimal part takes no scale above "mil", as in gladia-3.
        "2 coma 5 millones",
        "2 coma 5 mil",
        "",
    ],
)
def test_leaves_non_numbers(normalizer, text: str) -> None:
    assert normalizer(text) == text


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("tres mil cuatro mil personas", f"3000 {_LIST} 4000 personas"),
        ("dos mil tres millones", f"2000 {_LIST} 3000000"),
        ("veinte mil treinta mil", f"20000 {_LIST} 30000"),
    ],
)
def test_two_complete_numbers_are_not_added(
    normalizer, text: str, expected: str
) -> None:
    assert normalizer(text) == expected


def test_only_the_gladia_4_expansion_reads_scales() -> None:
    """gladia-3's expand_written_numbers is unchanged; gladia-4's hook reads millones."""
    operators = SpanishOperators()
    assert operators.expand_written_numbers("un millón") == "un millón"
    assert operators.expand_written_numbers_protecting_ordinals("un millón") == (
        "1000000"
    )
