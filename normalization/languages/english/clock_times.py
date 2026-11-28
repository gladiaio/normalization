"""Clock time data read by convert_clock_times (gladia-4)."""

# Prepositions often written before a clock time, as typed.
CLOCK_TIME_PREPOSITIONS: list[str] = ["at", "by", "until"]
# Words that make the hour before them a full hour.
CLOCK_FULL_HOUR_WORDS: list[str] = ["o'clock", "o clock", "oclock"]
# Names of an hour, read after a clock time word or a preposition only.
CLOCK_NAMED_HOURS: dict[str, int] = {"noon": 12, "midnight": 0}
# Spoken minutes said before the hour -> minutes added (negative: taken away).
CLOCK_MINUTES_BEFORE_HOUR: dict[str, int] = {
    "half past": 30,
    "quarter past": 15,
    "quarter to": -15,
    "a quarter past": 15,
    "a quarter to": -15,
}
# Words that open a range of hours, as typed.
CLOCK_RANGE_STARTS: list[str] = ["from", "between"]
# Words between the two hours of a range, as typed.
CLOCK_RANGE_ENDS: list[str] = ["to", "until", "till", "and"]
