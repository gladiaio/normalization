"""The words of the symbols read aloud by gladia-4's steps."""

from normalization.languages.base import LanguageOperators

HYPHEN_MINUS = "-"
MINUS_SIGN = "−"
_FROM_SYMBOLS_TO_WORDS = ("+", ">", "<")


def symbol_words(operators: LanguageOperators) -> dict[str, str]:
    """``config.symbols_to_words`` with the words of ``spelled_symbols_to_words`` over it:
    the words gladia-4's steps read for a symbol."""
    return {
        **operators.config.symbols_to_words,
        **(operators.config.spelled_symbols_to_words or {}),
    }


def spoken_symbol_words(operators: LanguageOperators) -> dict[str, str] | None:
    """``config.spoken_symbols`` with the '+', '>' and '<' of ``symbols_to_words`` and
    the minus sign '−' read like '-'. None when the language defines no spoken symbols."""
    spoken = operators.config.spoken_symbols
    if spoken is None:
        return None
    words = dict(spoken)
    symbols = symbol_words(operators)
    for symbol in _FROM_SYMBOLS_TO_WORDS:
        if symbol in symbols:
            words[symbol] = symbols[symbol]
    if HYPHEN_MINUS in words:
        words[MINUS_SIGN] = words[HYPHEN_MINUS]
    return words
