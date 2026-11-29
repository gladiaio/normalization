"""Single-token Portuguese colloquial / ASR variants → canonical form for WER."""

PORTUGUESE_REPLACEMENTS: dict[str, str] = {
    # Oral preposition / contraction variants
    "pra": "para",
    # Email spelling
    "emails": "email",
    # PT-PT / PT-BR orthography (canonical: PT-PT)
    "controles": "controlos",
    "equipe": "equipa",
    # Clitic / verb form variants (ASR subjunctive vs imperative)
    "envieme": "enviame",
    # Abbreviations / titles
    "dr": "doutor",
    "dra": "doutora",
    "sr": "senhor",
    "sra": "senhora",
    "exmo": "excelentissimo",
    "exma": "excelentissima",
    "etc": "etcetera",
    "tel": "telefone",
    # Acknowledgments / spelling variants
    "okay": "ok",
}

# Keys left out of the gladia-4 table. "emails" -> "email" drops a plural that "email"
# keeps apart. "controles" is also a verb form ("que tu controles"), and "equipe" one of
# "equipar": both Brazilian nouns are folded to the Portugal spelling only after a
# determiner or a preposition, in PortugueseOperators.expand_contractions_and_short_forms
# (PORTUGUESE_NOUNS_AFTER_DETERMINER).
_LEFT_OUT = frozenset({"emails", "controles", "equipe"})

PORTUGUESE_REPLACEMENTS_KEEPING_STANDARD_WORDS: dict[str, str] = {
    word: replacement
    for word, replacement in PORTUGUESE_REPLACEMENTS.items()
    if word not in _LEFT_OUT
}
"""Read by apply_word_replacements_keeping_standard_words (gladia-4).
PORTUGUESE_REPLACEMENTS, which apply_word_replacements reads, stays as it is."""

PORTUGUESE_NOUNS_AFTER_DETERMINER: dict[str, tuple[str, str]] = {
    "controle": ("controlo", "m"),
    "controles": ("controlos", "m"),
    "equipe": ("equipa", "f"),
    "equipes": ("equipas", "f"),
}
"""Brazilian noun -> (Portugal spelling, gender). gladia-4 folds the noun only after a
determiner of its gender or a preposition ("o controle", "as equipes", "em equipe"): the
same spellings are also verb forms ("que ele controle", "que tu controles"), which are
left as they are."""
