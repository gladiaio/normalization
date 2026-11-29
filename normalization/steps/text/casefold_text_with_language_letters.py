import re

from normalization.constants.protectors import ProtectPlaceholder
from normalization.languages.base import LanguageOperators
from normalization.steps.base import TextStep
from normalization.steps.registry import register_step

# The placeholders written as letters ("XDECIMALX"): lowered by str.casefold() alone,
# never by the language's letters, so the restore steps still find them.
_RE_WORD_PLACEHOLDER = re.compile(
    "("
    + "|".join(
        re.escape(p.value)
        for p in sorted(ProtectPlaceholder, key=lambda p: len(p.value), reverse=True)
        if len(p.value) > 1
    )
    + ")"
)


@register_step
class CasefoldTextWithLanguageLettersStep(TextStep):
    """Lowercase all text, with the language's own lowercase for the letters it lists.

    Reads ``operators.config.lowercase_letters`` (tr {'I': 'ı', 'İ': 'i'}), applied
    before ``str.casefold()``, so Turkish 'Irak' gives 'ırak' like 'ırak', and
    'İstanbul' gives 'istanbul' with no combining dot. Placeholders are lowered by
    ``str.casefold()`` alone. With no such letters it is casefold_text.
    """

    name = "casefold_text_with_language_letters"

    def __call__(self, text: str, operators: LanguageOperators) -> str:
        letters = operators.config.lowercase_letters
        if letters:
            table = str.maketrans(letters)
            # The placeholders are the odd items of the split.
            parts = _RE_WORD_PLACEHOLDER.split(text)
            parts[::2] = [part.translate(table) for part in parts[::2]]
            text = "".join(parts)
        return text.casefold()
