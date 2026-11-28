"""Words that tell a Roman numeral from a letter in Italian (gladia-4)."""

# Sostantivi seguiti da un numerale ("capitolo V", "atto III"), con i loro plurali.
NUMERAL_NOUNS: list[str] = [
    "allegato",
    "articolo",
    "articoli",
    "atto",
    "atti",
    "canto",
    "capitolo",
    "capitoli",
    "episodio",
    "fase",
    "guerra mondiale",
    "libro",
    "libri",
    "livello",
    "parte",
    "parti",
    "salmo",
    "scena",
    "secolo",
    "secoli",
    "sezione",
    "stagione",
    "titolo",
    "tomo",
    "turno",
    "volume",
    "volumi",
]

# Nomi di sovrani e papi ("Carlo V", "Giovanni Paolo II").
REGNAL_NAMES: list[str] = [
    "Alessandro",
    "Benedetto",
    "Carlo",
    "Clemente",
    "Elisabetta",
    "Enrico",
    "Federico",
    "Ferdinando",
    "Filippo",
    "Francesco",
    "Giacomo",
    "Giorgio",
    "Giovanni",
    "Giovanni Paolo",
    "Gregorio",
    "Innocenzo",
    "Leone",
    "Luigi",
    "Napoleone",
    "Paolo",
    "Pietro",
    "Pio",
    "Riccardo",
    "Umberto",
    "Vittorio Emanuele",
]

# Parole scritte con le sole lettere dei numeri romani ("vi" = you, "di" = of).
ROMAN_SHAPED_WORDS: list[str] = [
    "vi",
    "mi",
    "di",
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

# Up to ten, a regnal number is said as an ordinal ("Vittorio Emanuele terzo"),
# above as a cardinal ("Luigi quattordici").
REGNAL_ORDINAL_MAX = 10

REGNAL_ARTICLES: list[str] | None = None

# Ordinals read after a regnal name only: "prima" (also "before") and "secondo" (also the time unit), which the number
# expansion leaves as words.
REGNAL_SPELLED_ORDINALS: dict[str, str] | None = {
    "prima": "1",
    "secondo": "2",
    "seconda": "2",
}
