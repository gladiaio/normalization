import re

from normalization.languages.base import LanguageOperators
from normalization.steps.base import TextStep
from normalization.steps.registry import register_step


@register_step
class ApplySentenceLevelReplacementsKeepingStandardWordsStep(TextStep):
    """Apply multi-word phrase replacements, leaving standard words as they are.

    Same as apply_sentence_level_replacements, but reads
    operators.config.sentence_replacements_keeping_standard_words, the table without
    the entries that rewrite a standard word into another word (nl 'checks' ->
    'cheques'). Falls back to operators.config.sentence_replacements when a language
    does not set it. Applies longest match first. No effect when neither is set.
    """

    name = "apply_sentence_level_replacements_keeping_standard_words"

    def __call__(self, text: str, operators: LanguageOperators) -> str:
        replacements = operators.config.sentence_replacements_keeping_standard_words
        if replacements is None:
            replacements = operators.config.sentence_replacements
        if replacements is None:
            # TODO: warn or log when sentence_replacements is not configured for this language
            return text
        for pattern, replacement in sorted(
            replacements.items(), key=lambda x: len(x[0]), reverse=True
        ):
            text = re.sub(
                rf"\b{re.escape(pattern)}\b", replacement, text, flags=re.IGNORECASE
            )
        return text
