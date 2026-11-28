"""Spanish ordinal data: digit marks (1º, 1ª, 1.º, 1.er) and spelled ordinals.

Every ordinal is written as its number plus "º", masculine and feminine alike: the
spelled form, "1º", "1.º" and "1ª" all become "1º". "1er", "1.er" and "3er" (primer,
tercer) become "1º" and "3º". "segundo" (also the time unit, "un segundo")
and "cuarto" (also a room and a quarter, "un cuarto de hora") are left out, except
after a tens ordinal ("vigésimo segundo"), where they can only be ordinals.

The tens ordinals and their compounds are read as one ordinal: "vigésimo primero",
"vigésima primera", "vigesimoprimero" and "21.º" all become "21º". Each ordinal is
matched with or without its accent ("vigesimo", "decimo").
"""

ORDINAL_SUFFIXES: list[str] = [
    "º",
    "ª",
    ".º",
    ".ª",
    ".er",
    "er",
]

CANONICAL_SUFFIX = "º"

# Each stem takes the four endings o, a, os, as ("quinto", "quinta", "quintos", "quintas").
_STEMS: dict[str, int] = {
    "primer": 1,
    "tercer": 3,
    "quint": 5,
    "sext": 6,
    "séptim": 7,
    "sétim": 7,
    "octav": 8,
    "noven": 9,
    "décim": 10,
}

_ENDINGS = ("o", "a", "os", "as")

# The ordinals that stand before a units ordinal ("vigésimo primero" = 21st), and
# "décimo" (10th, "décimo tercero" = 13th). Each takes the four endings.
_TENS_STEMS: dict[str, int] = {
    "décim": 10,
    "vigésim": 20,
    "trigésim": 30,
    "cuadragésim": 40,
    "quincuagésim": 50,
    "sexagésim": 60,
    "septuagésim": 70,
    "octogésim": 80,
    "nonagésim": 90,
}

# Stems read alone only, never before a units ordinal.
_OTHER_STEMS: dict[str, int] = {
    "undécim": 11,
    "duodécim": 12,
    "centésim": 100,
}

# The units ordinals after a tens ordinal, with the endings they take there.
_UNIT_STEMS: dict[str, int] = {
    **{stem: value for stem, value in _STEMS.items() if value < 10},
    "segund": 2,
    "cuart": 4,
}


def _unaccented(word: str) -> str:
    return word.replace("á", "a").replace("é", "e").replace("í", "i").replace("ó", "o")


def _with_unaccented(ordinals: dict[str, str]) -> dict[str, str]:
    return {**ordinals, **{_unaccented(word): n for word, n in ordinals.items()}}


def _compounds() -> dict[str, str]:
    """ "vigésimo primero", "vigésima primera", "vigesimoprimero", "vigésimo primer" ..."""
    compounds: dict[str, str] = {}
    for tens_stem, tens in _TENS_STEMS.items():
        for unit_stem, unit in _UNIT_STEMS.items():
            number = str(tens + unit)
            for ending in _ENDINGS:
                unit_word = unit_stem + ending
                compounds[f"{tens_stem}{ending} {unit_word}"] = number
                # Written as one word, the first part ends in "o" whatever the gender.
                compounds[f"{_unaccented(tens_stem)}o{unit_word}"] = number
            if unit_stem in ("primer", "tercer"):
                # Apocopated before a masculine noun: "vigésimo primer piso".
                compounds[f"{tens_stem}o {unit_stem}"] = number
                compounds[f"{_unaccented(tens_stem)}o{unit_stem}"] = number
    return compounds


SPELLED_ORDINALS: dict[str, str] = _with_unaccented(
    {
        **{
            stem + ending: str(value)
            for stem, value in {**_STEMS, **_TENS_STEMS, **_OTHER_STEMS}.items()
            for ending in _ENDINGS
        },
        "primer": "1",
        "tercer": "3",
        "segunda": "2",
        "segundas": "2",
        "cuarta": "4",
        "cuartas": "4",
        **_compounds(),
    }
)
