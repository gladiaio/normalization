from normalization.languages.base import LanguageOperators
from normalization.steps.base import TextStep
from normalization.steps.registry import register_step


@register_step
class NormalizeTimeFormatsKeepingQuantitiesStep(TextStep):
    """Normalize time formats, leaving quantities that look like a time as they are.

    Same as normalize_numeric_time_formats, except in a language whose clock times
    convert_clock_times reads, telling them from the quantities said the same way (ro
    "la opt zece oameni", "după trei și jumătate de ani"): there it leaves the text as
    it is. Delegates to operators.normalize_time_formats_keeping_quantities().
    """

    name = "normalize_time_formats_keeping_quantities"

    def __call__(self, text: str, operators: LanguageOperators) -> str:
        return operators.normalize_time_formats_keeping_quantities(text)
