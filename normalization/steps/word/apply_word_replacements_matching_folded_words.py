from normalization.languages.base import LanguageOperators
from normalization.steps.base import WordStep
from normalization.steps.registry import register_step
from normalization.steps.text.remove_diacritics import RemoveDiacriticsStep
from normalization.steps.word.apply_word_replacements_keeping_standard_words import (
    ApplyWordReplacementsKeepingStandardWordsStep,
)

_FOLD = RemoveDiacriticsStep()
_APPLY_WORD_REPLACEMENTS = ApplyWordReplacementsKeepingStandardWordsStep()


@register_step
class ApplyWordReplacementsMatchingFoldedWordsStep(WordStep):
    """Apply single-word replacements, matching each word in its fully folded form.

    Reads the table of apply_word_replacements_keeping_standard_words (without the
    entries that rewrite a letter or a standard word into another word). The word
    tables are matched against words that remove_diacritics folded. In a language whose
    letters remove_diacritics_keeping_letters keeps (``config.kept_letters``), a word is
    replaced when its fully folded form matches, exactly as after remove_diacritics; a
    word that no entry matches keeps its letters. Without kept letters it is
    apply_word_replacements_keeping_standard_words.
    """

    name = "apply_word_replacements_matching_folded_words"

    def __call__(self, word: str, operators: LanguageOperators) -> str:
        if not operators.config.kept_letters:
            return _APPLY_WORD_REPLACEMENTS(word, operators)
        folded = _FOLD(word, operators)
        replaced = _APPLY_WORD_REPLACEMENTS(folded, operators)
        return word if replaced == folded else replaced
