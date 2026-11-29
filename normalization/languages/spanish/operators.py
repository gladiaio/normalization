import re

from normalization.languages.base import LanguageConfig, LanguageOperators
from normalization.languages.registry import register_language
from normalization.languages.spanish.abbreviations import (
    AMBIGUOUS_REPLACEMENT_KEYS,
    DOTTED_ABBREVIATIONS,
)
from normalization.languages.spanish.clock_times import (
    CLOCK_FULL_HOUR_CUES,
    CLOCK_FULL_HOUR_CUES_ADDED,
    CLOCK_HOUR_NUMBERS,
    CLOCK_HOUR_WORDS,
    CLOCK_MINUTES_AFTER_HOUR,
    CLOCK_NAMED_HOURS,
    CLOCK_RANGE_ENDS,
    CLOCK_RANGE_STARTS,
    CLOCK_TIME_PREPOSITIONS,
    CLOCK_TIME_WORDS_AFTER,
    CLOCK_TIME_WORDS_BEFORE,
)
from normalization.languages.spanish.number_normalizer import SpanishNumberNormalizer
from normalization.languages.spanish.ordinals import (
    CANONICAL_SUFFIX,
    ORDINAL_SUFFIXES,
    SPELLED_ORDINALS,
)
from normalization.languages.spanish.replacements import SPANISH_REPLACEMENTS
from normalization.languages.spanish.roman_numerals import (
    NUMERAL_NOUNS,
    REGNAL_ARTICLES,
    REGNAL_NAMES,
    REGNAL_ORDINAL_MAX,
    REGNAL_SPELLED_ORDINALS,
    ROMAN_SHAPED_WORDS,
)
from normalization.languages.spanish.scaled_number_normalizer import (
    SpanishScaledNumberNormalizer,
)

_ONE_TO_NINE: dict[str, str] = {
    "uno": "1",
    "dos": "2",
    "tres": "3",
    "cuatro": "4",
    "cinco": "5",
    "seis": "6",
    "siete": "7",
    "ocho": "8",
    "nueve": "9",
}

SPANISH_CONFIG = LanguageConfig(
    # gladia-5 (read_spoken_fractions): the words that say a fraction's denominator
    # after a number, and the word between a whole number and its fraction.
    fraction_denominator_words={"tercios": 3},
    fraction_whole_joiners=["y"],
    numeral_nouns=NUMERAL_NOUNS,
    regnal_names=REGNAL_NAMES,
    roman_shaped_words=ROMAN_SHAPED_WORDS,
    regnal_ordinal_max=REGNAL_ORDINAL_MAX,
    regnal_articles=REGNAL_ARTICLES,
    regnal_spelled_ordinals=REGNAL_SPELLED_ORDINALS,
    code="es",
    clock_range_starts=CLOCK_RANGE_STARTS,
    clock_range_ends=CLOCK_RANGE_ENDS,
    clock_time_words_before=CLOCK_TIME_WORDS_BEFORE,
    clock_time_prepositions=CLOCK_TIME_PREPOSITIONS,
    clock_full_hour_cues_added=CLOCK_FULL_HOUR_CUES_ADDED,
    clock_full_hour_cues=CLOCK_FULL_HOUR_CUES,
    clock_time_words_after=CLOCK_TIME_WORDS_AFTER,
    clock_hour_words=CLOCK_HOUR_WORDS,
    clock_hour_numbers=CLOCK_HOUR_NUMBERS,
    clock_named_hours=CLOCK_NAMED_HOURS,
    clock_minutes_after_hour=CLOCK_MINUTES_AFTER_HOUR,
    decimal_separator=",",
    decimal_word="coma",
    thousand_separator=".",
    symbols_to_words={
        "@": "arroba",
        ".": "punto",
        "+": "más",
        "=": "igual a",
        ">": "mayor que",
        "<": "menor que",
        "°": "grado",
        "°C": "grados celsius",
        "°F": "grados fahrenheit",
        "%": "por ciento",
    },
    currency_symbol_to_word={
        "€": "euros",
        "$": "dólares",
        "£": "libras",
        "¢": "céntimos",
        "¥": "yenes",
    },
    # gladia-4's currency words: the singular after 1, the plural after any other number.
    currency_words={
        "EUR": ("euro", "euros"),
        "USD": ("dólar", "dólares"),
        "GBP": ("libra", "libras"),
        "JPY": ("yen", "yenes"),
        "CHF": ("franco", "francos"),
        "BRL": ("real", "reales"),
        "CENT": ("céntimo", "céntimos"),
    },
    # Also ordinary words: read as money only when a symbol or code was written.
    currency_word_homographs=["real", "reales", "franco"],
    currency_word_variants={"centavo": "CENT", "centavos": "CENT"},
    currency_amount_linkers=["de"],
    currency_subunit_words=["céntimo", "céntimos", "centavo", "centavos"],
    currency_and_words=["y", "con"],
    currency_cents_joiners=["con"],
    filler_words=[
        "eh",
        "ehm",
        "mm",
        "mh",
        "bueno",
        "pues",
        "o sea",
        "tipo",
        "vale",
        "vaya",
        "mira",
        "hombre",
        "mujer",
        "digo",
        "entonces",
        "claro",
        "vamos",
        "este",
        "esta",
    ],
    # Read by remove_hesitation_sounds (gladia-4): sounds that are never a word.
    # Not "bueno", "este" (nor "está"), "mujer", "vamos" and the other words.
    hesitation_sounds=["eh", "ehm", "mm", "mh"],
    sentence_replacements=None,
    digit_words={"cero": "0", **_ONE_TO_NINE},
    number_words=[
        "cero",
        *_ONE_TO_NINE,
        "diez",
        "once",
        "doce",
        "trece",
        "catorce",
        "quince",
        "dieciséis",
        "dieciseis",
        "diecisiete",
        "dieciocho",
        "diecinueve",
        "veinte",
        "veintiuno",
        "veintidos",
        "veintitres",
        "veinticuatro",
        "veinticinco",
        "veintiseis",
        "veintisiete",
        "veintiocho",
        "veintinueve",
        "treinta",
        "cuarenta",
        "cincuenta",
        "sesenta",
        "setenta",
        "ochenta",
        "noventa",
        "cien",
        "ciento",
        "doscientos",
        "trescientos",
        "cuatrocientos",
        "quinientos",
        "seiscientos",
        "setecientos",
        "ochocientos",
        "novecientos",
        "mil",
        "millón",
        "millones",
        "mil millones",
        "billón",
        "billones",
    ],
    plus_word="más",
    digit_ordinal_suffixes=ORDINAL_SUFFIXES,
    canonical_ordinal_suffix=CANONICAL_SUFFIX,
    spelled_ordinals=SPELLED_ORDINALS,
    degree_words={
        "°": ("grado", "grados"),
        "°C": ("grado celsius", "grados celsius"),
        "°F": ("grado fahrenheit", "grados fahrenheit"),
    },
    spoken_symbols={
        "-": "menos",
        "×": "por",
        "÷": "dividido por",
        "±": "más o menos",
        "≥": "mayor o igual que",
        "≤": "menor o igual que",
        "~": "aproximadamente",
        "&": "y",
    },
    # ñ is a letter of the Spanish alphabet: "año" is not "ano". The accents are folded.
    kept_letters="ñ",
    joined_hyphen_prefixes=["e"],
    dotted_abbreviations=DOTTED_ABBREVIATIONS,
)


@register_language
class SpanishOperators(LanguageOperators):
    def __init__(self):
        super().__init__(SPANISH_CONFIG)
        self._number_normalizer = SpanishNumberNormalizer()
        self._scaled_number_normalizer = SpanishScaledNumberNormalizer()

    def fix_one_word_in_numeric_contexts(self, text: str) -> str:
        text = re.sub(r"(\d+)\s+uno\s+uno\b", r"\1 1 1", text)
        text = re.sub(r"\buno\s+uno\s+(\d)", r"1 1 \1", text)
        text = re.sub(r"(\d+)\s+uno\s+(\d)", r"\1 1 \2", text)
        text = re.sub(r"(\d+)\s+uno\b", r"\1 1", text)
        text = re.sub(r"\b(\d+)uno\b", r"\1 1", text)
        text = re.sub(r"\buno\s+(\d)", r"1 \1", text)
        text = re.sub(r"^uno\s+(?=[a-z])", "1 ", text)
        return text

    def get_word_replacements(self) -> dict[str, str]:
        return SPANISH_REPLACEMENTS

    def get_word_replacements_keeping_standard_words(self) -> dict[str, str]:
        """SPANISH_REPLACEMENTS without the keys that are also ordinary words or letters
        ("da", "d", "tel"): expand_dotted_abbreviations reads them with their dot."""
        return {
            key: value
            for key, value in SPANISH_REPLACEMENTS.items()
            if key not in AMBIGUOUS_REPLACEMENT_KEYS
        }

    def expand_written_numbers(self, text: str) -> str:
        return self._number_normalizer(text)

    def expand_written_numbers_protecting_ordinals(self, text: str) -> str:
        """gladia-4's number expansion: also reads millones, a leading "mil", the
        apocopated and feminine forms, and number words with punctuation attached
        (see scaled_number_normalizer). gladia-3's expand_written_numbers is unchanged.
        The Spanish expansion reads no ordinal: fold_spelled_ordinals reads them."""
        return self._scaled_number_normalizer(text)
