FRENCH_REPLACEMENTS = {
    # contractions in titles/prefixes
    "mme": "madame",
    "mlle": "mademoiselle",
    "mr": "monsieur",
    "st": "saint",
    "dr": "docteur",
    "prof": "professeur",
    "pr": "professeur",
    # sports
    "volley-ball": "volleyball",
    "basket-ball": "basketball",
    "water-polo": "waterpolo",
    "ping-pong": "pingpong",
    "hand-ball": "handball",
    # Tech / quotidien
    "wi-fi": "wifi",
    "cd-rom": "cdrom",
    "t-shirt": "tshirt",
    "chat-bot": "chatbot",
    "blogue": "blog",
    "e-mail": "email",
    "week-end": "weekend",
    "week-ends": "weekends",
    "porte-monnaie": "portemonnaie",
    "porte-feuille": "portefeuille",
    "extra-terrestre": "extraterrestre",
    # ASR / WER canonicalizations
    "kraker": "craker",
    "paie": "paye",
    "kw": "kilowatts",
    "alpiq": "alpic",
    "traitee": "traite",
    "kilowattheures": "kilowattheure",
    "monsieur": "m",
    "ouais": "oui",
}

# Keys left out of the gladia-4 table: "monsieur" -> "m" (the noun "un monsieur", and the
# opposite direction of "mr" -> "monsieur"), "traitee" -> "traite" and "kilowattheures"
# -> "kilowattheure" (they erase an agreement). An abbreviated title is expanded to its
# full word ("mr", "mme", "mlle", "dr"), and the full word is left as it is.
_LEFT_OUT = frozenset({"monsieur", "traitee", "kilowattheures"})

FRENCH_REPLACEMENTS_KEEPING_STANDARD_WORDS: dict[str, str] = {
    word: replacement
    for word, replacement in FRENCH_REPLACEMENTS.items()
    if word not in _LEFT_OUT
}
"""Read by apply_word_replacements_keeping_standard_words (gladia-4).
FRENCH_REPLACEMENTS, which apply_word_replacements reads, stays as it is."""
