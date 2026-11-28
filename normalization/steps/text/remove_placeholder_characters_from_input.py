import re

from normalization.constants.protectors import (
    ORDINAL_PLACEHOLDER_PREFIX,
    ProtectPlaceholder,
)
from normalization.languages.base import LanguageOperators
from normalization.steps.base import TextStep
from normalization.steps.registry import register_step

# The placeholders written as one symbol ("§", "†", "‡", "¤", "¶"), which are also
# real signs: the section sign, the dagger of a date of death, the pilcrow.
_SYMBOL_PLACEHOLDERS = "".join(p.value for p in ProtectPlaceholder if len(p.value) == 1)
_RE_SYMBOL_PLACEHOLDER = re.compile(f"[{re.escape(_SYMBOL_PLACEHOLDERS)}]")
# The placeholders written as letters ("XPLUSX", "xltrx", "xordx..."), matched in any case.
_RE_WORD_PLACEHOLDER = re.compile(
    "|".join(
        re.escape(p.value)
        for p in sorted(ProtectPlaceholder, key=lambda p: len(p.value), reverse=True)
        if len(p.value) > 1
    )
    + f"|{re.escape(ORDINAL_PLACEHOLDER_PREFIX)}",
    re.IGNORECASE,
)


@register_step
class RemovePlaceholderCharactersFromInputStep(TextStep):
    """Remove from the input every character and token the protect steps use as a placeholder.

    The protect steps hold a time colon, a unit slash or a number separator as one
    symbol ('§', '†', '‡', '¤', '¶') and an e-mail sign or a phone plus as a word
    ('XATX', 'XPLUSX'), and the restore steps turn each one back into a ':', a '/',
    a decimal word or a '+'. Removed here, before the first protect step, those
    characters can only come from a protect step: a section sign in the text
    ('§ 5') is a symbol like any other and becomes a space, never ':'.
    """

    name = "remove_placeholder_characters_from_input"

    def __call__(self, text: str, operators: LanguageOperators) -> str:
        text = _RE_SYMBOL_PLACEHOLDER.sub(" ", text)
        return _RE_WORD_PLACEHOLDER.sub(" ", text)
