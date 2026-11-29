import re

from normalization.languages.base import (
    LanguageConfig,
    LanguageOperators,
)
from normalization.languages.french.clock_times import (
    CLOCK_DOTTED_TIME_PREPOSITIONS,
    CLOCK_HOUR_NUMBERS,
    CLOCK_HOUR_WORDS,
    CLOCK_MINUTES_AFTER_HOUR,
    CLOCK_NAMED_HOURS,
    CLOCK_RANGE_ENDS,
    CLOCK_RANGE_STARTS,
    CLOCK_TIME_PREPOSITIONS,
    CLOCK_TIME_WORDS_AFTER,
    MEASURE_WORDS,
)
from normalization.languages.french.number_normalizer import FrenchNumberNormalizer
from normalization.languages.french.ordinals import (
    CANONICAL_SUFFIX,
    CANONICAL_SUFFIX_BY_NUMBER,
    ORDINAL_SUFFIXES,
    SPELLED_ORDINALS,
)
from normalization.languages.french.replacements import (
    FRENCH_REPLACEMENTS,
    FRENCH_REPLACEMENTS_KEEPING_STANDARD_WORDS,
)
from normalization.languages.french.roman_numerals import (
    NUMERAL_NOUNS,
    REGNAL_ARTICLES,
    REGNAL_NAMES,
    REGNAL_ORDINAL_MAX,
    REGNAL_SPELLED_ORDINALS,
    ROMAN_SHAPED_WORDS,
)
from normalization.languages.french.sentence_replacements import (
    FRENCH_SENTENCE_REPLACEMENTS,
    FRENCH_SENTENCE_REPLACEMENTS_KEEPING_STANDARD_WORDS,
)
from normalization.languages.registry import register_language

# French digit words (0-9) for steps that need digit-word recognition.
_FRENCH_DIGIT_WORDS: dict[str, str] = {
    "zéro": "0",
    "un": "1",
    "deux": "2",
    "trois": "3",
    "quatre": "4",
    "cinq": "5",
    "six": "6",
    "sept": "7",
    "huit": "8",
    "neuf": "9",
}

FRENCH_CONFIG = LanguageConfig(
    # gladia-5 (read_spoken_fractions): the words that say a fraction's denominator
    # after a number, and the word between a whole number and its fraction.
    fraction_denominator_words={"quart": 4, "quarts": 4, "tiers": 3},
    fraction_whole_joiners=["et"],
    numeral_nouns=NUMERAL_NOUNS,
    regnal_names=REGNAL_NAMES,
    roman_shaped_words=ROMAN_SHAPED_WORDS,
    regnal_ordinal_max=REGNAL_ORDINAL_MAX,
    regnal_articles=REGNAL_ARTICLES,
    regnal_spelled_ordinals=REGNAL_SPELLED_ORDINALS,
    code="fr",
    clock_range_starts=CLOCK_RANGE_STARTS,
    clock_range_ends=CLOCK_RANGE_ENDS,
    clock_time_prepositions=CLOCK_TIME_PREPOSITIONS,
    clock_dotted_time_prepositions=CLOCK_DOTTED_TIME_PREPOSITIONS,
    measure_words=MEASURE_WORDS,
    clock_time_words_after=CLOCK_TIME_WORDS_AFTER,
    clock_hour_words=CLOCK_HOUR_WORDS,
    clock_hour_numbers=CLOCK_HOUR_NUMBERS,
    clock_named_hours=CLOCK_NAMED_HOURS,
    clock_minutes_after_hour=CLOCK_MINUTES_AFTER_HOUR,
    decimal_separator=",",
    decimal_word="virgule",
    thousand_separator=" ",
    symbols_to_words={
        "@": "arobase",
        ".": "point",
        "+": "plus",
        "=": "égal à",
        ">": "plus grand que",
        "<": "plus petit que",
        "°": "degré",
        "°C": "degrés celsius",
        "°F": "degrés fahrenheit",
        "%": "pourcent",
    },
    currency_symbol_to_word={
        "€": "euros",
        "$": "dollars",
        "£": "livres",
        "¢": "cents",
        "¥": "yens",
    },
    # gladia-4's currency words: the singular after 1, the plural after any other number.
    # "cent" is not one of them: it is also the number 100.
    currency_words={
        "EUR": ("euro", "euros"),
        "USD": ("dollar", "dollars"),
        "GBP": ("livre", "livres"),
        "JPY": ("yen", "yens"),
        "CNY": ("yuan", "yuans"),
        "CHF": ("franc", "francs"),
        "INR": ("roupie", "roupies"),
        "RUB": ("rouble", "roubles"),
        "CENT": ("centime", "centimes"),
    },
    # Also ordinary words: read as money only when a symbol or code was written.
    currency_word_homographs=["livre", "livres", "franc"],
    currency_amount_linkers=["d", "de"],
    currency_subunit_words=["centime", "centimes"],
    currency_and_words=["et"],
    filler_words=["euh", "hum", "beh", "bah", "ben", "hein"],
    # Read by remove_hesitation_sounds (gladia-4): sounds that are never a word.
    # Not "ben" (also a first name), "bah", "beh" or "hein".
    hesitation_sounds=["euh", "heu", "hum", "hm", "mhm"],
    digit_words=_FRENCH_DIGIT_WORDS,
    sentence_replacements=FRENCH_SENTENCE_REPLACEMENTS,
    sentence_replacements_keeping_standard_words=(
        FRENCH_SENTENCE_REPLACEMENTS_KEEPING_STANDARD_WORDS
    ),
    number_words=[
        "zéro",
        "un",
        "deux",
        "trois",
        "quatre",
        "cinq",
        "six",
        "sept",
        "huit",
        "neuf",
        "dix",
        "onze",
        "douze",
        "treize",
        "quatorze",
        "quinze",
        "seize",
        "vingt",
        "trente",
        "quarante",
        "cinquante",
        "soixante",
        "septante",
        "octante",
        "huitante",
        "nonante",
        "cent",
        "mille",
        "million",
        "millions",
        "milliard",
        "milliards",
        "billion",
        "billions",
        "trillion",
        "trillions",
    ],
    plus_word="plus",
    digit_ordinal_suffixes=ORDINAL_SUFFIXES,
    canonical_ordinal_suffix=CANONICAL_SUFFIX,
    canonical_ordinal_suffix_by_number=CANONICAL_SUFFIX_BY_NUMBER,
    spelled_ordinals=SPELLED_ORDINALS,
    degree_words={
        "°": ("degré", "degrés"),
        "°C": ("degré celsius", "degrés celsius"),
        "°F": ("degré fahrenheit", "degrés fahrenheit"),
    },
    spoken_symbols={
        "-": "moins",
        "×": "fois",
        "÷": "divisé par",
        "±": "plus ou moins",
        "≥": "supérieur ou égal à",
        "≤": "inférieur ou égal à",
        "~": "environ",
        "&": "et",
    },
    joined_hyphen_prefixes=["e", "micro", "co", "anti", "multi", "mini"],
    joined_hyphen_compounds=[
        "week-end",
        "start-up",
        "t-shirt",
        "wi-fi",
        "basket-ball",
        "volley-ball",
        "hand-ball",
        "water-polo",
        "ping-pong",
        "cd-rom",
        "best-seller",
        "pop-corn",
    ],
    # Elided articles, pronouns and conjunctions: words of their own.
    elision_prefixes=[
        "l",
        "d",
        "j",
        "m",
        "n",
        "s",
        "t",
        "c",
        "qu",
        "jusqu",
        "lorsqu",
        "puisqu",
        "quoiqu",
        "presqu",
    ],
)

# Read by expand_contractions_and_short_forms (gladia-4) only.
# "M." and "MM." before a capitalised name are the titles "monsieur" and "messieurs",
# which the word table cannot see once the dot is gone. "M" without a dot, or not before
# a name ("la lettre M"), stays a letter.
_RE_TITLE_BEFORE_NAME = re.compile(r"\b(MM?)\.(?=\s+[A-ZÀ-ÖØ-Þ])")
_TITLES = {"M": "monsieur", "MM": "messieurs"}
# "pour 100" / "pour cent" is percent after a number ("20 pour cent", "vingt pour 100");
# elsewhere it is "for a hundred" ("de la place pour 100 personnes").
_NUMBER = "|".join(
    sorted(
        (re.escape(word) for word in FRENCH_CONFIG.number_words or []),
        key=lambda word: len(word),
        reverse=True,
    )
)
_RE_PERCENT_AFTER_NUMBER = re.compile(
    rf"\b(\d+|{_NUMBER})\s+pour\s+(?:100|cent)\b", re.IGNORECASE
)
_PERCENT_WORD = FRENCH_CONFIG.symbols_to_words["%"]


@register_language
class FrenchOperators(LanguageOperators):
    """French language operators: contractions, written numbers, word replacements."""

    def __init__(self) -> None:
        super().__init__(FRENCH_CONFIG)
        self._number_normalizer = FrenchNumberNormalizer()

    def expand_contractions(self, text: str) -> str:
        """Expand French informal spoken contractions before consonants only.

        French elision (apostrophe before a vowel or h) is the standard written form and
        must be preserved: j'ai, c'est, l'ami, d'accord stay as-is because expanding them
        would produce adjacent vowels that are incorrect in written French.

        Only expand when the apostrophe is followed by a consonant — those are informal
        spoken reductions (j'veux → je veux, j'suis → je suis, s'pas → se pas).
        """
        # Vowels + h: elision before these is standard written French — do not expand.
        vowels = "aàâeéèêiîïoôuùûyh"
        _V = rf"(?![{vowels}{vowels.upper()}])"
        text = re.sub(rf"\bj'{_V}", "je ", text, flags=re.IGNORECASE)
        text = re.sub(rf"\bc'{_V}", "ce ", text, flags=re.IGNORECASE)
        text = re.sub(rf"\bd'{_V}", "de ", text, flags=re.IGNORECASE)
        text = re.sub(rf"\bqu'{_V}", "que ", text, flags=re.IGNORECASE)
        text = re.sub(rf"\bn'{_V}", "ne ", text, flags=re.IGNORECASE)
        text = re.sub(rf"\bs'{_V}", "se ", text, flags=re.IGNORECASE)
        text = re.sub(rf"\bm'{_V}", "me ", text, flags=re.IGNORECASE)
        text = re.sub(rf"\bt'{_V}", "te ", text, flags=re.IGNORECASE)
        text = re.sub(rf"\bl'{_V}", "le ", text, flags=re.IGNORECASE)
        return text

    def expand_written_numbers(self, text: str) -> str:
        """Convert French spelled-out numbers to digits (vingt trois → 23).

        Uses FrenchNumberNormalizer, which normalizes mixed forms (3 milliards → trois milliards)
        then text2num.alpha2digit.
        """
        return self._number_normalizer(text)

    def expand_contractions_and_short_forms(self, text: str) -> str:
        """expand_contractions, plus the titles written with a dot and the percent.

        "M." and "MM." before a capitalised name become "monsieur" and "messieurs" ("M.
        Dupont" meets "Monsieur Dupont" and "Mr Dupont"); "pour 100" and "pour cent"
        after a number become "pourcent" ("20 pour 100" meets "20 %"), and stay as they
        are anywhere else ("de la place pour 100 personnes").
        """
        text = _RE_TITLE_BEFORE_NAME.sub(lambda m: _TITLES[m.group(1)], text)
        text = _RE_PERCENT_AFTER_NUMBER.sub(rf"\1 {_PERCENT_WORD}", text)
        return self.expand_contractions(text)

    def get_word_replacements(self) -> dict[str, str]:
        return FRENCH_REPLACEMENTS

    def get_word_replacements_keeping_standard_words(self) -> dict[str, str]:
        return FRENCH_REPLACEMENTS_KEEPING_STANDARD_WORDS
