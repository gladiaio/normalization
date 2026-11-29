"""Clock time data read by convert_clock_times (gladia-4)."""

_AND = ("și", "si")
_WITHOUT = ("fără", "fara")
_HALF = ("jumătate", "jumatate", "jumate")

# Words written right before a clock time and nothing else, as typed: "ora" (the
# hour), with the preposition or verb said before it ("la ora opt", "e ora opt"). "la"
# is listed too: Romanian writes a dotted time and an hour of 13-23 after it ("la
# 8.30", "la paisprezece treizeci") and its decimals with a comma; the amounts "la"
# also comes before are told by RomanianOperators.clock_time_is_quantity. As it is
# also in CLOCK_TIME_PREPOSITIONS, minutes of 1-9 are not read after it ("la trei
# și patru" stays a count, "la ora opt și trei" is 8:03).
CLOCK_TIME_WORDS_BEFORE: list[str] = [
    "la ora", "la orele", "e ora", "este ora", "după ora", "dupa ora", "ora", "orele",
    "la",
]  # fmt: skip
# Prepositions and verbs often written before a clock time, as typed.
CLOCK_TIME_PREPOSITIONS: list[str] = ["la", "după", "dupa", "e", "este"]
# Words after which a bare hour is a whole hour, as typed: "ora" ("la ora opt"). Not
# "la", which comes before counts, scores and house numbers as often ("am ajuns la 3",
# "locuiesc la 8"): "la opt" stays a number, as fr "à huit" does.
CLOCK_FULL_HOUR_CUES: list[str] = [w for w in CLOCK_TIME_WORDS_BEFORE if w != "la"]
# Words said between the hour and its minutes, as typed ("la opt și treizeci").
CLOCK_MINUTES_JOINERS: list[str] = list(_AND)
# Words read as an hour in a clock time only ("la ora una").
CLOCK_HOUR_NUMBERS: dict[str, int] = {"una": 1}
# Spoken minutes said after the hour -> minutes added (negative: taken away).
CLOCK_MINUTES_AFTER_HOUR: dict[str, int] = {
    **{half: 30 for half in _HALF},
    **{f"{a} {half}": 30 for a in _AND for half in _HALF},
    **{f"{a} un sfert": 15 for a in _AND},
    **{f"{a}-un sfert": 15 for a in _AND},
    **{f"{a} sfert": 15 for a in _AND},
    # Five past, said with "și" ("la opt și cinci"), which a lone "cinci" is not.
    **{f"{a} {five}": 5 for a in _AND for five in ("cinci", "5")},
    **{f"{w} un sfert": -15 for w in _WITHOUT},
    **{f"{w} sfert": -15 for w in _WITHOUT},
    **{f"{w} cinci": -5 for w in _WITHOUT},
    **{f"{w} zece": -10 for w in _WITHOUT},
    **{f"{w} douăzeci": -20 for w in _WITHOUT},
    **{f"{w} douăzeci {a} cinci": -25 for w in _WITHOUT for a in _AND},
}
# Words that open a range of hours, as typed.
CLOCK_RANGE_STARTS: list[str] = [
    "de la ora", "de la orele", "de la", "între orele", "intre orele", "între", "intre",
]  # fmt: skip
# Words between the two hours of a range, as typed.
CLOCK_RANGE_ENDS: list[str] = [
    "până la ora", "pana la ora", "până la", "pana la", "la ora", "la", *_AND,
]  # fmt: skip
