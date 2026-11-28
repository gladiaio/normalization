"""Clock time data read by convert_clock_times (gladia-4)."""

# Words written right before a clock time, as typed.
CLOCK_TIME_WORDS_BEFORE: list[str] = ["las", "la"]
# Words written right after a clock time, as typed.
CLOCK_TIME_WORDS_AFTER: list[str] = ["h"]
# Words between the hour and the minutes -> the word written after the time.
CLOCK_HOUR_WORDS: dict[str, str] = {"h": ""}
# Spoken minutes said after the hour -> minutes added (negative: taken away).
CLOCK_MINUTES_AFTER_HOUR: dict[str, int] = {
    "y media": 30,
    "y cuarto": 15,
    "menos cuarto": -15,
}
