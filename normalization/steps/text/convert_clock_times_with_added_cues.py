import copy
import dataclasses
import re

from normalization.languages.base import LanguageOperators
from normalization.steps.registry import register_step
from normalization.steps.text.convert_clock_times import (
    _COLON,
    _END,
    ConvertClockTimesStep,
    _alternation,
    _Reader,
)

_NOT_AFTER_NUMBER_OR_DOT = rf"(?<![\w.,{_COLON}])"

# Unit symbols that make a dotted number a measure whatever the language ("um 2.50 m").
_UNIT_SYMBOLS = frozenset(
    "m cm mm km kg g mg t l ml cl dl s h min ha m2 m3 km2 °".split()
)


@register_step
class ConvertClockTimesWithAddedCuesStep(ConvertClockTimesStep):
    """convert_clock_times, with more clock time cues, dotted times after a time
    preposition, and dotted times before a temporal suffix.

    - The cues of ``clock_time_prepositions_added`` count as prepositions and those of
      ``clock_full_hour_cues_added`` as full-hour cues (nl "rond 12 uur" -> "rond
      12:00"; es "hacia las 8", it "verso le 8", pt "por volta das 8" -> "8:00").
    - After a preposition of ``clock_dotted_time_prepositions`` (nl "om", de "um",
      pl "o", tr "saat"), an hour of 0-23, a dot and two-digit minutes of 00-59 is a
      clock time ("om 11.35" -> "om 11:35", like "om 11:35 uur"), unless an amount or a
      measure follows: a currency, a percent, a unit symbol or a word of
      ``measure_words`` ("um 2.50 Meter", "om 3.50 euro" stay numbers). The list holds
      only the prepositions that mark a time (not nl "tot", de "bis"), in languages
      whose decimal separator is a comma.
    - Before a suffix of ``clock_dotted_time_suffixes`` joined by a hyphen or space
      (hu "-kor": "8.15-kor" -> "8:15 kor"), an hour of 0-23, a dot and two-digit
      minutes of 00-59 is a clock time, keeping the suffix.

    A bare hour with an hour word is read after a cue only, as before ("het duurde 12
    uur" stays). convert_clock_times reads none of these.
    """

    name = "convert_clock_times_with_added_cues"

    def __init__(self) -> None:
        super().__init__()
        self._extended: dict[int, LanguageOperators] = {}
        self._dotted: dict[int, re.Pattern[str] | None] = {}
        self._dotted_suffix: dict[int, re.Pattern[str] | None] = {}

    def _with_added_cues(self, operators: LanguageOperators) -> LanguageOperators:
        key = id(operators.config)
        if key not in self._extended:
            config = operators.config
            extended = copy.copy(operators)
            extended.config = dataclasses.replace(
                config,
                clock_time_prepositions=(config.clock_time_prepositions or [])
                + (config.clock_time_prepositions_added or []),
                clock_full_hour_cues=(config.clock_full_hour_cues or [])
                + (config.clock_full_hour_cues_added or []),
            )
            self._extended[key] = extended
            prepositions = _alternation(config.clock_dotted_time_prepositions)
            self._dotted[key] = (
                re.compile(
                    rf"(?<!\w)(?P<cue>{prepositions})\s+"
                    rf"(?P<h>\d{{1,2}})\.(?P<m>\d{{2}}){_END}",
                    re.IGNORECASE,
                )
                if prepositions
                else None
            )
            suffixes = _alternation(config.clock_dotted_time_suffixes)
            self._dotted_suffix[key] = (
                re.compile(
                    rf"{_NOT_AFTER_NUMBER_OR_DOT}(?P<h>\d{{1,2}})\.(?P<m>\d{{2}})"
                    rf"(?=(?:-|\s+)(?:{suffixes})(?!\w))",
                    re.IGNORECASE,
                )
                if suffixes
                else None
            )
        return self._extended[key]

    def __call__(self, text: str, operators: LanguageOperators) -> str:
        extended = self._with_added_cues(operators)
        key = id(operators.config)
        dotted_patterns = [
            p for p in (self._dotted[key], self._dotted_suffix[key]) if p
        ]
        if dotted_patterns:
            reader = _Reader(extended, None)
            measures = (
                {w.lower() for w in operators.config.measure_words or []}
                | {s.lower() for s in operators.config.currency_symbols or ()}
                | _UNIT_SYMBOLS
            )

            def _read(match: re.Match[str]) -> str:
                rest = match.string[match.end() :].split(maxsplit=1)
                following = rest[0].lower().strip(".,;:!?") if rest else ""
                if following in measures:
                    return match.group(0)
                return reader.dotted(match)

            for pattern in dotted_patterns:
                text = pattern.sub(_read, text)
        return super().__call__(text, extended)
