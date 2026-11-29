import re
from typing import NamedTuple

from normalization.constants.protectors import ProtectPlaceholder
from normalization.languages.base import LanguageOperators
from normalization.steps.base import TextStep
from normalization.steps.registry import register_step

_MAX_HOUR = 23
_MAX_MINUTE = 59
_MINUTES_PER_HOUR = 60
# A spoken hour before "half past", "quarter to", "halb": a clock hour of 1 to 12;
# the hour before 1 is 12 ("quarter to one" -> "12:45").
_MAX_SPOKEN_HOUR = 12
# Minutes said as words: from 10 ("ten") to 59; a lone "five" after an hour is
# rather a count ("at eight five people").
_MIN_SPOKEN_MINUTE = 10
# Most words a spoken number of minutes is said with (ro "treizeci și cinci").
_MAX_MINUTE_WORDS = 3
_PERCENT = "%"

_WORD = r"[^\W\d_]+(?:['-][^\W\d_]+)*"
_HOUR = rf"\d{{1,2}}|{_WORD}"
_MINUTE_WORDS = rf"{_WORD}(?:\s+{_WORD}){{0,{_MAX_MINUTE_WORDS - 1}}}"
_COLON = re.escape(ProtectPlaceholder.TIME_COLON.value)
_NOT_AFTER_NUMBER = rf"(?<![\w.,{_COLON}])"
# The number goes no further: no digit, decimal group or word glued after it.
_END = rf"(?![\w{_COLON}]|[.,]\d)"


class _Patterns(NamedTuple):
    dotted_after_cue: re.Pattern[str] | None
    dotted_before_cue: re.Pattern[str] | None
    hour_word: re.Pattern[str] | None
    full_hour: re.Pattern[str] | None
    minutes_after_hour: re.Pattern[str] | None
    minutes_before_hour: re.Pattern[str] | None
    spoken_after_cue: re.Pattern[str] | None
    full_hour_after_cue: re.Pattern[str] | None
    dotted_full_hour_after_preposition: re.Pattern[str] | None
    word_after_time: re.Pattern[str] | None
    hour_range: re.Pattern[str] | None
    bare_range: re.Pattern[str] | None


def _alternation(
    words: list[str] | dict[str, str] | dict[str, int] | None,
) -> str | None:
    if not words:
        return None
    ordered = sorted(words, key=lambda w: len(w), reverse=True)
    return "|".join(re.escape(w).replace(r"\ ", r"\s+") for w in ordered)


def _compile(pattern: str | None) -> re.Pattern[str] | None:
    return re.compile(pattern, re.IGNORECASE) if pattern else None


def _build_patterns(operators: LanguageOperators) -> _Patterns:
    config = operators.config
    dedicated = _alternation(config.clock_time_words_before)
    prepositions = _alternation(config.clock_time_prepositions)
    cue = _alternation(
        (config.clock_time_words_before or [])
        + (config.clock_time_prepositions or [])
        + (config.clock_full_hour_cues or [])
    )
    after = _alternation(config.clock_time_words_after)
    hour_words = _alternation(config.clock_hour_words)
    full_hour = _alternation(config.clock_full_hour_words)
    after_hour = _alternation(config.clock_minutes_after_hour)
    before_hour = _alternation(config.clock_minutes_before_hour)
    # A cue ending with an apostrophe is glued to the hour (it "all'una").
    cue_group = rf"(?<!\w)(?P<cue>{cue})(?:(?<=')\s*|\s+)" if cue else None
    dedicated_group = rf"(?<!\w)(?P<cue>{dedicated})\s+" if dedicated else None
    preposition_group = rf"(?<!\w)(?P<cue>{prepositions})\s+" if prepositions else None
    any_hour_word = _alternation(
        (config.clock_hour_words or []) + (config.clock_full_hour_words or [])
    )
    starts = _alternation(config.clock_range_starts)
    ends = _alternation(config.clock_range_ends)
    joiners = _alternation(config.clock_minutes_joiners)
    joiner_group = rf"(?:(?P<joiner>{joiners})\s+)?" if joiners else ""
    # Digits are read around a joiner only ("la 7 și 15").
    spoken_hour = rf"{_WORD}|\d{{1,2}}(?=\s+(?:{joiners})\s+\d)" if joiners else _WORD
    spoken_minutes = (
        rf"{_MINUTE_WORDS}|(?<=\s)\d{{1,2}}{_END}" if joiners else _MINUTE_WORDS
    )

    def _end(n: int) -> str:
        return (
            rf"(?P<h{n}>\d{{1,2}}|{_WORD})(?:[.{_COLON}](?P<m{n}>\d{{2}}))?"
            rf"(?:\s*(?P<hw{n}>{any_hour_word or '(?!)'})(?![^\W\d_]))?"
        )

    hour_range = (
        starts
        and ends
        and rf"(?<!\w)(?P<start>{starts})\s+{_end(1)}\s*"
        rf"(?P<sep>[-\u2013]|(?:{ends})(?:(?<=')\s*|\s+))\s*{_end(2)}"
        rf"(?P<after>\s*(?:{after or '(?!)'})(?![^\W\d_]))?{_END}"
    )
    # A range left as it is by hour_range (a range of numbers): neither end is then
    # read as a time on its own ("de la 1 la 10").
    bare_range = (
        starts
        and ends
        and rf"(?<!\w)(?:{starts})\s+(?:{_HOUR})\s*"
        rf"(?:[-\u2013]|(?:{ends})(?:(?<=')\s*|\s+))\s*(?:{_HOUR}){_END}"
    )
    return _Patterns(
        hour_range=_compile(hour_range),
        bare_range=_compile(bare_range),
        dotted_after_cue=_compile(
            dedicated_group
            and rf"{dedicated_group}(?P<h>\d{{1,2}})\.(?P<m>\d{{2}}){_END}"
        ),
        dotted_before_cue=_compile(
            after
            and rf"{_NOT_AFTER_NUMBER}(?P<h>\d{{1,2}})\.(?P<m>\d{{2}})(?=\s*(?:{after})(?!\w))"
        ),
        hour_word=_compile(
            hour_words
            and rf"{_NOT_AFTER_NUMBER}(?P<h>\d{{1,2}}(?=\s*[^\W\d_])|{_WORD}(?=\s))\s*"
            rf"(?P<hw>{hour_words})(?![^\W\d_])\s*(?P<m>\d{{2}}{_END}|{_WORD}(?:\s+{_WORD})?)"
        ),
        full_hour=_compile(
            full_hour and rf"{_NOT_AFTER_NUMBER}(?P<h>{_HOUR})\s+(?:{full_hour})(?!\w)"
        ),
        minutes_after_hour=_compile(
            after_hour
            and rf"(?:{cue_group or '(?!)'})?{_NOT_AFTER_NUMBER}(?P<h>{_HOUR})\s+"
            rf"(?:(?P<hw>{hour_words or '(?!)'})\s+)?(?P<phrase>{after_hour})(?!\w)"
        ),
        minutes_before_hour=_compile(
            before_hour
            and rf"(?:{cue_group or '(?!)'})?(?<!\w)(?P<phrase>{before_hour})\s+"
            rf"(?P<h>{_HOUR}){_END}"
        ),
        spoken_after_cue=_compile(
            cue_group
            and rf"{cue_group}(?P<h>{spoken_hour})\s+{joiner_group}(?P<m>{spoken_minutes})"
        ),
        full_hour_after_cue=_compile(
            cue_group
            and rf"{cue_group}(?P<h>{_HOUR})"
            rf"(?:\s*(?P<hw>{any_hour_word or '(?!)'})(?![^\W\d_]))?{_END}"
        ),
        dotted_full_hour_after_preposition=_compile(
            preposition_group
            and rf"{preposition_group}(?P<h>\d{{1,2}})\.(?P<m>00){_END}"
        ),
        word_after_time=_compile(
            after and rf"(?<=\d{_COLON}\d\d)\s*(?:{after})(?![^\W\d_])"
        ),
    )


def _phrase_minutes(table: dict[str, int], said: str) -> int:
    said = " ".join(said.lower().split())
    return {k.lower(): v for k, v in table.items()}[said]


def _time(hour: int, minute: int) -> str:
    return f"{hour}{ProtectPlaceholder.TIME_COLON.value}{minute:02d}"


@register_step
class ConvertClockTimesStep(TextStep):
    """Write a clock time as the hour, the time colon and two-digit minutes.

    One rule for every language, read from its clock time data
    (``clock_time_words_before``, ``clock_time_prepositions``, ``clock_full_hour_cues``,
    ``clock_range_starts``, ``clock_range_ends``, ``clock_minutes_joiners``,
    ``clock_time_words_after``, ``clock_hour_words``, ``clock_hour_numbers``,
    ``clock_named_hours``,
    ``clock_full_hour_words``, ``clock_minutes_after_hour``,
    ``clock_minutes_before_hour``):

    - an hour of 0-23 and two-digit minutes joined by a dot, next to a word that
      marks a clock time ("12.30 Uhr", "kl. 19.30", "alle 15.45"), as "9:30" is; a
      preposition that also comes before amounts ("um 2.50 Meter") is not enough;
    - an hour and minutes around a clock hour word ("14h30", "14 heures 30",
      "zwölf Uhr dreißig" -> "12:30"), digits or words;
    - an hour before a full hour word ("five o clock" -> "5:00");
    - spoken minutes with a fixed meaning: after the hour, next to a clock time word
      or a clock hour word ("a las tres y media" -> "3:30", "huit heures et quart"
      -> "8:15"); before the hour ("half past three" -> "3:30", "um halb zehn" ->
      "9:30"), a one-word phrase only after a clock time word;
    - an hour and minutes said as words after a clock time word ("klokken nitten
      tredive" -> "19:30"), or a clock hour of 1-12 and its minutes after a
      preposition ("at eight thirty" -> "8:30"; "ab zwanzig fünfundzwanzig" is a
      year), unless the words read together are another number (fr "quatre vingt");
      a joiner may come between them, digits then too (ro "la opt și treizeci",
      "la 7 și 15" -> "8:30", "7:15"), minutes of 1-9 after a joiner only after a
      word that only marks a clock time ("la ora opt și trei" -> "8:03");
    - a whole hour after a clock time word or a preposition: with an hour word
      ("à 8 heures", "um acht Uhr", "at eight o'clock" -> "8:00"), with ".00"
      ("um 8.00"), alone after a full-hour cue ("a las ocho", "klokken otte"), or
      named ("à midi" -> "12:00", "by midnight" -> "0:00").

    - both ends of a range of hours, between ``clock_range_starts`` and
      ``clock_range_ends`` ("de 9h à 17h" -> "de 9:00 à 17:00", "from 9 to 5"), or
      said with a word that only marks a clock time ("de la ora 9 la ora 12"). The
      ends of a range of numbers are not read on their own ("de la 1 la 10").

    A word written after a time goes ("12:30 Uhr" -> "12:30"), so every written
    form of one time meets.

    Not read: a time followed by an amount's unit (a currency or "%": "um 3.50
    Euro"), an hour or minutes out of range, an hour word without a clock time word
    or a preposition ("pendant 8 heures", which may be a duration), a named hour
    elsewhere ("le Midi"), a time the language reads as a quantity from the words
    around it (operators.clock_time_is_quantity: ro "la opt zece oameni", "la 8 la
    sută"). Hours and minutes said as words are read with the
    language's number expansion. The colon is the time-colon placeholder, which
    restore_time_colon writes back. Runs before every number step.
    """

    name = "convert_clock_times"

    def __init__(self) -> None:
        self._cache: dict[int, _Patterns] = {}

    def __call__(self, text: str, operators: LanguageOperators) -> str:
        key = id(operators.config)
        if key not in self._cache:
            self._cache[key] = _build_patterns(operators)
        patterns = self._cache[key]
        reader = _Reader(operators, patterns.bare_range)
        steps = (
            (patterns.hour_range, reader.hour_range),
            (patterns.minutes_before_hour, reader.minutes_before_hour),
            (patterns.minutes_after_hour, reader.minutes_after_hour),
            (patterns.dotted_after_cue, reader.dotted),
            (patterns.dotted_before_cue, reader.dotted),
            (patterns.hour_word, reader.hour_word),
            (patterns.full_hour, reader.full_hour),
            (patterns.spoken_after_cue, reader.spoken_after_cue),
            (patterns.dotted_full_hour_after_preposition, reader.dotted),
            (patterns.full_hour_after_cue, reader.full_hour_after_cue),
        )
        for pattern, read in steps:
            if pattern is not None:
                text = pattern.sub(read, text)
        if patterns.word_after_time is not None:
            text = patterns.word_after_time.sub("", text)
        return text


class _Reader:
    """The replacements of ConvertClockTimesStep's patterns for one language."""

    def __init__(
        self, operators: LanguageOperators, bare_range: re.Pattern[str] | None
    ) -> None:
        self._operators = operators
        self._config = operators.config
        self._bare_range = bare_range

    def _is_quantity(self, match: re.Match[str], rest: str = "") -> bool:
        """Whether the language reads the time of ``match`` as a quantity, from the
        text around it; ``rest`` is what the time left of the match, said after it."""
        groups = match.groupdict()
        name = "cue" if groups.get("cue") else "start" if groups.get("start") else None
        cue = groups[name] if name else ""
        before = match.string[: match.start(name) if name else match.start()]
        after = (f" {rest}" if rest else "") + match.string[match.end() :]
        return self._operators.clock_time_is_quantity(before, cue, after)

    def _in_bare_range(self, match: re.Match[str]) -> bool:
        """Whether ``match`` is an end of a range hour_range left as numbers."""
        if self._bare_range is None:
            return False
        return any(
            r.start() < match.end() and match.start() < r.end()
            for r in self._bare_range.finditer(match.string)
        )

    def _hour(self, said: str, after_cue: bool = False) -> int | None:
        """An hour: a number or a named hour ("midi"). A word read as an hour in a
        clock time only ("una", "uma", "une") counts only right after a cue
        ("a la una"): elsewhere it is an article ("às 3 uma pessoa")."""
        key = " ".join(said.lower().split())
        named = {
            k.lower(): v for k, v in (self._config.clock_named_hours or {}).items()
        }
        if key in named:
            return named[key]
        numbers = {
            k.lower(): v for k, v in (self._config.clock_hour_numbers or {}).items()
        }
        if after_cue and key in numbers:
            return numbers[key]
        return self._number(said)

    def _number(self, said: str) -> int | None:
        if said.isdigit():
            return int(said)
        read = self._operators.expand_written_numbers(said).strip()
        if read.isdigit():
            return int(read)
        # A digit word the expansion keeps as a word ("one", "deux", "eins").
        digit = (self._config.digit_words or {}).get(said.lower())
        return int(digit) if digit is not None else None

    def _is_named_hour(self, said: str) -> bool:
        named = {k.lower() for k in self._config.clock_named_hours or {}}
        return " ".join(said.lower().split()) in named

    def _is_full_hour_cue(self, cue: str) -> bool:
        said = " ".join(cue.lower().split())
        return said in {w.lower() for w in self._config.clock_full_hour_cues or []}

    def full_hour_after_cue(self, match: re.Match[str]) -> str:
        # A bare hour is a full hour after a full-hour cue ("a las ocho", "klokken
        # otte") or when it is a named hour ("à midi"); after a preposition only
        # with an hour word ("à 8 heures", "um acht Uhr", "at eight o'clock").
        bare = not match["hw"]
        if bare and not (
            self._is_full_hour_cue(match["cue"]) or self._is_named_hour(match["h"])
        ):
            return match.group(0)
        hour = self._hour(match["h"], after_cue=True)
        if hour is None or hour > _MAX_HOUR or self._amount_follows(match):
            return match.group(0)
        if bare and self._in_bare_range(match):
            return match.group(0)
        if self._is_quantity(match):
            return match.group(0)
        return self._cue(match) + _time(hour, 0)

    def _range_end(self, match: re.Match[str], n: int) -> str | None:
        hour = self._hour(match[f"h{n}"], after_cue=True)
        minutes = match[f"m{n}"]
        minute = int(minutes) if minutes else 0
        if hour is None or hour > _MAX_HOUR or minute > _MAX_MINUTE:
            return None
        return _time(hour, minute)

    def _reads_as_hours(self, match: re.Match[str]) -> bool:
        """A range with no hour word, minutes or word after it: at the end of a
        sentence, and only when it wraps round the clock ("from 9 to 5") or ends on
        an afternoon hour ("fra 9 til 17"). "from 3 to 4 years" and "from 1 to 10"
        are ranges of numbers."""
        rest = match.string[match.end() :].lstrip()
        if rest and rest[0].isalnum():
            return False
        first = self._hour(match["h1"], after_cue=True) or 0
        second = self._hour(match["h2"], after_cue=True) or 0
        return first > second or second > _MAX_SPOKEN_HOUR

    def hour_range(self, match: re.Match[str]) -> str:
        # Both ends of a range of hours ("de 9h à 17h", "von 9 bis 17 Uhr"). With
        # no hour word, minutes or word after it ("from 9 to 5"), only at the end of
        # a sentence: "from 3 to 4 years" is a range of numbers.
        first, second = self._range_end(match, 1), self._range_end(match, 2)
        if first is None or second is None or self._amount_follows(match):
            return match.group(0)
        marked = any(match[g] for g in ("m1", "m2", "hw1", "hw2", "after")) or any(
            self._ends_with_dedicated(match[g]) for g in ("start", "sep")
        )
        if not marked and not self._reads_as_hours(match):
            return match.group(0)
        if self._is_quantity(match):
            return match.group(0)
        sep = match["sep"].strip()
        return f"{match['start']} {first} {sep} {second}"

    def _is_dedicated(self, cue: str) -> bool:
        said = " ".join(cue.lower().split())
        return said in {w.lower() for w in self._config.clock_time_words_before or []}

    def _is_preposition(self, cue: str) -> bool:
        said = " ".join(cue.lower().split())
        return said in {w.lower() for w in self._config.clock_time_prepositions or []}

    def _ends_with_dedicated(self, words: str) -> bool:
        """Whether ``words`` end with a word that only marks a clock time ("de la ora"):
        a range said with one is a range of hours."""
        said = " ".join(words.lower().split())
        return any(
            said == w.lower() or said.endswith(f" {w.lower()}")
            for w in self._config.clock_time_words_before or []
            if not self._is_preposition(w)
        )

    def _amount_follows(self, match: re.Match[str]) -> bool:
        rest = match.string[match.end() :].lstrip()
        if not rest:
            return False
        if rest.startswith(_PERCENT):
            return True
        symbols = self._config.currency_symbol_to_word
        if any(rest.startswith(symbol) for symbol in symbols):
            return True
        following = rest.split(maxsplit=1)[0].lower().strip(".,;:!?")
        amount_words = {w.lower() for w in symbols.values()}
        percent_word = self._config.symbols_to_words.get(_PERCENT)
        if percent_word:
            amount_words.add(percent_word.lower())
        return following in amount_words or f"{following}s" in amount_words

    @staticmethod
    def _cue(match: re.Match[str]) -> str:
        cue = match.groupdict().get("cue")
        return f"{cue} " if cue else ""

    def dotted(self, match: re.Match[str]) -> str:
        hour, minute = int(match["h"]), int(match["m"])
        if hour > _MAX_HOUR or minute > _MAX_MINUTE or self._amount_follows(match):
            return match.group(0)
        if self._is_quantity(match):
            return match.group(0)
        return self._cue(match) + _time(hour, minute)

    def hour_word(self, match: re.Match[str]) -> str:
        hour = self._hour(match["h"])
        if hour is None or hour > _MAX_HOUR:
            return match.group(0)
        said = match["m"].split()
        for count in range(len(said), 0, -1):
            words = said[:count]
            minute = self._number(" ".join(words))
            is_digits = words[0].isdigit()
            if minute is None or minute > _MAX_MINUTE:
                continue
            if not is_digits and minute < _MIN_SPOKEN_MINUTE:
                continue
            rest = " ".join(said[count:])
            if self._is_quantity(match, rest):
                return match.group(0)
            return _time(hour, minute) + (f" {rest}" if rest else "")
        return match.group(0)

    def full_hour(self, match: re.Match[str]) -> str:
        hour = self._hour(match["h"])
        if hour is None or hour > _MAX_HOUR or self._is_quantity(match):
            return match.group(0)
        return _time(hour, 0)

    def minutes_after_hour(self, match: re.Match[str]) -> str:
        cue = match.groupdict().get("cue")
        if not cue and not match["hw"]:
            return match.group(0)
        hour = self._hour(match["h"], after_cue=bool(cue))
        if hour is None or hour > _MAX_HOUR or self._is_quantity(match):
            return match.group(0)
        table = self._config.clock_minutes_after_hour or {}
        hour, minute = self._shift(hour, _phrase_minutes(table, match["phrase"]))
        return self._cue(match) + _time(hour, minute)

    def minutes_before_hour(self, match: re.Match[str]) -> str:
        phrase = match["phrase"]
        if not match.groupdict().get("cue") and len(phrase.split()) == 1:
            return match.group(0)
        hour = self._hour(match["h"])
        if hour is None or not 1 <= hour <= _MAX_SPOKEN_HOUR:
            return match.group(0)
        if self._amount_follows(match) or self._is_quantity(match):
            return match.group(0)
        table = self._config.clock_minutes_before_hour or {}
        hour, minute = self._shift(hour, _phrase_minutes(table, phrase))
        return self._cue(match) + _time(hour, minute)

    @staticmethod
    def _shift(hour: int, minutes: int) -> tuple[int, int]:
        total = hour * _MINUTES_PER_HOUR + minutes
        shifted, minute = divmod(total, _MINUTES_PER_HOUR)
        if shifted <= 0 and hour <= _MAX_SPOKEN_HOUR:
            shifted += _MAX_SPOKEN_HOUR
        return shifted, minute

    def spoken_after_cue(self, match: re.Match[str]) -> str:
        hour = self._hour(match["h"], after_cue=True)
        # After a preposition ("at", "ab"), a clock hour of 1 to 12 only: "ab
        # zwanzig fünfundzwanzig" is a year said in two pairs.
        highest = _MAX_HOUR if self._is_dedicated(match["cue"]) else _MAX_SPOKEN_HOUR
        if hour is None or hour > highest:
            return match.group(0)
        # Joined to the hour ("la ora opt și trei"), minutes under 10 are no count
        # after a word that only marks a clock time, which no preposition is.
        joiner = match.groupdict().get("joiner")
        if match["m"].isdigit() and not joiner:
            return match.group(0)
        cue = match["cue"]
        only_clock = self._is_dedicated(cue) and not self._is_preposition(cue)
        lowest = 1 if joiner and only_clock else _MIN_SPOKEN_MINUTE
        said = match["m"].split()
        for count in range(len(said), 0, -1):
            minutes_said = " ".join(said[:count])
            minute = self._number(minutes_said)
            if minute is None or not lowest <= minute <= _MAX_MINUTE:
                continue
            # The words read together as another number are that number:
            # fr "quatre vingt" is 80, where "eight thirty" reads "830".
            joined = f"{joiner} {minutes_said}" if joiner else minutes_said
            together = self._operators.expand_written_numbers(
                f"{match['h']} {joined}"
            ).strip()
            if together.isdigit() and together != f"{hour}{minute:02d}":
                return match.group(0)
            rest = " ".join(said[count:])
            if self._is_quantity(match, rest):
                return match.group(0)
            return self._cue(match) + _time(hour, minute) + (f" {rest}" if rest else "")
        return match.group(0)
