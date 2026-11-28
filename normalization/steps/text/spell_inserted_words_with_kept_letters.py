import re

from normalization.languages.base import LanguageOperators
from normalization.steps.base import TextStep
from normalization.steps.registry import register_step


@register_step
class SpellInsertedWordsWithKeptLettersStep(TextStep):
    """Write the words the restore steps insert with the letters the language keeps.

    The restore steps write config values that earlier presets wrote folded, after
    remove_diacritics ran (ro decimal word 'virgula'). In gladia-4, where
    remove_diacritics_keeping_letters keeps ro 'ă', a spoken 'virgulă' keeps it too,
    so ``operators.config.inserted_word_spellings`` maps the inserted word to that
    spelling ('3,5' -> '3 virgulă 5', like 'trei virgulă cinci'). Whole words only.
    None = step is skipped.
    """

    name = "spell_inserted_words_with_kept_letters"

    def __call__(self, text: str, operators: LanguageOperators) -> str:
        spellings = operators.config.inserted_word_spellings
        if not spellings:
            return text
        pattern = "|".join(
            re.escape(w) for w in sorted(spellings, key=lambda w: len(w), reverse=True)
        )
        return re.sub(
            rf"(?<!\w)(?:{pattern})(?!\w)", lambda m: spellings[m.group(0)], text
        )
