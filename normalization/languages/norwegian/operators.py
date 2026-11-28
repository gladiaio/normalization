import re

from normalization.languages.base import LanguageConfig, LanguageOperators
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
    roman_numerals_uppercase_only=True,
    expand_all_caps_letter_by_letter=False,
    decimal_separator=",",
    decimal_word="komma",
    thousand_separator=" ",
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

# The spoken "dom" (de, dem) is also the noun "dom" (verdict). Read by
# expand_contractions_and_short_forms (gladia-4): "dom" is the noun after a determiner,
# a participle in -ende/-ande or a definite genitive, or before i, mot, over
# ("lagmannsrettens dom", "en fellende dom", "dom i saken"); anywhere else it is the pronoun ("dom kommer", "med dom").
_DOM_NOUN_AFTER = frozenset(
    {
        "en",
        "den",
        "denne",
        "samme",
        "sin",
        "min",
        "din",
        "hans",
        "hennes",
        "deres",
        "vår",
        "ingen",
        "noen",
        "hver",
    }
)
_DOM_NOUN_BEFORE = frozenset({"i", "mot", "over"})
_RE_PARTICIPLE_OR_GENITIVE = re.compile(r"\w{2,}(?:ande|ende|ens|ets|nas|enes|rnes)$")
_RE_DOM = re.compile(r"(?<!\w)dom(?!\w)", re.IGNORECASE)
_RE_WORD = re.compile(r"\w+")
# How far around "dom" its neighbours are looked for, in characters.
_CONTEXT = 60


def _pronoun_dom_to_de(text: str) -> str:
    """Write the pronoun "dom" as "de", leaving the noun "dom" as it is."""

    def _sub(m: re.Match[str]) -> str:
        before = _RE_WORD.findall(text[max(0, m.start() - _CONTEXT) : m.start()])
        after = _RE_WORD.findall(text[m.end() : m.end() + _CONTEXT])
        previous = before[-1].lower() if before else ""
        following = after[0].lower() if after else ""
        if (
            previous in _DOM_NOUN_AFTER
            or _RE_PARTICIPLE_OR_GENITIVE.match(previous)
            or following in _DOM_NOUN_BEFORE
        ):
            return m.group(0)
        return "de"

    return _RE_DOM.sub(_sub, text)


@register_language
class NorwegianOperators(LanguageOperators):
    def __init__(self) -> None:
        super().__init__(NORWEGIAN_CONFIG)
        self._number_normalizer = NorwegianNumberNormalizer(
            NORWEGIAN_CONFIG.currency_symbol_to_word,
        )
        self._compound_number_normalizer = NorwegianNumberNormalizer(
            NORWEGIAN_CONFIG.currency_symbol_to_word,
            read_compound_numbers=True,
        )

    def expand_written_numbers(self, text: str) -> str:
        """Convert Norwegian spelled-out numbers to digits (e.g. tjue fem → 25)."""
        return self._number_normalizer(text)

    def expand_written_numbers_protecting_ordinals(self, text: str) -> str:
        """The number expansion of gladia-4: expand_written_numbers, plus the years and
        glued compounds gladia-3 leaves as words (see read_compound_numbers)."""
        return self._compound_number_normalizer(text)

    def expand_contractions_and_short_forms(self, text: str) -> str:
        """expand_contractions, plus the spoken "dom" read as "de" where it is the
        pronoun ("dom kommer"), not the noun ("tingsrättens dom")."""
        return self.expand_contractions(_pronoun_dom_to_de(text))

    def get_word_replacements(self) -> dict[str, str]:
        from normalization.languages.norwegian.replacements import (
            NORWEGIAN_REPLACEMENTS,
        )

        return NORWEGIAN_REPLACEMENTS

    def get_word_replacements_keeping_standard_words(self) -> dict[str, str]:
        from normalization.languages.norwegian.replacements import (
            NORWEGIAN_REPLACEMENTS_KEEPING_STANDARD_WORDS,
        )

        return NORWEGIAN_REPLACEMENTS_KEEPING_STANDARD_WORDS
