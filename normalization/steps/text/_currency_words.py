"""The currency words of a language, shared by gladia-4's currency steps."""

from normalization.constants.currencies import CURRENCY_WORDS_FALLBACK
from normalization.languages.base import LanguageOperators

# The number after which a currency word is in the singular.
SINGULAR_AMOUNT = "1"


def currency_word(code: str, amount: str, operators: LanguageOperators) -> str:
    """The word of ``code`` after the whole number ``amount``: the singular after 1 and
    the other form after any other number, from ``config.currency_words``; the code in
    lowercase when the language has no word for it ('500 ₽' -> '500 rub')."""
    words = operators.config.currency_words or {}
    forms = words.get(code) or words.get(CURRENCY_WORDS_FALLBACK.get(code, code))
    if forms is None:
        return code.lower()
    singular, other = forms
    return singular if amount == SINGULAR_AMOUNT else other
