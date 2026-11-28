"""Clock time data read by convert_clock_times (gladia-4)."""

# Words written right before a clock time, as typed.
CLOCK_TIME_WORDS_BEFORE: list[str] = ["klokka", "klokken", "kl.", "kl"]
# Spoken minutes said before the hour -> minutes added (negative: taken away).
CLOCK_MINUTES_BEFORE_HOUR: dict[str, int] = {
    "halv": -30,
    "kvart over": 15,
    "kvart på": -15,
}
