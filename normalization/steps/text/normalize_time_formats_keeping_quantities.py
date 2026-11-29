from normalization.languages.base import LanguageOperators
from normalization.steps.base import TextStep
from normalization.steps.registry import register_step


@register_step
class NormalizeTimeFormatsKeepingQuantitiesStep(TextStep):
    """Normalize time formats, leaving quantities that look like a time as they are.

    Same as normalize_numeric_time_formats, except that a language can tell a time from
    a quantity said the same way (ro "la opt zece oameni", "după trei și jumătate de
    ani"), and read a time the same whichever way it is written ("la opt și treizeci",
    "la 8:30"). Delegates to operators.normalize_time_formats_keeping_quantities().
    """

    name = "normalize_time_formats_keeping_quantities"

    def __call__(self, text: str, operators: LanguageOperators) -> str:
        return operators.normalize_time_formats_keeping_quantities(text)
