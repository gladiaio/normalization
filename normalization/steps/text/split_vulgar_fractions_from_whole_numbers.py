import re
import unicodedata

from normalization.languages.base import LanguageOperators
from normalization.steps.base import TextStep
from normalization.steps.registry import register_step

_FRACTION_SLASH = "⁄"
# The vulgar fraction characters ("½", "¾", "⅞"), with the numerator, the slash and the
# denominator each stands for ("3/4").
_FRACTIONS: dict[str, str] = {
    c: unicodedata.normalize("NFKC", c).replace(_FRACTION_SLASH, "/")
    for c in map(chr, [*range(0x00BC, 0x00BF), *range(0x2150, 0x215F), 0x2189])
    if unicodedata.name(c, "").startswith("VULGAR FRACTION")
}
_RE_FRACTION = re.compile(rf"(\d?)([{''.join(_FRACTIONS)}])")
_RE_FRACTION_SLASH = re.compile(rf"(?<=\d){_FRACTION_SLASH}(?=\d)")


@register_step
class SplitVulgarFractionsFromWholeNumbersStep(TextStep):
    """Write a vulgar fraction character as its digits and a slash, apart from a whole
    number before it.

    '29¾', '29 ¾' and '29 3/4' are written '29 3/4', and the fraction slash between
    digits ('3⁄4') as '/': protect_fractions then holds '3/4' whole, so the three
    spellings of one number give '29 3/4'. Runs before fold_compatibility_characters, whose NFKC
    turns '29¾' into '293⁄4', where the whole number and the numerator can no longer
    be told apart.
    """

    name = "split_vulgar_fractions_from_whole_numbers"

    def __call__(self, text: str, operators: LanguageOperators) -> str:
        if text.isascii():
            return text
        text = _RE_FRACTION.sub(
            lambda m: (
                f"{m.group(1)} {_FRACTIONS[m.group(2)]}"
                if m.group(1)
                else _FRACTIONS[m.group(2)]
            ),
            text,
        )
        return _RE_FRACTION_SLASH.sub("/", text)
