"""Italian number normalizer using text2num's alpha2digit.

Converts spelled-out numbers to digits (e.g. venti → 20) and handles
mixed digit+word forms (e.g. 2 cento → due cento) before conversion
so alpha2digit does not misinterpret them.

A post-pass replaces words alpha2digit leaves unconverted in isolation:
- 'uno' → '1'
- 'due' → '2'
"""

import re

from text_to_num import alpha2digit

_RE_MIXED_NUMBER = re.compile(
    r"\b(\d+)\s+(cento|mila?|milioni?|miliardi?)\b",
    re.IGNORECASE,
)

# A number glued to an elided article or preposition ("l'otto marzo", "nell'ottantadue"),
# split off so the number is read alone ("l' 8 marzo", like "l'8 marzo"). Only the number
# words that start with a vowel can be elided onto; "nell'ottobre" is not a number.
_RE_ELIDED_BEFORE_NUMBER = re.compile(
    r"\b((?:l|all|dall|dell|nell|sull|coll|pell|quell)['’])"
    r"(?=(?:undici|otto(?:cento\w*|mila)?|ottant\w+)\b)",
    re.IGNORECASE,
)
# Tens and hundreds elided before a vowel ("vent'anni", "trent'anni", "cent'anni"), read
# as the full number. Not "quattr'occhi", an idiom ("a quattr'occhi", in private).
_ELIDED_NUMERALS = {
    "vent": "venti",
    "trent": "trenta",
    "quarant": "quaranta",
    "cinquant": "cinquanta",
    "sessant": "sessanta",
    "settant": "settanta",
    "ottant": "ottanta",
    "novant": "novanta",
    "cent": "cento",
}
_RE_ELIDED_NUMERAL = re.compile(
    r"\b((?:due|tre|quattro|cinque|sei|sette|otto|nove)?)"
    rf"({'|'.join(_ELIDED_NUMERALS)})['’](?=[aeiouàèéìòù])",
    re.IGNORECASE,
)
# A number of two digits or more before a scale word ("25 mila", "150 milioni"): the
# product, as alpha2digit writes "venticinquemila" (25000). One digit is spelled out and
# read by alpha2digit, as before ("2 mila" -> "due mila" -> 2000).
_SCALES = {"mila": 1_000, "milioni": 1_000_000, "miliardi": 1_000_000_000}
_RE_DIGITS_BEFORE_SCALE = re.compile(
    rf"\b(\d{{2,}})\s+({'|'.join(_SCALES)})\b", re.IGNORECASE
)

_RE_UNO = re.compile(r"\buno\b", re.IGNORECASE)
_RE_DUE = re.compile(r"\bdue\b", re.IGNORECASE)


def _fix_remaining_words(text: str) -> str:
    """Replace number words alpha2digit did not convert."""
    text = _RE_UNO.sub("1", text)
    text = _RE_DUE.sub("2", text)
    return text


class ItalianNumberNormalizer:
    """Convert Italian spelled-out numbers to digits via text2num.alpha2digit.

    Accepts digit_words (word→digit mapping from LanguageConfig) to derive
    the digit→word mapping used for mixed-form pre-passes (e.g. '2 cento' → 'due cento').
    """

    def __init__(
        self, digit_words: dict[str, str], read_elided_numbers: bool = False
    ) -> None:
        """``read_elided_numbers`` (gladia-4 only) also reads a number after an elided
        article ("l'otto marzo"), an elided numeral ("vent'anni") and a number of two
        digits or more before "mila", "milioni" or "miliardi" ("25 mila")."""
        self._digit_to_word = {v: k for k, v in digit_words.items()}
        self._read_elided_numbers = read_elided_numbers

    def _normalize_mixed_numbers(self, text: str) -> str:
        """Convert '2 cento' → 'due cento' so alpha2digit yields 200, not '2 100'."""

        def replace(match: re.Match) -> str:
            number = match.group(1)
            multiplier = match.group(2)
            if len(number) == 1 and number in self._digit_to_word:
                return f"{self._digit_to_word[number]} {multiplier}"
            return match.group(0)

        return _RE_MIXED_NUMBER.sub(replace, text)

    def __call__(self, text: str) -> str:
        if self._read_elided_numbers:
            text = _RE_ELIDED_BEFORE_NUMBER.sub(r"\1 ", text)
            text = _RE_ELIDED_NUMERAL.sub(
                lambda m: f"{m.group(1)}{_ELIDED_NUMERALS[m.group(2).lower()]} ", text
            )
            text = _RE_DIGITS_BEFORE_SCALE.sub(
                lambda m: str(int(m.group(1)) * _SCALES[m.group(2).lower()]), text
            )
        text = self._normalize_mixed_numbers(text)
        text = alpha2digit(text, "it")
        text = _fix_remaining_words(text)
        return text
