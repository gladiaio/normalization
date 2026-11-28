"""Spanish abbreviations that are also ordinary words once their dot is gone."""

# Keys of SPANISH_REPLACEMENTS that are also ordinary words or letters once their dot
# is gone: "da" (gives), "d" (the letter), "doc", "tel" (tel aviv), "ing", "av".
# gladia-4's apply_word_replacements_keeping_standard_words leaves them, and
# expand_dotted_abbreviations reads them with their dot (DOTTED_ABBREVIATIONS).
# gladia-3 still applies every key.
AMBIGUOUS_REPLACEMENT_KEYS: list[str] = ["av", "d", "da", "doc", "ing", "tel"]

# Abbreviations read with their dot, before a following word (expand_dotted_abbreviations).
DOTTED_ABBREVIATIONS: dict[str, str] = {
    "D.": "don",
    "Dña.": "doña",
    "D.ª": "doña",
    "Dª": "doña",
    **{
        written: word
        for abbreviation, word in {
            "Av.": "avenida",
            "Doc.": "documento",
            "Ing.": "ingeniero",
            "Tel.": "teléfono",
        }.items()
        for written in (abbreviation, abbreviation.lower())
    },
}
