from normalization.languages.base import LanguageConfig, LanguageOperators
from normalization.languages.danish.clock_times import (
    CLOCK_FULL_HOUR_CUES,
    CLOCK_MINUTES_BEFORE_HOUR,
    CLOCK_RANGE_ENDS,
    CLOCK_RANGE_STARTS,
    CLOCK_TIME_WORDS_BEFORE,
)
from normalization.languages.danish.number_normalizer import DanishNumberNormalizer
from normalization.languages.danish.ordinals import CANONICAL_SUFFIX, ORDINAL_SUFFIXES
from normalization.languages.danish.roman_numerals import (
    NUMERAL_NOUNS,
    REGNAL_ARTICLES,
    REGNAL_NAMES,
    REGNAL_ORDINAL_MAX,
    REGNAL_SPELLED_ORDINALS,
    ROMAN_SHAPED_WORDS,
)
from normalization.languages.danish.sentence_replacements import (
    DANISH_SENTENCE_REPLACEMENTS,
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
    numeral_nouns=NUMERAL_NOUNS,
    regnal_names=REGNAL_NAMES,
    roman_shaped_words=ROMAN_SHAPED_WORDS,
    regnal_ordinal_max=REGNAL_ORDINAL_MAX,
    regnal_articles=REGNAL_ARTICLES,
    regnal_spelled_ordinals=REGNAL_SPELLED_ORDINALS,
    code="da",
    clock_range_starts=CLOCK_RANGE_STARTS,
    clock_range_ends=CLOCK_RANGE_ENDS,
    clock_time_words_before=CLOCK_TIME_WORDS_BEFORE,
    clock_full_hour_cues=CLOCK_FULL_HOUR_CUES,
    clock_minutes_before_hour=CLOCK_MINUTES_BEFORE_HOUR,
    decimal_separator=",",
    decimal_word="komma",
    thousand_separator=".",
    reads_years_said_in_pairs=True,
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
    # gladia-4's currency words: Danish says "1 krone" and "5 kroner", "5 dollar".
    currency_words={
        "DKK": ("krone", "kroner"),
        "NOK": ("krone", "kroner"),
        "SEK": ("krone", "kroner"),
        "EUR": ("euro", "euro"),
        "USD": ("dollar", "dollar"),
        "GBP": ("pund", "pund"),
        "JPY": ("yen", "yen"),
        "CENT": ("cent", "cent"),
    },
    currency_word_variants={"euros": "EUR", "dollars": "USD", "cents": "CENT"},
    currency_symbols={"kr.": "DKK", "kr": "DKK"},
    currency_subunit_words=["øre", "cent"],
    currency_and_words=["og"],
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
    digit_ordinal_suffixes=ORDINAL_SUFFIXES,
    canonical_ordinal_suffix=CANONICAL_SUFFIX,
    degree_words={
        "°": ("grad", "grader"),
        "°C": ("grad celsius", "grader celsius"),
        "°F": ("grad fahrenheit", "grader fahrenheit"),
    },
    spoken_symbols={
        "-": "minus",
        "×": "gange",
        "÷": "divideret med",
        "±": "plus minus",
        "≥": "større end eller lig med",
        "≤": "mindre end eller lig med",
        "~": "cirka",
        "&": "og",
    },
    # æ, ø and å are letters of the Danish alphabet: 'hår' (hair) is not 'har' (has).
    kept_letters="æøå",
    joined_hyphen_prefixes=["e"],
)


@register_language
class DanishOperators(LanguageOperators):
    def __init__(self) -> None:
        super().__init__(DANISH_CONFIG)
        self._number_normalizer = DanishNumberNormalizer(
            DANISH_CONFIG.currency_symbol_to_word,
        )
        # gladia-4 writes currency symbols with convert_currency_symbols_to_words, after
        # the whole amount, and agrees the word with it: this expansion leaves them.
        self._protecting_ordinals_number_normalizer = DanishNumberNormalizer(
            None,
            protect_ordinals=True,
        )

    def expand_written_numbers(self, text: str) -> str:
        """Convert Danish spelled-out numbers to digits (e.g. en og tyve → 21)."""
        return self._number_normalizer(text)

    def expand_written_numbers_protecting_ordinals(self, text: str) -> str:
        """Like expand_written_numbers, with each ordinal as an ordinal placeholder
        ("første" → the placeholder of 1, which restore_ordinals writes "1.")."""
        return self._protecting_ordinals_number_normalizer(
            self.join_years_said_in_pairs(text)
        )

    def get_word_replacements(self) -> dict[str, str]:
        from normalization.languages.danish.replacements import DANISH_REPLACEMENTS

        return DANISH_REPLACEMENTS
