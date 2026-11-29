"""The Romanian switches only gladia-4 turns on; gladia-3's readings stay as they are."""

import pytest

from normalization.constants import ProtectPlaceholder
from normalization.languages.romanian.number_normalizer import RomanianNumberNormalizer
from normalization.languages.romanian.time_normalizer import RomanianTimeNormalizer

_COLON = ProtectPlaceholder.TIME_COLON.value


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("cel de-al doilea", "cel de-al 2"),
        ("cea de-a treia zi", "cea de-a 3 zi"),
        ("Liga întâi", "Liga 1"),
        ("clasa intai", "clasa 1"),
        ("pe întâi", "pe 1"),
        ("întâi decembrie", "1 decembrie"),
        ("mai întâi mâncăm", "mai întâi mâncăm"),
        ("am mers întâi acasă", "am mers întâi acasă"),
    ],
)
def test_read_ordinal_contexts(text: str, expected: str) -> None:
    assert RomanianNumberNormalizer(read_ordinal_contexts=True)(text) == expected


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("douăzeci de oameni", "20 oameni"),
        ("20 de grade", "20 grade"),
        ("1200 de euro", "1200 euro"),
        ("o sută de locuri", "100 locuri"),
        ("am 20 de făcut", "am 20 de făcut"),
        ("camera 200 de sus", "camera 200 de sus"),
        ("în 2024 de Crăciun", "în 2024 de Crăciun"),
        ("în 2024 de crăciun", "în 2024 de crăciun"),
        ("20 de aici", "20 de aici"),
    ],
)
def test_keep_de_before_non_nouns(text: str, expected: str) -> None:
    assert RomanianNumberNormalizer(keep_de_before_non_nouns=True)(text) == expected


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("cel de-al doilea", "cel de-al doilea"),
        ("Liga întâi", "Liga întâi"),
        ("am 20 de făcut", "am 20 făcut"),
    ],
)
def test_number_switches_are_off_by_default(text: str, expected: str) -> None:
    assert RomanianNumberNormalizer()(text) == expected


@pytest.mark.parametrize(
    ("before", "cue", "after"),
    [
        ("", "la", " zece oameni"),
        ("", "la", " de mașini"),
        ("am venit ", "la", " oameni"),
        ("", "la", " la sută"),
        ("", "la", "% baterie"),
        ("", "la", " lei"),
        ("inflația a crescut ", "la", ""),
        ("costă ", "la", ""),
        ("a scăzut ", "de la", " la trei"),
        ("plătim ", "la", " decembrie"),
        ("scorul e unu ", "la", ""),
        ("", "la", ", trei oameni"),
        ("", "după", " de ani"),
        ("", "la", "-1"),
    ],
)
def test_is_quantity(before: str, cue: str, after: str) -> None:
    assert RomanianTimeNormalizer().is_quantity(before, cue, after)


@pytest.mark.parametrize(
    ("before", "cue", "after"),
    [
        ("ne vedem ", "la", ""),
        ("ne vedem ", "la", " seara"),
        ("", "la", " de dimineață"),
        ("", "la", "."),
        ("", "la ora", " oameni"),
        ("a ajuns ", "la", " acasă"),
        ("", "", " plecăm"),
        ("", "la", " și plecăm"),
    ],
)
def test_is_not_quantity(before: str, cue: str, after: str) -> None:
    assert not RomanianTimeNormalizer().is_quantity(before, cue, after)


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("la opt zece oameni", "la 8:10 oameni"),
        ("la opt și treizeci", "la opt și treizeci"),
        ("la 8:00", "la 8:00"),
        (f"la 8{_COLON}00", f"la 8{_COLON}00"),
    ],
)
def test_gladia_3_reading_is_unchanged(text: str, expected: str) -> None:
    assert RomanianTimeNormalizer()(text) == expected
