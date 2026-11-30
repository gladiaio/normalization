"""Clock time data read by convert_clock_times (gladia-4)."""

# Words written right before a clock time and nothing else, as typed.
CLOCK_TIME_WORDS_BEFORE: list[str] = ["alle", "dalle", "ore"]
# Prepositions often written before a clock time, as typed.
CLOCK_TIME_PREPOSITIONS: list[str] = ["le", "a"]
# Words after which a bare hour is a whole hour, as typed.
CLOCK_FULL_HOUR_CUES: list[str] = ["alle", "all'", "dalle"]
# Words read as an hour in a clock time only.
CLOCK_HOUR_NUMBERS: dict[str, int] = {"una": 1}
# Names of an hour, read after a clock time word or a preposition only.
CLOCK_NAMED_HOURS: dict[str, int] = {"mezzogiorno": 12, "mezzanotte": 0}
# Spoken minutes said after the hour -> minutes added (negative: taken away).
CLOCK_MINUTES_AFTER_HOUR: dict[str, int] = {
    "e mezza": 30,
    "e mezzo": 30,
    "e un quarto": 15,
    "meno un quarto": -15,
    "e tre quarti": 45,
}
# Words that open a range of hours, as typed.
CLOCK_RANGE_STARTS: list[str] = ["dalle", "dall'", "tra le", "fra le"]
# Words between the two hours of a range, as typed.
CLOCK_RANGE_ENDS: list[str] = ["alle", "all'", "e le"]

# gladia-5 (convert_clock_times_with_added_cues): "verso le 8" is a whole hour.
CLOCK_FULL_HOUR_CUES_ADDED: list[str] = ["verso le", "verso l'"]
