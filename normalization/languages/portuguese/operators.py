import re

from normalization.languages.base import LanguageConfig, LanguageOperators
from normalization.languages.portuguese.clitics import merge_hyphenated_clitics
from normalization.languages.portuguese.number_normalizer import (
    PortugueseNumberNormalizer,
)
from normalization.languages.portuguese.ordinals import (
    CANONICAL_SUFFIX,
    ORDINAL_SUFFIXES,
    SPELLED_ORDINALS,
)
from normalization.languages.portuguese.replacements import (
    PORTUGUESE_NOUNS_AFTER_DETERMINER,
    PORTUGUESE_REPLACEMENTS,
    PORTUGUESE_REPLACEMENTS_KEEPING_STANDARD_WORDS,
)
from normalization.languages.portuguese.sentence_replacements import (
    PORTUGUESE_SENTENCE_REPLACEMENTS,
    PORTUGUESE_SENTENCE_REPLACEMENTS_KEEPING_STANDARD_WORDS,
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
    sentence_replacements_keeping_standard_words=(
        PORTUGUESE_SENTENCE_REPLACEMENTS_KEEPING_STANDARD_WORDS
    ),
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

# Determiners of each gender, read by expand_contractions_and_short_forms (gladia-4): a
# noun of PORTUGUESE_NOUNS_AFTER_DETERMINER is folded only after one of its gender.
_DETERMINERS = {
    "m": (
        "o os um uns do dos no nos ao aos pelo pelos num nuns dum duns meu meus teu teus"
        " seu seus nosso nossos vosso vossos este estes esse esses aquele aqueles deste"
        " destes desse desses daquele daqueles neste nestes nesse nesses naquele"
        " naqueles cada outro outros novo novos mesmo mesmos todo todos"
    ).split(),
    "f": (
        "a as uma umas da das na nas à às pela pelas numa numas duma dumas minha minhas"
        " tua tuas sua suas nossa nossas vossa vossas esta estas essa essas aquela"
        " aquelas desta destas dessa dessas daquela daquelas nesta nestas nessa nessas"
        " naquela naquelas cada outra outras nova novas mesma mesmas toda todas"
    ).split(),
}
# A bare preposition is a noun cue too: it cannot come before a finite verb ("trabalho
# em equipe", "fora de controle").
_PREPOSITIONS = "de em sob sem com por para contra entre".split()
_RE_NOUN_AFTER_DETERMINER = {
    gender: re.compile(
        rf"\b((?:{'|'.join([*determiners, *_PREPOSITIONS])})\s+)"
        rf"({'|'.join(n for n, (_, g) in PORTUGUESE_NOUNS_AFTER_DETERMINER.items() if g == gender)})\b",
        re.IGNORECASE,
    )
    for gender, determiners in _DETERMINERS.items()
}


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

    def expand_contractions_and_short_forms(self, text: str) -> str:
        """gladia-4: a verb and its clitic stay two words, and nouns fold in context.

        A hyphenated clitic is not glued to its verb ("disse-me" -> "disse me", like the
        spaced "disse me"; "dar-te-ei" keeps its three parts): the hyphen becomes a space
        later, as anywhere else. A Brazilian noun of PORTUGUESE_NOUNS_AFTER_DETERMINER is
        written the Portugal way after a determiner of its gender or a preposition ("o
        controle" -> "o controlo", "em equipe" -> "em equipa"); its verb forms are left
        as they are ("que tu controles").
        """
        for regex in _RE_NOUN_AFTER_DETERMINER.values():
            text = regex.sub(
                lambda m: (
                    m.group(1)
                    + PORTUGUESE_NOUNS_AFTER_DETERMINER[m.group(2).lower()][0]
                ),
                text,
            )
        return text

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

    def get_word_replacements_keeping_standard_words(self) -> dict[str, str]:
        return PORTUGUESE_REPLACEMENTS_KEEPING_STANDARD_WORDS
