import re

from normalization.languages.base import LanguageOperators
from normalization.steps.base import TextStep
from normalization.steps.registry import register_step


@register_step
class SpellOclockWordAsWrittenStep(TextStep):
    """Rewrite the other spellings of the o'clock word to it (en 'oclock' -> "o'clock").

    Reads operators.config.oclock_spellings and operators.config.oclock_word, so that
    convert_oclock_to_numeric_time, which runs next, reads "five oclock" as it reads
    "five o'clock". No operation when either field is None.
    """

    name = "spell_oclock_word_as_written"

    def __call__(self, text: str, operators: LanguageOperators) -> str:
        oclock_word = operators.config.oclock_word
        spellings = operators.config.oclock_spellings
        if oclock_word is None or spellings is None:
            # TODO: warn or log when oclock_spellings is not configured for this language
            return text
        for spelling in spellings:
            text = re.sub(
                rf"(?<![\w'’]){re.escape(spelling)}(?![\w'’])",
                oclock_word,
                text,
                flags=re.IGNORECASE,
            )
        return text
