FRENCH_SENTENCE_REPLACEMENTS: dict[str, str] = {
    "super predateur": "superprédateur",
    "ping pong": "pingpong",
    "hand ball": "handball",
    "water polo": "waterpolo",
    "basket ball": "basketball",
    "volley ball": "volleyball",
    "wi fi": "wifi",
    "cd rom": "cdrom",
    "t shirt": "tshirt",
    "pour 100": "pourcent",
    "pour cent": "pourcent",
    # ASR / WER canonicalizations
    "my people doc": "mypeopledoc",
    "releve d heure": "releve d heures",
    # Surface area: converge spoken form and symbol (not bare ``metres``).
    # apply_sentence_level_replacements runs before remove_diacritics, so both
    # accented and ASCII forms must be listed (IGNORECASE covers casing only).
    "mètres carrés": "m2",
    "mètre carré": "m2",
    "mètres carré": "m2",
    "metres carres": "m2",
    "metre carre": "m2",
    "metres carre": "m2",
}

# "pour 100" and "pour cent" are percent only after a number ("20 pour cent"); elsewhere
# they are "for a hundred" ("de la place pour 100 personnes"). gladia-4 reads them in
# context, in FrenchOperators.expand_contractions_and_short_forms.
FRENCH_SENTENCE_REPLACEMENTS_KEEPING_STANDARD_WORDS: dict[str, str] = {
    phrase: replacement
    for phrase, replacement in FRENCH_SENTENCE_REPLACEMENTS.items()
    if phrase not in ("pour 100", "pour cent")
}
"""Read by apply_sentence_level_replacements_keeping_standard_words (gladia-4).
FRENCH_SENTENCE_REPLACEMENTS, which apply_sentence_level_replacements reads, stays as it
is."""
