"""Abbreviations gladia-4 reads from the words around them, before casefolding.

gladia-3's word table expands them on every token ("st" -> "saint", "gen" ->
"general"), so "Main St." becomes "main saint", "Gen Z" "general z" and ".gov"
"governor". gladia-4 leaves them out of its word table (see
ENGLISH_WORDS_FOLDED_BY_GLADIA_3) and expands them here, from the capitals around them.
"""

# A title expanded only before a capitalised name ("Gen. Patton", "Rep. Smith").
TITLES_BEFORE_NAMES: dict[str, str] = {
    "col": "colonel",
    "gen": "general",
    "gov": "governor",
    "hon": "honorable",
    "pres": "president",
    "rep": "representative",
    "st": "saint",
}

# "St", written with its capital, after a capitalised name or a number, and not before
# a capitalised name
# ("Main St.", "10 Downing St", "42nd St"): a street.
STREET_ABBREVIATION: str = "St"
STREET_WORD: str = "street"

# "No." before a number ("No. 1 in the charts").
NUMBER_ABBREVIATION: str = "no"
NUMBER_WORD: str = "number"
