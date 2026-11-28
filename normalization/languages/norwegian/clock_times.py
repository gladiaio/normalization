"""Clock time data read by convert_clock_times (gladia-4)."""

# Words written right before a clock time and nothing else, as typed.
CLOCK_TIME_WORDS_BEFORE: list[str] = ["klokka", "klokken", "kl.", "kl"]
# Words after which a bare hour is a whole hour, as typed.
CLOCK_FULL_HOUR_CUES: list[str] = ["klokka", "klokken", "kl.", "kl"]
# Spoken minutes said before the hour -> minutes added (negative: taken away).
CLOCK_MINUTES_BEFORE_HOUR: dict[str, int] = {
    "halv": -30,
    "kvart over": 15,
    "kvart på": -15,
}
