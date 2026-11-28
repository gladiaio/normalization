"""Clock time data read by convert_clock_times (gladia-4)."""

# Prepositions often written before a clock time, as typed.
CLOCK_TIME_PREPOSITIONS: list[str] = ["à", "vers", "dès"]
# Words written right after a clock time, as typed.
CLOCK_TIME_WORDS_AFTER: list[str] = ["h"]
# Words between the hour and the minutes -> the word written after the time.
CLOCK_HOUR_WORDS: dict[str, str] = {"h": "", "heures": "", "heure": ""}
# Spoken minutes said after the hour -> minutes added (negative: taken away).
CLOCK_MINUTES_AFTER_HOUR: dict[str, int] = {
    "et quart": 15,
    "et demie": 30,
    "et demi": 30,
    "moins le quart": -15,
    "moins quart": -15,
}
