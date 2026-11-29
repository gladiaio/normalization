"""Clock time data read by convert_clock_times (gladia-4)."""

# Prepositions often written before a clock time, as typed.
CLOCK_TIME_PREPOSITIONS: list[str] = ["à", "vers", "dès"]
# Words written right after a clock time, as typed.
CLOCK_TIME_WORDS_AFTER: list[str] = ["h"]
# Words written after the hour, before its minutes or alone.
CLOCK_HOUR_WORDS: list[str] = ["h", "heures", "heure"]
# Words read as an hour in a clock time only.
CLOCK_HOUR_NUMBERS: dict[str, int] = {"une": 1}
# Names of an hour, read after a clock time word or a preposition only.
CLOCK_NAMED_HOURS: dict[str, int] = {"midi": 12, "minuit": 0}
# Spoken minutes said after the hour -> minutes added (negative: taken away).
CLOCK_MINUTES_AFTER_HOUR: dict[str, int] = {
    "et quart": 15,
    "et demie": 30,
    "et demi": 30,
    "moins le quart": -15,
    "moins quart": -15,
}
# Words that open a range of hours, as typed.
CLOCK_RANGE_STARTS: list[str] = ["de", "entre"]
# Words between the two hours of a range, as typed.
CLOCK_RANGE_ENDS: list[str] = ["à", "a", "et"]

# gladia-5 (convert_clock_times_with_added_cues): a dotted "H.MM" after "à", "vers", "dès"
# is a clock time unless a measure follows ("à 2.50 mètres").
CLOCK_DOTTED_TIME_PREPOSITIONS: list[str] = ["à", "vers", "dès"]
MEASURE_WORDS: list[str] = [
    "mètre",
    "mètres",
    "kilomètre",
    "kilomètres",
    "centimètre",
    "centimètres",
    "kilo",
    "kilos",
    "gramme",
    "grammes",
    "litre",
    "litres",
    "degré",
    "degrés",
    "secondes",
    "minutes",
    "points",
]
