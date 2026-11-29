import re

from normalization.languages.base import LanguageConfig, LanguageOperators
from normalization.languages.portuguese.clitics import merge_hyphenated_clitics
from normalization.languages.portuguese.clock_times import (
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
from normalization.languages.portuguese.roman_numerals import (
    NUMERAL_NOUNS,
    REGNAL_ARTICLES,
    REGNAL_NAMES,
    REGNAL_ORDINAL_MAX,
    REGNAL_SPELLED_ORDINALS,
    ROMAN_SHAPED_WORDS,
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
    numeral_nouns=NUMERAL_NOUNS,
    regnal_names=REGNAL_NAMES,
    roman_shaped_words=ROMAN_SHAPED_WORDS,
    regnal_ordinal_max=REGNAL_ORDINAL_MAX,
    regnal_articles=REGNAL_ARTICLES,
    regnal_spelled_ordinals=REGNAL_SPELLED_ORDINALS,
    code="pt",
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
    # gladia-4's currency words: the singular after 1, the plural after any other number.
    currency_words={
        "EUR": ("euro", "euros"),
        "USD": ("dólar", "dólares"),
        "BRL": ("real", "reais"),
        "GBP": ("libra", "libras"),
        "JPY": ("iene", "ienes"),
        "CHF": ("franco", "francos"),
        "CENT": ("centavo", "centavos"),
    },
    # Also ordinary words: read as money only when a symbol or code was written.
    currency_word_homographs=["real", "franco"],
    currency_word_variants={"cêntimo": "CENT", "cêntimos": "CENT"},
    currency_amount_linkers=["de"],
    currency_subunit_words=["centavo", "centavos", "cêntimo", "cêntimos"],
    currency_and_words=["e"],
    currency_cents_joiners=["e"],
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
    # Read by remove_hesitation_sounds (gladia-4): sounds that are never a word.
    # Not the interjection "ah".
    hesitation_sounds=["eh", "ehm", "hm", "hum", "mm", "mhm"],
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
    degree_words={
        "°": ("grau", "graus"),
        "°C": ("grau celsius", "graus celsius"),
        "°F": ("grau fahrenheit", "graus fahrenheit"),
    },
    spoken_symbols={
        "-": "menos",
        "×": "vezes",
        "÷": "dividido por",
        "±": "mais ou menos",
        "≥": "maior ou igual a",
        "≤": "menor ou igual a",
        "~": "cerca de",
        "&": "e",
    },
    joined_hyphen_prefixes=["e"],
    # Elided preposition ('copo d'água'): a word of its own.
    elision_prefixes=["d"],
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
        # gladia-4 writes currency symbols with convert_currency_symbols_to_words, after
        # the whole amount, and agrees the word with it: its expansion leaves them.
        self._number_normalizer_leaving_currency = PortugueseNumberNormalizer()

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

    def expand_contractions_and_short_forms_keeping_regional_spellings(
        self, text: str
    ) -> str:
        """gladia-5: a verb and its clitic stay two words, and no noun is respelled.

        The nouns of PORTUGUESE_NOUNS_AFTER_DETERMINER keep the spelling they are
        written with wherever they stand: folding them after a determiner only gave one
        noun two spellings ("a equipe" -> "a equipa", "era equipe" kept), and they
        cannot be folded everywhere, as the same spellings are verb forms ("que ele
        equipe", "que tu controles").
        """
        return text

    def expand_written_numbers(self, text: str) -> str:
        """Convert Portuguese spelled-out numbers to digits (vinte e tres → 23)."""
        return self._number_normalizer(text)

    def expand_written_numbers_protecting_ordinals(self, text: str) -> str:
        """Like expand_written_numbers, leaving currency symbols to gladia-4's currency
        steps."""
        return self._number_normalizer_leaving_currency(
            self.join_years_said_in_pairs(text)
        )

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
