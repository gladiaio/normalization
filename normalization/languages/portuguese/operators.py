import re

from normalization.languages.base import LanguageConfig, LanguageOperators
from normalization.languages.portuguese.clitics import merge_hyphenated_clitics
from normalization.languages.portuguese.clock_times import (
    CLOCK_FULL_HOUR_CUES,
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
from normalization.languages.portuguese.number_normalizer import (
    PortugueseNumberNormalizer,
)
from normalization.languages.portuguese.ordinals import (
    CANONICAL_SUFFIX,
    ORDINAL_SUFFIXES,
    SPELLED_ORDINALS,
)
from normalization.languages.portuguese.replacements import PORTUGUESE_REPLACEMENTS
from normalization.languages.portuguese.sentence_replacements import (
    PORTUGUESE_SENTENCE_REPLACEMENTS,
)
from normalization.languages.registry import register_language

_PORTUGUESE_DIGIT_WORDS: dict[str, str] = {
    "zero": "0",
    "um": "1",
    "dois": "2",
    "tres": "3",
    "quatro": "4",
    "cinco": "5",
    "seis": "6",
    "sete": "7",
    "oito": "8",
    "nove": "9",
}

PORTUGUESE_CONFIG = LanguageConfig(
    code="pt",
    clock_range_starts=CLOCK_RANGE_STARTS,
    clock_range_ends=CLOCK_RANGE_ENDS,
    clock_time_words_before=CLOCK_TIME_WORDS_BEFORE,
    clock_time_prepositions=CLOCK_TIME_PREPOSITIONS,
    clock_full_hour_cues=CLOCK_FULL_HOUR_CUES,
    clock_time_words_after=CLOCK_TIME_WORDS_AFTER,
    clock_hour_words=CLOCK_HOUR_WORDS,
    clock_hour_numbers=CLOCK_HOUR_NUMBERS,
    clock_named_hours=CLOCK_NAMED_HOURS,
    clock_minutes_after_hour=CLOCK_MINUTES_AFTER_HOUR,
    decimal_separator=",",
    decimal_word="virgula",
    thousand_separator=" ",
    symbols_to_words={
        "@": "arroba",
        ".": "ponto",
        "+": "mais",
        "=": "igual a",
        ">": "maior que",
        "<": "menor que",
        "°": "grau",
        "°C": "graus celsius",
        "°F": "graus fahrenheit",
        "%": "por cento",
    },
    currency_symbol_to_word={
        "€": "euros",
        "R$": "reais",
        "$": "dolares",
        "£": "libras",
        "¢": "centavos",
        "¥": "ienes",
    },
    filler_words=[
        # Hesitations / backchannels only — avoid stripping meaningful words
        # (e.g. "claro", "bem" in "tudo bem", "pronto" in "e pronto, foi assim",
        # "entao" / "portanto" as discourse markers).
        "ah",
        "eh",
        "ehm",
        "mm",
        "mmm",
        "mhm",
        "hmm",
        "hm",
        "hum",
        "humm",
    ],
    sentence_replacements=PORTUGUESE_SENTENCE_REPLACEMENTS,
    digit_words=_PORTUGUESE_DIGIT_WORDS,
    number_words=[
        *_PORTUGUESE_DIGIT_WORDS,
        "dez",
        "onze",
        "doze",
        "treze",
        "catorze",
        "quinze",
        "dezasseis",
        "dezesseis",
        "dezassete",
        "dezessete",
        "dezoito",
        "dezenove",
        "vinte",
        "trinta",
        "quarenta",
        "cinquenta",
        "sessenta",
        "setenta",
        "oitenta",
        "noventa",
        "cem",
        "cento",
        "mil",
        "milhao",
        "milhoes",
        "milhão",
        "milhões",
        "bilhao",
        "bilhoes",
        "bilhão",
        "bilhões",
    ],
    plus_word="mais",
    digit_ordinal_suffixes=ORDINAL_SUFFIXES,
    canonical_ordinal_suffix=CANONICAL_SUFFIX,
    spelled_ordinals=SPELLED_ORDINALS,
)


@register_language
class PortugueseOperators(LanguageOperators):
    """Portuguese language operators: clitics, written numbers, word replacements."""

    def __init__(self) -> None:
        super().__init__(PORTUGUESE_CONFIG)
        self._number_normalizer = PortugueseNumberNormalizer(
            PORTUGUESE_CONFIG.currency_symbol_to_word,
        )

    def expand_contractions(self, text: str) -> str:
        """Merge hyphenated clitic pronouns (envie-me → enviame)."""
        return merge_hyphenated_clitics(text)

    def expand_written_numbers(self, text: str) -> str:
        """Convert Portuguese spelled-out numbers to digits (vinte e tres → 23)."""
        return self._number_normalizer(text)

    def fix_one_word_in_numeric_contexts(self, text: str) -> str:
        text = re.sub(r"(\d+)\s+um(a)?\b", r"\1 1", text, flags=re.IGNORECASE)
        text = re.sub(r"\bum(a)?\s+(\d)", r"1 \2", text, flags=re.IGNORECASE)
        text = re.sub(r"(\d+)um(a)?\b", r"\1 1", text, flags=re.IGNORECASE)
        text = re.sub(r"\bum(a)?(\d)", r"1 \2", text, flags=re.IGNORECASE)
        return text

    def get_word_replacements(self) -> dict[str, str]:
        return PORTUGUESE_REPLACEMENTS
