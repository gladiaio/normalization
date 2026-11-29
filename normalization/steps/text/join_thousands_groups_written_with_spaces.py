import re

from normalization.languages.base import LanguageOperators
from normalization.steps.base import TextStep
from normalization.steps.registry import register_step

# Digit groups typed with spaces between them, the whole run: a run is joined whole or
# not at all ("620 911 3040" is a phone number, not "620911 3040").
_RE_DIGIT_RUN = re.compile(r"(?<![\w.,])\d+(?: \d+)+(?!\d)")
# A number with a thousands space: a first group of 1 to 3 digits that does not start
# with a zero, then groups of exactly 3 digits ("40 000", "1 234 567").
_RE_THOUSANDS = re.compile(r"[1-9]\d{0,2}(?: \d{3})+")
# Fewest digits of a group no thousands number starts with: a year ("2019").
_MIN_HEAD_DIGITS = 4


def _join(run: str) -> str:
    if _RE_THOUSANDS.fullmatch(run):
        return run.replace(" ", "")
    head, _, rest = run.partition(" ")
    if len(head) >= _MIN_HEAD_DIGITS and _RE_THOUSANDS.fullmatch(rest):
        return f"{head} {rest.replace(' ', '')}"
    return run


@register_step
class JoinThousandsGroupsWrittenWithSpacesStep(TextStep):
    """Join a number written with a space between its thousands, in every language.

    '40 000', '1 234 567' and '10 000,5' are one number, as '40.000' and '40,000' are:
    a first group of 1 to 3 digits, then groups of exactly 3 digits, each after one
    space. Only digits typed in the text are read, before the number words are
    expanded, so two numbers said one after the other stay apart ('zwanzig dreihundert'
    -> '20 300'), and so do a year and a number ('in 2020 50 people', 'en 1976 300
    personas': the first group has four digits) and any run of groups that is not one
    number with thousands ('620 911 3040' is left to the digit collapse). A group of
    four digits or more before a number with thousands stays apart from it ('en 2019
    40 000 personas' -> 'en 2019 40000 personas'). Runs after
    fold_compatibility_characters, which writes a no-break space as a space.
    gladia-4 joins a thousands space only in the languages whose thousands separator
    is a space (remove_spaces_within_digit_sequences).
    """

    name = "join_thousands_groups_written_with_spaces"

    def __call__(self, text: str, operators: LanguageOperators) -> str:
        return _RE_DIGIT_RUN.sub(lambda m: _join(m.group(0)), text)
