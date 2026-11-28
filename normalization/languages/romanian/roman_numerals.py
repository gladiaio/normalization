"""Words that tell a Roman numeral from a letter in Romanian (gladia-4)."""

# Substantive urmate de un numeral ("capitolul V", "secolul XXI"), cu pluralele lor.
NUMERAL_NOUNS: list[str] = [
    "actul",
    "anexa",
    "articolul",
    "capitolul",
    "capitolele",
    "cartea",
    "episodul",
    "etapa",
    "faza",
    "nivelul",
    "partea",
    "războiul mondial",
    "runda",
    "scena",
    "secolul",
    "secolele",
    "sezonul",
    "titlul",
    "volumul",
]

# Prenume de suverani și papi ("Carol I", "Mihai I", "Ioan Paul al II-lea").
REGNAL_NAMES: list[str] = [
    "Alexandru",
    "Benedict",
    "Carol",
    "Constantin",
    "Ferdinand",
    "Ioan",
    "Ioan Paul",
    "Ludovic",
    "Mihai",
    "Napoleon",
    "Petru",
    "Pius",
    "Ștefan",
]

# Cuvinte scrise doar cu litere de cifre romane ("vi" = vouă, "mi" = mie, "îl").
ROMAN_SHAPED_WORDS: list[str] = [
    "vi",
    "mi",
    "li",
    "il",
    "mix",
    "cd",
    "cv",
    "dc",
    "xl",
    "mm",
    "cm",
]
