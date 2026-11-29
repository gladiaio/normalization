import re

from normalization.languages.base import LanguageOperators
from normalization.steps.base import TextStep
from normalization.steps.registry import register_step

# A clock time whose hour is written with a leading zero ("09:30", "00:15").
_RE_LEADING_ZERO_TIME = re.compile(r"(?<![\w.:])0(\d):([0-5]\d)(?!\d)")


@register_step
class RemoveLeadingZeroFromClockTimesStep(TextStep):
    """Write the hour of a clock time without its leading zero ("09:30" -> "9:30").

    A time is written the same whether it was typed with two hour digits or said
    ("nine thirty" -> "9:30"). Runs after restore_time_colon.
    """

    name = "remove_leading_zero_from_clock_times"

    def __call__(self, text: str, operators: LanguageOperators) -> str:
        return _RE_LEADING_ZERO_TIME.sub(r"\1:\2", text)
