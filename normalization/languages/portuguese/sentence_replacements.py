"""Multi-word Portuguese phrase normalization (oral variants, compounds, ASR repairs)."""

PORTUGUESE_SENTENCE_REPLACEMENTS: dict[str, str] = {
    # Email compounds (hyphenated forms run in text_pre; spaced forms after cleanup)
    "e-mails": "email",
    "e-mail": "email",
    "e mail": "email",
    "e mails": "email",
    # Clitic spacing (ASR splits glued imperatives)
    "envie me": "enviame",
    "diga me": "digame",
    "fale me": "faleme",
}

PORTUGUESE_SENTENCE_REPLACEMENTS_KEEPING_STANDARD_WORDS: dict[str, str] = {
    # Only the hyphenated spelling of e-mail, with its plural: "e mail" is also the
    # conjunction "e" before "mail" ("pai e mãe e mail").
    "e-mails": "emails",
    "e-mail": "email",
}
"""Read by apply_sentence_level_replacements_keeping_standard_words (gladia-4).
A verb and its clitic are two words in gladia-4, written with a hyphen or a space
("diga-me", "diga me"): the entries that glue them are left out.
PORTUGUESE_SENTENCE_REPLACEMENTS, which apply_sentence_level_replacements reads, stays as
it is."""
