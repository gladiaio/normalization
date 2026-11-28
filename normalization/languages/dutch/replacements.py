"""Single-token Flemish / colloquial → standard Dutch (canonical for WER)."""

DUTCH_REPLACEMENTS: dict[str, str] = {
    # Flemish dialect → standard Dutch
    "ge": "je",
    "da": "dat",
    "ne": "een",
    "efkes": "even",
    "effe": "even",
    "awel": "wel",
    "den": "de",
    "mijne": "mijn",
    "gij": "jij",
    "zij": "ze",
    "zijne": "zijn",
    # Bare clitics (apostrophe dropped by ASR)
    "t": "het",
    "s": "is",
    "r": "er",
    "k": "ik",
    # Formal / informal pronoun conflation (Flemish customer service)
    # ref uses formal u/uw; models transcribe je — normalise to je
    "u": "je",
    "uw": "je",
    # Spelling variants → canonical
    "okee": "oke",  # oke is already in filler_words; okee must map to it
    "euro": "euros",  # collapse singular/plural
}

# Keys that are also a letter or a standard Dutch word. A token read without its context
# cannot tell the clitic 'k from the letter K, the polite "u" from "je", "zij" (she,
# side) from "ze", "den" (pine, Den Haag) from "de", "de mijne" from "de mijn". The
# clitics written with their apostrophe are expanded by expand_contractions_and_short_forms.
_LETTERS_AND_STANDARD_WORDS = frozenset(
    {"t", "s", "r", "k", "u", "uw", "zij", "den", "mijne", "zijne"}
)

DUTCH_REPLACEMENTS_KEEPING_STANDARD_WORDS: dict[str, str] = {
    **{
        word: replacement
        for word, replacement in DUTCH_REPLACEMENTS.items()
        if word not in _LETTERS_AND_STANDARD_WORDS
    },
    # "pond" is the weight as well as the currency: "5 pond" stays "5 pond", and the
    # currency, written "ponden" by the number expansion ("£5"), is folded onto it.
    "ponden": "pond",
}
"""Read by apply_word_replacements_keeping_standard_words (gladia-4).
DUTCH_REPLACEMENTS, which apply_word_replacements reads, stays as it is."""
