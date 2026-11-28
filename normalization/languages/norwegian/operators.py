from normalization.languages.base import LanguageConfig, LanguageOperators
from normalization.languages.norwegian.clock_times import (
    CLOCK_FULL_HOUR_CUES,
    CLOCK_MINUTES_BEFORE_HOUR,
    CLOCK_RANGE_ENDS,
    CLOCK_RANGE_STARTS,
    CLOCK_TIME_WORDS_BEFORE,
)
from normalization.languages.norwegian.number_normalizer import (
    NorwegianNumberNormalizer,
)
from normalization.languages.norwegian.ordinals import (
    CANONICAL_SUFFIX,
    ORDINAL_SUFFIXES,
    SPELLED_ORDINALS,
)
from normalization.languages.registry import register_language

_NORWEGIAN_DIGIT_WORDS: dict[str, str] = {
    "null": "0",
    "en": "1",
    "ett": "1",
    "et": "1",
    "ein": "1",
    "to": "2",
    "tre": "3",
    "fire": "4",
    "fem": "5",
    "seks": "6",
    "sju": "7",
    "syv": "7",
    "åtte": "8",
    "ni": "9",
}

NORWEGIAN_CONFIG = LanguageConfig(
    code="no",
    clock_range_starts=CLOCK_RANGE_STARTS,
    clock_range_ends=CLOCK_RANGE_ENDS,
    clock_time_words_before=CLOCK_TIME_WORDS_BEFORE,
    clock_full_hour_cues=CLOCK_FULL_HOUR_CUES,
    clock_minutes_before_hour=CLOCK_MINUTES_BEFORE_HOUR,
    roman_numerals_uppercase_only=True,
    expand_all_caps_letter_by_letter=False,
    decimal_separator=",",
    decimal_word="komma",
    thousand_separator=" ",
    reads_years_said_in_pairs=True,
    symbols_to_words={
        "@": "krollalfa",
        ".": "punkt",
        "+": "plus",
        "=": "er lik med",
        ">": "storre enn",
        "<": "mindre enn",
        "°": "grader",
        "°C": "grader celsius",
        "°F": "grader fahrenheit",
        "%": "prosent",
    },
    currency_symbol_to_word={
        "€": "euros",
        "$": "dollars",
        "£": "pounds",
        "¢": "cent",
        "¥": "yens",
        "kr": "kroner",
    },
    filler_words=[
        "eh",
        "øh",
        "hm",
        "hmm",
        "mm",
        "mhm",
        "altså",
        "liksom",
        "bare",
        "nå",
        "a",
        "aa",
        "mmm",
    ],
    digit_words=_NORWEGIAN_DIGIT_WORDS,
    number_words=[
        *_NORWEGIAN_DIGIT_WORDS,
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
        "tjue",
        "tyve",
        "tretti",
        "førti",
        "forti",
        "femti",
        "seksti",
        "sytti",
        "åtti",
        "atti",
        "nitti",
        "hundre",
        "tusen",
        "million",
        "millioner",
        "milliard",
        "milliarder",
        "billion",
        "billioner",
    ],
    plus_word="plus",
    digit_ordinal_suffixes=ORDINAL_SUFFIXES,
    canonical_ordinal_suffix=CANONICAL_SUFFIX,
    spelled_ordinals=SPELLED_ORDINALS,
)


@register_language
class NorwegianOperators(LanguageOperators):
    def __init__(self) -> None:
        super().__init__(NORWEGIAN_CONFIG)
        self._number_normalizer = NorwegianNumberNormalizer(
            NORWEGIAN_CONFIG.currency_symbol_to_word,
        )

    def expand_written_numbers(self, text: str) -> str:
        """Convert Norwegian spelled-out numbers to digits (e.g. tjue fem → 25)."""
        return self._number_normalizer(text)

    def get_word_replacements(self) -> dict[str, str]:
        from normalization.languages.norwegian.replacements import (
            NORWEGIAN_REPLACEMENTS,
        )

        return NORWEGIAN_REPLACEMENTS
