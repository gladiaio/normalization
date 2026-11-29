"""Danish ordinal data: the suffixes of a digit ordinal (1ste, 2en, 3dje, 20ende, 1.).

Every ordinal is written as its number plus ".", the Danish ordinal mark: "første",
"1ste" and "1." all become "1.". The spelled ordinals (første, tyvende) are read by the
number normalizer. "." only counts before another word (see protect_digit_ordinals).
"""

ORDINAL_SUFFIXES: list[str] = ["ste", "te", "en", "den", "dje", "de", "ende", "."]

CANONICAL_SUFFIX = "."

# gladia-5: words that make "N." an ordinal whatever their case (a month, or a noun an
# ordinal is written before, capitalised in a name) and words an ordinal follows. A
# capitalised word after "N." starts a new sentence otherwise (see
# protect_digit_ordinals_reading_sentence_ends).
DOTTED_ORDINAL_WORDS_AFTER: list[str] = [
    "januar",
    "februar",
    "marts",
    "april",
    "maj",
    "juni",
    "juli",
    "august",
    "september",
    "oktober",
    "november",
    "december",
    "verdenskrig",
]
# "den" before a date ("den 5. Det var en mandag"). The prepositions also come before
# a cardinal ("fra 10 til 25. Det var"), and the nouns after them are lowercase.
DOTTED_ORDINAL_WORDS_BEFORE: list[str] = ["den"]
