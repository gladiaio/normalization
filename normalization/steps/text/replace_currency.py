import re

from normalization.constants import ProtectPlaceholder
from normalization.languages.base import LanguageOperators
from normalization.steps.base import TextStep
from normalization.steps.registry import register_step

_CURRENCY_NUM = rf"\d+(?:{ProtectPlaceholder.DECIMAL_SEPARATOR.value}\d+)?"


def _currency_symbol_pattern(symbol: str) -> str:
    escaped = re.escape(symbol)
    if len(symbol) == 1:
        return escaped
    if symbol[-1].isalnum():
        return rf"\b{escaped}\b"
    return rf"(?<!\w){escaped}(?!\w)"


def _make_currency_patterns(
    symbol: str,
) -> tuple[re.Pattern[str], re.Pattern[str]]:
    sym = _currency_symbol_pattern(symbol)
    before = re.compile(rf"{sym}\s*({_CURRENCY_NUM})", re.IGNORECASE)
    after = re.compile(rf"({_CURRENCY_NUM})\s*{sym}", re.IGNORECASE)
    return before, after


@register_step
class ReplaceCurrencyStep(TextStep):
    """Replace currency symbols with their corresponding words next to amounts.

    Reads ``operators.config.currency_symbol_to_word``. Multi-character symbols
    (e.g. ``kr``) are matched with word boundaries so amounts already written as
    ``… kronor`` are not parsed as ``… kr`` + ``onor``.
    """

    name = "replace_currency"

    def __call__(self, text: str, operators: LanguageOperators) -> str:
        for symbol, word in operators.config.currency_symbol_to_word.items():
            before, after = _make_currency_patterns(symbol)
            text = before.sub(rf"\1 {word}", text)
            text = after.sub(rf"\1 {word}", text)
        return text


@register_step
class ReplaceCurrencyWithSingularAfterOneStep(TextStep):
    """Replace currency symbols with their words next to amounts, singular after 1.

    Same as replace_currency, except that an amount of exactly 1 takes the singular
    of ``operators.config.currency_symbol_to_singular_word`` ("$1" -> "1 dollar", as
    "one dollar" and "1 dollar" are read), where replace_currency writes "1 dollars".
    A symbol without a singular keeps the word of ``currency_symbol_to_word``.
    """

    name = "replace_currency_with_singular_after_one"

    def __call__(self, text: str, operators: LanguageOperators) -> str:
        singulars = operators.config.currency_symbol_to_singular_word or {}
        for symbol, word in operators.config.currency_symbol_to_word.items():
            singular = singulars.get(symbol, word)
            before, after = _make_currency_patterns(symbol)

            def _replace(match: re.Match[str], word: str = word, singular=singular):
                amount = match.group(1)
                return f"{amount} {singular if amount == '1' else word}"

            text = before.sub(_replace, text)
            text = after.sub(_replace, text)
        return text
