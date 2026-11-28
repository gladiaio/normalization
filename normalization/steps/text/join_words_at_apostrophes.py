import re

from normalization.languages.base import LanguageOperators
from normalization.steps.base import TextStep
from normalization.steps.registry import register_step

# The apostrophes: ASCII, right and left single quotes, the modifier letter apostrophe
# (Ukrainian "обʼєкт") and the backtick.
_APOSTROPHES = "'’‘ʼ`"
_ASCII_APOSTROPHE = "'"
# A letter, or a combining mark on one.
_LETTER = r"(?:[^\W\d_]|[̀-ͯ])"
_RE_APOSTROPHE_IN_WORD = re.compile(rf"(?<={_LETTER})[{_APOSTROPHES}](?=[^\W\d_])")
_RE_OTHER_APOSTROPHE = re.compile(f"[{_APOSTROPHES}]")


@register_step
class JoinWordsAtApostrophesStep(TextStep):
    """Remove an apostrophe between two letters without a space, so the word stays whole.

    tr "Ankara'da" -> "Ankarada", uk "п'ять" -> "пять", de "geht's" -> "gehts",
    en "John's" -> "Johns", fr "p'tit" -> "ptit", "l'avion" -> "lavion".
    remove_symbols replaces it with a space and cuts the word in two. The apostrophes
    "'", "’", "‘", "ʼ" and "`" are the same character: any other one becomes "'",
    which remove_symbols turns into a space (quotes around a word, "5'10").
    Runs after expand_contractions, which reads the contractions of the language
    with their apostrophe ("it's" -> "it is").
    """

    name = "join_words_at_apostrophes"

    def __call__(self, text: str, operators: LanguageOperators) -> str:
        text = _RE_APOSTROPHE_IN_WORD.sub("", text)
        return _RE_OTHER_APOSTROPHE.sub(_ASCII_APOSTROPHE, text)
