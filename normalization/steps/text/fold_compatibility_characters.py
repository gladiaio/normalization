import re
import unicodedata

from normalization.languages.base import LanguageOperators
from normalization.steps.base import TextStep
from normalization.steps.registry import register_step

# The ordinal indicators stay: NFKC would turn them into the letters "o" and "a",
# and they mark an ordinal (es "1º", it "2ª") or a degree (es "25 ºC").
_RE_KEPT = re.compile("([ºª])")


@register_step
class FoldCompatibilityCharactersStep(TextStep):
    """Fold compatibility characters to their plain form (NFKC) before any other step.

    Fullwidth digits and punctuation ('１４：３０' -> '14:30'), ligatures ('ﬁ' -> 'fi'),
    superscripts and subscripts ('m²' -> 'm2', 'CO₂' -> 'CO2') and signs such as
    '№' -> 'No' and '℃' -> '°C' are read by the steps after it like their plain
    spelling: the time, decimal and number steps see the plain characters, and
    casefold_text lowers the letters they give. The ordinal indicators 'º' and 'ª'
    are kept. gladia-3 folds them inside remove_symbols, after those steps ran.
    """

    name = "fold_compatibility_characters"

    def __call__(self, text: str, operators: LanguageOperators) -> str:
        if text.isascii():
            return text
        # The kept signs are the odd items of the split: only the text between them folds.
        parts = _RE_KEPT.split(text)
        parts[::2] = [unicodedata.normalize("NFKC", part) for part in parts[::2]]
        return "".join(parts)
