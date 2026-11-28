import re

from normalization.constants.protectors import ProtectPlaceholder
from normalization.languages.base import LanguageOperators
from normalization.steps.base import TextStep
from normalization.steps.registry import register_step

# Groups a run needs to be read as one dictated sequence ("1 2 3", "06 12 34 56 78").
_MIN_SEQUENCE_GROUPS = 3
# Digits of a thousands group, and the most digits of the group before it ("10 000").
_THOUSANDS_GROUP_DIGITS = 3
_MAX_LEADING_GROUP_DIGITS = 3
# Digits of each group of a number read in pairs ("19 84" from de "neunzehn
# vierundachtzig", a year).
_PAIR_DIGITS = 2

_PLUS_PREFIX = rf"(?:\+|{re.escape(ProtectPlaceholder.PHONE_PLUS.value)})"
# Two digit groups or more, separated by spaces only. A token that carries a letter
# ("2nd", "5ème") or a sign other than a leading phone plus is not a group.
_RE_DIGIT_RUN = re.compile(
    rf"(?<!\S)(?:{_PLUS_PREFIX})?\d+(?:\s+\d+)+(?!\S)", flags=re.IGNORECASE
)
_RE_PLUS_PREFIX = re.compile(rf"^{_PLUS_PREFIX}", flags=re.IGNORECASE)


def _is_one_number(groups: list[str], spaced_thousands: bool) -> bool:
    if len(groups) >= _MIN_SEQUENCE_GROUPS:
        return True
    first, second = groups
    if _RE_PLUS_PREFIX.match(first) or first.startswith("0"):
        return True
    if len(first) == _PAIR_DIGITS and len(second) == _PAIR_DIGITS:
        return True
    return (
        spaced_thousands
        and len(first) <= _MAX_LEADING_GROUP_DIGITS
        and len(second) == _THOUSANDS_GROUP_DIGITS
    )


@register_step
class RemoveSpacesWithinDigitSequencesStep(TextStep):
    """Join digit groups separated by spaces only when they make one number.

    Unlike remove_spaces_between_adjacent_digits, two numbers that stand next to
    each other stay apart ("in 2020 50 people", "2 3 days" from "two three days").
    A run of groups is joined when it is:

    - three groups or more: a number dictated digit by digit or in pairs
      ("1 2 3" -> "123", "06 12 34 56 78" -> "0612345678");
    - two groups the first of which starts with a zero or a phone plus, as a
      number never does ("0 6" -> "06", "+33 612345678");
    - two groups of two digits: a number read in pairs, such as a year
      ("19 84" from de "neunzehn vierundachtzig" -> "1984");
    - a number written with a space between thousands, in a language whose
      thousands separator is a space ("10 000" -> "10000" in French).

    Never crosses the list marker (written by
    protect_number_separators_keeping_numbers_apart for a comma, a sentence end,
    a hyphen, a slash, a colon or an apostrophe between two numbers) or the joining
    separator marker.
    """

    name = "remove_spaces_within_digit_sequences"

    def __call__(self, text: str, operators: LanguageOperators) -> str:
        spaced_thousands = operators.config.thousand_separator == " "
        boundaries = (
            ProtectPlaceholder.NUMBER_SEPARATOR.value,
            ProtectPlaceholder.NUMBER_LIST_COMMA.value,
        )
        pattern = "|".join(re.escape(b) for b in boundaries)

        def _join(match: re.Match) -> str:
            groups = match.group(0).split()
            if _is_one_number(groups, spaced_thousands):
                return "".join(groups)
            return match.group(0)

        bits = re.split(f"({pattern})", text)
        return "".join(
            bit if bit in boundaries else _RE_DIGIT_RUN.sub(_join, bit) for bit in bits
        )
