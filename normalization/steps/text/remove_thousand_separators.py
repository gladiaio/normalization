import re

from normalization.languages.base import LanguageOperators
from normalization.steps.base import TextStep
from normalization.steps.registry import register_step


@register_step
class RemoveThousandSeparatorsStep(TextStep):
    """Remove thousand separators based on the language config.

    English uses comma (1,234 -> 1234), European languages use period (1.234 -> 1234).
    """

    name = "remove_thousand_separators"

    def __call__(self, text: str, operators: LanguageOperators) -> str:
        sep = re.escape(operators.config.thousand_separator)
        dec = re.escape(operators.config.decimal_separator)
        full = re.compile(rf"(\d){sep}(\d{{3}}(?:{sep}\d{{3}})*(?:{dec}\d+)?)\b")
        simple = re.compile(rf"(\d){sep}(\d{{3}})\b")
        text = full.sub(r"\1\2", text)
        text = simple.sub(r"\1\2", text)
        return text


_COMMA = ","
_DOT = "."
# A number written with dots or commas between its digit groups.
_RE_SEPARATED_NUMBER = re.compile(r"(?<![\d.,])\d+(?:[.,]\d+)+(?!\d)")
_RE_NUMBER_SEPARATOR = re.compile(r"([.,])")
# Digits of a thousands group, and the most digits of the group before the first one.
_THOUSANDS_GROUP_DIGITS = 3
_MAX_LEADING_GROUP_DIGITS = 3
# Groups of a comma list written without spaces ("1,2,3").
_MIN_LIST_GROUPS = 3
_SPACE = " "
# A number written with a space between thousands ("15 000", "1 500 000").
_RE_SPACED_THOUSANDS = re.compile(r"(?<![\d.,])\d{1,3}(?: \d{3})+(?!\d)")


def _are_thousands(groups: list[str]) -> bool:
    return (
        len(groups[0]) <= _MAX_LEADING_GROUP_DIGITS
        and not groups[0].startswith("0")
        and all(len(g) == _THOUSANDS_GROUP_DIGITS for g in groups[1:])
    )


@register_step
class RemoveThousandSeparatorsInEitherConventionStep(TextStep):
    """Remove thousands separators written with a comma or a dot, in any language.

    Each number written with dots or commas between digit groups is read whole,
    by one rule for every language:

    - both a dot and a comma: the last one is the decimal separator, the others
      separate thousands ("1,234.56" and "1.234,56" -> 1234 and 56, written with
      the language's decimal separator);
    - one separator repeated between groups of three digits: thousands, however
      many groups ("$1,200,000,000" -> "$1200000000", "1.000.000" -> "1000000");
    - a lone comma before exactly three digits: thousands ("1,000 pesos" ->
      "1000 pesos"), unless the number starts with 0 ("0,125");
    - a lone separator that is the language's thousands separator, before exactly
      three digits: thousands, as remove_thousand_separators does; where that
      separator is a space, only after a group of one to three digits ("15 000"
      -> "15000", "en 2020 500" unchanged);
    - commas between three groups or more that are not thousands: a list written
      without spaces ("1,2,3" -> "1, 2, 3"), which
      protect_number_separators_keeping_numbers_apart then keeps apart.

    Anything else is left to the decimal and technical steps: a decimal ("3,5",
    "2.5"), an IP address ("192.168.1.1"), a version ("1.2.3").
    """

    name = "remove_thousand_separators_in_either_convention"

    def __call__(self, text: str, operators: LanguageOperators) -> str:
        thousands = operators.config.thousand_separator
        decimal = operators.config.decimal_separator

        def _resolve(match: re.Match) -> str:
            number = match.group(0)
            parts = _RE_NUMBER_SEPARATOR.split(number)
            groups, separators = parts[::2], parts[1::2]
            kinds = set(separators)
            if len(kinds) > 1:
                last = separators[-1]
                if last not in separators[:-1] and _are_thousands(groups[:-1]):
                    return "".join(groups[:-1]) + decimal + groups[-1]
                return number
            (kind,) = kinds
            if _are_thousands(groups) and (
                len(groups) > 2 or kind in (_COMMA, thousands)
            ):
                return "".join(groups)
            if kind == _COMMA and len(groups) >= _MIN_LIST_GROUPS:
                return f"{_COMMA} ".join(groups)
            return number

        text = _RE_SEPARATED_NUMBER.sub(_resolve, text)
        if thousands == _SPACE:
            text = _RE_SPACED_THOUSANDS.sub(
                lambda m: m.group(0).replace(_SPACE, ""), text
            )
        return text
