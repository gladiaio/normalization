"""Words that tell a Roman numeral from a letter in Danish (gladia-4)."""

# Nouns a numeral follows ("kapitel V"), with their plurals.
NUMERAL_NOUNS: list[str] = [
    "afsnit",
    "akt",
    "akter",
    "artikel",
    "bilag",
    "bind",
    "bog",
    "bøger",
    "del",
    "dele",
    "episode",
    "fase",
    "kapitel",
    "kapitler",
    "niveau",
    "paragraf",
    "runde",
    "scene",
    "sæson",
    "titel",
    "verdenskrig",
]

# First names of monarchs and popes.
REGNAL_NAMES: list[str] = [
    "Benedikt",
    "Christian",
    "Elizabeth",
    "Erik",
    "Frederik",
    "Gustav",
    "Haakon",
    "Hans",
    "Harald",
    "Henrik",
    "Johannes Paul",
    "Karl",
    "Knud",
    "Ludvig",
    "Margrethe",
    "Olav",
    "Pius",
    "Valdemar",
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

# Every regnal number is said as an ordinal ("Christian den Tiende").
REGNAL_ORDINAL_MAX = 3999

# Articles said between a regnal name and its ordinal, dropped there.
REGNAL_ARTICLES: list[str] | None = ["den"]

# Ordinals read after a regnal name only: "anden" (also "other"), which the number expansion leaves as
# a word.
REGNAL_SPELLED_ORDINALS: dict[str, str] | None = {"anden": "2", "andet": "2"}
