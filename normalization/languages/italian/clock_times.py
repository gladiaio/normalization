"""Clock time data read by convert_clock_times (gladia-4)."""

# Words written right before a clock time, as typed.
CLOCK_TIME_WORDS_BEFORE: list[str] = ["alle", "dalle", "le", "ore"]
# Spoken minutes said after the hour -> minutes added (negative: taken away).
CLOCK_MINUTES_AFTER_HOUR: dict[str, int] = {
    "e mezza": 30,
    "e mezzo": 30,
    "e un quarto": 15,
    "meno un quarto": -15,
    "e tre quarti": 45,
}
