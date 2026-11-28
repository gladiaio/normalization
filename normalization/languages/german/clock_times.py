"""Clock time data read by convert_clock_times (gladia-4)."""

# Prepositions often written before a clock time, as typed.
CLOCK_TIME_PREPOSITIONS: list[str] = ["um", "gegen", "ab", "bis"]
# Words written right after a clock time, as typed.
CLOCK_TIME_WORDS_AFTER: list[str] = ["Uhr"]
# Words between the hour and the minutes -> the word written after the time.
CLOCK_HOUR_WORDS: dict[str, str] = {"Uhr": "Uhr"}
# Spoken minutes said before the hour -> minutes added (negative: taken away).
CLOCK_MINUTES_BEFORE_HOUR: dict[str, int] = {
    "halb": -30,
    "viertel nach": 15,
    "viertel vor": -15,
    "dreiviertel": -15,
}
