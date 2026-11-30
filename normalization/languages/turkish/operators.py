from normalization.languages.base import LanguageConfig, LanguageOperators
from normalization.languages.registry import register_language
from normalization.languages.turkish.clock_times import (
    CLOCK_DOTTED_TIME_PREPOSITIONS,
    MEASURE_WORDS,
)

# Only the data that gladia-4's steps read. The fields that gladia-3's steps read keep
# the values of the language-neutral fallback, which gladia-3 used for Turkish before
# this module existed, so gladia-3's Turkish output does not change.
TURKISH_CONFIG = LanguageConfig(
    code="tr",
    # Turkish pairs dotless I with ı and dotted İ with i.
    lowercase_letters={"I": "ı", "İ": "i"},
    # ç ğ ı ö ş ü are letters of the Turkish alphabet: 'ışık' is not 'isik'. The
    # circumflex (â î û) is an optional accent and is folded: 'kâr' is 'kar'.
    kept_letters="çğıöşü",
    # gladia-4's currency words: Turkish says the word in the singular after a number.
    currency_words={
        "TRY": ("lira", "lira"),
        "EUR": ("euro", "euro"),
        "USD": ("dolar", "dolar"),
        "GBP": ("sterlin", "sterlin"),
        "CENT": ("kuruş", "kuruş"),
    },
    currency_word_variants={"avro": "EUR"},
    currency_symbols={"TL": "TRY"},
    currency_subunit_words=["kuruş"],
    clock_dotted_time_prepositions=CLOCK_DOTTED_TIME_PREPOSITIONS,
    measure_words=MEASURE_WORDS,
)


@register_language
class TurkishOperators(LanguageOperators):
    def __init__(self) -> None:
        super().__init__(TURKISH_CONFIG)

    def get_word_replacements(self) -> dict[str, str]:
        from normalization.languages.turkish.replacements import TURKISH_REPLACEMENTS

        return TURKISH_REPLACEMENTS
