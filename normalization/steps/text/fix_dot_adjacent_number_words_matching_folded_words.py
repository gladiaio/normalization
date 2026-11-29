import re

from normalization.languages.base import LanguageOperators
from normalization.steps.base import TextStep
from normalization.steps.registry import register_step
from normalization.steps.word.apply_folded_word_replacements_keeping_standard_words import (
    fold_like_text,
)

_DOT = "."

# Its own cache: the folded digit words and dot word of one language.
_CACHE: dict[str, tuple[dict[str, str], str | None]] = {}


def _folded_words(operators: LanguageOperators) -> tuple[dict[str, str], str | None]:
    code = operators.config.code
    if code not in _CACHE:
        digit_words: dict[str, str] = {}
        for word, digit in (operators.config.digit_words or {}).items():
            digit_words.setdefault(fold_like_text(word, operators), digit)
        dot_word = operators.config.symbols_to_words.get(_DOT)
        _CACHE[code] = (
            digit_words,
            fold_like_text(dot_word, operators) if dot_word else None,
        )
    return _CACHE[code]


@register_step
class FixDotAdjacentNumberWordsMatchingFoldedWordsStep(TextStep):
    """Convert number words back to digits next to the dot word, in folded spelling.

    Same as fix_dot_adjacent_number_words ('zero dot one' -> '0 dot 1'), which runs
    after remove_diacritics, but with operators.config.digit_words and the dot word
    folded like the text (casefold, symbols, diacritics), so a digit word written with
    an accent matches (fr "deux point zéro" -> "2 point 0"). Single-character digit
    words are skipped, as there.
    """

    name = "fix_dot_adjacent_number_words_matching_folded_words"

    def __call__(self, text: str, operators: LanguageOperators) -> str:
        digit_words, dot_word = _folded_words(operators)
        if not digit_words or not dot_word:
            return text
        for word, digit in digit_words.items():
            if len(word) < 2:
                continue
            text = re.sub(
                rf"\b{re.escape(word)}\b(?=\s+{re.escape(dot_word)}\b)", digit, text
            )
            text = re.sub(
                rf"(?<=\b{re.escape(dot_word)}\s){re.escape(word)}\b", digit, text
            )
        return text
