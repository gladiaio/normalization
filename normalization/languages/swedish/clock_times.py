"""Clock time data read by convert_clock_times (gladia-4)."""

# Words written right before a clock time and nothing else, as typed.
CLOCK_TIME_WORDS_BEFORE: list[str] = ["klockan", "kl.", "kl"]
# Words after which a bare hour is a whole hour, as typed.
CLOCK_FULL_HOUR_CUES: list[str] = ["klockan", "kl.", "kl"]
# Spoken minutes said before the hour -> minutes added (negative: taken away).
CLOCK_MINUTES_BEFORE_HOUR: dict[str, int] = {
    "halv": -30,
    "kvart över": 15,
    "kvart i": -15,
}
# Words that open a range of hours, as typed.
CLOCK_RANGE_STARTS: list[str] = ["från", "mellan"]
# Words between the two hours of a range, as typed.
CLOCK_RANGE_ENDS: list[str] = ["till", "och"]
