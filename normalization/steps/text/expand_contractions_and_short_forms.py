from normalization.languages.base import LanguageOperators
from normalization.steps.base import TextStep
from normalization.steps.registry import register_step


@register_step
class ExpandContractionsAndShortFormsStep(TextStep):
    """Expand contractions and the short forms expand_contractions leaves alone.

    Same as expand_contractions, plus the short forms written with an apostrophe inside
    or after a word, or glued to a number (nl "zo'n" -> "zo een", "foto's" -> "fotos",
    "14u30" -> "14 uur 30"), so a later step does not split them into stray letters.
    Delegates to operators.expand_contractions_and_short_forms().
    """

    name = "expand_contractions_and_short_forms"

    def __call__(self, text: str, operators: LanguageOperators) -> str:
        return operators.expand_contractions_and_short_forms(text)
