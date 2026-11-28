import re

from normalization.constants.protectors import ProtectPlaceholder
from normalization.languages.base import LanguageOperators
from normalization.steps.base import TextStep
from normalization.steps.registry import register_step


@register_step
class FixVersionNumberVPrefixStep(TextStep):
    """Collapse space between 'v' and digit (v 2 -> v2). 'v' must be followed by a digit."""

    name = "fix_version_number_v_prefix"

    def __call__(self, text: str, operators: LanguageOperators) -> str:
        return re.sub(r"\bv\s+(\d)", r"v\1", text)


@register_step
class FixVersionNumberVPrefixBeforeDottedNumbersStep(TextStep):
    """Collapse the space between 'v' and a dotted number only (v 2.0 -> v2.0).

    Same as fix_version_number_v_prefix, which glues 'v' to any number, also where
    'v' is a word (cs 'v 5 hodin' = at 5 o'clock, en '2 v 2' = versus). A version
    is only read where the number has a dot: a protected decimal ('v 2.0') or
    groups joined by the language's dot word ('v 1 dot 2 dot 3', from
    convert_dots_to_words_in_technical_contexts).
    """

    name = "fix_version_number_v_prefix_before_dotted_numbers"

    def __call__(self, text: str, operators: LanguageOperators) -> str:
        dotted = [re.escape(ProtectPlaceholder.DECIMAL_SEPARATOR.value)]
        dot = operators.config.symbols_to_words.get(".")
        if dot:
            dotted.append(rf"\s+{re.escape(dot)}\s+\d")
        pattern = rf"\bv\s+(\d+(?:{'|'.join(dotted)}))"
        return re.sub(pattern, r"v\1", text, flags=re.IGNORECASE)
