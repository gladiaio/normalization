"""convert_clock_times_with_added_cues (gladia-5): dotted times after a time
preposition, and the added clock cues."""

import pytest

from normalization.constants.protectors import ProtectPlaceholder
from normalization.languages.base import LanguageOperators
from normalization.languages.dutch import DutchOperators
from normalization.languages.german import GermanOperators
from normalization.languages.spanish import SpanishOperators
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
        # An amount or a measure follows, the hour or minutes are out of range, or
        # the preposition does not mark a time.
        (DutchOperators(), "om 3.50 euro", "om 3.50 euro"),
        (DutchOperators(), "om 2.50 meter", "om 2.50 meter"),
        (GermanOperators(), "um 2.50 Meter", "um 2.50 Meter"),
        (GermanOperators(), "um 1.50 m", "um 1.50 m"),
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
