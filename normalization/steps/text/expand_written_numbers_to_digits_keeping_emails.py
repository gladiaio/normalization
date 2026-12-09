import re

from normalization.constants.protectors import ProtectPlaceholder
from normalization.languages.base import LanguageOperators
from normalization.steps.base import TextStep
from normalization.steps.registry import register_step
from normalization.steps.text.expand_written_numbers_to_digits_protecting_ordinals import (
    ExpandWrittenNumbersToDigitsProtectingOrdinalsStep,
)

# An e-mail address held as one token by protect_email_symbols_keeping_sentence_end.
_RE_HELD_EMAIL = re.compile(
    rf"\S*{re.escape(ProtectPlaceholder.EMAIL_AT.value)}\S*", re.IGNORECASE
)


@register_step
class ExpandWrittenNumbersToDigitsKeepingEmailsStep(
    ExpandWrittenNumbersToDigitsProtectingOrdinalsStep
):
    """Convert written numbers to digits, leaving e-mail addresses as they are.

    Same as expand_written_numbers_to_digits_protecting_ordinals, run on the text
    between the addresses that protect_email_symbols_keeping_sentence_end holds as
    one token: an expansion that splits letters from digits ("john123" ->
    "john 123") would cut the address apart.
    """

    name = "expand_written_numbers_to_digits_protecting_ordinals_keeping_emails"

    def __call__(self, text: str, operators: LanguageOperators) -> str:
        if not _RE_HELD_EMAIL.search(text):
            return super().__call__(text, operators)
        pieces: list[str] = []
        start = 0
        for match in _RE_HELD_EMAIL.finditer(text):
            pieces.append(self._expand(text[start : match.start()], operators))
            pieces.append(match.group(0))
            start = match.end()
        pieces.append(self._expand(text[start:], operators))
        return "".join(pieces)

    def _expand(self, text: str, operators: LanguageOperators) -> str:
        if not text.strip():
            return text
        leading = text[: len(text) - len(text.lstrip())]
        trailing = text[len(text.rstrip()) :]
        return leading + super().__call__(text.strip(), operators) + trailing


_RE_SPLIT_HELD_EMAIL = re.compile(f"({_RE_HELD_EMAIL.pattern})", _RE_HELD_EMAIL.flags)


@register_step
class ExpandCompoundCardinalsKeepingEmailsStep(TextStep):
    """Convert unambiguous compound cardinals in languages providing an operator."""

    name = "expand_compound_cardinals_keeping_emails"

    def __call__(self, text: str, operators: LanguageOperators) -> str:
        pieces = _RE_SPLIT_HELD_EMAIL.split(text)
        return "".join(
            piece if i % 2 else operators.expand_compound_cardinals(piece)
            for i, piece in enumerate(pieces)
        )
