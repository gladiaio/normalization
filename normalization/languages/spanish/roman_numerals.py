"""Words that tell a Roman numeral from a letter in Spanish (gladia-4)."""

# Sustantivos a los que sigue un numeral ("capítulo V", "siglo XXI"), con sus plurales.
NUMERAL_NOUNS: list[str] = [
    "acto",
    "actos",
    "anexo",
    "artículo",
    "artículos",
    "canto",
    "capítulo",
    "capítulos",
    "episodio",
    "escena",
    "fase",
    "guerra mundial",
    "libro",
    "nivel",
    "parte",
    "partes",
    "ronda",
    "salmo",
    "sección",
    "siglo",
    "siglos",
    "temporada",
    "título",
    "tomo",
    "tomos",
    "volumen",
]

# Nombres de reyes y papas ("Felipe V", "Juan Carlos I").
REGNAL_NAMES: list[str] = [
    "Alejandro",
    "Alfonso",
    "Benedicto",
    "Carlos",
    "Clemente",
    "Enrique",
    "Felipe",
    "Fernando",
    "Francisco",
    "Gregorio",
    "Isabel",
    "Jaime",
    "Juan",
    "Juan Carlos",
    "Juan Pablo",
    "León",
    "Luis",
    "Napoleón",
    "Pablo",
    "Pedro",
    "Pío",
    "Ricardo",
    "Sancho",
]

# Palabras escritas solo con letras de números romanos ("vi" = I saw, "mi" = my).
ROMAN_SHAPED_WORDS: list[str] = [
    "vi",
    "mi",
    "di",
    "mix",
    "cd",
    "cv",
    "dc",
    "xl",
    "mm",
    "cm",
]

# Up to ten, a regnal number is said as an ordinal ("Felipe sexto"), above as a
# cardinal ("Alfonso trece").
REGNAL_ORDINAL_MAX = 10

REGNAL_ARTICLES: list[str] | None = None

# Ordinals read after a regnal name only: "segundo" (also the time unit) and "cuarto" (also a room), which the number
# expansion leaves as words.
REGNAL_SPELLED_ORDINALS: dict[str, str] | None = {
    "segundo": "2",
    "segunda": "2",
    "cuarto": "4",
}
