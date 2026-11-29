import re

from normalization.constants.protectors import ordinal_placeholder
from normalization.languages.base import LanguageConfig, LanguageOperators
from normalization.languages.german.clock_times import (
    CLOCK_DOTTED_TIME_PREPOSITIONS,
    CLOCK_HOUR_WORDS,
    CLOCK_MINUTES_BEFORE_HOUR,
    CLOCK_NAMED_HOURS,
    CLOCK_RANGE_ENDS,
    CLOCK_RANGE_STARTS,
    CLOCK_TIME_PREPOSITIONS,
    CLOCK_TIME_WORDS_AFTER,
    MEASURE_WORDS,
)
from normalization.languages.german.number_normalizer import GermanNumberNormalizer
from normalization.languages.german.ordinals import (
    CANONICAL_SUFFIX,
    DOTTED_ORDINAL_WORDS_AFTER,
    DOTTED_ORDINAL_WORDS_BEFORE,
    ORDINAL_SUFFIXES,
    SPELLED_ORDINALS,
)
from normalization.languages.german.replacements import (
    GERMAN_REPLACEMENTS,
    GERMAN_REPLACEMENTS_KEEPING_STANDARD_WORDS,
)
from normalization.languages.german.roman_numerals import (
    NUMERAL_NOUNS,
    REGNAL_ARTICLES,
    REGNAL_NAMES,
    REGNAL_ORDINAL_MAX,
    REGNAL_SPELLED_ORDINALS,
    ROMAN_SHAPED_WORDS,
)
from normalization.languages.german.sentence_replacements import (
    GERMAN_SENTENCE_REPLACEMENTS,
)
from normalization.languages.registry import register_language

_GERMAN_DIGIT_WORDS: dict[str, str] = {
    "null": "0",
    "ein": "1",
    "eins": "1",
    "zwei": "2",
    "drei": "3",
    "vier": "4",
    "fünf": "5",
    "sechs": "6",
    "sieben": "7",
    "acht": "8",
    "neun": "9",
}

GERMAN_CONFIG = LanguageConfig(
    # gladia-5 (read_spoken_fractions): the words that say a fraction's denominator
    # after a number, and the word between a whole number and its fraction.
    fraction_denominator_words={"Viertel": 4, "Drittel": 3, "Achtel": 8},
    fraction_whole_joiners=["und"],
    numeral_nouns=NUMERAL_NOUNS,
    regnal_names=REGNAL_NAMES,
    roman_shaped_words=ROMAN_SHAPED_WORDS,
    regnal_ordinal_max=REGNAL_ORDINAL_MAX,
    regnal_articles=REGNAL_ARTICLES,
    regnal_spelled_ordinals=REGNAL_SPELLED_ORDINALS,
    code="de",
    clock_range_starts=CLOCK_RANGE_STARTS,
    clock_range_ends=CLOCK_RANGE_ENDS,
    clock_time_prepositions=CLOCK_TIME_PREPOSITIONS,
    clock_dotted_time_prepositions=CLOCK_DOTTED_TIME_PREPOSITIONS,
    measure_words=MEASURE_WORDS,
    clock_time_words_after=CLOCK_TIME_WORDS_AFTER,
    clock_hour_words=CLOCK_HOUR_WORDS,
    clock_named_hours=CLOCK_NAMED_HOURS,
    clock_minutes_before_hour=CLOCK_MINUTES_BEFORE_HOUR,
    decimal_separator=",",
    decimal_word="komma",
    thousand_separator=".",
    reads_years_said_in_pairs=True,
    symbols_to_words={
        "@": "at",
        ".": "punkt",
        "+": "plus",
        "=": "gleich",
        ">": "größer als",
        "<": "kleiner als",
        "°": "grad",
        "°C": "grad celsius",
        "°F": "grad fahrenheit",
        "%": "prozent",
    },
    currency_symbol_to_word={
        "€": "euros",
        "$": "dollars",
        "£": "pounds",
        "¢": "cents",
        "¥": "yens",
    },
    # gladia-4's currency words: German says "1 Euro" and "5 Euro", "5 Pfund".
    currency_words={
        "EUR": ("euro", "euro"),
        "USD": ("dollar", "dollar"),
        "GBP": ("pfund", "pfund"),
        "JPY": ("yen", "yen"),
        "CHF": ("franken", "franken"),
        "INR": ("rupie", "rupien"),
        "RUB": ("rubel", "rubel"),
        "CENT": ("cent", "cent"),
    },
    currency_word_variants={"euros": "EUR", "dollars": "USD", "cents": "CENT"},
    currency_subunit_words=["cent", "cents", "rappen"],
    currency_and_words=["und"],
    filler_words=["äh", "ähm", "hm", "also", "naja", "halt"],
    # Read by remove_hesitation_sounds (gladia-4): sounds that are never a word.
    # Not "halt", "also", "naja", or "eh" (anyway).
    hesitation_sounds=["äh", "ähm", "öh", "öhm", "ehm", "hm", "mm", "mhm"],
    sentence_replacements=GERMAN_SENTENCE_REPLACEMENTS,
    digit_words=_GERMAN_DIGIT_WORDS,
    number_words=[
        *_GERMAN_DIGIT_WORDS,
        "zehn",
        "elf",
        "zwölf",
        "dreizehn",
        "vierzehn",
        "fünfzehn",
        "sechzehn",
        "siebzehn",
        "achtzehn",
        "neunzehn",
        "zwanzig",
        "dreißig",
        "vierzig",
        "fünfzig",
        "sechzig",
        "siebzig",
        "achtzig",
        "neunzig",
        "hundert",
        "tausend",
        "million",
        "millionen",
        "milliarde",
        "milliarden",
        "billion",
        "billionen",
    ],
    plus_word="plus",
    digit_ordinal_suffixes=ORDINAL_SUFFIXES,
    dotted_ordinal_words_after=DOTTED_ORDINAL_WORDS_AFTER,
    dotted_ordinal_words_before=DOTTED_ORDINAL_WORDS_BEFORE,
    canonical_ordinal_suffix=CANONICAL_SUFFIX,
    spelled_ordinals=SPELLED_ORDINALS,
    degree_words={
        "°": ("grad", "grad"),
        "°C": ("grad celsius", "grad celsius"),
        "°F": ("grad fahrenheit", "grad fahrenheit"),
    },
    spoken_symbols={
        "-": "minus",
        "×": "mal",
        "÷": "geteilt durch",
        "±": "plus minus",
        "≥": "größer gleich",
        "≤": "kleiner gleich",
        "~": "etwa",
        "&": "und",
    },
    # ä, ö and ü are letters of their own: 'schön' is not 'schon'. ß is lowered to 'ss'.
    kept_letters="äöü",
    joined_hyphen_prefixes=["e"],
    joined_hyphen_compounds=[
        "make-up",
        "start-up",
        "t-shirt",
        "check-in",
        "log-in",
    ],
    joined_gender_suffixes=["innen", "in"],
)


# A period before a space or the end of the text, hidden from alpha2digit during
# expand_written_numbers_protecting_ordinals. The space keeps the word before it whole.
_RE_SENTENCE_PERIOD = re.compile(r"\.(?=\s|$)")
_HIDDEN_PERIOD = " \u01c2"
_RE_WRITTEN_ORDINAL = re.compile(r"(?<![\w.,])(\d+)\.(?!\d)")


@register_language
class GermanOperators(LanguageOperators):
    def __init__(self):
        super().__init__(GERMAN_CONFIG)
        self._number_normalizer = GermanNumberNormalizer()

    def get_word_replacements(self) -> dict[str, str]:
        return GERMAN_REPLACEMENTS

    def get_word_replacements_keeping_standard_words(self) -> dict[str, str]:
        return GERMAN_REPLACEMENTS_KEEPING_STANDARD_WORDS

    def expand_written_numbers(self, text: str) -> str:
        return self._number_normalizer(text)

    def expand_written_numbers_protecting_ordinals(self, text: str) -> str:
        """Like expand_written_numbers, with each ordinal it reads as an ordinal placeholder.

        alpha2digit writes a spelled ordinal as "N." ("dritten" -> "3."), like a
        cardinal before a period ("drei." -> "3."). Periods already in the text are
        hidden behind a spaced mark first, so every "N." alpha2digit writes is an
        ordinal; the marks are put back as periods afterwards, apart from a number before
        them.
        """
        text = self.join_years_said_in_pairs(text)
        text = _RE_SENTENCE_PERIOD.sub(_HIDDEN_PERIOD, text)
        text = self._number_normalizer(text)
        text = _RE_WRITTEN_ORDINAL.sub(lambda m: ordinal_placeholder(m.group(1)), text)
        # A period back after a number ("drei." -> "3 .") is kept apart from it, so
        # protect_digit_ordinals does not read the cardinal as an ordinal.
        text = text.replace(_HIDDEN_PERIOD, " .")
        return re.sub(r"(?<=\D) \.", ".", text)
