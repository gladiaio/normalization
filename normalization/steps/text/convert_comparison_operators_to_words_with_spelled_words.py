import re

from normalization.languages.base import LanguageOperators
from normalization.steps.base import TextStep
from normalization.steps.registry import register_step
from normalization.steps.text._spoken_symbols import symbol_words

_RE_GREATER_THAN = re.compile(r"(\d+)\s*>\s*(\d+)")
_RE_LESS_THAN = re.compile(r"(\d+)\s*<\s*(\d+)")
_RE_EQUALS = re.compile(r"(\w+)\s*=\s*(\d+)")


@register_step
class ConvertComparisonOperatorsToWordsWithSpelledWordsStep(TextStep):
    """Convert >, <, = between numbers to the language's words, spelled with its letters.

    convert_comparison_operators_to_words, reading ``config.spelled_symbols_to_words``
    before ``symbols_to_words``: no '5 > 3' -> '5 større enn 3', where the stored
    value is 'storre enn', so a typed '>' meets the spoken 'større enn' once
    remove_diacritics_keeping_letters keeps 'ø'.
    """

    name = "convert_comparison_operators_to_words_with_spelled_words"

    def __call__(self, text: str, operators: LanguageOperators) -> str:
        words = symbol_words(operators)
        if ">" in words:
            text = _RE_GREATER_THAN.sub(rf"\1 {words['>']} \2", text)
        if "<" in words:
            text = _RE_LESS_THAN.sub(rf"\1 {words['<']} \2", text)
        if "=" in words:
            text = _RE_EQUALS.sub(rf"\1 {words['=']} \2", text)
        return text
