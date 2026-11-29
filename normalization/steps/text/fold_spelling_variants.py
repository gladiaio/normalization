from normalization.languages.base import LanguageOperators
from normalization.steps.base import TextStep
from normalization.steps.registry import register_step


@register_step
class FoldSpellingVariantsStep(TextStep):
    """Write the spellings of one word that differ by convention one way. Delegates to operators.fold_spelling_variants().

    For the folds that read a letter with its neighbours, which a table of
    single characters (``character_replacements``) cannot do: Arabic writes a
    hamza before ``و`` on its waw seat (``مسئول`` and ``رءوس`` as ``مسؤول``,
    ``رؤوس``); Hindi and Bengali write a nasal consonant before a consonant of its
    class as anusvara (``केन्द्रीय`` -> ``केंद्रीय``); Japanese writes katakana as
    hiragana, expands ``々``, drops a word-final ``ー`` and writes the counter ``ヶ``
    as ``か`` (``コンピューター`` and ``コンピュータ`` -> ``こんぴゅーた``). Runs after the compatibility fold and before
    apply_character_replacements, which folds each seat to its letter. A no-op
    for a language that does not override the operator method.
    """

    name = "fold_spelling_variants"

    def __call__(self, text: str, operators: LanguageOperators) -> str:
        return operators.fold_spelling_variants(text)
