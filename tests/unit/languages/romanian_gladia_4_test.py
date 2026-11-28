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
    ("text", "expected"),
    [
        ("la opt zece oameni", "la opt zece oameni"),
        ("după trei și jumătate de ani", "după trei și jumătate de ani"),
        ("costă la trei și douăzeci", "costă la trei și douăzeci"),
        ("la opt și treizeci", "la 8:30"),
        ("la opt și treizeci și cinci", "la 8:35"),
        ("e opt și treizeci", "e 8:30"),
        ("după trei și douăzeci de minute", "după trei și douăzeci de minute"),
        ("la opt și zece dimineața", "la 8:10 dimineața"),
        ("la opt și jumătate de dimineață", "la 8:30 de dimineață"),
        ("la ora opt zece oameni", "la ora 8:10 oameni"),
        ("la 8:00", "la 8"),
        ("08:30", "8:30"),
        (f"la 08{_COLON}00", "la 8"),
        (f"la 8{_COLON}30", f"la 8{_COLON}30"),
        ("08:30:15", "08:30:15"),
        ("8:00 - 16:00", "8:00 - 16:00"),
        ("8:00-16:00", "8:00-16:00"),
        ("la trei și patru ore", "la trei și patru ore"),
        ("la ora opt și trei", "la ora 8:03"),
        ("după opt și douăzeci plecăm", "după 8:20 plecăm"),
    ],
)
def test_keep_quantities(text: str, expected: str) -> None:
    assert RomanianTimeNormalizer(keep_quantities=True)(text) == expected


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("la opt zece oameni", "la 8:10 oameni"),
        ("la opt și treizeci", "la opt și treizeci"),
        ("la 8:00", "la 8:00"),
    ],
)
def test_time_switch_is_off_by_default(text: str, expected: str) -> None:
    assert RomanianTimeNormalizer()(text) == expected
