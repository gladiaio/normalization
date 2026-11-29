import re

from normalization.languages.base import LanguageOperators
from normalization.steps.base import TextStep
from normalization.steps.registry import register_step

# A code: a group of three digits or more, a dot, a group of two digits or more and one
# or two small letters glued to it, ending the token ("802.11n", "802.11ac"). A decimal
# with a unit is shorter ("2.4GHz", "3.5m", "12.5kg") or has capitals ("433.92MHz"); a
# second group of exactly three digits is a thousands group ("100.000km").
_RE_DOTTED_CODE = re.compile(r"(?<![\w.,])(\d{3,})\.((?:\d{2}|\d{4,})[a-z]{1,2})(?!\w)")


@register_step
class SplitDottedCodesGluedToLettersStep(TextStep):
    """Read a dotted code glued to a letter as a code, not as a decimal.

    '802.11n' is written '802 11n', so it meets '802-11n', '802 11n' and '802 11 n'
    (all '802 11 n' once expand_alphanumeric_codes_keeping_digit_runs splits the
    letter), where the decimal steps read it '802 coma 11n'. The shape of the code
    is its whole test: three digits or more, a dot, two digits or more but not
    exactly three, then one or two small letters ending the token. A decimal with a
    unit ('2.4GHz', '3.5m', '12.5kg'), a number with a dot between thousands glued to
    its unit ('100.000km') and a dotted number with no letter ('802.11') keep their
    reading.
    """

    name = "split_dotted_codes_glued_to_letters"

    def __call__(self, text: str, operators: LanguageOperators) -> str:
        return _RE_DOTTED_CODE.sub(r"\1 \2", text)
