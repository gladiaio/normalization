"""Words that tell a Roman numeral from a letter in Portuguese (gladia-4)."""

# Substantivos seguidos de um numeral ("capítulo V", "século XXI"), com os plurais.
NUMERAL_NOUNS: list[str] = [
    "anexo",
    "artigo",
    "artigos",
    "ato",
    "atos",
    "canto",
    "capítulo",
    "capítulos",
    "cena",
    "episódio",
    "fase",
    "guerra mundial",
    "livro",
    "nível",
    "parte",
    "partes",
    "rodada",
    "salmo",
    "secção",
    "seção",
    "século",
    "séculos",
    "temporada",
    "título",
    "tomo",
    "volume",
]

# Nomes de reis e papas ("João VI", "Pedro I").
REGNAL_NAMES: list[str] = [
    "Afonso",
    "Bento",
    "Carlos",
    "Clemente",
    "Dinis",
    "Duarte",
    "Fernando",
    "Filipe",
    "Francisco",
    "Gregório",
    "Henrique",
    "Isabel",
    "João",
    "João Paulo",
    "Juan Carlos",
    "Leão",
    "Luís",
    "Manuel",
    "Maria",
    "Napoleão",
    "Paulo",
    "Pedro",
    "Pio",
    "Sebastião",
]

# Palavras escritas só com letras de números romanos ("vi" = I saw).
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

# Up to ten, a regnal number is said as an ordinal ("João sexto"), above as a
# cardinal ("Luís catorze").
REGNAL_ORDINAL_MAX = 10

REGNAL_ARTICLES: list[str] | None = None

# Ordinals read after a regnal name only: "segundo" (also the time unit), which the number expansion leaves as a word.
REGNAL_SPELLED_ORDINALS: dict[str, str] | None = {"segundo": "2", "segunda": "2"}
