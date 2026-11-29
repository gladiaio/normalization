import re

from normalization.languages.base import LanguageOperators
from normalization.steps.base import TextStep
from normalization.steps.registry import register_step

# The characters of the scripts written without spaces between words: hiragana and
# katakana (with the prolonged sound mark), the CJK ideographs of every block, and
# the ideographic iteration mark "々".
_CJK = "々぀-ヿㇰ-ㇿ㐀-䶿一-鿿豈-﫿\U00020000-\U0003134f"
_RE_SPACE_BETWEEN_CJK = re.compile(rf"(?<=[{_CJK}]) +(?=[{_CJK}])")


@register_step
class RemoveSpacesBetweenCjkCharactersStep(TextStep):
    """Remove every space between two Chinese or Japanese characters.

    Chinese and Japanese are written without spaces, so the punctuation that
    remove_symbols turned into a space, and a space typed between two words, are
    removed: '東京、大阪' and '東京大阪' give '東京大阪', '你好，世界' gives '你好世界'.
    A space between such a character and a Latin word or a number is kept as it is
    written. Hangul is written with spaces and is left alone.
    """

    name = "remove_spaces_between_cjk_characters"

    def __call__(self, text: str, operators: LanguageOperators) -> str:
        return _RE_SPACE_BETWEEN_CJK.sub("", text)
