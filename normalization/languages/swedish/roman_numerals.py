"""Words that tell a Roman numeral from a letter in Swedish (gladia-4)."""

# Nouns a numeral follows ("kapitel V"), with their plurals.
NUMERAL_NOUNS: list[str] = [
    "akt",
    "akten",
    "artikel",
    "avsnitt",
    "band",
    "bilaga",
    "bok",
    "del",
    "delen",
    "episod",
    "fas",
    "kapitel",
    "kapitlet",
    "nivå",
    "omgång",
    "scen",
    "säsong",
    "titel",
    "världskriget",
]

# First names of monarchs and popes.
REGNAL_NAMES: list[str] = [
    "Adolf Fredrik",
    "Benedictus",
    "Christian",
    "Elizabeth",
    "Erik",
    "Fredrik",
    "Gustaf",
    "Gustav",
    "Haakon",
    "Harald",
    "Henrik",
    "Johan",
    "Johannes Paulus",
    "Karl",
    "Kristian",
    "Kristina",
    "Ludvig",
    "Olav",
    "Oscar",
    "Oskar",
    "Pius",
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

# Every regnal number is said as an ordinal ("Karl den tolfte").
REGNAL_ORDINAL_MAX = 3999

# Articles said between a regnal name and its ordinal, dropped there.
REGNAL_ARTICLES: list[str] | None = ["den"]

# Ordinals read after a regnal name only: "andra" and "andre" (also "other"), which the number expansion leaves as
# a word.
REGNAL_SPELLED_ORDINALS: dict[str, str] | None = {"andra": "2", "andre": "2"}
