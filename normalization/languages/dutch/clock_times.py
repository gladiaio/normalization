"""Clock time data read by convert_clock_times (gladia-4)."""

# Prepositions often written before a clock time, as typed.
CLOCK_TIME_PREPOSITIONS: list[str] = ["om", "tegen", "vanaf", "tot"]
# Words written right after a clock time, as typed.
CLOCK_TIME_WORDS_AFTER: list[str] = ["uur"]
# Words written after the hour, before its minutes or alone.
CLOCK_HOUR_WORDS: list[str] = ["uur", "u"]
# Names of an hour, read after a clock time word or a preposition only.
CLOCK_NAMED_HOURS: dict[str, int] = {"middernacht": 0}
# Spoken minutes said before the hour -> minutes added (negative: taken away).
CLOCK_MINUTES_BEFORE_HOUR: dict[str, int] = {
    "half": -30,
    "kwart over": 15,
    "kwart voor": -15,
}
# Words that open a range of hours, as typed.
CLOCK_RANGE_STARTS: list[str] = ["van", "tussen"]
# Words between the two hours of a range, as typed.
CLOCK_RANGE_ENDS: list[str] = ["tot", "en"]

# gladia-5 (convert_clock_times_with_added_cues): "rond 12 uur" is a time too; a dotted
# "H.MM" after "om", "rond", "tegen", "vanaf" is one unless a measure follows.
CLOCK_TIME_PREPOSITIONS_ADDED: list[str] = ["rond"]
CLOCK_DOTTED_TIME_PREPOSITIONS: list[str] = ["om", "rond", "tegen", "vanaf"]
MEASURE_WORDS: list[str] = [
    "meter",
    "kilometer",
    "centimeter",
    "millimeter",
    "kilo",
    "kilogram",
    "gram",
    "liter",
    "procent",
    "graden",
    "seconden",
    "minuten",
]
