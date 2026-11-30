from normalization.languages.base import LanguageConfig, LanguageOperators
from normalization.languages.polish.clock_times import (
    CLOCK_DOTTED_TIME_PREPOSITIONS,
    MEASURE_WORDS,
)
from normalization.languages.registry import register_language

# ą ć ę ł ń ó ś ź ż are letters of the Polish alphabet: 'łaska' (grace) is not 'laska' (cane).
POLISH_LETTERS = "ąćęłńóśźż"

# Only the data that gladia-4's steps read. The fields that gladia-3's steps read keep
# the values of the language-neutral fallback, which gladia-3 used for Polish before
# this module existed, so gladia-3's Polish output does not change.
POLISH_CONFIG = LanguageConfig(
    code="pl",
    kept_letters=POLISH_LETTERS,
    # gladia-4's currency words: the singular after 1 and the genitive plural after any
    # other number ("5 złotych"); the plural said after 2 to 4 ("2 złote") is read as it.
    currency_words={
        "PLN": ("złoty", "złotych"),
        "EUR": ("euro", "euro"),
        "USD": ("dolar", "dolarów"),
        "GBP": ("funt", "funtów"),
        "CHF": ("frank", "franków"),
        "CENT": ("grosz", "groszy"),
    },
    currency_word_variants={
        "złote": "PLN",
        "dolary": "USD",
        "funty": "GBP",
        "franki": "CHF",
        "grosze": "CENT",
    },
    currency_symbols={"zł": "PLN"},
    currency_subunit_words=["grosz", "grosze", "groszy"],
    currency_and_words=["i"],
    clock_dotted_time_prepositions=CLOCK_DOTTED_TIME_PREPOSITIONS,
    measure_words=MEASURE_WORDS,
)


@register_language
class PolishOperators(LanguageOperators):
    def __init__(self) -> None:
        super().__init__(POLISH_CONFIG)

    def get_word_replacements(self) -> dict[str, str]:
        from normalization.languages.polish.replacements import POLISH_REPLACEMENTS

        return POLISH_REPLACEMENTS
