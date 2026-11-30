"""Clock time data read by convert_clock_times (gladia-4)."""

# Prepositions often written before a clock time, as typed.
CLOCK_TIME_PREPOSITIONS: list[str] = ["um", "gegen", "ab", "bis"]
# Words written right after a clock time, as typed.
CLOCK_TIME_WORDS_AFTER: list[str] = ["Uhr"]
# Words written after the hour, before its minutes or alone.
CLOCK_HOUR_WORDS: list[str] = ["Uhr"]
# Names of an hour, read after a clock time word or a preposition only.
CLOCK_NAMED_HOURS: dict[str, int] = {"Mitternacht": 0}
# Spoken minutes said before the hour -> minutes added (negative: taken away).
CLOCK_MINUTES_BEFORE_HOUR: dict[str, int] = {
    "halb": -30,
    "viertel nach": 15,
    "viertel vor": -15,
    "dreiviertel": -15,
}
# Words that open a range of hours, as typed.
CLOCK_RANGE_STARTS: list[str] = ["von", "zwischen"]
# Words between the two hours of a range, as typed.
CLOCK_RANGE_ENDS: list[str] = ["bis", "und"]

# gladia-5 (convert_clock_times_with_added_cues): a dotted "H.MM" after "um", "gegen" is a
# clock time unless a measure follows ("um 2.50 Meter").
CLOCK_DOTTED_TIME_PREPOSITIONS: list[str] = ["um", "gegen"]
MEASURE_WORDS: list[str] = [
    "Meter",
    "Kilometer",
    "Zentimeter",
    "Millimeter",
    "Kilo",
    "Kilogramm",
    "Gramm",
    "Liter",
    "Prozent",
    "Prozentpunkte",
    "Grad",
    "Sekunden",
    "Minuten",
    "Punkte",
]
