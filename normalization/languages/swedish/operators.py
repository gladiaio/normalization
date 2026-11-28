from normalization.languages.base import LanguageConfig, LanguageOperators
from normalization.languages.registry import register_language
from normalization.languages.swedish.clock_times import (
    CLOCK_FULL_HOUR_CUES,
    CLOCK_MINUTES_BEFORE_HOUR,
    CLOCK_RANGE_ENDS,
    CLOCK_RANGE_STARTS,
    CLOCK_TIME_WORDS_BEFORE,
)
from normalization.languages.swedish.number_normalizer import SwedishNumberNormalizer
from normalization.languages.swedish.ordinals import (
    CANONICAL_SUFFIX,
    CANONICAL_SUFFIX_BY_ENDING,
    ORDINAL_SUFFIXES,
    SPELLED_ORDINALS,
)
from normalization.languages.swedish.roman_numerals import (
    NUMERAL_NOUNS,
    REGNAL_ARTICLES,
    REGNAL_NAMES,
    REGNAL_ORDINAL_MAX,
    REGNAL_SPELLED_ORDINALS,
    ROMAN_SHAPED_WORDS,
)

_SWEDISH_DIGIT_WORDS: dict[str, str] = {
    "noll": "0",
    "ett": "1",
    "en": "1",
    "två": "2",
    "tre": "3",
    "fyra": "4",
    "fem": "5",
    "sex": "6",
    "sju": "7",
    "åtta": "8",
    "nio": "9",
}

SWEDISH_CONFIG = LanguageConfig(
    numeral_nouns=NUMERAL_NOUNS,
    regnal_names=REGNAL_NAMES,
    roman_shaped_words=ROMAN_SHAPED_WORDS,
    regnal_ordinal_max=REGNAL_ORDINAL_MAX,
    regnal_articles=REGNAL_ARTICLES,
    regnal_spelled_ordinals=REGNAL_SPELLED_ORDINALS,
    code="sv",
    clock_range_starts=CLOCK_RANGE_STARTS,
    clock_range_ends=CLOCK_RANGE_ENDS,
    clock_time_words_before=CLOCK_TIME_WORDS_BEFORE,
    clock_full_hour_cues=CLOCK_FULL_HOUR_CUES,
    clock_minutes_before_hour=CLOCK_MINUTES_BEFORE_HOUR,
    decimal_separator=",",
    decimal_word="komma",
    thousand_separator=" ",
    reads_years_said_in_pairs=True,
    symbols_to_words={
        "@": "snabel a",
        ".": "punkt",
        "+": "plus",
        "=": "är lika med",
        ">": "större än",
        "<": "mindre än",
        "°": "grader",
        "°C": "grader celsius",
        "°F": "grader fahrenheit",
        "%": "procent",
    },
    currency_symbol_to_word={
        "€": "euros",
        "$": "dollars",
        "£": "pounds",
        "¢": "cent",
        "¥": "yens",
        "kr": "kronor",
    },
    # gladia-4's currency words: Swedish says "1 krona" and "5 kronor", "5 dollar".
    currency_words={
        "SEK": ("krona", "kronor"),
        "DKK": ("krona", "kronor"),
        "NOK": ("krona", "kronor"),
        "EUR": ("euro", "euro"),
        "USD": ("dollar", "dollar"),
        "GBP": ("pund", "pund"),
        "JPY": ("yen", "yen"),
        "CENT": ("cent", "cent"),
    },
    currency_word_variants={"euros": "EUR", "dollars": "USD", "cents": "CENT"},
    currency_symbols={"kr.": "SEK", "kr": "SEK"},
    currency_subunit_words=["öre", "cent"],
    currency_and_words=["och"],
    filler_words=[
        "eh",
        "äh",
        "öh",
        "hm",
        "hmm",
        "mm",
        "mhm",
        "asså",
        "alltså",
        "liksom",
        "typ",
        "ba",
        "va",
        "nå",
    ],
    digit_words=_SWEDISH_DIGIT_WORDS,
    number_words=[
        *_SWEDISH_DIGIT_WORDS,
        "tio",
        "elva",
        "tolv",
        "tretton",
        "fjorton",
        "femton",
        "sexton",
        "sjutton",
        "arton",
        "aderton",
        "nitton",
        "tjugo",
        "trettio",
        "fyrtio",
        "femtio",
        "sextio",
        "sjuttio",
        "åttio",
        "attio",
        "nittio",
        "hundra",
        "tusen",
        "miljon",
        "miljoner",
        "miljard",
        "miljarder",
        "biljon",
        "biljoner",
    ],
    plus_word="plus",
    digit_ordinal_suffixes=ORDINAL_SUFFIXES,
    canonical_ordinal_suffix=CANONICAL_SUFFIX,
    canonical_ordinal_suffix_by_ending=CANONICAL_SUFFIX_BY_ENDING,
    spelled_ordinals=SPELLED_ORDINALS,
    degree_words={
        "°": ("grad", "grader"),
        "°C": ("grad celsius", "grader celsius"),
        "°F": ("grad fahrenheit", "grader fahrenheit"),
    },
    spoken_symbols={
        "-": "minus",
        "×": "gånger",
        "÷": "delat med",
        "±": "plus minus",
        "≥": "större än eller lika med",
        "≤": "mindre än eller lika med",
        "~": "cirka",
        "&": "och",
    },
    # å, ä and ö are letters of the Swedish alphabet: 'höra' is not 'hora'.
    kept_letters="åäö",
    joined_hyphen_prefixes=["e"],
)


@register_language
class SwedishOperators(LanguageOperators):
    def __init__(self) -> None:
        super().__init__(SWEDISH_CONFIG)
        self._number_normalizer = SwedishNumberNormalizer(
            SWEDISH_CONFIG.currency_symbol_to_word,
        )
        # gladia-4 writes currency symbols with convert_currency_symbols_to_words, after
        # the whole amount, and agrees the word with it: its expansion leaves them.
        self._number_normalizer_leaving_currency = SwedishNumberNormalizer()

    def expand_written_numbers(self, text: str) -> str:
        """Convert Swedish spelled-out numbers to digits (e.g. tjugo fem → 25)."""
        return self._number_normalizer(text)

    def expand_written_numbers_protecting_ordinals(self, text: str) -> str:
        """Like expand_written_numbers, leaving currency symbols to gladia-4's currency
        steps."""
        return self._number_normalizer_leaving_currency(
            self.join_years_said_in_pairs(text)
        )

    def get_word_replacements(self) -> dict[str, str]:
        from normalization.languages.swedish.replacements import SWEDISH_REPLACEMENTS

        return SWEDISH_REPLACEMENTS
