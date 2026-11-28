from normalization.languages.base import LanguageOperators
from normalization.steps.base import TextStep
from normalization.steps.registry import register_step


@register_step
class ExpandAbbreviationsAroundNamesStep(TextStep):
    """Expand the abbreviations whose reading depends on the words around them.

    A word table sees one lowercase token and cannot tell "St. Paul" (saint) from
    "Main St." (street), or "Gen. Patton" (general) from "Gen Z". This step reads the
    capitals around the abbreviation, so it runs before casefold_text. Delegates to
    operators.expand_abbreviations_around_names(); no-op for a language without such
    abbreviations.
    """

    name = "expand_abbreviations_around_names"

    def __call__(self, text: str, operators: LanguageOperators) -> str:
        return operators.expand_abbreviations_around_names(text)
