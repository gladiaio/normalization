DANISH_SENTENCE_REPLACEMENTS: dict[str, str] = {
    "curriculum vitae": "curriculum vitæ",
    "for resten": "forresten",
    "gud bevares": "gudbevares",
    "gud fader bevares": "gudfaderbevares",
    "gud fader": "gudfader",
    "gud hjælpe mig": "gudhjælpemig",
    "herre gud": "herregud",
    "immer væk": "immervæk",
    "gud ske lov": "gudskelov",
    "her til lands": "hertillands",
    "ingen sinde": "ingensinde",
    "ingen ting": "ingenting",
    "laissez faire-politik": "laissez-faire-politik",
    "lille bitte": "lillebitte",
    "nogen sinde": "nogensinde",
    "om bord": "ombord",
    "om end": "omend",
    "selv om": "selvom",
    "selv samme": "selvsamme",
    "siden hen": "sidenhen",
    "simpelt hen": "simpelthen",
    "somme tider": "sommetider",
    "stadig væk": "stadigvæk",
    "tids nok": "tidsnok",
    "til fælles": "tilfælles",
    "til lykke": "tillykke",
}

# Two-word forms that are also a phrase of their own: "for resten af året" (for the rest
# of the year), "stadig væk" (still gone), "selv om morgenen" (himself in the morning).
# Gluing them changes the meaning, so the one-word form is split instead, which loses
# nothing: "forresten" -> "for resten", "stadigvæk" -> "stadig væk", "selvom" -> "selv om".
_GLUING_PHRASES = frozenset({"for resten", "stadig væk", "selv om"})

DANISH_SENTENCE_REPLACEMENTS_KEEPING_STANDARD_WORDS: dict[str, str] = {
    **{
        phrase: replacement
        for phrase, replacement in DANISH_SENTENCE_REPLACEMENTS.items()
        if phrase not in _GLUING_PHRASES
    },
    "forresten": "for resten",
    "stadigvæk": "stadig væk",
    "selvom": "selv om",
}
"""Read by apply_sentence_level_replacements_keeping_standard_words (gladia-4)."""
