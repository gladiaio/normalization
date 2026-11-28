"""Words that tell a Roman numeral from a letter in Dutch (gladia-4)."""

# Zelfstandige naamwoorden waarop een getal volgt ("hoofdstuk V", "deel II").
NUMERAL_NOUNS: list[str] = [
    "aflevering",
    "akte",
    "artikel",
    "bedrijf",
    "bijlage",
    "boek",
    "deel",
    "delen",
    "fase",
    "hoofdstuk",
    "hoofdstukken",
    "niveau",
    "psalm",
    "ronde",
    "scène",
    "seizoen",
    "sectie",
    "titel",
    "wereldoorlog",
]

# Voornamen van vorsten en pausen ("Willem III", "Johannes Paulus II").
REGNAL_NAMES: list[str] = [
    "Alexander",
    "Benedictus",
    "Elizabeth",
    "Filips",
    "Frederik",
    "Gregorius",
    "Hendrik",
    "Johannes",
    "Johannes Paulus",
    "Juan Carlos",
    "Karel",
    "Leo",
    "Leopold",
    "Lodewijk",
    "Napoleon",
    "Paulus",
    "Pius",
    "Willem",
]

# Woorden die alleen uit letters van Romeinse cijfers bestaan.
ROMAN_SHAPED_WORDS: list[str] = ["mix", "cd", "cv", "dc", "xl", "mm", "cm"]

# Every regnal number is said as an ordinal ("Willem de Derde").
REGNAL_ORDINAL_MAX = 3999

# Articles said between a regnal name and its ordinal, dropped there.
REGNAL_ARTICLES: list[str] | None = ["de"]

REGNAL_SPELLED_ORDINALS: dict[str, str] | None = None
