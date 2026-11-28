import re

from normalization.languages.base import LanguageOperators
from normalization.steps.base import TextStep
from normalization.steps.registry import register_step
from normalization.steps.text._spoken_symbols import symbol_words

_DEGREE = "°"
_ORDINAL_SIGN = "º"
# A number, an optional space, a degree sign ('°', or 'º' before C or F) and the scale.
_RE_DEGREE_SCALE = re.compile(
    r"(\d+(?:[.,]\d+)?)\s*(?:°\s*|º\s*(?=[CF]\b))([CF])\b", re.IGNORECASE
)
# A number and a lone degree sign.
_RE_DEGREE = re.compile(r"(\d+(?:[.,]\d+)?)\s*°")
# A digit ordinal written with the degree sign ('1° maggio'): the sign glued to a
# whole number and followed by a word.
_RE_DEGREE_AS_ORDINAL = re.compile(r"(?<![\d.,])(\d+)°(?=\s+[^\W\d_])")
_SINGULAR_NUMBER = "1"


@register_step
class ConvertDegreeSignsToWordsStep(TextStep):
    """Read a degree sign after a number with the language's words, written in any spacing.

    '20°C', '20 °C', '20 ºC' and '20 ° C' give the same words ('20 degrés celsius'),
    the singular after 1 and the plural after any other number, from
    ``operators.config.degree_words`` (the words of ``symbols_to_words``, or of
    ``spelled_symbols_to_words``, when it is None). In a language whose digit
    ordinals are written with 'º' (it, es, pt), a
    degree sign glued to a number and followed by a word is that ordinal sign
    ('il 1° maggio' -> 'il 1º maggio'), read by the second run of protect_digit_ordinals.
    """

    name = "convert_degree_signs_to_words"

    def __call__(self, text: str, operators: LanguageOperators) -> str:
        if _DEGREE not in text and _ORDINAL_SIGN not in text:
            return text
        if _ORDINAL_SIGN in (operators.config.digit_ordinal_suffixes or []):
            text = _RE_DEGREE_AS_ORDINAL.sub(rf"\1{_ORDINAL_SIGN}", text)
        degree_words = operators.config.degree_words
        words_of_symbols = symbol_words(operators)

        def _word(symbol: str, number: str) -> str | None:
            if degree_words is not None and symbol in degree_words:
                singular, plural = degree_words[symbol]
                return singular if number == _SINGULAR_NUMBER else plural
            return words_of_symbols.get(symbol)

        def _scale(match: re.Match) -> str:
            word = _word(f"{_DEGREE}{match.group(2).upper()}", match.group(1))
            return f"{match.group(1)} {word}" if word else match.group(0)

        def _degree(match: re.Match) -> str:
            word = _word(_DEGREE, match.group(1))
            return f"{match.group(1)} {word}" if word else match.group(0)

        text = _RE_DEGREE_SCALE.sub(_scale, text)
        return _RE_DEGREE.sub(_degree, text)
