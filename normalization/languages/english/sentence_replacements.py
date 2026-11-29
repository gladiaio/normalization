ENGLISH_SENTENCE_REPLACEMENTS: dict[str, str] = {
    "good bye": "goodbye",
    # ASR / WER canonicalizations
    "m a c": "mac",
    "all right": "alright",
    "fire fire": "firefires",
    "paul s": "pauls",
}

# gladia-4's phrase table: without the one-off entries ("fire fire" -> "firefires",
# "paul s", "m a c") and without "all right" -> "alright", which also fires before a
# hyphenated word ("all right-handed"); the word table writes "alright" "all right".
ENGLISH_SENTENCE_REPLACEMENTS_KEEPING_STANDARD_WORDS: dict[str, str] = {
    "good bye": "goodbye",
}
