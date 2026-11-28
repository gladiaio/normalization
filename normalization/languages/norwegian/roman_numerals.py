"""Words that tell a Roman numeral from a letter in Norwegian (gladia-4)."""

# Nouns a numeral follows ("kapitel V"), with their plurals.
NUMERAL_NOUNS: list[str] = [
    "akt",
    "artikkel",
    "avsnitt",
    "bind",
    "bok",
    "del",
    "deler",
    "episode",
    "fase",
    "kapittel",
    "kapitler",
    "nivå",
    "runde",
    "scene",
    "sesong",
    "tittel",
    "vedlegg",
    "verdenskrig",
]

# First names of monarchs and popes.
REGNAL_NAMES: list[str] = [
    "Benedikt",
    "Christian",
    "Elizabeth",
    "Erik",
    "Frederik",
    "Haakon",
    "Harald",
    "Henrik",
    "Håkon",
    "Johannes Paul",
    "Karl",
    "Ludvig",
    "Magnus",
    "Olav",
    "Oscar",
    "Oskar",
    "Pius",
    "Sverre",
]

# Words written with Roman numeral letters only ("vi" = we).
ROMAN_SHAPED_WORDS: list[str] = [
    "vi",
    "mix",
    "cd",
    "cv",
    "dc",
    "xl",
    "mm",
    "cm",
]

# Every regnal number is said as an ordinal ("Harald den femte").
REGNAL_ORDINAL_MAX = 3999

# Articles said between a regnal name and its ordinal, dropped there.
REGNAL_ARTICLES: list[str] | None = ["den"]

# Ordinals read after a regnal name only: "andre" (also "other"), which the number expansion leaves as
# a word.
REGNAL_SPELLED_ORDINALS: dict[str, str] | None = {"andre": "2"}
