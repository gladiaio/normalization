"""Multi-word and phrase-level normalization for Dutch (incl. Flemish variants)."""

DUTCH_SENTENCE_REPLACEMENTS: dict[str, str] = {
    "fifty fifty": "5050",
    "fiftyfifty": "5050",
    "checks": "cheques",
    "goeiemiddag": "goedemiddag",
    "kollega": "collega",
}

DUTCH_SENTENCE_REPLACEMENTS_KEEPING_STANDARD_WORDS: dict[str, str] = {
    phrase: replacement
    for phrase, replacement in DUTCH_SENTENCE_REPLACEMENTS.items()
    # "checks" is a standard word (check, to check), not only the bank "cheques".
    if phrase != "checks"
}
"""Read by apply_sentence_level_replacements_keeping_standard_words (gladia-4)."""
