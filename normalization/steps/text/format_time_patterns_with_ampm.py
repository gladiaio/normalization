import re

from normalization.languages.base import LanguageOperators
from normalization.steps.base import TextStep
from normalization.steps.registry import register_step


@register_step
class FormatTimePatternsWithAmpmStep(TextStep):
    """Format '5 45 p m' -> '5:45 pm' and '545 pm' -> '5:45 pm'.

    Reads operators.config.am_word and operators.config.pm_word.
    No-op when either is None.
    """

    name = "format_time_patterns_with_ampm"

    def __call__(self, text: str, operators: LanguageOperators) -> str:
        am_word = operators.config.am_word
        pm_word = operators.config.pm_word
        if am_word is None or pm_word is None:
            return text

        prefix_class = f"[{re.escape(am_word[0])}{re.escape(pm_word[0])}]"

        def _format_time(match: re.Match) -> str:
            hour = str(int(match.group(1)))
            minute = match.group(2)
            ampm = match.group(3)
            return f"{hour}:{minute} {ampm}m"

        def _format_compact_time(match: re.Match) -> str:
            digits = match.group(1)
            ampm = match.group(2)
            if len(digits) == 3:
                hour = str(int(digits[0]))
                minute = digits[1:3]
            else:
                hour = str(int(digits[0:2]))
                minute = digits[2:4]
            return f"{hour}:{minute} {ampm}m"

        text = re.sub(
            rf"\b(\d{{1,2}})\s+(\d{{2}})\s+({prefix_class})\s*m\b",
            _format_time,
            text,
        )
        text = re.sub(
            rf"\b(\d{{3,4}})\s+({prefix_class})\s*m\b",
            _format_compact_time,
            text,
        )
        return text


# A clock hour before "am" / "pm" (1 to 12) and its minutes (00 to 59).
_MAX_AMPM_HOUR = 12
_MAX_MINUTE = 59
_COMPACT_SHORT_DIGITS = 3


@register_step
class FormatTimePatternsWithAmpmReadingClockHoursStep(TextStep):
    """Format '5 45 p m' -> '5:45 pm' and '545 pm' -> '5:45 pm', for a valid clock time only.

    Same as format_time_patterns_with_ampm, except that the hour must be 1 to 12
    and the minutes 00 to 59: a year or a count before the word "am" ("in 2020 am
    I right", "the 1950 AM radio") stays a number, where format_time_patterns_with_ampm
    writes "20:20 am". Reads operators.config.am_word and operators.config.pm_word.
    No-op when either is None.
    """

    name = "format_time_patterns_with_ampm_reading_clock_hours"

    def __call__(self, text: str, operators: LanguageOperators) -> str:
        am_word = operators.config.am_word
        pm_word = operators.config.pm_word
        if am_word is None or pm_word is None:
            return text

        prefix_class = f"[{re.escape(am_word[0])}{re.escape(pm_word[0])}]"

        def _time(match: re.Match, hour: str, minute: str, ampm: str) -> str:
            if not 1 <= int(hour) <= _MAX_AMPM_HOUR or int(minute) > _MAX_MINUTE:
                return match.group(0)
            return f"{int(hour)}:{minute} {ampm}m"

        def _format_time(match: re.Match) -> str:
            return _time(match, match.group(1), match.group(2), match.group(3))

        def _format_compact_time(match: re.Match) -> str:
            digits = match.group(1)
            split = 1 if len(digits) == _COMPACT_SHORT_DIGITS else 2
            return _time(match, digits[:split], digits[split:], match.group(2))

        text = re.sub(
            rf"\b(\d{{1,2}})\s+(\d{{2}})\s+({prefix_class})\s*m\b",
            _format_time,
            text,
        )
        return re.sub(
            rf"\b(\d{{3,4}})\s+({prefix_class})\s*m\b",
            _format_compact_time,
            text,
        )
