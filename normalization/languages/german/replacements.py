GERMAN_REPLACEMENTS: dict[str, str] = {
    # Colloquial / ASR variants (VoxPopuli DE)
    "einmal": "mal",
    "eines": "eins",
    "konnt": "konnen",
    "kottonou": "cotonou",
    "u.": "unter",
    "chr.": "christus",
    "rissströmungen": "riss-strömungen",
    "kilometer": "km",
    "xdrtb": "xdr-tb",
    "dualradio": "dual-radio",
    "st.": "sankt",
    "maubewegung": "mau-bewegung",
}

# Keys left out of the gladia-4 table. "eines" (the genitive article, "das Haus eines
# Freundes"), "einmal" ("auf einmal", "es war einmal") and "konnt" are standard words
# that the table rewrote into other words. "u.", "chr." and "st." can never match: the
# word stage sees a token after remove_symbols has dropped its dot.
_LEFT_OUT = frozenset({"eines", "einmal", "konnt", "u.", "chr.", "st."})

GERMAN_REPLACEMENTS_KEEPING_STANDARD_WORDS: dict[str, str] = {
    word: replacement
    for word, replacement in GERMAN_REPLACEMENTS.items()
    if word not in _LEFT_OUT
}
"""Read by apply_word_replacements_keeping_standard_words (gladia-4).
GERMAN_REPLACEMENTS, which apply_word_replacements reads, stays as it is."""
