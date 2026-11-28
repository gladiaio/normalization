import re

from normalization.languages.base import LanguageConfig, LanguageOperators
from normalization.languages.finnish.number_normalizer import FinnishNumberNormalizer
from normalization.languages.registry import register_language

_FINNISH_DIGIT_WORDS: dict[str, str] = {
    "nolla": "0",
    "yksi": "1",
    "kaksi": "2",
    "kolme": "3",
    "neljä": "4",
    "viisi": "5",
    "kuusi": "6",
    "seitsemän": "7",
    "kahdeksan": "8",
    "yhdeksän": "9",
}

FINNISH_CONFIG = LanguageConfig(
    code="fi",
    decimal_separator=",",
    decimal_word="pilkku",
    thousand_separator=" ",
    symbols_to_words={
        "@": "at merkki",
        ".": "piste",
        "+": "plus",
        "=": "yhtä kuin",
        ">": "suurempi kuin",
        "<": "pienempi kuin",
        "°": "astetta",
        "°C": "astetta celsius",
        "°F": "astetta fahrenheit",
        "%": "prosenttia",
    },
    currency_symbol_to_word={
        "€": "euros",
        "$": "dollars",
        "£": "pounds",
        "¢": "cent",
        "¥": "yens",
    },
    filler_words=[
        "eh",
        "öö",
        "hm",
        "hmm",
        "mm",
        "mhm",
        "tota",
        "tuota",
        "niinkun",
        "tavallaan",
        "aha",
        "aa",
    ],
    digit_words=_FINNISH_DIGIT_WORDS,
    number_words=[
        *_FINNISH_DIGIT_WORDS,
        "kymmenen",
        "yksitoista",
        "kaksitoista",
        "kolmetoista",
        "neljätoista",
        "viisitoista",
        "kuusitoista",
        "seitsemäntoista",
        "kahdeksantoista",
        "yhdeksäntoista",
        "kymmentä",
        "sata",
        "sataa",
        "tuhat",
        "tuhatta",
        "miljoona",
        "miljoonaa",
        "miljoonan",
        "miljardi",
        "miljardia",
        "miljardin",
        "biljoona",
        "biljoonaa",
        "biljoonan",
    ],
    plus_word="plus",
)

# The spoken pronouns read by expand_contractions_and_short_forms (gladia-4), before
# remove_diacritics turns "mää" into the noun "maa" (land) and "sä" into "sa".
_RE_SPOKEN_PRONOUN = re.compile(r"(?<!\w)(mää|sä)(?!\w)", re.IGNORECASE)
_SPOKEN_PRONOUN_TO_WORD = {"mää": "minä", "sä": "sinä"}


@register_language
class FinnishOperators(LanguageOperators):
    def __init__(self) -> None:
        super().__init__(FINNISH_CONFIG)
        self._number_normalizer = FinnishNumberNormalizer(
            FINNISH_CONFIG.currency_symbol_to_word,
        )
        self._compound_number_normalizer = FinnishNumberNormalizer(
            FINNISH_CONFIG.currency_symbol_to_word,
            read_compound_numbers=True,
        )

    def expand_written_numbers(self, text: str) -> str:
        """Convert Finnish spelled-out numbers to digits (e.g. kaksi kymmentä viisi → 25)."""
        return self._number_normalizer(text)

    def expand_written_numbers_protecting_ordinals(self, text: str) -> str:
        """The number expansion of gladia-4: expand_written_numbers, plus the numbers
        written as one word and the inflected ones (see read_compound_numbers)."""
        return self._compound_number_normalizer(text)

    def expand_contractions_and_short_forms(self, text: str) -> str:
        """expand_contractions, plus the spoken pronouns "mää" and "sä" ("minä",
        "sinä"), read while their diacritics still tell "mää" from "maa" (land)."""
        text = _RE_SPOKEN_PRONOUN.sub(
            lambda m: _SPOKEN_PRONOUN_TO_WORD[m.group(1).lower()], text
        )
        return self.expand_contractions(text)

    def get_word_replacements(self) -> dict[str, str]:
        from normalization.languages.finnish.replacements import FINNISH_REPLACEMENTS

        return FINNISH_REPLACEMENTS

    def get_word_replacements_keeping_standard_words(self) -> dict[str, str]:
        from normalization.languages.finnish.replacements import (
            FINNISH_REPLACEMENTS_KEEPING_STANDARD_WORDS,
        )

        return FINNISH_REPLACEMENTS_KEEPING_STANDARD_WORDS
