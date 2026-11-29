import json
import pkgutil
import re
from typing import cast

import contractions

from normalization.languages.base import LanguageConfig, LanguageOperators
from normalization.languages.english.abbreviations import (
    NUMBER_ABBREVIATION,
    NUMBER_WORD,
    STREET_ABBREVIATION,
    STREET_WORD,
    TITLES_BEFORE_NAMES,
)
from normalization.languages.english.clock_times import (
    CLOCK_FULL_HOUR_WORDS,
    CLOCK_MINUTES_BEFORE_HOUR,
    CLOCK_NAMED_HOURS,
    CLOCK_RANGE_ENDS,
    CLOCK_RANGE_STARTS,
    CLOCK_TIME_PREPOSITIONS,
)
from normalization.languages.english.contraction_readings import (
    ADVERBS_BEFORE_PARTICIPLE,
    PARTICIPLES_AFTER_HAD,
    PARTICIPLES_AFTER_HAS,
)
from normalization.languages.english.number_normalizer import EnglishNumberNormalizer
from normalization.languages.english.replacements import (
    ENGLISH_REPLACEMENTS,
    ENGLISH_REPLACEMENTS_KEEPING_STANDARD_WORDS,
)
from normalization.languages.english.roman_numerals import (
    NUMERAL_NOUNS,
    REGNAL_ARTICLES,
    REGNAL_NAMES,
    REGNAL_ORDINAL_MAX,
    REGNAL_SPELLED_ORDINALS,
    ROMAN_SHAPED_WORDS,
)
from normalization.languages.english.sentence_replacements import (
    ENGLISH_SENTENCE_REPLACEMENTS,
    ENGLISH_SENTENCE_REPLACEMENTS_KEEPING_STANDARD_WORDS,
)
from normalization.languages.english.slang import KEPT_CHAT_SLANG, WORDS_NOT_EXPANDED
from normalization.languages.registry import register_language

# Single digits 1-9 as words: shared by _TIME_WORDS, digit_words, and
# get_compound_minutes() so each word is defined exactly once.
_ONE_TO_NINE: dict[str, str] = {
    "one": "1",
    "two": "2",
    "three": "3",
    "four": "4",
    "five": "5",
    "six": "6",
    "seven": "7",
    "eight": "8",
    "nine": "9",
}

# All spoken time values: clock hours (1-12) and minute-worth values (13-50).
# Covers both o'clock patterns and "eight thirty"-style patterns.
_TIME_WORDS: dict[str, str] = {
    **_ONE_TO_NINE,
    "ten": "10",
    "eleven": "11",
    "twelve": "12",
    "noon": "12",
    "midnight": "12",
    "thirteen": "13",
    "fourteen": "14",
    "fifteen": "15",
    "sixteen": "16",
    "seventeen": "17",
    "eighteen": "18",
    "nineteen": "19",
    "twenty": "20",
    "thirty": "30",
    "forty": "40",
    "fifty": "50",
}

ENGLISH_CONFIG = LanguageConfig(
    # gladia-5 (read_spoken_fractions): the words that say a fraction's denominator
    # after a number, and the word between a whole number and its fraction.
    fraction_denominator_words={
        "quarter": 4,
        "quarters": 4,
        "fourths": 4,
        "thirds": 3,
        "half": 2,
    },
    fraction_whole_joiners=["and"],
    numeral_nouns=NUMERAL_NOUNS,
    regnal_names=REGNAL_NAMES,
    roman_shaped_words=ROMAN_SHAPED_WORDS,
    regnal_ordinal_max=REGNAL_ORDINAL_MAX,
    regnal_articles=REGNAL_ARTICLES,
    regnal_spelled_ordinals=REGNAL_SPELLED_ORDINALS,
    code="en",
    clock_range_starts=CLOCK_RANGE_STARTS,
    clock_range_ends=CLOCK_RANGE_ENDS,
    clock_time_prepositions=CLOCK_TIME_PREPOSITIONS,
    clock_full_hour_words=CLOCK_FULL_HOUR_WORDS,
    clock_named_hours=CLOCK_NAMED_HOURS,
    clock_minutes_before_hour=CLOCK_MINUTES_BEFORE_HOUR,
    decimal_separator=".",
    decimal_word="point",
    thousand_separator=",",
    symbols_to_words={
        "@": "at",
        ".": "dot",
        "+": "plus",
        "=": "equals",
        ">": "greater than",
        "<": "less than",
        "°": "degree",
        "°C": "degree celsius",
        "°F": "degree fahrenheit",
        "%": "percent",
    },
    currency_symbol_to_word={
        "€": "euros",
        "$": "dollars",
        "£": "pounds",
        "¢": "cents",
        "¥": "yens",
    },
    # Read by replace_currency_with_singular_after_one (gladia-4): "$1" -> "1 dollar".
    currency_symbol_to_singular_word={
        "€": "euro",
        "$": "dollar",
        "£": "pound",
        "¢": "cent",
        "¥": "yen",
    },
    # gladia-4's currency words: the singular after 1, the plural after any other number.
    currency_words={
        "EUR": ("euro", "euros"),
        "USD": ("dollar", "dollars"),
        "GBP": ("pound", "pounds"),
        "JPY": ("yen", "yen"),
        "CNY": ("yuan", "yuan"),
        "CHF": ("franc", "francs"),
        "INR": ("rupee", "rupees"),
        "RUB": ("ruble", "rubles"),
        "KRW": ("won", "won"),
        "VND": ("dong", "dong"),
        "ILS": ("shekel", "shekels"),
        "TRY": ("lira", "lira"),
        "UAH": ("hryvnia", "hryvnias"),
        "BRL": ("real", "reais"),
        "PLN": ("zloty", "zlotys"),
        "DKK": ("krone", "kroner"),
        "NOK": ("krone", "kroner"),
        "SEK": ("krona", "kronor"),
        "CENT": ("cent", "cents"),
    },
    # Also ordinary words: read as money only when a symbol or code was written.
    currency_word_homographs=["real", "won", "dong"],
    currency_word_variants={
        "yens": "JPY",
        "rouble": "RUB",
        "roubles": "RUB",
        "liras": "TRY",
        "reals": "BRL",
    },
    currency_subunit_words=["cent", "cents", "penny", "pence", "pennies"],
    currency_and_words=["and"],
    filler_words=[
        "um",
        "uh",
        "uhm",
        "ooh",
        "yeah",
        "yep",
        "yup",
        "hmm",
        "huh",
        "mhm",
        "mm",
        "mmm",
    ],
    # Read by remove_hesitation_sounds (gladia-4): sounds that are never a word.
    # Not "yeah", "yep", "yup", "huh" or "ooh"; not "er", whose lengthened "err" is a verb.
    hesitation_sounds=["um", "uh", "uhm", "erm", "hm", "mm", "mhm"],
    oclock_word="o'clock",
    # Read by spell_oclock_word_as_written (gladia-4): "five oclock" -> "five o'clock".
    oclock_spellings=["oclock"],
    time_words=_TIME_WORDS,
    sentence_replacements=ENGLISH_SENTENCE_REPLACEMENTS,
    sentence_replacements_keeping_standard_words=(
        ENGLISH_SENTENCE_REPLACEMENTS_KEEPING_STANDARD_WORDS
    ),
    # _ONE_TO_NINE (1-9) plus zero and its spoken aliases ("oh", "o").
    digit_words={"zero": "0", "oh": "0", "o": "0", **_ONE_TO_NINE},
    # Full number-word vocabulary used for contextual detection.
    # Reuses _TIME_WORDS (1-50) to avoid repeating every word,
    # then appends zero/aliases and the remaining tens (60-90) and scale words.
    number_words=[
        "zero",
        "oh",
        "o",
        *_TIME_WORDS,  # one … fifty
        "sixty",
        "seventy",
        "eighty",
        "ninety",
        "hundred",
        "thousand",
        "million",
        "billion",
        "trillion",
    ],
    plus_word="plus",
    ordinal_suffixes=["st", "nd", "rd", "th"],
    # Read by restore_ordinals (gladia-4) only: the regnal ordinals ('Henry V') are
    # written as the number expansion writes a spelled ordinal ('fifth' -> '5th').
    canonical_ordinal_suffix="th",
    canonical_ordinal_suffix_by_ending={
        "1": "st",
        "2": "nd",
        "3": "rd",
        "11": "th",
        "12": "th",
        "13": "th",
    },
    am_word="am",
    pm_word="pm",
    degree_words={
        "°": ("degree", "degrees"),
        "°C": ("degree celsius", "degrees celsius"),
        "°F": ("degree fahrenheit", "degrees fahrenheit"),
    },
    spoken_symbols={
        "-": "minus",
        "×": "times",
        "÷": "divided by",
        "±": "plus or minus",
        "≥": "greater than or equal to",
        "≤": "less than or equal to",
        "~": "about",
        "&": "and",
        "#": "sharp",
    },
    joined_hyphen_prefixes=["e", "co", "non", "anti", "micro", "multi"],
    joined_hyphen_compounds=[
        "good-bye",
        "week-end",
        "t-shirt",
        "make-up",
        "start-up",
        "set-up",
        "log-in",
        "on-line",
        "wi-fi",
        "web-site",
    ],
)


# The entries of the library's slang table that gladia-4 expands: its chat slang that
# cannot be a word, and the contractions written without their apostrophe ('dont'),
# less those that are words or acronyms ('shed', 'SOS'). contractions.slang_dict holds
# both; its own data file holds the chat slang alone.
_LIBRARY_CHAT_SLANG: set[str] = set(
    json.loads(pkgutil.get_data("contractions", "data/slang_dict.json") or b"{}")
)
_KEPT_SLANG: dict[str, str] = {
    key.lower(): value
    for key, value in contractions.slang_dict.items()
    if key.lower() not in WORDS_NOT_EXPANDED
    and (key in KEPT_CHAT_SLANG or key not in _LIBRARY_CHAT_SLANG)
}
_RE_KEPT_SLANG = re.compile(
    r"(?<![\w'’])(?:"
    + "|".join(
        re.escape(k) for k in sorted(_KEPT_SLANG, key=lambda k: len(k), reverse=True)
    )
    + r")(?![\w'’])",
    re.IGNORECASE,
)

# A contracted "'s" or "'d" followed by a participle that only "has" or "had" takes,
# with an adverb or two in between ("it's never been", "she'd already finished").
_ADVERBS = "|".join(sorted(ADVERBS_BEFORE_PARTICIPLE))
_RE_HAS_CONTRACTION = re.compile(
    rf"\b(\w+)['’]s((?:\s+(?:{_ADVERBS}))*\s+(?:{'|'.join(sorted(PARTICIPLES_AFTER_HAS))}))\b",
    re.IGNORECASE,
)
_RE_HAD_CONTRACTION = re.compile(
    rf"\b(\w+)['’]d((?:\s+(?:{_ADVERBS}))*\s+"
    rf"(?:{'|'.join(sorted(PARTICIPLES_AFTER_HAD))}|\w+(?<!e)ed))\b",
    re.IGNORECASE,
)

# A capitalised name: a capital and at least one lowercase letter ("Paul", not "Z").
_NAME = r"[A-Z][a-z]+"
_RE_TITLE_BEFORE_NAME = re.compile(
    rf"\b(?i:({'|'.join(sorted(TITLES_BEFORE_NAMES))}))\b(?:\.\s*|\s+)(?={_NAME}\b)"
)
_RE_STREET = re.compile(
    rf"\b({_NAME}|\d+(?:st|nd|rd|th)?)(\s+){STREET_ABBREVIATION}\b\.?"
)
_RE_NUMBER_ABBREVIATION = re.compile(rf"\b(?i:{NUMBER_ABBREVIATION})\.\s*(?=\d)")


@register_language
class EnglishOperators(LanguageOperators):
    def __init__(self):
        super().__init__(ENGLISH_CONFIG)
        self._number_normalizer = EnglishNumberNormalizer()
        # gladia-4's expansion: an ordinal before a number stays an ordinal, and a 1
        # in a run of numbers stays a digit.
        self._ordinal_keeping_number_normalizer = EnglishNumberNormalizer(
            keep_ordinal_before_number=True,
            keep_one_in_number_runs=True,
            keep_sign_and_point_words=True,
            keep_and_between_numbers=True,
            keep_one_in_amounts=True,
            split_hyphens_after_number_words=True,
        )

    def expand_contractions(self, text: str) -> str:
        text = re.sub(
            r"\bhe ain't gonna\b", "he is not going to", text, flags=re.IGNORECASE
        )
        text = re.sub(
            r"\bshe ain't gonna\b", "she is not going to", text, flags=re.IGNORECASE
        )
        text = re.sub(
            r"\bit ain't gonna\b", "it is not going to", text, flags=re.IGNORECASE
        )
        text = re.sub(r"\bi'ma\b", "i am going to", text, flags=re.IGNORECASE)
        text = cast(str, contractions.fix(text, slang=True))
        return text

    def expand_contractions_without_slang(self, text: str) -> str:
        """Same as expand_contractions, without the library's slang table.

        That table is case-insensitive and holds chat abbreviations and contractions
        written without their apostrophe, many of which are words or acronyms:
        '500 BC' -> 'because', 'RN' -> 'right now', 'SOS' -> 'so is', 'U' -> 'you',
        'shed' -> 'she would', 'lets' -> 'let us'. Only the entries that cannot be a
        word are expanded ('gonna', 'lemme', 'dont', 'youre'; see slang.py).
        """
        text = re.sub(
            r"\bhe ain't gonna\b", "he is not going to", text, flags=re.IGNORECASE
        )
        text = re.sub(
            r"\bshe ain't gonna\b", "she is not going to", text, flags=re.IGNORECASE
        )
        text = re.sub(
            r"\bit ain't gonna\b", "it is not going to", text, flags=re.IGNORECASE
        )
        text = re.sub(r"\bi'ma\b", "i am going to", text, flags=re.IGNORECASE)
        # "'s" and "'d" before a participle only "has" and "had" take: "it's been" ->
        # "it has been", "he'd gone" -> "he had gone", which the library writes "it is
        # been" and "he would gone" (contraction_readings.py).
        text = _RE_HAS_CONTRACTION.sub(r"\1 has\2", text)
        text = _RE_HAD_CONTRACTION.sub(r"\1 had\2", text)
        text = cast(str, contractions.fix(text, slang=False))
        return _RE_KEPT_SLANG.sub(lambda m: _KEPT_SLANG[m.group(0).lower()], text)

    def expand_abbreviations_around_names(self, text: str) -> str:
        """Expand "St", the titles and "No." from the capitals and numbers around them.

        A title before a capitalised name is the title ("St. Paul" -> "saint", "Gen.
        Patton" -> "general"); "St" after a capitalised name or a number is a street
        ("Main St.", "10 Downing St", "42nd St"); "No." before a number is "number"
        ("No. 1"). Anywhere else they stay as written ("Gen Z", ".gov", "a rep"). Before
        a name wins: "Main St. Paul" reads "saint Paul".
        """
        text = _RE_TITLE_BEFORE_NAME.sub(
            lambda m: f"{TITLES_BEFORE_NAMES[m.group(1).lower()]} ", text
        )
        text = _RE_STREET.sub(rf"\1\2{STREET_WORD}", text)
        return _RE_NUMBER_ABBREVIATION.sub(f"{NUMBER_WORD} ", text)

    def get_compound_minutes(self) -> dict[str, str]:
        """Build compound minute expressions: 'twenty-one'/'twenty one' → '21', … 'fifty-nine' → '59'.

        Uses _ONE_TO_NINE for the ones component so no word is listed twice.
        Both hyphenated and spaced forms are produced (English uses both).
        """
        result: dict[str, str] = {}
        for tens_word, tens_val in [
            ("twenty", 20),
            ("thirty", 30),
            ("forty", 40),
            ("fifty", 50),
        ]:
            for ones_word, ones_str in _ONE_TO_NINE.items():
                value = str(tens_val + int(ones_str))
                result[f"{tens_word}-{ones_word}"] = value
                result[f"{tens_word} {ones_word}"] = value
        return result

    def normalize_numeric_time_formats(self, text: str) -> str:
        def _format_dot_time(match: re.Match) -> str:
            hour = str(int(match.group(1)))
            minute = match.group(2)
            ampm = match.group(3).lower()
            return f"{hour}:{minute} {ampm}m"

        text = re.sub(
            r"\b(\d{1,2})\.(\d{2})\s*([ap])\.?m\.?\b",
            _format_dot_time,
            text,
            flags=re.IGNORECASE,
        )

        def _format_colon_time(match: re.Match) -> str:
            hour = str(int(match.group(1)))
            minute = match.group(2)
            ampm = match.group(3).lower()
            return f"{hour}:{minute} {ampm}m"

        text = re.sub(
            r"\b(\d{1,2}):(\d{2})([ap])m\b",
            _format_colon_time,
            text,
            flags=re.IGNORECASE,
        )
        return text

    def fix_one_word_in_numeric_contexts(self, text: str) -> str:
        text = re.sub(r"(\d+)\s+one\s+one\b", r"\1 1 1", text)
        text = re.sub(r"\bone\s+one\s+(\d)", r"1 1 \1", text)
        text = re.sub(r"(\d+)\s+one\s+(\d)", r"\1 1 \2", text)
        text = re.sub(r"(\d+)\s+one\b", r"\1 1", text)
        text = re.sub(r"\b(\d+)one\b", r"\1 1", text)
        text = re.sub(r"\bone\s+(\d)", r"1 \1", text)
        text = re.sub(r"^one\s+(?=[a-z])", "1 ", text)
        return text

    def get_word_replacements(self) -> dict[str, str]:
        return ENGLISH_REPLACEMENTS

    def get_word_replacements_keeping_standard_words(self) -> dict[str, str]:
        return ENGLISH_REPLACEMENTS_KEEPING_STANDARD_WORDS

    def expand_written_numbers(self, text: str) -> str:
        return self._number_normalizer(text)

    def expand_written_numbers_protecting_ordinals(self, text: str) -> str:
        """Like expand_written_numbers, but an ordinal before a number stays an ordinal
        ("the first 2 May" -> "the 1st 2 May", not "the 1 2 May")."""
        return self._ordinal_keeping_number_normalizer(text)
