"""Colloquial / spelling variants → standard Bokmål (canonical for WER)."""

NORWEGIAN_REPLACEMENTS: dict[str, str] = {
    "dom": "de",
    "ke": "ikke",
    "kor": "hvor",
    "ska": "skal",
    "euro": "euros",
    "krone": "kroner",
    "ok": "okei",
    "kreditkort": "kredittkort",
    "kreditkortet": "kredittkortet",
    "derre": "der",
}

# Keys that are also a standard Bokmål word: "dom" (verdict, judgment), "kor" (choir)
# and the singular "krone" (also a crown). The pronoun "dom" is read as "de" from its
# context by expand_contractions_and_short_forms; "kor" and "krone" stay as they are.
_STANDARD_WORDS = frozenset({"dom", "kor", "krone"})

NORWEGIAN_REPLACEMENTS_KEEPING_STANDARD_WORDS: dict[str, str] = {
    word: replacement
    for word, replacement in NORWEGIAN_REPLACEMENTS.items()
    if word not in _STANDARD_WORDS
}
"""Read by apply_word_replacements_keeping_standard_words (gladia-4).
NORWEGIAN_REPLACEMENTS, which apply_word_replacements reads, stays as it is."""
