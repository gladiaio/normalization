import re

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
    # gladia-5 (read_spoken_fractions): the words that say a fraction's denominator
    # after a number, and the word between a whole number and its fraction.
    fraction_denominator_words={
        "fjärdedel": 4,
        "fjärdedelar": 4,
        "tredjedel": 3,
        "tredjedelar": 3,
    },
    fraction_whole_joiners=["och"],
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
        "ehm",
        "öhm",
        "hm",
        "hmm",
        "mm",
        "mhm",
        "asså",
        "alltså",
        "ba",
        "va",
        "nå",
    ],
    # Read by remove_hesitation_sounds (gladia-4): sounds that are never a word.
    # Not "typ", "va", "ba", "liksom", "asså", "alltså" or "nå".
    hesitation_sounds=["eh", "äh", "öh", "ehm", "öhm", "hm", "mm", "mhm"],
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
    # gladia-5: "km/t" and "km/h" meet as "km/h".
    unit_abbreviation_variants={"km/t": "km/h"},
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
    # "sånt" and "nåt" fold to "sant" (true) and "nat" (the folded "nät", net).
    standard_words_matching_folded_keys=frozenset({"sant", "nat"}),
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
        # gladia-3 reads expand_written_numbers. Compound years such as
        # "nittonhundranittio" are part of the Swedish issue list, so this
        # expansion now reads the same glued numbers as gladia-4.
        self._number_normalizer = SwedishNumberNormalizer(
            SWEDISH_CONFIG.currency_symbol_to_word,
            read_compound_numbers=True,
        )
        # gladia-4 writes currency symbols with convert_currency_symbols_to_words, after
        # the whole amount, and agrees the word with it: its expansion leaves them. It
        # also reads the numbers gladia-3 leaves as words (see read_compound_numbers).
        self._number_normalizer_leaving_currency = SwedishNumberNormalizer(
            read_compound_numbers=True
        )

    def expand_written_numbers(self, text: str) -> str:
        """Convert Swedish spelled-out numbers to digits (e.g. tjugo fem → 25)."""
        return self._number_normalizer(text)

    def normalize_numeric_time_formats(self, text: str) -> str:
        """Rewrite Swedish clock periods, decimals, ranges, fractions and §."""
        from normalization.languages.swedish.surface_forms import (
            rewrite_numeric_surface_forms,
        )

        return rewrite_numeric_surface_forms(text)

    def normalize_time_formats_keeping_quantities(self, text: str) -> str:
        """Keep the later-preset time reading unchanged.

        gladia-4 and gladia-5 call this method, which used to fall through to the
        no-op normalize_numeric_time_formats. The Swedish numeric rewrites stay
        on the gladia-3 path only.
        """
        return text

    def expand_contractions(self, text: str) -> str:
        """Apply gladia-3 Swedish surface-form rewrites.

        Later presets call expand_contractions_and_short_forms instead, so their
        locked outputs stay unchanged.
        """
        from normalization.languages.swedish.surface_forms import (
            rewrite_linguistic_surface_forms,
        )

        return rewrite_linguistic_surface_forms(text)

    def expand_written_numbers_protecting_ordinals(self, text: str) -> str:
        """The number expansion of gladia-4: expand_written_numbers, plus the numbers
        gladia-3 leaves as words (see read_compound_numbers), leaving currency symbols
        to gladia-4's currency steps."""
        return self._number_normalizer_leaving_currency(
            self.join_years_said_in_pairs(text)
        )

    def expand_contractions_and_short_forms(self, text: str) -> str:
        """Read the spoken "dom" as "de" where it is the pronoun ("dom kommer"),
        not the noun ("tingsrättens dom").

        Later presets call this method rather than expand_contractions, so the
        gladia-3 Swedish surface-form rewrites stay off their locked outputs.
        """
        return _pronoun_dom_to_de(text)

    def get_word_replacements(self) -> dict[str, str]:
        from normalization.languages.swedish.replacements import SWEDISH_REPLACEMENTS

        return SWEDISH_REPLACEMENTS

    def get_word_replacements_keeping_standard_words(self) -> dict[str, str]:
        from normalization.languages.swedish.replacements import (
            SWEDISH_REPLACEMENTS_KEEPING_STANDARD_WORDS,
        )

        return SWEDISH_REPLACEMENTS_KEEPING_STANDARD_WORDS
