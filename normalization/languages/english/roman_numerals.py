"""Words that tell a Roman numeral from a letter in English (gladia-4)."""

# Nouns a numeral follows ("chapter V", "World War II"), with their plurals.
NUMERAL_NOUNS: list[str] = [
    "act",
    "acts",
    "annex",
    "annexes",
    "appendix",
    "article",
    "articles",
    "book",
    "books",
    "canto",
    "chapter",
    "chapters",
    "episode",
    "episodes",
    "level",
    "levels",
    "part",
    "parts",
    "phase",
    "phases",
    "psalm",
    "round",
    "rounds",
    "scene",
    "scenes",
    "season",
    "seasons",
    "section",
    "sections",
    "super bowl",
    "title",
    "titles",
    "tome",
    "volume",
    "volumes",
    "world war",
]

# First names of monarchs and popes ("Henry V", "John Paul II").
REGNAL_NAMES: list[str] = [
    "Alexander",
    "Alfonso",
    "Benedict",
    "Charles",
    "Christian",
    "Clement",
    "Constantine",
    "Edward",
    "Elizabeth",
    "Ferdinand",
    "Francis",
    "Frederick",
    "George",
    "Gregory",
    "Gustav",
    "Haakon",
    "Harald",
    "Henry",
    "Innocent",
    "James",
    "John",
    "John Paul",
    "Juan Carlos",
    "Leo",
    "Louis",
    "Mary",
    "Napoleon",
    "Olav",
    "Paul",
    "Peter",
    "Philip",
    "Pius",
    "Ramesses",
    "Richard",
    "Urban",
    "William",
]

# Words and acronyms written with Roman numeral letters only ("MIX", "CD", "CV").
ROMAN_SHAPED_WORDS: list[str] = ["mix", "cd", "cv", "dc", "xl", "mm", "cm"]

# Every regnal number is said as an ordinal ("Henry the Fifth", "Louis the Fourteenth").
REGNAL_ORDINAL_MAX = 3999

# Articles said between a regnal name and its ordinal, dropped there.
REGNAL_ARTICLES: list[str] | None = ["the"]

REGNAL_SPELLED_ORDINALS: dict[str, str] | None = None
