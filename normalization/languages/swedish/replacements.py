"""Single-token colloquial / spelling variants → standard Swedish (canonical for WER)."""

SWEDISH_REPLACEMENTS: dict[str, str] = {
    "mej": "mig",
    "dej": "dig",
    "dom": "de",
    "nåt": "något",
    "nånting": "någonting",
    "sån": "sådan",
    "sånt": "sådant",
    "såna": "sådana",
    "euro": "euros",
    "krona": "kronor",
}

# Keys that are also a standard Swedish word: "dom" (verdict, judgment) and the singular
# "krona" (also a crown). The pronoun "dom" is read as "de" from its context by
# expand_contractions_and_short_forms; the singular currency stays singular.
_STANDARD_WORDS = frozenset({"dom", "krona"})

SWEDISH_REPLACEMENTS_KEEPING_STANDARD_WORDS: dict[str, str] = {
    word: replacement
    for word, replacement in SWEDISH_REPLACEMENTS.items()
    if word not in _STANDARD_WORDS
}
"""Read by apply_word_replacements_keeping_standard_words (gladia-4).
SWEDISH_REPLACEMENTS, which apply_word_replacements reads, stays as it is."""
