import pytest

from normalization.constants import ProtectPlaceholder
from normalization.languages.registry import get_language_registry
from normalization.steps.text.placeholders import (
    ProtectDecimalSeparatorInEitherConventionKeepingDottedDatesStep,
    ProtectDecimalSeparatorKeepingDottedDatesStep,
)

_DECIMAL = ProtectPlaceholder.DECIMAL_SEPARATOR.value
_LIST = ProtectPlaceholder.NUMBER_LIST_COMMA.value


@pytest.mark.parametrize(
    "step",
    [
        ProtectDecimalSeparatorKeepingDottedDatesStep(),
        ProtectDecimalSeparatorInEitherConventionKeepingDottedDatesStep(),
    ],
)
@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("dne 3.5. přijde", "dne 3.5. přijde"),  # a day and a month: a date
        ("3.5. 2020", "3.5. 2020"),
        (f"3.5 {_LIST} 2020", f"3.5 {_LIST} 2020"),  # the year already set apart
        ("je to 6.5. Pak", f"je to 6{_DECIMAL}5. Pak"),  # a sentence end
        ("wynik 6.5", f"wynik 6{_DECIMAL}5"),
        ("wynik 6.5, potem", f"wynik 6{_DECIMAL}5, potem"),
    ],
)
def test_dotted_day_and_month_keep_their_dots(step, text: str, expected: str) -> None:
    assert step(text, get_language_registry()["pl"]()) == expected
