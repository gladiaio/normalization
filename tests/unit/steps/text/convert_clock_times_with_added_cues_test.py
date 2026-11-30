"""convert_clock_times_with_added_cues (gladia-5): dotted times after a time
preposition, and the added clock cues."""

import pytest

from normalization.constants.protectors import ProtectPlaceholder
from normalization.languages.base import LanguageOperators
from normalization.languages.dutch import DutchOperators
from normalization.languages.german import GermanOperators
from normalization.languages.hungarian import HungarianOperators
from normalization.languages.polish import PolishOperators
from normalization.languages.spanish import SpanishOperators
from normalization.languages.turkish import TurkishOperators
from normalization.steps.text.convert_clock_times_with_added_cues import (
    ConvertClockTimesWithAddedCuesStep,
)

from .conftest import assert_text_step_registered

_C = ProtectPlaceholder.TIME_COLON.value


def test_step_is_registered() -> None:
    assert_text_step_registered(ConvertClockTimesWithAddedCuesStep)


@pytest.mark.parametrize(
    ("operators", "text", "expected"),
    [
        (DutchOperators(), "om 11.35 het sein", f"om 11{_C}35 het sein"),
        (DutchOperators(), "rond 12 uur", f"rond 12{_C}00"),
        (DutchOperators(), "tegen 9.45", f"tegen 9{_C}45"),
        (GermanOperators(), "um 11.35 kam er", f"um 11{_C}35 kam er"),
        (SpanishOperators(), "hacia las 8", f"hacia las 8{_C}00"),
        (TurkishOperators(), "Saat 14.30", f"Saat 14{_C}30"),
        (PolishOperators(), "o 14.30", f"o 14{_C}30"),
        (HungarianOperators(), "Reggel 8.15-kor", f"Reggel 8{_C}15-kor"),
        (HungarianOperators(), "8.15 kor", f"8{_C}15 kor"),
        # An amount or a measure follows, the hour or minutes are out of range, or
        # the preposition does not mark a time.
        (DutchOperators(), "om 3.50 euro", "om 3.50 euro"),
        (DutchOperators(), "om 2.50 meter", "om 2.50 meter"),
        (GermanOperators(), "um 2.50 Meter", "um 2.50 Meter"),
        (GermanOperators(), "um 1.50 m", "um 1.50 m"),
        (TurkishOperators(), "saat 2.50 metre", "saat 2.50 metre"),
        (TurkishOperators(), "saat 3.50 lira", "saat 3.50 lira"),
        (TurkishOperators(), "saat 3.50 TL", "saat 3.50 TL"),
        (PolishOperators(), "o 2.50 procent", "o 2.50 procent"),
        (PolishOperators(), "o 2.50 metra", "o 2.50 metra"),
        (PolishOperators(), "o 3.50 zł", "o 3.50 zł"),
        (PolishOperators(), "o 1.50 m", "o 1.50 m"),
        (HungarianOperators(), "25.10-kor", "25.10-kor"),
        (HungarianOperators(), "8.75-kor", "8.75-kor"),
        (HungarianOperators(), "1.8.15-kor", "1.8.15-kor"),
        (DutchOperators(), "om 25.10", "om 25.10"),
        (DutchOperators(), "tot 2.50", "tot 2.50"),
        (DutchOperators(), "het duurde 12 uur", "het duurde 12 uur"),
    ],
)
def test_reads_added_clock_cues(
    operators: LanguageOperators, text: str, expected: str
) -> None:
    assert ConvertClockTimesWithAddedCuesStep()(text, operators) == expected


def test_does_not_change_the_operators(operators: LanguageOperators) -> None:
    dutch = DutchOperators()
    ConvertClockTimesWithAddedCuesStep()("rond 12 uur", dutch)
    assert "rond" not in (dutch.config.clock_time_prepositions or [])


@pytest.mark.parametrize(
    ("preset", "language", "text", "expected"),
    [
        ("gladia-3", "tr", "Saat 14.30 ve saat 14:30.", "saat 1430 ve saat 14:30"),
        ("gladia-4", "tr", "Saat 14.30 ve saat 14:30.", "saat 14 30 ve saat 14:30"),
        ("gladia-3", "pl", "o 14.30", "o 1430"),
        ("gladia-4", "pl", "o 14.30", "o 14 30"),
        (
            "gladia-3",
            "hu",
            "Reggel 8.15-kor és 8:15-kor.",
            "reggel 815 kor es 8:15 kor",
        ),
        (
            "gladia-4",
            "hu",
            "Reggel 8.15-kor és 8:15-kor.",
            "reggel 8 15 kor és 8:15 kor",
        ),
    ],
)
def test_preserves_published_presets(
    preset: str, language: str, text: str, expected: str
) -> None:
    from normalization.pipeline.loader import load_pipeline

    assert load_pipeline(preset, language).normalize(text) == expected
