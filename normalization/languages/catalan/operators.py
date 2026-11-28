from normalization.languages.base import LanguageConfig, LanguageOperators
from normalization.languages.registry import register_language

# Only the data that gladia-4's steps read. The fields that gladia-3's steps read keep
# the values of the language-neutral fallback, which gladia-3 used for Catalan before
# this module existed, so gladia-3's Catalan output does not change.
CATALAN_CONFIG = LanguageConfig(
    code="ca",
    # Elided articles, prepositions and pronouns ("l'home", "d'aigua", "m'agrada",
    # "s'ha", "n'hi"): words of their own.
    elision_prefixes=["l", "d", "m", "t", "s", "n"],
    # gladia-4's currency words: the singular after 1, the plural after any other number.
    currency_words={
        "EUR": ("euro", "euros"),
        "USD": ("dòlar", "dòlars"),
        "GBP": ("lliura", "lliures"),
        "CENT": ("cèntim", "cèntims"),
    },
    currency_amount_linkers=["d", "de"],
    currency_subunit_words=["cèntim", "cèntims"],
    currency_and_words=["i"],
)


@register_language
class CatalanOperators(LanguageOperators):
    def __init__(self) -> None:
        super().__init__(CATALAN_CONFIG)

    def get_word_replacements(self) -> dict[str, str]:
        from normalization.languages.catalan.replacements import CATALAN_REPLACEMENTS

        return CATALAN_REPLACEMENTS
