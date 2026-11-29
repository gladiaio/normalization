from normalization.languages.base import LanguageConfig, LanguageOperators
from normalization.languages.italian.clock_times import (
    CLOCK_FULL_HOUR_CUES,
    CLOCK_FULL_HOUR_CUES_ADDED,
    CLOCK_HOUR_NUMBERS,
    CLOCK_MINUTES_AFTER_HOUR,
    CLOCK_NAMED_HOURS,
    CLOCK_RANGE_ENDS,
    CLOCK_RANGE_STARTS,
    CLOCK_TIME_PREPOSITIONS,
    CLOCK_TIME_WORDS_BEFORE,
)
from normalization.languages.italian.number_normalizer import ItalianNumberNormalizer
from normalization.languages.italian.ordinals import (
    CANONICAL_SUFFIX,
    ORDINAL_SUFFIXES,
    SPELLED_ORDINALS,
)
from normalization.languages.italian.replacements import ITALIAN_REPLACEMENTS
from normalization.languages.italian.roman_numerals import (
    NUMERAL_NOUNS,
    REGNAL_ARTICLES,
    REGNAL_NAMES,
    REGNAL_ORDINAL_MAX,
    REGNAL_SPELLED_ORDINALS,
    ROMAN_SHAPED_WORDS,
)
from normalization.languages.italian.sentence_replacements import (
    ITALIAN_SENTENCE_REPLACEMENTS,
)
from normalization.languages.registry import register_language

# Single digits 1-9: shared by digit_words and any future time/compound helpers.
_ONE_TO_NINE: dict[str, str] = {
    "uno": "1",
    "due": "2",
    "tre": "3",
    "quattro": "4",
    "cinque": "5",
    "sei": "6",
    "sette": "7",
    "otto": "8",
    "nove": "9",
}

ITALIAN_CONFIG = LanguageConfig(
    numeral_nouns=NUMERAL_NOUNS,
    regnal_names=REGNAL_NAMES,
    roman_shaped_words=ROMAN_SHAPED_WORDS,
    regnal_ordinal_max=REGNAL_ORDINAL_MAX,
    regnal_articles=REGNAL_ARTICLES,
    regnal_spelled_ordinals=REGNAL_SPELLED_ORDINALS,
    code="it",
    clock_range_starts=CLOCK_RANGE_STARTS,
    clock_range_ends=CLOCK_RANGE_ENDS,
    clock_time_words_before=CLOCK_TIME_WORDS_BEFORE,
    clock_time_prepositions=CLOCK_TIME_PREPOSITIONS,
    clock_full_hour_cues_added=CLOCK_FULL_HOUR_CUES_ADDED,
    clock_full_hour_cues=CLOCK_FULL_HOUR_CUES,
    clock_hour_numbers=CLOCK_HOUR_NUMBERS,
    clock_named_hours=CLOCK_NAMED_HOURS,
    clock_minutes_after_hour=CLOCK_MINUTES_AFTER_HOUR,
    decimal_separator=",",
    decimal_word="virgola",
    thousand_separator=".",
    symbols_to_words={
        "@": "chiocciola",
        ".": "punto",
        "+": "più",
        "=": "uguale a",
        ">": "maggiore di",
        "<": "minore di",
        "°": "grado",
        "°C": "gradi celsius",
        "°F": "gradi fahrenheit",
        "%": "percento",
    },
    currency_symbol_to_word={
        "€": "euro",
        "$": "dollari",
        "£": "sterline",
        "¢": "centesimi",
        "¥": "yen",
    },
    # gladia-4's currency words: the singular after 1, the plural after any other number.
    currency_words={
        "EUR": ("euro", "euro"),
        "USD": ("dollaro", "dollari"),
        "GBP": ("sterlina", "sterline"),
        "JPY": ("yen", "yen"),
        "CHF": ("franco", "franchi"),
        "CENT": ("centesimo", "centesimi"),
    },
    # Also ordinary words: read as money only when a symbol or code was written.
    currency_word_homographs=["franco"],
    currency_word_variants={"euri": "EUR"},
    currency_amount_linkers=["di"],
    currency_subunit_words=["centesimo", "centesimi"],
    currency_and_words=["e"],
    currency_cents_joiners=["e"],
    filler_words=[
        "eh",
        "ehm",
        "mm",
        "mh",
        "cioè",
        "cioe",
        "tipo",
        "insomma",
        "allora",
        "beh",
        "bah",
        "dunque",
        "magari",
        "praticamente",
    ],
    # Read by remove_hesitation_sounds (gladia-4): sounds that are never a word.
    # Not "allora", "tipo", "magari", "cioè" and the other discourse markers.
    hesitation_sounds=["eh", "ehm", "mm", "mh"],
    sentence_replacements=ITALIAN_SENTENCE_REPLACEMENTS,
    digit_words={"zero": "0", **_ONE_TO_NINE},
    number_words=[
        "zero",
        *_ONE_TO_NINE,
        "dieci",
        "undici",
        "dodici",
        "tredici",
        "quattordici",
        "quindici",
        "sedici",
        "diciassette",
        "diciotto",
        "diciannove",
        "venti",
        "trenta",
        "quaranta",
        "cinquanta",
        "sessanta",
        "settanta",
        "ottanta",
        "novanta",
        "cento",
        "mille",
        "mila",
        "milione",
        "milioni",
        "miliardo",
        "miliardi",
    ],
    plus_word="più",
    digit_ordinal_suffixes=ORDINAL_SUFFIXES,
    canonical_ordinal_suffix=CANONICAL_SUFFIX,
    spelled_ordinals=SPELLED_ORDINALS,
    degree_words={
        "°": ("grado", "gradi"),
        "°C": ("grado celsius", "gradi celsius"),
        "°F": ("grado fahrenheit", "gradi fahrenheit"),
    },
    spoken_symbols={
        "-": "meno",
        "×": "per",
        "÷": "diviso",
        "±": "più o meno",
        "≥": "maggiore o uguale a",
        "≤": "minore o uguale a",
        "~": "circa",
        "&": "e",
    },
    joined_hyphen_prefixes=["e"],
    # Elided articles, prepositions and words: words of their own. The elided tens and
    # hundreds ('vent'anni') and 'quattr'occhi' too.
    elision_prefixes=[
        "l",
        "d",
        "dell",
        "all",
        "nell",
        "sull",
        "dall",
        "coll",
        "pell",
        "degl",
        "dagl",
        "negl",
        "sugl",
        "gl",
        "un",
        "quell",
        "bell",
        "sant",
        "c",
        "ch",
        "quest",
        "nessun",
        "qualcun",
        "ciascun",
        "senz",
        "tutt",
        "com",
        "dov",
        "cos",
        "anch",
        "mezz",
        "quattr",
        "vent",
        "trent",
        "quarant",
        "cinquant",
        "sessant",
        "settant",
        "ottant",
        "novant",
        "cent",
    ],
)


@register_language
class ItalianOperators(LanguageOperators):
    def __init__(self):
        super().__init__(ITALIAN_CONFIG)
        self._number_normalizer = ItalianNumberNormalizer(
            ITALIAN_CONFIG.digit_words or {}
        )
        self._number_normalizer_reading_elisions = ItalianNumberNormalizer(
            ITALIAN_CONFIG.digit_words or {}, read_elided_numbers=True
        )

    def get_word_replacements(self) -> dict[str, str]:
        return ITALIAN_REPLACEMENTS

    def expand_written_numbers(self, text: str) -> str:
        return self._number_normalizer(text)

    def expand_written_numbers_protecting_ordinals(self, text: str) -> str:
        """expand_written_numbers for gladia-4, which also reads a number after an elided
        article ("l'otto marzo" -> "l' 8 marzo"), an elided numeral ("vent'anni" -> "20
        anni") and digits before a scale word ("25 mila" -> "25000")."""
        return self._number_normalizer_reading_elisions(text)
