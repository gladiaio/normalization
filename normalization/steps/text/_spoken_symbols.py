"""The words of the symbols read aloud by convert_math_signs_to_words and
convert_signs_in_names_to_words."""

from normalization.languages.base import LanguageOperators

HYPHEN_MINUS = "-"
MINUS_SIGN = "−"
_FROM_SYMBOLS_TO_WORDS = ("+", ">", "<")


def spoken_symbol_words(operators: LanguageOperators) -> dict[str, str] | None:
    """``config.spoken_symbols`` with the '+', '>' and '<' of ``symbols_to_words`` and
    the minus sign '−' read like '-'. None when the language defines no spoken symbols."""
    spoken = operators.config.spoken_symbols
    if spoken is None:
        return None
    words = dict(spoken)
    for symbol in _FROM_SYMBOLS_TO_WORDS:
        if symbol in operators.config.symbols_to_words:
            words[symbol] = operators.config.symbols_to_words[symbol]
    if HYPHEN_MINUS in words:
        words[MINUS_SIGN] = words[HYPHEN_MINUS]
    return words
