import re

from normalization.languages.base import (
    LanguageConfig,
    LanguageOperators,
)
from normalization.languages.dutch.clock_times import (
    CLOCK_HOUR_WORDS,
    CLOCK_MINUTES_BEFORE_HOUR,
    CLOCK_NAMED_HOURS,
    CLOCK_RANGE_ENDS,
    CLOCK_RANGE_STARTS,
    CLOCK_TIME_PREPOSITIONS,
    CLOCK_TIME_WORDS_AFTER,
)
from normalization.languages.dutch.number_normalizer import DutchNumberNormalizer
from normalization.languages.dutch.ordinals import (
    CANONICAL_SUFFIX,
    ORDINAL_SUFFIXES,
    SPELLED_ORDINALS,
)
from normalization.languages.dutch.roman_numerals import (
    NUMERAL_NOUNS,
    REGNAL_ARTICLES,
    REGNAL_NAMES,
    REGNAL_ORDINAL_MAX,
    REGNAL_SPELLED_ORDINALS,
    ROMAN_SHAPED_WORDS,
)
from normalization.languages.dutch.sentence_replacements import (
    DUTCH_SENTENCE_REPLACEMENTS,
)
from normalization.languages.registry import register_language

# Flemish apostrophe clitics (straight or typographic apostrophe). (?<!\w) avoids
# English-style possessives (e.g. Jan's) where the apostrophe follows a letter.
_APOST = r"['\u2019]"
_TEMPORAL_S_AFTER = (
    r"ochtends|morgens|middags|namiddags|avonds|nachts|"
    r"zaterdags|zondags|weekend|weekends"
)
_RE_TEMPORAL_S = re.compile(
    rf"(?<!\w){_APOST}s(\s+)({_TEMPORAL_S_AFTER})\b",
    re.IGNORECASE,
)
_RE_CLITIC_S = re.compile(rf"(?<!\w){_APOST}s\b", re.IGNORECASE)
_RE_CLITIC_TRNKM = re.compile(rf"(?<!\w){_APOST}([trnkm])\b", re.IGNORECASE)

_CLITIC_LETTER_TO_WORD = {
    "t": "het",
    "r": "er",
    "n": "een",
    "k": "ik",
    "m": "hem",
}

_DUTCH_DIGIT_WORDS: dict[str, str] = {
    "nul": "0",
    "een": "1",
    "twee": "2",
    "drie": "3",
    "vier": "4",
    "vijf": "5",
    "zes": "6",
    "zeven": "7",
    "acht": "8",
    "negen": "9",
}

DUTCH_CONFIG = LanguageConfig(
    numeral_nouns=NUMERAL_NOUNS,
    regnal_names=REGNAL_NAMES,
    roman_shaped_words=ROMAN_SHAPED_WORDS,
    regnal_ordinal_max=REGNAL_ORDINAL_MAX,
    regnal_articles=REGNAL_ARTICLES,
    regnal_spelled_ordinals=REGNAL_SPELLED_ORDINALS,
    code="nl",
    clock_range_starts=CLOCK_RANGE_STARTS,
    clock_range_ends=CLOCK_RANGE_ENDS,
    clock_time_prepositions=CLOCK_TIME_PREPOSITIONS,
    clock_time_words_after=CLOCK_TIME_WORDS_AFTER,
    clock_hour_words=CLOCK_HOUR_WORDS,
    clock_named_hours=CLOCK_NAMED_HOURS,
    clock_minutes_before_hour=CLOCK_MINUTES_BEFORE_HOUR,
    decimal_separator=",",
    decimal_word="komma",
    thousand_separator=" ",
    reads_years_said_in_pairs=True,
    symbols_to_words={
        "@": "apenstaartje",
        ".": "punt",
        "+": "plus",
        "=": "gelijk aan",
        ">": "groter dan",
        "<": "kleiner dan",
        "°": "graden",
        "°C": "graden celsius",
        "°F": "graden fahrenheit",
        "%": "procent",
    },
    currency_symbol_to_word={
        "€": "euros",
        "$": "dollars",
        "£": "ponden",
        "¢": "cent",
        "¥": "yens",
    },
    # gladia-4's currency words: Dutch says "1 euro" and "5 euro", "5 pond".
    currency_words={
        "EUR": ("euro", "euro"),
        "USD": ("dollar", "dollar"),
        "GBP": ("pond", "pond"),
        "JPY": ("yen", "yen"),
        "CHF": ("frank", "frank"),
        "CENT": ("cent", "cent"),
    },
    currency_word_variants={
        "euros": "EUR",
        "dollars": "USD",
        "ponden": "GBP",
        "yens": "JPY",
        "cents": "CENT",
    },
    currency_subunit_words=["cent", "cents"],
    currency_and_words=["en"],
    filler_words=[
        "ah",
        "allee",
        "alee",
        "eh",
        "ehm",
        "hé",
        "hè",
        "he",
        "hm",
        "hmm",
        "mm",
        "mmm",
        "mhm",
        "nou",
        "o",
        "oke",
        "okee",
        "oké",
        "uh",
    ],
    sentence_replacements=DUTCH_SENTENCE_REPLACEMENTS,
    digit_words=_DUTCH_DIGIT_WORDS,
    number_words=[
        *_DUTCH_DIGIT_WORDS,
        "tien",
        "elf",
        "twaalf",
        "dertien",
        "veertien",
        "vijftien",
        "zestien",
        "zeventien",
        "achttien",
        "negentien",
        "twintig",
        "dertig",
        "veertig",
        "vijftig",
        "zestig",
        "zeventig",
        "tachtig",
        "negentig",
        "honderd",
        "duizend",
        "miljoen",
        "miljoenen",
        "miljard",
        "miljarden",
        "biljoen",
        "biljoenen",
    ],
    plus_word="plus",
    digit_ordinal_suffixes=ORDINAL_SUFFIXES,
    canonical_ordinal_suffix=CANONICAL_SUFFIX,
    spelled_ordinals=SPELLED_ORDINALS,
    degree_words={
        "°": ("graad", "graden"),
        "°C": ("graad celsius", "graden celsius"),
        "°F": ("graad fahrenheit", "graden fahrenheit"),
    },
    spoken_symbols={
        "-": "min",
        "×": "keer",
        "÷": "gedeeld door",
        "±": "plus of min",
        "≥": "groter dan of gelijk aan",
        "≤": "kleiner dan of gelijk aan",
        "~": "ongeveer",
        "&": "en",
    },
    joined_hyphen_prefixes=["e"],
)


@register_language
class DutchOperators(LanguageOperators):
    def __init__(self):
        super().__init__(DUTCH_CONFIG)
        self._number_normalizer = DutchNumberNormalizer(
            DUTCH_CONFIG.currency_symbol_to_word,
        )
        # gladia-4 writes currency symbols with convert_currency_symbols_to_words, after
        # the whole amount, and agrees the word with it: its expansion leaves them.
        self._number_normalizer_leaving_currency = DutchNumberNormalizer()

    def expand_written_numbers(self, text: str) -> str:
        """Convert Dutch spelled-out numbers to digits (vijf en twintig → 25).

        Uses DutchNumberNormalizer, which normalizes currency symbols and mixed forms
        (3 miljard → drie miljard), then text2num.alpha2digit.
        """
        return self._number_normalizer(text)

    def expand_written_numbers_protecting_ordinals(self, text: str) -> str:
        """Like expand_written_numbers, leaving currency symbols to gladia-4's currency
        steps."""
        return self._number_normalizer_leaving_currency(
            self.join_years_said_in_pairs(text)
        )

    def expand_contractions(self, text: str) -> str:
        def _temporal_sub(m: re.Match[str]) -> str:
            return f"des{m.group(1)}{m.group(2).lower()}"

        text = _RE_TEMPORAL_S.sub(_temporal_sub, text)
        text = _RE_CLITIC_S.sub("is", text)

        def _clitic_sub(m: re.Match[str]) -> str:
            return _CLITIC_LETTER_TO_WORD[m.group(1).lower()]

        text = _RE_CLITIC_TRNKM.sub(_clitic_sub, text)
        return text

    def get_word_replacements(self) -> dict[str, str]:
        from normalization.languages.dutch.replacements import DUTCH_REPLACEMENTS

        return DUTCH_REPLACEMENTS
