import re

from normalization.languages.base import LanguageOperators
from normalization.steps.base import TextStep
from normalization.steps.registry import register_step


@register_step
class FoldUnitAbbreviationVariantsStep(TextStep):
    """Write each spelling of a unit abbreviation the one way the language reads it.

    Reads ``operators.config.unit_abbreviation_variants`` (da 'km/h' -> 'km/t', which
    the Danish word table reads as 'kilometer i timen'; no and sv 'km/t' -> 'km/h'),
    whatever the case, as a whole token. Runs before protect_unit_slash, which holds
    'km/h' as it is.
    """

    name = "fold_unit_abbreviation_variants"

    def __init__(self) -> None:
        self._cache: dict[int, re.Pattern[str]] = {}

    def __call__(self, text: str, operators: LanguageOperators) -> str:
        variants = operators.config.unit_abbreviation_variants
        if not variants:
            return text
        key = id(operators.config)
        if key not in self._cache:
            ordered = sorted(variants, key=lambda v: len(v), reverse=True)
            self._cache[key] = re.compile(
                rf"(?<![\w/])({'|'.join(re.escape(v) for v in ordered)})(?![\w/])",
                re.IGNORECASE,
            )
        pattern = self._cache[key]
        lowered = {k.lower(): v for k, v in variants.items()}
        return pattern.sub(lambda m: lowered[m.group(1).lower()], text)
