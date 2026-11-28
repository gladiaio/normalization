"""The currency words of a language, shared by gladia-4's currency steps."""

from collections.abc import Callable

from normalization.constants.currencies import CENT, CURRENCY_WORDS_FALLBACK
from normalization.languages.base import LanguageOperators

# The number after which a currency word is in the singular.
SINGULAR_AMOUNT = "1"
# Decimals written as subunits: exactly two digits ('5,50 €'; '1,5 €' stays a decimal).
_SUBUNIT_DIGITS = 2
# An amount under 1: its subunits are said with the subunit word ('0,50 €' -> '50 centimes').
_NO_UNITS = "0"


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


def subunits_said(digits: str) -> str | None:
    """'05' -> '5', '00' -> None: the subunits as they are said."""
    return str(int(digits)) if int(digits) else None


def amount_words(
    written: str,
    integer: str,
    decimals: str | None,
    code: str,
    operators: LanguageOperators,
    subunits: str | None = None,
    write: Callable[[str], str] = lambda word: word,
) -> list[str]:
    """The words of an amount in its one form: the units, the currency word agreeing
    with them, then the subunits ('5,50 €' -> '5 euros 50'; '0,50 €' -> '50 centimes').
    Decimals of other than two digits stay the decimal ``written`` ('1,5 euros').
    ``write`` writes the currency word as the step that calls it writes the text."""
    if decimals is not None:
        if len(decimals) != _SUBUNIT_DIGITS:
            return [written, write(currency_word(code, written, operators))]
        subunits = subunits_said(decimals)
    if integer == _NO_UNITS and subunits and code != CENT:
        return [subunits, write(currency_word(CENT, subunits, operators))]
    words = [integer, write(currency_word(code, integer, operators))]
    return [*words, subunits] if subunits else words
