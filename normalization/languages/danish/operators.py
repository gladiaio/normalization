import re

from normalization.languages.base import LanguageConfig, LanguageOperators
from normalization.languages.danish.number_normalizer import DanishNumberNormalizer
from normalization.languages.danish.ordinals import CANONICAL_SUFFIX, ORDINAL_SUFFIXES
from normalization.languages.danish.sentence_replacements import (
    DANISH_SENTENCE_REPLACEMENTS,
    DANISH_SENTENCE_REPLACEMENTS_KEEPING_STANDARD_WORDS,
)
from normalization.languages.registry import register_language

_DANISH_DIGIT_WORDS: dict[str, str] = {
    "nul": "0",
    "en": "1",
    "et": "1",
    "to": "2",
    "tre": "3",
    "fire": "4",
    "fem": "5",
    "seks": "6",
    "syv": "7",
    "otte": "8",
    "ni": "9",
}

DANISH_CONFIG = LanguageConfig(
    code="da",
    decimal_separator=",",
    decimal_word="komma",
    thousand_separator=".",
    symbols_to_words={
        "@": "snabel a",
        ".": "punktum",
        "+": "plus",
        "=": "er lig med",
        ">": "større end",
        "<": "mindre end",
        "°": "grader",
        "°C": "grader celsius",
        "°F": "grader fahrenheit",
        "%": "procent",
    },
    currency_symbol_to_word={
        "€": "euro",
        "$": "dollar",
        "£": "pund",
        "¢": "cent",
        "¥": "yen",
        "kr": "kroner",
    },
    filler_words=[
        # Post-diacritics forms: remove_diacritics runs before remove_filler_words,
        # so ø→o and å→a conversions have already happened at match time.
        # "ohm" (from "øhm") is intentionally excluded: after diacritics removal it
        # collides with the SI unit "ohm", which would be silently deleted in phrases
        # like "modstanden er 10 ohm".
        "oh",  # from "øh"
        "hm",
        "hmm",
        "mm",
        "mhm",
        "altsa",  # from "altså"
        "na",  # from "nå"
    ],
    digit_words=_DANISH_DIGIT_WORDS,
    number_words=[
        *_DANISH_DIGIT_WORDS,
        "ti",
        "elleve",
        "tolv",
        "tretten",
        "fjorten",
        "femten",
        "seksten",
        "sytten",
        "atten",
        "nitten",
        "tyve",
        "tredive",
        "tredve",
        "fyrre",
        "halvtreds",
        "tres",
        "halvfjerds",
        "firs",
        "halvfems",
        "hundrede",
        "tusind",
        "tusinde",
        "million",
        "millioner",
        "milliard",
        "milliarder",
        "billion",
        "billioner",
    ],
    plus_word="plus",
    sentence_replacements=DANISH_SENTENCE_REPLACEMENTS,
    sentence_replacements_keeping_standard_words=(
        DANISH_SENTENCE_REPLACEMENTS_KEEPING_STANDARD_WORDS
    ),
    digit_ordinal_suffixes=ORDINAL_SUFFIXES,
    canonical_ordinal_suffix=CANONICAL_SUFFIX,
)

# Short forms read by expand_contractions_and_short_forms (gladia-4) only. The word
# table of gladia-4 leaves "ha", "mia", "maks" and "bla" alone ("jeg vil ha det", the
# names Mia and Maks, "bla bla"): they are abbreviations only next to a number, or
# written with their dots. "en"/"et" are left out of the numbers: "en ha" is rare and
# "en" is mostly the article.
_NUMBER = "|".join(
    sorted(
        (
            re.escape(w)
            for w in DANISH_CONFIG.number_words or []
            if w not in ("en", "et")
        ),
        key=lambda w: len(w),
        reverse=True,
    )
)
_RE_AFTER_NUMBER = re.compile(
    rf"\b(\d+|{_NUMBER})\s+(ha|mia)\b\.?(?!\w)", re.IGNORECASE
)
_AFTER_NUMBER_TO_WORD = {"ha": "hektar", "mia": "milliard"}
_RE_MAKS_BEFORE_NUMBER = re.compile(
    rf"\bmaks\b\.?(?=\s+(?:\d|(?:{_NUMBER})\b))", re.IGNORECASE
)
_RE_BL_A = re.compile(r"\bbl\.\s?a\.(?!\w)", re.IGNORECASE)


@register_language
class DanishOperators(LanguageOperators):
    def __init__(self) -> None:
        super().__init__(DANISH_CONFIG)
        self._number_normalizer = DanishNumberNormalizer(
            DANISH_CONFIG.currency_symbol_to_word,
        )
        self._protecting_ordinals_number_normalizer = DanishNumberNormalizer(
            DANISH_CONFIG.currency_symbol_to_word,
            protect_ordinals=True,
            read_compound_numbers=True,
        )

    def expand_written_numbers(self, text: str) -> str:
        """Convert Danish spelled-out numbers to digits (e.g. en og tyve → 21)."""
        return self._number_normalizer(text)

    def expand_written_numbers_protecting_ordinals(self, text: str) -> str:
        """Like expand_written_numbers, with each ordinal as an ordinal placeholder
        ("første" → the placeholder of 1, which restore_ordinals writes "1.")."""
        return self._protecting_ordinals_number_normalizer(text)

    def expand_contractions_and_short_forms(self, text: str) -> str:
        """expand_contractions, plus the abbreviations that are also words.

        "ha" and "mia" after a number ("5 ha" -> "5 hektar", "3 mia." -> "3 milliard"),
        "maks" before a number ("maks 50" -> "maksimum 50") and "bl.a." with its dots
        ("blandt andet"). Elsewhere they are words or names and stay as they are.
        """
        text = _RE_BL_A.sub("blandt andet", text)
        text = _RE_AFTER_NUMBER.sub(
            lambda m: f"{m.group(1)} {_AFTER_NUMBER_TO_WORD[m.group(2).lower()]}", text
        )
        text = _RE_MAKS_BEFORE_NUMBER.sub("maksimum", text)
        return self.expand_contractions(text)

    def get_word_replacements(self) -> dict[str, str]:
        from normalization.languages.danish.replacements import DANISH_REPLACEMENTS

        return DANISH_REPLACEMENTS

    def get_word_replacements_keeping_standard_words(self) -> dict[str, str]:
        from normalization.languages.danish.replacements import (
            DANISH_REPLACEMENTS_KEEPING_STANDARD_WORDS,
        )

        return DANISH_REPLACEMENTS_KEEPING_STANDARD_WORDS
