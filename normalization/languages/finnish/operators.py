import re

from normalization.languages.base import LanguageConfig, LanguageOperators
from normalization.languages.finnish.clock_times import (
    CLOCK_FULL_HOUR_CUES,
    CLOCK_TIME_WORDS_BEFORE,
)
from normalization.languages.finnish.number_normalizer import FinnishNumberNormalizer
from normalization.languages.finnish.roman_numerals import (
    NUMERAL_NOUNS,
    REGNAL_ARTICLES,
    REGNAL_NAMES,
    REGNAL_ORDINAL_MAX,
    REGNAL_SPELLED_ORDINALS,
    ROMAN_SHAPED_WORDS,
)
from normalization.languages.registry import register_language

_FINNISH_DIGIT_WORDS: dict[str, str] = {
    "nolla": "0",
    "yksi": "1",
    "kaksi": "2",
    "kolme": "3",
    "neljä": "4",
    "viisi": "5",
    "kuusi": "6",
    "seitsemän": "7",
    "kahdeksan": "8",
    "yhdeksän": "9",
}

FINNISH_CONFIG = LanguageConfig(
    numeral_nouns=NUMERAL_NOUNS,
    regnal_names=REGNAL_NAMES,
    roman_shaped_words=ROMAN_SHAPED_WORDS,
    regnal_ordinal_max=REGNAL_ORDINAL_MAX,
    regnal_articles=REGNAL_ARTICLES,
    regnal_spelled_ordinals=REGNAL_SPELLED_ORDINALS,
    code="fi",
    clock_time_words_before=CLOCK_TIME_WORDS_BEFORE,
    clock_full_hour_cues=CLOCK_FULL_HOUR_CUES,
    decimal_separator=",",
    decimal_word="pilkku",
    thousand_separator=" ",
    symbols_to_words={
        "@": "at merkki",
        ".": "piste",
        "+": "plus",
        "=": "yhtä kuin",
        ">": "suurempi kuin",
        "<": "pienempi kuin",
        "°": "astetta",
        "°C": "astetta celsius",
        "°F": "astetta fahrenheit",
        "%": "prosenttia",
    },
    currency_symbol_to_word={
        "€": "euros",
        "$": "dollars",
        "£": "pounds",
        "¢": "cent",
        "¥": "yens",
    },
    # gladia-4's currency words: the nominative after 1 and the partitive after any other
    # number ("1 euro", "5 euroa").
    currency_words={
        "EUR": ("euro", "euroa"),
        "USD": ("dollari", "dollaria"),
        "GBP": ("punta", "puntaa"),
        "JPY": ("jeni", "jeniä"),
        "SEK": ("kruunu", "kruunua"),
        "DKK": ("kruunu", "kruunua"),
        "NOK": ("kruunu", "kruunua"),
        "CENT": ("sentti", "senttiä"),
    },
    currency_word_variants={
        "euros": "EUR",
        "euroja": "EUR",
        "dollareita": "USD",
        "senttejä": "CENT",
    },
    currency_subunit_words=["sentti", "senttiä", "senttejä"],
    currency_and_words=["ja"],
    filler_words=[
        "eh",
        "öö",
        "hm",
        "hmm",
        "mm",
        "mhm",
        "tota",
        "tuota",
        "niinkun",
        "tavallaan",
        "aha",
        "aa",
    ],
    # Read by remove_hesitation_sounds (gladia-4): sounds that are never a word.
    # Not "tuota", "tota", "niinkun", "tavallaan", "aha" or "aa" (the letter A).
    hesitation_sounds=["eh", "öö", "hm", "mm", "mhm"],
    digit_words=_FINNISH_DIGIT_WORDS,
    number_words=[
        *_FINNISH_DIGIT_WORDS,
        "kymmenen",
        "yksitoista",
        "kaksitoista",
        "kolmetoista",
        "neljätoista",
        "viisitoista",
        "kuusitoista",
        "seitsemäntoista",
        "kahdeksantoista",
        "yhdeksäntoista",
        "kymmentä",
        "sata",
        "sataa",
        "tuhat",
        "tuhatta",
        "miljoona",
        "miljoonaa",
        "miljoonan",
        "miljardi",
        "miljardia",
        "miljardin",
        "biljoona",
        "biljoonaa",
        "biljoonan",
    ],
    plus_word="plus",
    degree_words={
        "°": ("aste", "astetta"),
        "°C": ("aste celsius", "astetta celsius"),
        "°F": ("aste fahrenheit", "astetta fahrenheit"),
    },
    spoken_symbols={
        "-": "miinus",
        "×": "kertaa",
        "÷": "jaettuna",
        "±": "plus miinus",
        "≥": "suurempi tai yhtä suuri kuin",
        "≤": "pienempi tai yhtä suuri kuin",
        "~": "noin",
        "&": "ja",
    },
    # å, ä and ö are letters of the Finnish alphabet: 'päivää' is not 'paivaa'.
    kept_letters="åäö",
)

# The spoken pronouns read by expand_contractions_and_short_forms (gladia-4), before
# remove_diacritics turns "mää" into the noun "maa" (land) and "sä" into "sa".
_RE_SPOKEN_PRONOUN = re.compile(r"(?<!\w)(mää|sä)(?!\w)", re.IGNORECASE)
_SPOKEN_PRONOUN_TO_WORD = {"mää": "minä", "sä": "sinä"}


@register_language
class FinnishOperators(LanguageOperators):
    def __init__(self) -> None:
        super().__init__(FINNISH_CONFIG)
        self._number_normalizer = FinnishNumberNormalizer(
            FINNISH_CONFIG.currency_symbol_to_word,
        )
        # gladia-4 writes currency symbols with convert_currency_symbols_to_words, after
        # the whole amount, and agrees the word with it: its expansion leaves them. It
        # also reads the numbers gladia-3 leaves as words (see read_compound_numbers).
        self._number_normalizer_leaving_currency = FinnishNumberNormalizer(
            read_compound_numbers=True
        )

    def expand_written_numbers(self, text: str) -> str:
        """Convert Finnish spelled-out numbers to digits (e.g. kaksi kymmentä viisi → 25)."""
        return self._number_normalizer(text)

    def expand_written_numbers_protecting_ordinals(self, text: str) -> str:
        """The number expansion of gladia-4: expand_written_numbers, plus the numbers
        gladia-3 leaves as words (see read_compound_numbers), leaving currency symbols
        to gladia-4's currency steps."""
        return self._number_normalizer_leaving_currency(
            self.join_years_said_in_pairs(text)
        )

    def expand_contractions_and_short_forms(self, text: str) -> str:
        """expand_contractions, plus the spoken pronouns "mää" and "sä" ("minä",
        "sinä"), read while their diacritics still tell "mää" from "maa" (land)."""
        text = _RE_SPOKEN_PRONOUN.sub(
            lambda m: _SPOKEN_PRONOUN_TO_WORD[m.group(1).lower()], text
        )
        return self.expand_contractions(text)

    def get_word_replacements(self) -> dict[str, str]:
        from normalization.languages.finnish.replacements import FINNISH_REPLACEMENTS

        return FINNISH_REPLACEMENTS

    def get_word_replacements_keeping_standard_words(self) -> dict[str, str]:
        from normalization.languages.finnish.replacements import (
            FINNISH_REPLACEMENTS_KEEPING_STANDARD_WORDS,
        )

        return FINNISH_REPLACEMENTS_KEEPING_STANDARD_WORDS
