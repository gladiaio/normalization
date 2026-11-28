import re
from functools import lru_cache

from normalization.languages.base import LanguageOperators
from normalization.steps.base import TextStep
from normalization.steps.registry import register_step


def _lengthened(sound: str) -> str:
    """Pattern of a sound and its lengthened forms: each letter may repeat ('eh' -> 'e+h+')."""
    return "".join(re.escape(char) + "+" for char in sound)


@lru_cache(maxsize=None)
def _pattern(sounds: tuple[str, ...], units: tuple[str, ...]) -> re.Pattern[str]:
    alternatives = [_lengthened(s) for s in sounds if s not in units]
    # A unit symbol is a hesitation only when no number comes right before it.
    alternatives += [rf"(?<!\d)(?<!\d\s){_lengthened(s)}" for s in sounds if s in units]
    return re.compile(
        r"\b(?:" + "|".join(alternatives) + r")\b[,.]?\s*", flags=re.IGNORECASE
    )


# The sounds of a language without a list of its own: the language-neutral ones.
_NEUTRAL_SOUNDS = LanguageOperators().config.hesitation_sounds or []


@register_step
class RemoveHesitationSoundsStep(TextStep):
    """Remove hesitation sounds (um, euh, äh, øh) and their lengthened forms (ummm, euhhh).

    Reads operators.config.hesitation_sounds, the sounds that are never a word of the
    language, or operators.config.filler_words when a language does not set it, or the
    language-neutral sounds ('hmm', 'eee', 'yyy') when it sets neither. Each
    sound also matches its lengthened forms, each letter repeated ('eh' matches 'ehhh'),
    never a shorter form. Runs before remove_diacritics, on the speaker's spelling, so a
    sound is never matched against a word it folds into (da 'øh', es 'está'). A sound
    listed in operators.config.hesitation_units ('mm') is kept after a number, where it is
    the unit ('5 mm').
    """

    name = "remove_hesitation_sounds"

    def __call__(self, text: str, operators: LanguageOperators) -> str:
        sounds = operators.config.hesitation_sounds
        if sounds is None:
            sounds = operators.config.filler_words or _NEUTRAL_SOUNDS
        if not sounds:
            return text
        pattern = _pattern(tuple(sounds), tuple(operators.config.hesitation_units))
        return pattern.sub("", text)
