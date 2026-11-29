import re

from normalization.languages.base import LanguageOperators
from normalization.steps.base import TextStep
from normalization.steps.registry import register_step


@register_step
class RemoveAcronymPeriodsStep(TextStep):
    """Remove periods from acronyms (U.S.A. -> USA, U.S. -> US)."""

    name = "remove_acronym_periods"

    def __call__(self, text: str, operators: LanguageOperators) -> str:
        text = re.sub(r"\b([A-Z])\.([A-Z])\.([A-Z])\.", r"\1\2\3", text)
        text = re.sub(r"\b([A-Z])\.([A-Z])\.", r"\1\2", text)
        return text


# Two capitals or more, each followed by a period, with no letter or period before.
_RE_DOTTED_CAPITALS = re.compile(r"(?<![\w.])(?:[^\W\d_]\.){2,}")


@register_step
class RemoveAcronymPeriodsAnyLengthStep(TextStep):
    """Remove the periods of an acronym of any length (S.N.C.F. -> SNCF, U.S. -> US).

    Same as remove_acronym_periods, which only joins two or three letters, for any
    number of capitals, of any alphabet ('Ł.K.S.'). Small letters are left as they
    are ('e.g.').
    """

    name = "remove_acronym_periods_any_length"

    def __call__(self, text: str, operators: LanguageOperators) -> str:
        def _join(match: re.Match) -> str:
            letters = match.group(0).replace(".", "")
            return letters if letters.isupper() else match.group(0)

        return _RE_DOTTED_CAPITALS.sub(_join, text)
