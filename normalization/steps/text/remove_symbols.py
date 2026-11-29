import re
import unicodedata

from normalization.constants.protectors import ProtectPlaceholder
from normalization.languages.base import LanguageOperators
from normalization.steps.base import TextStep
from normalization.steps.registry import register_step

_KEEP_CHARS = "".join(p.value for p in ProtectPlaceholder) + "€$£¥¢%"


def expand_percent_after_numbers(text: str, operators: LanguageOperators) -> str:
    """Write ``%`` after a decimal or integer literal as the language's word for it
    (``symbols_to_words["%"]``), if it has one."""
    pct_word = operators.config.symbols_to_words.get("%")
    if not pct_word:
        return text
    # Only expand ``%`` after numeric literals (e.g. 8,75%) so brand-style
    # strings like ``Signal%%Mark`` stay intact.
    return re.sub(
        rf"(\d+(?:[.,]\d+)?)\s*{re.escape('%')}",
        rf"\1 {pct_word}",
        text,
    )


@register_step
class RemoveSymbolsStep(TextStep):
    """Replace markers, symbols, and punctuation with spaces.

    Preserves letters, digits, and all placeholder characters. When
    ``symbols_to_words`` defines a word for ``%``, expands ``%`` only when it
    follows a decimal or integer literal (e.g. ``8,75%``), so other ``%`` uses
    stay unchanged.
    """

    name = "remove_symbols"

    def __call__(self, text: str, operators: LanguageOperators) -> str:
        text = expand_percent_after_numbers(
            unicodedata.normalize("NFKC", text), operators
        )
        return "".join(
            c if c in _KEEP_CHARS else " " if unicodedata.category(c)[0] in "MSP" else c
            for c in text
        )
