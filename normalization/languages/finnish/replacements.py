"""Colloquial / spoken variants → standard Finnish (canonical for WER).

Keys and values use the same ASCII-folded surface form as the rest of the gladia-3
pipeline after ``casefold_text`` and ``remove_diacritics``.
"""

FINNISH_REPLACEMENTS: dict[str, str] = {
    "ma": "mina",
    "maa": "mina",
    "mulle": "minulle",
    "mulla": "minulla",
    "mua": "minua",
    "mun": "minun",
    "sa": "sina",
    "sulle": "sinulle",
    "sulla": "sinulla",
    "sua": "sinua",
    "sun": "sinun",
    "toi": "tuo",
    "ton": "tuon",
    "tossa": "tuossa",
    "tosta": "tuosta",
    "tohon": "tuohon",
    "taa": "tama",
    "naa": "nama",
    "olis": "olisi",
    "ois": "olisi",
    "oo": "ole",
    "ollu": "ollut",
    "onks": "onko",
    "oliks": "oliko",
    "oisko": "olisiko",
    "vois": "voisi",
    "katotaan": "katsotaan",
    "kattoa": "katsoa",
    "mut": "mutta",
    "sit": "sitten",
    "sitte": "sitten",
    "et": "etta",
    "sillon": "silloin",
    "viimeks": "viimeksi",
    "elikka": "eli",
    "juu": "joo",
    "jes": "joo",
    "ok": "okei",
    "bank": "pankki",
    "bankin": "pankin",
    "euro": "euros",
}

# Keys that are also a standard Finnish word: "maa" (land, the spoken "mää" once its
# diacritics are removed), "et" (you do not), "toi" (brought), "ton", "sit" and "sa".
# The unambiguous spoken pronouns "mää" and "sä" are read before diacritics are removed,
# by expand_contractions_and_short_forms.
_STANDARD_WORDS = frozenset({"maa", "et", "toi", "sa", "ton", "sit"})

FINNISH_REPLACEMENTS_KEEPING_STANDARD_WORDS: dict[str, str] = {
    **{
        word: replacement
        for word, replacement in FINNISH_REPLACEMENTS.items()
        if word not in _STANDARD_WORDS
    },
    # gladia-4 keeps "ä" and "ö": a pronoun is written as spelled, so the spoken "mä",
    # "tää" and "nää" (matched folded, "ma", "taa", "naa") meet "minä", "tämä", "nämä".
    "ma": "minä",
    "taa": "tämä",
    "naa": "nämä",
    # The spoken forms of "olla" for every person "oo" (ole) has: "mä oon" = "minä olen".
    "oon": "olen",
    "oot": "olet",
    "ootte": "olette",
}
"""Read by apply_word_replacements_keeping_standard_words (gladia-4).
FINNISH_REPLACEMENTS, which apply_word_replacements reads, stays as it is."""
