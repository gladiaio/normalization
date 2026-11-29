from normalization.languages.base import LanguageOperators
from normalization.steps.base import TextStep
from normalization.steps.registry import register_step


@register_step
class ExpandContractionsAndShortFormsKeepingRegionalSpellingsStep(TextStep):
    """Expand contractions and short forms, and leave a word's regional spelling as it
    is.

    Same as expand_contractions_and_short_forms, except that no word is respelled from
    the words around it: pt 'equipe' and 'controle' stay as written after any word
    ('a equipe', 'era equipe'), where expand_contractions_and_short_forms writes them
    'equipa' and 'controlo' after a determiner or a preposition only, so one noun came
    out in two spellings. Delegates to
    operators.expand_contractions_and_short_forms_keeping_regional_spellings().
    """

    name = "expand_contractions_and_short_forms_keeping_regional_spellings"

    def __call__(self, text: str, operators: LanguageOperators) -> str:
        return operators.expand_contractions_and_short_forms_keeping_regional_spellings(
            text
        )
