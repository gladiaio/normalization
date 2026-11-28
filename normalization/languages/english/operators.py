import json
import pkgutil
import re
from typing import cast

import contractions

from normalization.languages.base import LanguageConfig, LanguageOperators
from normalization.languages.english.number_normalizer import EnglishNumberNormalizer
from normalization.languages.english.replacements import ENGLISH_REPLACEMENTS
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
    numeral_nouns=NUMERAL_NOUNS,
    regnal_names=REGNAL_NAMES,
    roman_shaped_words=ROMAN_SHAPED_WORDS,
    regnal_ordinal_max=REGNAL_ORDINAL_MAX,
    regnal_articles=REGNAL_ARTICLES,
    regnal_spelled_ordinals=REGNAL_SPELLED_ORDINALS,
    code="en",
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
    oclock_word="o'clock",
    time_words=_TIME_WORDS,
    sentence_replacements=ENGLISH_SENTENCE_REPLACEMENTS,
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


@register_language
class EnglishOperators(LanguageOperators):
    def __init__(self):
        super().__init__(ENGLISH_CONFIG)
        self._number_normalizer = EnglishNumberNormalizer()
        # gladia-4's expansion: an ordinal before a number stays an ordinal, and a 1
        # in a run of numbers stays a digit.
        self._ordinal_keeping_number_normalizer = EnglishNumberNormalizer(
            keep_ordinal_before_number=True, keep_one_in_number_runs=True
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
        text = cast(str, contractions.fix(text, slang=False))
        return _RE_KEPT_SLANG.sub(lambda m: _KEPT_SLANG[m.group(0).lower()], text)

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

    def expand_written_numbers(self, text: str) -> str:
        return self._number_normalizer(text)

    def expand_written_numbers_protecting_ordinals(self, text: str) -> str:
        """Like expand_written_numbers, but an ordinal before a number stays an ordinal
        ("the first 2 May" -> "the 1st 2 May", not "the 1 2 May")."""
        return self._ordinal_keeping_number_normalizer(text)
