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
    "dr": "doktor",
    "ca": "cirka",
    "nr": "nummer",
    "kl": "klockan",
    "km": "kilometer",
}

# Keys that are also a standard Swedish word: "dom" (verdict, judgment) and the singular
# "krona" (also a crown). The pronoun "dom" is read as "de" from its context by
# expand_contractions_and_short_forms; the singular currency stays singular.
# The abbreviation expansions below are read by gladia-3 only: later presets keep
# "5km" as "5 km" and leave "kl" / "dr" as written.
_STANDARD_WORDS = frozenset({"dom", "krona"})
_GLADIA_3_ABBREVIATIONS = frozenset({"dr", "ca", "nr", "kl", "km"})

SWEDISH_REPLACEMENTS_KEEPING_STANDARD_WORDS: dict[str, str] = {
    word: replacement
    for word, replacement in SWEDISH_REPLACEMENTS.items()
    if word not in _STANDARD_WORDS and word not in _GLADIA_3_ABBREVIATIONS
}
"""Read by apply_word_replacements_keeping_standard_words (gladia-4).
SWEDISH_REPLACEMENTS, which apply_word_replacements reads, stays as it is."""
