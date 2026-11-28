from normalization.languages.base import LanguageOperators
from normalization.steps.base import TextStep
from normalization.steps.registry import register_step


@register_step
class ExpandContractionsStep(TextStep):
    """Expand contractions (it's -> it is, can't -> cannot).

    Delegates to operators.expand_contractions().
    """

    name = "expand_contractions"

    def __call__(self, text: str, operators: LanguageOperators) -> str:
        return operators.expand_contractions(text)


@register_step
class ExpandContractionsWithoutSlangStep(TextStep):
    """Expand contractions (it's -> it is, can't -> cannot), leaving slang as written.

    Same as expand_contractions, which in English also expands a chat abbreviation or
    a contraction written without its apostrophe, whatever its case, where it is a
    word or an acronym ('500 BC' -> '500 because', 'SOS' -> 'so is', 'the garden
    shed' -> 'the garden she would'). Delegates to
    operators.expand_contractions_without_slang().
    """

    name = "expand_contractions_without_slang"

    def __call__(self, text: str, operators: LanguageOperators) -> str:
        return operators.expand_contractions_without_slang(text)
