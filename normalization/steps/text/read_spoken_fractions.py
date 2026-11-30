import re

from normalization.constants.protectors import (
    FRACTION_PLACEHOLDER_PREFIX,
    fraction_placeholder,
)
from normalization.languages.base import LanguageOperators
from normalization.steps.base import TextStep
from normalization.steps.registry import register_step

_FRACTION = rf"{FRACTION_PLACEHOLDER_PREFIX}[a-j]+x[a-j]+x"


@register_step
class ReadSpokenFractionsStep(TextStep):
    """Read a spoken fraction as the fraction placeholder restore_fractions writes '3/4'.

    Reads ``operators.config.fraction_denominator_words`` (en 'quarters' -> 4, fr
    'tiers' -> 3, de 'Viertel' -> 4): a number the expansion wrote in digits, then one of
    those words, is a fraction when the number is smaller than the denominator ('3
    quarters' -> '3/4', from 'three quarters'). A fraction word with no number before it
    stays a word (fr 'un quart d'heure', en 'a quarter past'). Then a whole number, a
    word of ``operators.config.fraction_whole_joiners`` and a fraction lose the joiner
    ('29 and 3/4' -> '29 3/4'), as '29¾' is written. Runs after the number expansion.
    None = step is skipped.
    """

    name = "read_spoken_fractions"

    def __init__(self) -> None:
        self._cache: dict[int, tuple[re.Pattern[str], re.Pattern[str] | None]] = {}

    def _patterns(
        self, operators: LanguageOperators
    ) -> tuple[re.Pattern[str], re.Pattern[str] | None]:
        key = id(operators.config)
        if key not in self._cache:
            config = operators.config
            words = sorted(
                config.fraction_denominator_words or {}, key=lambda w: -len(w)
            )
            spoken = re.compile(
                rf"(?<![\w.,])(\d{{1,2}})\s+({'|'.join(re.escape(w) for w in words)})(?!\w)",
                re.IGNORECASE,
            )
            joiners = config.fraction_whole_joiners
            joined = (
                re.compile(
                    rf"(?<![\w.,])(\d+)\s+(?:{'|'.join(re.escape(j) for j in joiners)})\s+"
                    rf"({_FRACTION})",
                    re.IGNORECASE,
                )
                if joiners
                else None
            )
            self._cache[key] = (spoken, joined)
        return self._cache[key]

    def __call__(self, text: str, operators: LanguageOperators) -> str:
        denominators = operators.config.fraction_denominator_words
        if not denominators:
            return text
        lowered = {w.lower(): d for w, d in denominators.items()}
        spoken, joined = self._patterns(operators)

        def _read(match: re.Match[str]) -> str:
            numerator = int(match.group(1))
            denominator = lowered[match.group(2).lower()]
            if not 0 < numerator < denominator:
                return match.group(0)
            return fraction_placeholder(str(numerator), str(denominator))

        text = spoken.sub(_read, text)
        if joined is not None:
            text = joined.sub(r"\1 \2", text)
        return text
