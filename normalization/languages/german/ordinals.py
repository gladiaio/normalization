"""German ordinal data: digit suffixes (1te, 1ten, 20sten) and the spelled ordinals the
number normalizer leaves as words.

Every ordinal is written as its number plus ".", the German ordinal mark: "ersten",
"1ten" and "1." all become "1.". The number normalizer writes "dritten" as "3.";
"erst-" and "zweit-" are the two it does not read. "Erstens" (firstly) is left out.
"." only counts before another word (see protect_digit_ordinals).
"""

ORDINAL_SUFFIXES: list[str] = [
    "te",
    "ten",
    "ter",
    "tes",
    "tem",
    "ste",
    "sten",
    "ster",
    "stes",
    "stem",
    ".",
]

CANONICAL_SUFFIX = "."

# gladia-5: words that make "N." an ordinal whatever their case (a month, or a noun an
# ordinal is often written before) and the articles and contracted prepositions an
# ordinal follows ("die 2. Frau"). German nouns are capitalised, so a capital alone does
# not tell a new sentence from a noun (see protect_digit_ordinals_reading_sentence_ends).
DOTTED_ORDINAL_WORDS_AFTER: list[str] = [
    "Januar",
    "Jänner",
    "Februar",
    "März",
    "April",
    "Mai",
    "Juni",
    "Juli",
    "August",
    "September",
    "Oktober",
    "November",
    "Dezember",
    "Mal",
    "Platz",
    "Stock",
    "Stelle",
    "Klasse",
    "Jahrhundert",
    "Jahrtausend",
    "Geburtstag",
    "Jahrestag",
    "Weltkrieg",
    "Liga",
    "Runde",
    "Etage",
    "Kapitel",
    "Auflage",
    "Sinfonie",
    "Symphonie",
]
# Articles, contracted prepositions and the inflected determiners ("eine 2. Chance",
# "sein 3. Buch", "jede 2. Woche"). A genitive name ("Peters 3. Buch") or a bare
# preposition before the number is not read: a capital after "N." then ends a sentence.
_DETERMINER_STEMS = (
    "ein",
    "kein",
    "mein",
    "dein",
    "sein",
    "ihr",
    "unser",
    "eur",
    "dies",
    "jed",
    "jen",
    "welch",
    "manch",
)
_DETERMINER_ENDINGS = ("", "e", "en", "em", "er", "es")
DOTTED_ORDINAL_WORDS_BEFORE: list[str] = [
    "der",
    "die",
    "das",
    "den",
    "dem",
    "des",
    "am",
    "im",
    "zum",
    "zur",
    "vom",
    "beim",
    "ins",
    "ans",
    "euer",
    *(stem + ending for stem in _DETERMINER_STEMS for ending in _DETERMINER_ENDINGS),
]

_ENDINGS: tuple[str, ...] = ("e", "en", "er", "es", "em")

SPELLED_ORDINALS: dict[str, str] = {
    **{"erst" + ending: "1" for ending in _ENDINGS},
    **{"zweit" + ending: "2" for ending in _ENDINGS},
}
