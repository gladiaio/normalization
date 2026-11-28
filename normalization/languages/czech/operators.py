from normalization.languages.base import LanguageConfig, LanguageOperators
from normalization.languages.registry import register_language

# The Czech letters with a mark are letters of their own: 'řeka' is not 'reka'.
CZECH_LETTERS = "áčďéěíňóřšťúůýž"

# Only the data that gladia-4's steps read. The fields that gladia-3's steps read keep
# the values of the language-neutral fallback, which gladia-3 used for Czech before
# this module existed, so gladia-3's Czech output does not change.
CZECH_CONFIG = LanguageConfig(
    code="cs",
    kept_letters=CZECH_LETTERS,
    # gladia-4's currency words: the singular after 1 and the genitive plural after any
    # other number ("5 korun"); the plural said after 2 to 4 ("2 koruny") is read as it.
    currency_words={
        "CZK": ("koruna", "korun"),
        "EUR": ("euro", "eur"),
        "USD": ("dolar", "dolarů"),
    },
    currency_word_variants={"koruny": "CZK", "eura": "EUR", "dolary": "USD"},
    currency_symbols={"Kč": "CZK"},
    currency_subunit_words=["haléř", "haléře", "haléřů"],
    currency_and_words=["a"],
)


@register_language
class CzechOperators(LanguageOperators):
    def __init__(self) -> None:
        super().__init__(CZECH_CONFIG)

    def get_word_replacements(self) -> dict[str, str]:
        from normalization.languages.czech.replacements import CZECH_REPLACEMENTS

        return CZECH_REPLACEMENTS
