import re

from normalization.languages.base import LanguageConfig, LanguageOperators
from normalization.languages.registry import register_language
from normalization.languages.swedish.number_normalizer import SwedishNumberNormalizer
from normalization.languages.swedish.ordinals import (
    CANONICAL_SUFFIX,
    CANONICAL_SUFFIX_BY_ENDING,
    ORDINAL_SUFFIXES,
    SPELLED_ORDINALS,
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
    code="sv",
    decimal_separator=",",
    decimal_word="komma",
    thousand_separator=" ",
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
)

# The spoken "dom" (de, dem) is also the noun "dom" (verdict). Read by
# expand_contractions_and_short_forms (gladia-4): "dom" is the noun after a determiner,
# a participle in -ende/-ande or a definite genitive, or before i, mot, över
# ("tingsrättens dom", "en fällande dom", "dom i målet"); anywhere else it is the pronoun ("dom kommer", "med dom").
_DOM_NOUN_AFTER = frozenset(
    {
        "en",
        "den",
        "denna",
        "samma",
        "sin",
        "min",
        "din",
        "hans",
        "hennes",
        "deras",
        "vår",
        "er",
        "ingen",
        "någon",
        "varje",
    }
)
_DOM_NOUN_BEFORE = frozenset({"i", "mot", "över"})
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
class SwedishOperators(LanguageOperators):
    def __init__(self) -> None:
        super().__init__(SWEDISH_CONFIG)
        self._number_normalizer = SwedishNumberNormalizer(
            SWEDISH_CONFIG.currency_symbol_to_word,
        )
        self._compound_number_normalizer = SwedishNumberNormalizer(
            SWEDISH_CONFIG.currency_symbol_to_word,
            read_compound_numbers=True,
        )

    def expand_written_numbers(self, text: str) -> str:
        """Convert Swedish spelled-out numbers to digits (e.g. tjugo fem → 25)."""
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
        from normalization.languages.swedish.replacements import SWEDISH_REPLACEMENTS

        return SWEDISH_REPLACEMENTS

    def get_word_replacements_keeping_standard_words(self) -> dict[str, str]:
        from normalization.languages.swedish.replacements import (
            SWEDISH_REPLACEMENTS_KEEPING_STANDARD_WORDS,
        )

        return SWEDISH_REPLACEMENTS_KEEPING_STANDARD_WORDS
