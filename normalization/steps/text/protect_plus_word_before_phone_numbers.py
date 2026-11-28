import re

from normalization.constants.protectors import ProtectPlaceholder
from normalization.languages.base import LanguageOperators
from normalization.steps.base import TextStep
from normalization.steps.registry import register_step

# A dictated phone number after the plus word: at least two groups and three digits
# ("plus three three six", "plus 33 6 12 34 56 78", "plus 1 555 0100"), or one group
# as long as the shortest national number ("plus 33612345678").
_MIN_PHONE_GROUPS = 2
_MIN_PHONE_DIGITS = 3
_MIN_SINGLE_GROUP_PHONE_DIGITS = 7


@register_step
class ProtectPlusWordBeforePhoneNumbersStep(TextStep):
    """Turn the plus word into the phone plus placeholder only before a dictated phone number.

    The number after the word must be a run of digit words or digit groups of at
    least two groups and three digits ('plus three three one ...', 'plus 33 6 12 ...'),
    or a single group of seven digits or more ('plus 33612345678').
    Anywhere else the word stays a word: a sum ('two plus two'), the adverb
    (fr 'en plus cinq personnes', 'en plus 500 euros'), 'a plus one', 'C plus plus'.
    gladia-3's protect_plus_word_before_digit_words takes any digit word after it.
    Reads operators.config.plus_word and operators.config.digit_words.
    """

    name = "protect_plus_word_before_phone_numbers"

    def __call__(self, text: str, operators: LanguageOperators) -> str:
        plus_word = operators.config.plus_word
        digit_words = operators.config.digit_words
        if plus_word is None or not digit_words:
            return text
        sorted_words = sorted(digit_words, key=lambda w: len(w), reverse=True)
        group = rf"(?:\d+|{'|'.join(re.escape(w) for w in sorted_words)})\b"
        pattern = re.compile(
            rf"\b{re.escape(plus_word)}\s+(?=({group}(?:\s+{group})*))", re.IGNORECASE
        )

        def _protect(match: re.Match) -> str:
            groups = match.group(1).split()
            digits = sum(len(g) if g.isdigit() else 1 for g in groups)
            if (len(groups) >= _MIN_PHONE_GROUPS and digits >= _MIN_PHONE_DIGITS) or (
                digits >= _MIN_SINGLE_GROUP_PHONE_DIGITS
            ):
                return f"{ProtectPlaceholder.PHONE_PLUS.value} "
            return match.group(0)

        return pattern.sub(_protect, text)
