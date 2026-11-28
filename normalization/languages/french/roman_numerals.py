"""Words that tell a Roman numeral from a letter in French (gladia-4)."""

# Noms qu'un numéral suit ("chapitre V", "acte III"), avec leurs pluriels.
NUMERAL_NOUNS: list[str] = [
    "acte",
    "actes",
    "annexe",
    "annexes",
    "article",
    "articles",
    "chant",
    "chapitre",
    "chapitres",
    "épisode",
    "épisodes",
    "guerre mondiale",
    "livre",
    "livres",
    "manche",
    "niveau",
    "niveaux",
    "partie",
    "parties",
    "phase",
    "phases",
    "psaume",
    "saison",
    "saisons",
    "scène",
    "scènes",
    "section",
    "sections",
    "titre",
    "titres",
    "tome",
    "tomes",
    "volume",
    "volumes",
]

# Prénoms de souverains et de papes ("Henri V", "Jean-Paul II", "François Ier").
REGNAL_NAMES: list[str] = [
    "Alexandre",
    "Alphonse",
    "Benoît",
    "Charles",
    "Christian",
    "Clément",
    "Édouard",
    "Elisabeth",
    "Élisabeth",
    "Ferdinand",
    "François",
    "Frédéric",
    "George",
    "Georges",
    "Grégoire",
    "Guillaume",
    "Gustave",
    "Henri",
    "Innocent",
    "Jacques",
    "Jean",
    "Jean-Paul",
    "Juan Carlos",
    "Léon",
    "Louis",
    "Napoléon",
    "Paul",
    "Philippe",
    "Pie",
    "Pierre",
    "Ramsès",
    "Richard",
    "Urbain",
]

# Mots écrits avec les seules lettres des chiffres romains.
ROMAN_SHAPED_WORDS: list[str] = ["mix", "dix", "cd", "cv", "dc", "xl", "mm", "cm", "mi"]

# Only the first is said as an ordinal ("François premier", "Louis quatorze").
REGNAL_ORDINAL_MAX = 1

REGNAL_ARTICLES: list[str] | None = None

REGNAL_SPELLED_ORDINALS: dict[str, str] | None = None
