import re

from normalization.languages.base import LanguageOperators
from normalization.pipeline.replacer import Replacer
from normalization.steps.base import WordStep
from normalization.steps.registry import register_step

_RE_EMAIL = re.compile(r"^[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}$")

# Its own cache: apply_word_replacements caches the other table under the same code.
_REPLACER_CACHE: dict[str, Replacer] = {}


def _get_replacer(operators: LanguageOperators) -> Replacer:
    code = operators.config.code
    if code not in _REPLACER_CACHE:
        _REPLACER_CACHE[code] = Replacer(
            operators.get_word_replacements_keeping_standard_words()
        )
    return _REPLACER_CACHE[code]


@register_step
class ApplyWordReplacementsKeepingStandardWordsStep(WordStep):
    """Apply single-word replacements, leaving letters and standard words as they are.

    Same as apply_word_replacements, but reads
    operators.get_word_replacements_keeping_standard_words(): the table without the
    entries that rewrite a single letter or a standard word into another word (nl 'k' ->
    'ik', 'u' -> 'je'), which a token seen without its context cannot tell apart.
    Skips email tokens.
    """

    name = "apply_word_replacements_keeping_standard_words"

    def __call__(self, word: str, operators: LanguageOperators) -> str:
        if _RE_EMAIL.match(word):
            return word
        replacer = _get_replacer(operators)
        return replacer(word).strip()
