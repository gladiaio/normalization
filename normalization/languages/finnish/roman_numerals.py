"""Words that tell a Roman numeral from a letter in Finnish (gladia-4)."""

# Nouns a numeral follows ("luku V").
NUMERAL_NOUNS: list[str] = [
    "artikla",
    "jakso",
    "kausi",
    "kierros",
    "kirja",
    "kohtaus",
    "liite",
    "luku",
    "maailmansota",
    "näytös",
    "nide",
    "osa",
    "pykälä",
    "taso",
    "vaihe",
]

# First names of monarchs and popes.
REGNAL_NAMES: list[str] = [
    "Aleksanteri",
    "Benedictus",
    "Eerik",
    "Elisabet",
    "Fredrik",
    "Henrik",
    "Johannes Paavali",
    "Juhana",
    "Kaarle",
    "Kristiina",
    "Kustaa",
    "Ludvig",
    "Nikolai",
    "Pietari",
    "Pius",
]

# Words and acronyms written with Roman numeral letters only.
ROMAN_SHAPED_WORDS: list[str] = [
    "mix",
    "cd",
    "cv",
    "dc",
    "xl",
    "mm",
    "cm",
]

# A regnal number is said as an ordinal ("Kaarle kahdestoista"), but Finnish has no
# digit ordinal form in gladia-4: the numeral and the spoken ordinal are both
# written as the number.
REGNAL_ORDINAL_MAX: int | None = None

REGNAL_ARTICLES: list[str] | None = None

# Ordinals read after a regnal name, which the number expansion leaves as words.
REGNAL_SPELLED_ORDINALS: dict[str, str] | None = {
    "ensimmäinen": "1",
    "toinen": "2",
    "kolmas": "3",
    "neljäs": "4",
    "viides": "5",
    "kuudes": "6",
    "seitsemäs": "7",
    "kahdeksas": "8",
    "yhdeksäs": "9",
    "kymmenes": "10",
    "yhdestoista": "11",
    "kahdestoista": "12",
    "kolmastoista": "13",
    "neljästoista": "14",
    "viidestoista": "15",
    "kuudestoista": "16",
    "seitsemästoista": "17",
    "kahdeksastoista": "18",
    "yhdeksästoista": "19",
    "kahdeskymmenes": "20",
}
