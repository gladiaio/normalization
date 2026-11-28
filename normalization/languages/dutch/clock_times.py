"""Clock time data read by convert_clock_times (gladia-4)."""

# Prepositions often written before a clock time, as typed.
CLOCK_TIME_PREPOSITIONS: list[str] = ["om", "tegen", "vanaf", "tot"]
# Words written right after a clock time, as typed.
CLOCK_TIME_WORDS_AFTER: list[str] = ["uur"]
# Words between the hour and the minutes -> the word written after the time.
CLOCK_HOUR_WORDS: dict[str, str] = {"uur": "uur", "u": ""}
# Spoken minutes said before the hour -> minutes added (negative: taken away).
CLOCK_MINUTES_BEFORE_HOUR: dict[str, int] = {
    "half": -30,
    "kwart over": 15,
    "kwart voor": -15,
}
