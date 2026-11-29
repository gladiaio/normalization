import re
import unicodedata

from normalization.languages.base import LanguageOperators
from normalization.steps.base import TextStep
from normalization.steps.registry import register_step
from normalization.steps.text.remove_symbols import (
    RemoveSymbolsStep,
    expand_percent_after_numbers,
)

# A geresh or gershayim inside a Hebrew word (an abbreviation such as 'צה"ל', or a loan
# sound such as "ג'"), written with the Hebrew signs or the ASCII quotes.
_RE_HEBREW_WORD_QUOTE = re.compile(r"(?<=[א-ת])[\"'׳״](?=[א-ת])")
# Holds the place of a combining mark while remove_symbols runs: a control character,
# which remove_symbols keeps.
_MARK_SLOT = "\x00"
_REMOVE_SYMBOLS = RemoveSymbolsStep()


def _is_mark(char: str) -> bool:
    return unicodedata.category(char)[0] == "M"


@register_step
class RemoveSymbolsKeepingCombiningMarksStep(TextStep):
    """Replace symbols and punctuation with spaces, keeping combining marks on their letter.

    remove_symbols, except that:

    - combining marks are kept, where remove_symbols turns each one into a space and
      cuts the word ("İstanbul" -> "i stanbul", Hindi and Bengali words at each vowel
      sign): remove_diacritics_keeping_letters removes or keeps each one with its letter.
    - a geresh or gershayim between two Hebrew letters is removed ('צה"ל' -> 'צהל').
    """

    name = "remove_symbols_keeping_combining_marks"

    def __call__(self, text: str, operators: LanguageOperators) -> str:
        text = unicodedata.normalize("NFKC", text)
        text = _RE_HEBREW_WORD_QUOTE.sub("", text)
        marks = [c for c in text if _is_mark(c)]
        if not marks:
            return _REMOVE_SYMBOLS(text, operators)
        held = "".join(_MARK_SLOT if _is_mark(c) else c for c in text)
        cleaned = _REMOVE_SYMBOLS(held, operators)
        restored = iter(marks)
        return "".join(next(restored) if c == _MARK_SLOT else c for c in cleaned)


@register_step
class RemoveSymbolsKeepingCombiningMarksInSymbolWordsStep(
    RemoveSymbolsKeepingCombiningMarksStep
):
    """remove_symbols_keeping_combining_marks, keeping the marks of the percent word too.

    remove_symbols writes ``%`` after a number as the language's word after the marks
    of the text were set aside, so the marks of that word became spaces (hi ``50%`` ->
    ``50 प रत शत``). This step writes the word first: hi ``50%`` -> ``50 प्रतिशत``, like
    the spoken ``पचास प्रतिशत``.
    """

    name = "remove_symbols_keeping_combining_marks_in_symbol_words"

    def __call__(self, text: str, operators: LanguageOperators) -> str:
        text = expand_percent_after_numbers(
            unicodedata.normalize("NFKC", text), operators
        )
        return super().__call__(text, operators)
