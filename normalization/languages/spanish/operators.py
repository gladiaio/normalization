import re

from normalization.languages.base import LanguageConfig, LanguageOperators
from normalization.languages.registry import register_language
from normalization.languages.spanish.abbreviations import (
    AMBIGUOUS_REPLACEMENT_KEYS,
    DOTTED_ABBREVIATIONS,
)
from normalization.languages.spanish.number_normalizer import SpanishNumberNormalizer
from normalization.languages.spanish.ordinals import (
    CANONICAL_SUFFIX,
    ORDINAL_SUFFIXES,
    SPELLED_ORDINALS,
)
from normalization.languages.spanish.replacements import SPANISH_REPLACEMENTS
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
    code="es",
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
