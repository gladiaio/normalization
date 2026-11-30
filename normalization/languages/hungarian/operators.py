from normalization.languages.base import LanguageConfig, LanguageOperators
from normalization.languages.hungarian.clock_times import CLOCK_DOTTED_TIME_SUFFIXES
from normalization.languages.registry import register_language

# The Hungarian vowels with a mark are letters of their own: 'kör', 'kor' and 'kőr' differ.
HUNGARIAN_LETTERS = "áéíóöőúüű"

# Only the data that gladia-4's steps read. The fields that gladia-3's steps read keep
# the values of the language-neutral fallback, which gladia-3 used for Hungarian before
# this module existed, so gladia-3's Hungarian output does not change.
HUNGARIAN_CONFIG = LanguageConfig(
    code="hu",
    kept_letters=HUNGARIAN_LETTERS,
    # gladia-4's currency words: Hungarian says the word in the singular after a number.
    currency_words={
        "HUF": ("forint", "forint"),
        "EUR": ("euró", "euró"),
        "USD": ("dollár", "dollár"),
    },
    currency_word_variants={"euro": "EUR"},
    currency_symbols={"Ft": "HUF"},
    clock_dotted_time_suffixes=CLOCK_DOTTED_TIME_SUFFIXES,
)


@register_language
class HungarianOperators(LanguageOperators):
    def __init__(self) -> None:
        super().__init__(HUNGARIAN_CONFIG)

    def get_word_replacements(self) -> dict[str, str]:
        from normalization.languages.hungarian.replacements import (
            HUNGARIAN_REPLACEMENTS,
        )

        return HUNGARIAN_REPLACEMENTS
