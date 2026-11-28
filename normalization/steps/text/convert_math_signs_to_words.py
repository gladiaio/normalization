import re

from normalization.languages.base import LanguageOperators
from normalization.steps.base import TextStep
from normalization.steps.registry import register_step
from normalization.steps.text._spoken_symbols import (
    HYPHEN_MINUS,
    MINUS_SIGN,
    spoken_symbol_words,
)

# An operator between two numbers: "5 + 5", "6×7", "10 − 3".
_RE_BETWEEN_NUMBERS = re.compile(rf"(?<=\d)\s*([+×÷{MINUS_SIGN}])\s*(?=\d)")
# A minus sign before a number, at the start, after a space or an opening bracket.
_RE_MINUS_BEFORE_NUMBER = re.compile(
    rf"(?:^|(?<=[\s(\[]))[{HYPHEN_MINUS}{MINUS_SIGN}](?=\d)"
)
# A number just before the sign ("10 -12" is a range, "3 >2" a comparison).
_RE_NUMBER_AT_END = re.compile(r"\d\s*$")
# A sign before a number: "~50", "≥ 18", "±0.5", ">50".
_RE_SIGN_BEFORE_NUMBER = re.compile(r"([~≥≤±<>])\s*(?=\d)")
_COMPARISON_SIGNS = "<>"
_RE_SPACES = re.compile(r" {2,}")


@register_step
class ConvertMathSignsToWordsStep(TextStep):
    """Read aloud the arithmetic and comparison signs of numbers, with the language's words.

    - '+', '×', '÷' and the minus sign '−' between two numbers: '5 + 5' -> '5 plus 5',
      where remove_symbols leaves '5 5'. A hyphen between two numbers stays a range
      ('10-12').
    - '-' or '−' before a number that no number precedes, at the start, after a space
      or a bracket: '-5 °C' -> 'minus 5 °C', so it does not equal '5 °C'.
    - '>' and '<' before a number that no number precedes ('>50' -> 'greater than 50';
      between two numbers convert_comparison_operators_to_words reads them), and
      '≥', '≤', '±', '~' before a number.

    Words come from ``operators.config.spoken_symbols``, and for '+', '>' and '<'
    from ``symbols_to_words``. A sign with no word is left to remove_symbols.
    None = step is skipped.
    """

    name = "convert_math_signs_to_words"

    def __call__(self, text: str, operators: LanguageOperators) -> str:
        words = spoken_symbol_words(operators)
        if words is None:
            return text

        def _between(match: re.Match) -> str:
            word = words.get(match.group(1))
            return f" {word} " if word else match.group(0)

        def _minus(match: re.Match) -> str:
            word = words.get(match.group(0))
            if not word or _RE_NUMBER_AT_END.search(match.string[: match.start()]):
                return match.group(0)
            return f"{word} "

        def _sign(match: re.Match) -> str:
            sign = match.group(1)
            word = words.get(sign)
            if not word:
                return match.group(0)
            if sign in _COMPARISON_SIGNS and _RE_NUMBER_AT_END.search(
                match.string[: match.start()]
            ):
                return match.group(0)
            return f" {word} "

        text = _RE_BETWEEN_NUMBERS.sub(_between, text)
        text = _RE_MINUS_BEFORE_NUMBER.sub(_minus, text)
        text = _RE_SIGN_BEFORE_NUMBER.sub(_sign, text)
        return _RE_SPACES.sub(" ", text).strip()
