import re

from normalization.constants import ProtectPlaceholder
from normalization.constants.currencies import CURRENCY_CODES, CURRENCY_SYMBOLS
from normalization.languages.base import LanguageOperators
from normalization.steps.base import TextStep
from normalization.steps.registry import register_step
from normalization.steps.text._currency_words import amount_words, currency_word

_DECIMAL = ProtectPlaceholder.DECIMAL_SEPARATOR.value
# An amount: digits, with the decimals that protect_decimal_separator held.
_AMOUNT = rf"\d+(?:{_DECIMAL}\d+)?"
# A power of ten after a decimal amount, which the number expansion wrote for its scale
# word ('$1.2 billion' -> '$1.2 1000000000'): part of the amount.
_SCALE = r"10{3,}"
# Not a letter: the edge of a symbol or code that ends or starts with one.
_NOT_LETTER_BEFORE = r"(?<![^\W\d_])"
_NOT_LETTER_AFTER = r"(?![^\W\d_])"


def _symbol_pattern(symbol: str, ignore_case: bool) -> str:
    pattern = re.escape(symbol)
    if symbol[0].isalpha():
        pattern = _NOT_LETTER_BEFORE + pattern
    if symbol[-1].isalpha():
        pattern += _NOT_LETTER_AFTER
    return f"(?i:{pattern})" if ignore_case else pattern


def _build(operators: LanguageOperators) -> tuple[re.Pattern[str], dict[str, str]]:
    """The pattern of an amount with a symbol or code before or after it, and the code
    of each symbol and code, keyed in lowercase."""
    own = operators.config.currency_symbols or {}
    codes = {s.lower(): c for s, c in CURRENCY_SYMBOLS.items()}
    codes.update({c.lower(): c for c in CURRENCY_CODES})
    codes.update({s.lower(): c for s, c in own.items()})
    alternatives = [
        _symbol_pattern(s, ignore_case=s in own)
        for s in sorted({*CURRENCY_SYMBOLS, *own}, key=lambda s: len(s), reverse=True)
    ]
    alternatives.append(
        _NOT_LETTER_BEFORE
        + "(?:"
        + "|".join(sorted(CURRENCY_CODES))
        + ")"
        + _NOT_LETTER_AFTER
    )
    symbol = "(?:" + "|".join(alternatives) + ")"
    digit_words = "|".join(
        re.escape(w)
        for w in sorted(
            operators.config.digit_words or {}, key=lambda w: len(w), reverse=True
        )
    )
    # The English expansion writes the cents of "one dollar and one cent" with a dot.
    spelled = (
        rf"|(?P<spelled>{digit_words}){_NOT_LETTER_AFTER}(?:\.(?P<cents>\d\d)(?!\d))?"
        if digit_words
        else ""
    )
    spelled_first = (
        rf"|{_NOT_LETTER_BEFORE}(?i:(?P<spelled_first>{digit_words}))"
        if digit_words
        else ""
    )
    # A linking word between the amount and its symbol (ro "20 de €", like "20 de lei").
    linkers = "|".join(
        re.escape(w) for w in operators.config.currency_amount_linkers or []
    )
    linker = rf"(?:(?i:{linkers})\s+)?" if linkers else ""
    pattern = re.compile(
        # The symbol or code before the amount, or glued before a digit word the
        # English number expansion writes ('$one').
        # A decimal before a symbol glued to a scale is that scale's multiple
        # ('1.2 $1000000000', the English expansion of '1.2 billion dollars').
        rf"(?:(?<![\w.,])(?P<lead>\d+{_DECIMAL}\d+)\s+(?=(?:{symbol}){_SCALE}(?!\d)))?"
        rf"(?P<before>{symbol})(?:\s*(?P<amount>{_AMOUNT})(?:\s+(?P<scale>{_SCALE}))?"
        rf"(?![\d]){spelled})"
        # The amount, then the symbol or code: glued to the amount, or after a space and
        # not glued to the next number ('1.2 $1000000000' is that number in dollars).
        # A digit word before it is the lone "one" the English expansion writes ("one $").
        rf"|(?:(?<![\w.,])(?P<amount_first>{_AMOUNT}){spelled_first})"
        rf"(?:(?P<glued>{symbol})|\s+{linker}(?P<after>{symbol})(?!\d))"
    )
    return pattern, codes


def _times(decimal: str, scale: str) -> str:
    """'1XDECIMALX2' times '1000000000' -> '1200000000', when the scale has at least as
    many zeros as the decimal has digits; else the two as written."""
    units, decimals = decimal.split(_DECIMAL)
    zeros = len(scale) - 1
    if zeros < len(decimals):
        return f"{decimal} {scale}"
    return str(int(units + decimals + "0" * (zeros - len(decimals))))


@register_step
class ConvertCurrencySymbolsToWordsStep(TextStep):
    """Write a currency symbol or ISO code next to an amount as the language's word,
    after the whole amount.

    '15 €', '15€', '€ 15', '€15' and '15 EUR' all give '15' and the word of
    ``operators.config.currency_words`` for the euro, the singular after 1 and the other
    form after any other number; the code in lowercase when the language has no word
    for it ('500 ₽' -> '500 rub'). The word goes after the decimals ('€ 5,50' -> '5,50
    euros'), a decimal before a scale the number expansion wrote is multiplied by it
    ('$1.2 billion' -> '1200000000 dollars', like 'one point two billion dollars'), and a symbol
    between two numbers stays between them ('15€50' -> '15 euros 50', the shop notation
    of 15,50 €). The symbols are the shared ones of ``constants.currencies`` and the
    language's ``currency_symbols`` ('kr.'); the codes are written in capitals.
    A symbol with no amount next to it is left to remove_standalone_currency_symbols.
    """

    name = "convert_currency_symbols_to_words"

    def __call__(self, text: str, operators: LanguageOperators) -> str:
        pattern, codes = _build(operators)
        digit_words = {
            w.lower(): d for w, d in (operators.config.digit_words or {}).items()
        }

        def _replace(match: re.Match[str]) -> str:
            if match.group("glued") or match.group("after"):
                amount = match.group("amount_first")
                if amount is None:
                    amount = digit_words[match.group("spelled_first").lower()]
                symbol = match.group("glued") or match.group("after")
                scale = None
            else:
                symbol = match.group("before")
                amount = match.group("amount")
                if amount is None:
                    amount = digit_words[match.group("spelled").lower()]
                    if match.group("cents"):
                        amount += _DECIMAL + match.group("cents")
                scale = match.group("scale")
                if match.group("lead") and amount is not None:
                    amount, scale = match.group("lead"), amount
                if scale and _DECIMAL in amount:
                    amount, scale = _times(amount, scale), None
            code = codes[symbol.lower()]
            if scale:
                written = f"{amount} {scale} {currency_word(code, scale, operators)}"
            else:
                units, _, decimals = amount.partition(_DECIMAL)
                written = " ".join(
                    amount_words(amount, units, decimals or None, code, operators)
                )
            start, end = match.span()
            if start > 0 and text[start - 1].isalnum():
                written = f" {written}"
            if end < len(text) and text[end].isalnum():
                written = f"{written} "
            return written

        return pattern.sub(_replace, text)
