"""Clock time data read by convert_clock_times (gladia-4)."""

# Words written right before a clock time and nothing else, as typed.
CLOCK_TIME_WORDS_BEFORE: list[str] = ["las"]
# Prepositions often written before a clock time, as typed.
CLOCK_TIME_PREPOSITIONS: list[str] = ["la", "al"]
# Words after which a bare hour is a whole hour, as typed.
CLOCK_FULL_HOUR_CUES: list[str] = ["a las", "a la"]
# Words written right after a clock time, as typed.
CLOCK_TIME_WORDS_AFTER: list[str] = ["h"]
# Words written after the hour, before its minutes or alone.
CLOCK_HOUR_WORDS: list[str] = ["h"]
# Words read as an hour in a clock time only.
CLOCK_HOUR_NUMBERS: dict[str, int] = {"una": 1}
# Names of an hour, read after a clock time word or a preposition only.
CLOCK_NAMED_HOURS: dict[str, int] = {"mediodía": 12, "medianoche": 0}
# Spoken minutes said after the hour -> minutes added (negative: taken away).
CLOCK_MINUTES_AFTER_HOUR: dict[str, int] = {
    "y media": 30,
    "y cuarto": 15,
    "menos cuarto": -15,
}
# Words that open a range of hours, as typed.
CLOCK_RANGE_STARTS: list[str] = ["de las", "de la", "de", "entre las", "entre"]
# Words between the two hours of a range, as typed.
CLOCK_RANGE_ENDS: list[str] = ["a las", "a la", "a", "y las", "y"]

# gladia-5 (convert_clock_times_with_added_cues): "hacia las 8" is a whole hour.
CLOCK_FULL_HOUR_CUES_ADDED: list[str] = ["hacia las", "hacia la"]
