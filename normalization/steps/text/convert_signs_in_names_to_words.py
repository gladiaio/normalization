import re

from normalization.languages.base import LanguageOperators
from normalization.steps.base import TextStep
from normalization.steps.registry import register_step
from normalization.steps.text._spoken_symbols import spoken_symbol_words

_AMPERSAND = "&"
_PLUS = "+"
_SHARP = "#"
# One or more "+" glued to the end of a word: "Canal+", "C++".
_RE_PLUS_AFTER_WORD = re.compile(r"(?<=[^\W\d_])(\++)(?!\w)")
# "+" glued to the start of a word: English number expansion writes "plus and" as "+and".
_RE_PLUS_BEFORE_WORD = re.compile(r"(?:^|(?<=\s))\+(?=[^\W\d_])")
# "#" glued to the end of a letter: "C#", "F#".
_RE_SHARP_AFTER_LETTER = re.compile(r"(?<=[^\W\d_])#(?!\w)")
_RE_SPACES = re.compile(r" {2,}")


@register_step
class ConvertSignsInNamesToWordsStep(TextStep):
    """Read aloud the signs that are part of a name, with the language's words.

    - '&' anywhere: 'R&D' -> 'R and D', 'Müller & Söhne' -> 'Müller und Söhne'.
    - '+' glued to the end of a word, once per sign: 'Canal+' -> 'Canal plus',
      'C++' -> 'C plus plus'; and glued to the start of a word ('+and', which the
      English number expansion writes for 'plus and').
    - '#' glued to a letter where the language has a word: 'C#' -> 'C sharp'.

    remove_symbols deletes them, so 'C', 'C++' and 'C#' all give 'c'. Runs after the
    number expansion, which would read a 'plus' it writes as a sign. Words come from
    ``operators.config.spoken_symbols`` ('&', '#') and ``symbols_to_words`` ('+').
    None = step is skipped.
    """

    name = "convert_signs_in_names_to_words"

    def __call__(self, text: str, operators: LanguageOperators) -> str:
        words = spoken_symbol_words(operators)
        if words is None:
            return text
        if _AMPERSAND in words:
            text = text.replace(_AMPERSAND, f" {words[_AMPERSAND]} ")
        if _PLUS in words:
            plus = words[_PLUS]
            text = _RE_PLUS_AFTER_WORD.sub(lambda m: f" {plus}" * len(m.group(1)), text)
            text = _RE_PLUS_BEFORE_WORD.sub(f"{plus} ", text)
        if _SHARP in words:
            text = _RE_SHARP_AFTER_LETTER.sub(f" {words[_SHARP]}", text)
        return _RE_SPACES.sub(" ", text).strip()
