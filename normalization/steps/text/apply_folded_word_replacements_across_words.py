from normalization.languages.base import LanguageOperators
from normalization.steps.base import TextStep
from normalization.steps.registry import register_step
from normalization.steps.word.apply_folded_word_replacements_keeping_standard_words import (
    get_folded_word_table,
)


@register_step
class ApplyFoldedWordReplacementsAcrossWordsStep(TextStep):
    """Apply the word-table entries whose key folds to several words.

    A key written with a hyphen, a slash or an apostrophe (fr "week-end", da "km/t")
    is split into several words by remove_symbols, so no single token of the word
    stage can match it. Reads the table of
    apply_folded_word_replacements_keeping_standard_words, folded like the text, and
    replaces those keys longest first, between spaces. Runs after the folds of
    text_pre, before the word stage.
    """

    name = "apply_folded_word_replacements_across_words"

    def __call__(self, text: str, operators: LanguageOperators) -> str:
        for pattern, replacement in get_folded_word_table(operators).multi:
            text = pattern.sub(replacement, text)
        return text
