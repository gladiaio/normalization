import re

from normalization.languages.base import LanguageOperators
from normalization.steps.base import TextStep
from normalization.steps.registry import register_step

# Every format character (Unicode General_Category Cf): the direction marks (LRM,
# RLM, the Arabic letter mark U+061C, the embeddings U+202A-U+202E and the isolates
# U+2066-U+2069), the zero-width space, ZWNJ, ZWJ, the word joiner, the byte order
# mark, the soft hyphen and the end-of-ayah sign. They steer display and spell no
# letter; editors insert them silently, around mixed right-to-left and left-to-right
# text in particular. The list is Unicode 15.1's, written out so that every Python
# version (each ships its own Unicode database) removes the same characters.
_RE_FORMAT_CHARACTER = re.compile(
    r"[­؀-؅؜۝܏࢐࢑࣢᠎​-‏‪-‮⁠-⁤⁦-⁯﻿￹-￻\U000110bd\U000110cd\U00013430-\U0001343f\U0001bca0-\U0001bca3\U0001d173-\U0001d17a\U000e0001\U000e0020-\U000e007f]"
)


@register_step
class RemoveFormatCharactersStep(TextStep):
    """Remove the invisible format characters (Unicode category Cf).

    A direction mark, a zero-width space or joiner, a byte order mark or a soft
    hyphen is a display hint, not a letter, so a word that carries one meets the
    same word without it (``\\u200fمرحبا`` -> ``مرحبا``, ``مرحبا\\u200bبك`` ->
    ``مرحبابك``). Runs first, in every language.
    """

    name = "remove_format_characters"

    def __call__(self, text: str, operators: LanguageOperators) -> str:
        return _RE_FORMAT_CHARACTER.sub("", text)
