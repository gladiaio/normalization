import re

from normalization.languages.arabic.context_number_normalizer import (
    ArabicContextNumberNormalizer,
)
from normalization.languages.arabic.number_normalizer import ArabicNumberNormalizer
from normalization.languages.arabic.replacements import ARABIC_REPLACEMENTS
from normalization.languages.base import LanguageConfig, LanguageOperators
from normalization.languages.registry import register_language

# Short vowels, tanween, shadda, sukun and related marks (U+064B–U+065F) plus
# the superscript alef. Transcripts rarely agree on vocalization, and
# remove_symbols would otherwise turn each mark into a word-splitting space.
_HARAKAT: dict[str, str] = {chr(c): "" for c in range(0x064B, 0x0660)} | {"\u0670": ""}

# Tatweel / kashida: purely typographic letter elongation (عـــربي → عربي).
_TATWEEL: dict[str, str] = {"\u0640": ""}

# Orthographic variants that transcribers and STT engines use interchangeably.
# Folding them is standard practice for Arabic WER scoring.
_LETTER_VARIANTS: dict[str, str] = {
    "أ": "ا",  # alef with hamza above
    "إ": "ا",  # alef with hamza below
    "آ": "ا",  # alef with madda
    "ٱ": "ا",  # alef wasla
    "ؤ": "و",  # waw with hamza above
    "ئ": "ي",  # yeh with hamza above
    "ى": "ي",  # alef maqsura
    "ة": "ه",  # ta marbuta
    "ی": "ي",  # Persian yeh
    "ک": "ك",  # keheh
}

# A hamza before و inside a word is written on a waw (مسؤول, رؤوس), on a yeh
# (مسئول, the usual Egyptian spelling) or on the line (رءوس, يقرءون): grammars give
# these as alternatives when a long ū follows the hamza. fold_spelling_variants
# (gladia-5) writes all three on the waw, which _LETTER_VARIANTS then folds to و, so
# each pair is one word. Harakat may stand around the hamza (مَسْئُول). A ئ before
# another letter (بيئة, هيئة) and a word-final ء (سماء) are not matched, nor a
# hamza before the و of a relative adjective in -وي (مئوية, رئوي, فئوية): there و is
# a consonant, the seat on ي is the only spelling, and the config writes the word
# with that seat folded ("°C" -> "درجه ميويه").
_HAMZA_ON_WAW = "ؤ"
_HARAKAT_CLASS = f"[{''.join(_HARAKAT)}]*"
_RE_HAMZA_BEFORE_WAW = re.compile(
    rf"(?<=\w)({_HARAKAT_CLASS})[ئءؤ](?={_HARAKAT_CLASS}و(?!{_HARAKAT_CLASS}ي))"
)

# Arabic-Indic (U+0660–U+0669) and Eastern Arabic-Indic (U+06F0–U+06F9) digits
# become ASCII so every numeric step sees them; the Arabic decimal/thousands
# separators and percent sign map to the characters those steps expect.
_DIGITS_AND_SEPARATORS: dict[str, str] = (
    {chr(0x0660 + d): str(d) for d in range(10)}
    | {chr(0x06F0 + d): str(d) for d in range(10)}
    | {
        "٫": ".",  # Arabic decimal separator
        "٬": ",",  # Arabic thousands separator
        "٪": "%",  # Arabic percent sign
    }
)

# Digit words for digit-by-digit readings (phone numbers, codes). Only the full
# forms: short forms like ست / سبع are also common nouns.
_ARABIC_DIGIT_WORDS: dict[str, str] = {
    "صفر": "0",
    "واحد": "1",
    "اثنين": "2",
    "اثنان": "2",
    "اتنين": "2",
    "ثلاثه": "3",
    "تلاته": "3",
    "اربعه": "4",
    "خمسه": "5",
    "سته": "6",
    "سبعه": "7",
    "ثمانيه": "8",
    "تمانيه": "8",
    "تسعه": "9",
}

# Words inserted by steps (symbols, currencies, fillers) are written in the
# normalized surface form (no hamza seats, alef maqsura or ta marbuta) so they
# match the rest of the normalized text.
ARABIC_CONFIG = LanguageConfig(
    code="ar",
    decimal_separator=".",
    decimal_word="فاصله",
    thousand_separator=",",
    symbols_to_words={
        "@": "ات",
        ".": "نقطه",
        "+": "زايد",
        "=": "يساوي",
        ">": "اكبر من",
        "<": "اصغر من",
        "°": "درجه",
        "°C": "درجه ميويه",
        "°F": "درجه فهرنهايت",
        "%": "بالميه",
    },
    currency_symbol_to_word={
        "$": "دولار",
        "€": "يورو",
        "£": "جنيه",
        "¥": "ين",
    },
    # gladia-4's currency words, one form after every number: Arabic says the word in
    # the singular, the dual or the plural depending on the number and on how it is
    # spelled, so every form is read as the singular ("خمسة دولارات" -> "5 دولار").
    currency_words={
        "USD": ("دولار", "دولار"),
        "EUR": ("يورو", "يورو"),
        "GBP": ("جنيه", "جنيه"),
        "JPY": ("ين", "ين"),
        "SAR": ("ريال", "ريال"),
        "AED": ("درهم", "درهم"),
    },
    currency_word_variants={
        "دولارات": "USD",
        "دولاران": "USD",
        "دولارين": "USD",
        "دولارا": "USD",
        "جنيهات": "GBP",
        "جنيهان": "GBP",
        "جنيهين": "GBP",
        "جنيها": "GBP",
        "ريالات": "SAR",
        "ريالا": "SAR",
        "دراهم": "AED",
        "درهما": "AED",
    },
    character_replacements={
        **_HARAKAT,
        **_TATWEEL,
        **_LETTER_VARIANTS,
        **_DIGITS_AND_SEPARATORS,
    },
    # "اه" (dialectal "yes") and "امم" ("nations" once alef is folded) are real
    # words, so only the elongated hesitation forms are treated as fillers.
    filler_words=[
        "اهه",
        "اممم",
        "ممم",
    ],
    # Read by remove_hesitation_sounds (gladia-4): sounds that are never a word.
    hesitation_sounds=["اهه", "اممم", "ممم"],
    digit_words=_ARABIC_DIGIT_WORDS,
    # Same vocabulary as digit_words: used by
    # normalize_punctuation_between_number_words so "صفر، خمسة" becomes
    # "صفر خمسة" before convert_digit_word_sequences_to_digits.
    number_words=list(_ARABIC_DIGIT_WORDS),
)


@register_language
class ArabicOperators(LanguageOperators):
    def __init__(self) -> None:
        super().__init__(ARABIC_CONFIG)
        self._number_normalizer = ArabicNumberNormalizer(
            ARABIC_CONFIG.character_replacements
        )
        self._context_number_normalizer = ArabicContextNumberNormalizer(
            ARABIC_CONFIG.character_replacements
        )

    def fold_spelling_variants(self, text: str) -> str:
        """Write a hamza before و on its waw seat (مسئول, رءوس -> مسؤول, رؤوس)."""
        return _RE_HAMZA_BEFORE_WAW.sub(rf"\1{_HAMZA_ON_WAW}", text)

    def expand_written_numbers(self, text: str) -> str:
        """Convert Arabic spelled-out numbers to digits (e.g. خمسة وعشرون → 25)."""
        return self._number_normalizer(text)

    def expand_written_numbers_protecting_ordinals(self, text: str) -> str:
        """gladia-4's number expansion: also reads a number word with its neighbours
        (compound ordinals kept, the dual, glued prefixes, ونصف, homographs; see
        context_number_normalizer). gladia-3's expand_written_numbers is unchanged.
        Arabic ordinals stay words, so no ordinal placeholder is written."""
        return self._context_number_normalizer(text)

    def get_word_replacements(self) -> dict[str, str]:
        return ARABIC_REPLACEMENTS
