import re

from normalization.languages.base import LanguageOperators
from normalization.steps.base import TextStep
from normalization.steps.registry import register_step
from normalization.steps.text.remove_diacritics import RemoveDiacriticsStep
from normalization.steps.text.remove_filler_words import RemoveFillerWordsStep

_FOLD = RemoveDiacriticsStep()
_REMOVE_FILLER_WORDS = RemoveFillerWordsStep()
_RE_FILLER_TAIL = r"\b[,.]?\s*"


@register_step
class RemoveFillerWordsMatchingFoldedWordsStep(TextStep):
    """Remove filler words, matching each word in its fully folded form.

    The filler lists are matched against text that remove_diacritics folded, so they
    are written folded (da 'oh' for 'øh'). In a language whose letters
    remove_diacritics_keeping_letters keeps (``config.kept_letters``), a word is a
    filler when its fully folded form is in the list as written, exactly as with
    remove_filler_words after remove_diacritics: da 'øh' is removed, and an entry
    written with a kept letter (no 'nå') still matches nothing. Without kept letters it
    is remove_filler_words.
    """

    name = "remove_filler_words_matching_folded_words"

    def __call__(self, text: str, operators: LanguageOperators) -> str:
        fillers = operators.config.filler_words
        if not operators.config.kept_letters or not fillers:
            return _REMOVE_FILLER_WORDS(text, operators)
        words = text.split(" ")
        folded = [_FOLD(word, operators) for word in words]
        # Where each folded word starts in the folded text.
        starts, position = [], 0
        for word in folded:
            starts.append(position)
            position += len(word) + 1
        folded_text = " ".join(folded)
        pattern = re.compile(
            r"\b(?:" + "|".join(re.escape(f) for f in fillers) + ")" + _RE_FILLER_TAIL,
            re.IGNORECASE,
        )
        removed: set[int] = set()
        for match in pattern.finditer(folded_text):
            first = starts.index(match.start()) if match.start() in starts else None
            if first is None:
                continue
            end = match.end()
            index = first
            while index < len(folded) and starts[index] + len(folded[index]) <= end:
                removed.add(index)
                index += 1
        return " ".join(word for i, word in enumerate(words) if i not in removed)
