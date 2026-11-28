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
_RE_PREFIX_TAIL = rf"[{_APOSTROPHES}](?=[^\W\d_])"


@register_step
class JoinWordsAtApostrophesStep(TextStep):
    """Remove an apostrophe between two letters without a space, so the word stays whole,
    except after an elided word of the language, which is a word of its own.

    tr "Ankara'da" -> "Ankarada", uk "п'ять" -> "пять", de "geht's" -> "gehts",
    en "John's" -> "Johns", fr "p'tit" -> "ptit": remove_symbols replaces it with a
    space and cuts the word in two. After a word of
    ``operators.config.elision_prefixes`` at the start of a word, the apostrophe is a
    space: fr "l'avion" -> "l avion", "jusqu'à" -> "jusqu à", it "dell'anno" ->
    "dell anno". The apostrophes
    "'", "’", "‘", "ʼ" and "`" are the same character: any other one becomes "'",
    which remove_symbols turns into a space (quotes around a word, "5'10").
    Runs after expand_contractions, which reads the contractions of the language
    with their apostrophe ("it's" -> "it is").
    """

    name = "join_words_at_apostrophes"

    def __call__(self, text: str, operators: LanguageOperators) -> str:
        prefixes = operators.config.elision_prefixes
        if prefixes:
            alternatives = "|".join(
                re.escape(p)
                for p in sorted(prefixes, key=lambda p: len(p), reverse=True)
            )
            text = re.sub(
                rf"(?<!\w)({alternatives}){_RE_PREFIX_TAIL}",
                r"\1 ",
                text,
                flags=re.IGNORECASE,
            )
        text = _RE_APOSTROPHE_IN_WORD.sub("", text)
        return _RE_OTHER_APOSTROPHE.sub(_ASCII_APOSTROPHE, text)
