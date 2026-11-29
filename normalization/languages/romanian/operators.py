from normalization.languages.base import LanguageConfig, LanguageOperators
from normalization.languages.registry import register_language
from normalization.languages.romanian.clock_times import (
    CLOCK_FULL_HOUR_CUES,
    CLOCK_HOUR_NUMBERS,
    CLOCK_MINUTES_AFTER_HOUR,
    CLOCK_MINUTES_JOINERS,
    CLOCK_RANGE_ENDS,
    CLOCK_RANGE_STARTS,
    CLOCK_TIME_PREPOSITIONS,
    CLOCK_TIME_WORDS_BEFORE,
)
from normalization.languages.romanian.number_normalizer import (
    NUMBER_WORDS,
    RomanianNumberNormalizer,
)
from normalization.languages.romanian.roman_numerals import (
    NUMERAL_NOUNS,
    REGNAL_ARTICLES,
    REGNAL_NAMES,
    REGNAL_ORDINAL_MAX,
    REGNAL_SPELLED_ORDINALS,
    ROMAN_SHAPED_WORDS,
)
from normalization.languages.romanian.time_normalizer import RomanianTimeNormalizer

_ROMANIAN_DIGIT_WORDS: dict[str, str] = {
    "zero": "0",
    "unu": "1",
    "doi": "2",
    "două": "2",
    "trei": "3",
    "patru": "4",
    "cinci": "5",
    "șase": "6",
    "sase": "6",
    "șapte": "7",
    "sapte": "7",
    "opt": "8",
    "nouă": "9",
    # Excluded on purpose: "una" (also the pronoun "one"), and the diacritic-less "doua" and
    # "noua", which also spell "a doua" (the second) and "noua" (the new one).
}

ROMANIAN_CONFIG = LanguageConfig(
    numeral_nouns=NUMERAL_NOUNS,
    regnal_names=REGNAL_NAMES,
    roman_shaped_words=ROMAN_SHAPED_WORDS,
    regnal_ordinal_max=REGNAL_ORDINAL_MAX,
    regnal_articles=REGNAL_ARTICLES,
    regnal_spelled_ordinals=REGNAL_SPELLED_ORDINALS,
    code="ro",
    decimal_separator=",",
    # Folded form: the steps that write and match the decimal word run after
    # remove_diacritics, so "3,5" and "trei virgulă cinci" both become "3 virgula 5".
    decimal_word="virgula",
    thousand_separator=".",
    symbols_to_words={
        "@": "arond",
        ".": "punct",
        "+": "plus",
        "=": "egal",
        ">": "mai mare decât",
        "<": "mai mic decât",
        "°": "grade",
        "°C": "grade celsius",
        "°F": "grade fahrenheit",
        "%": "la sută",
    },
    currency_symbol_to_word={
        "€": "euro",
        "$": "dolari",
        "£": "lire",
    },
    # gladia-4's currency words: the singular after 1, the plural after any other number;
    # the "de" said after 20 and above ("20 de lei") is left out.
    currency_words={
        "RON": ("leu", "lei"),
        "EUR": ("euro", "euro"),
        "USD": ("dolar", "dolari"),
        "GBP": ("liră", "lire"),
        "CHF": ("franc", "franci"),
        "CENT": ("cent", "cenți"),
    },
    currency_amount_linkers=["de"],
    currency_subunit_words=["ban", "bani", "cent", "cenți"],
    currency_and_words=["și"],
    filler_words=[
        # Post-diacritics forms: remove_diacritics runs before remove_filler_words, so the
        # hesitations "ăă"/"ăăă" arrive as "aa"/"aaa". A single "ă" is not listed (it becomes
        # "a", a real word), and neither is "îî" (it becomes "ii", the pronoun "îi").
        "aa",
        "aaa",
        "aaaa",
        "ee",
        "eee",
        "mm",
        "mmm",
        "hm",
        "hmm",
        "mhm",
        "ahm",
        "ehm",
        "eh",
    ],
    # Read by remove_hesitation_sounds (gladia-4): sounds that are never a word.
    # Matched before remove_diacritics, so "ă" is never the word "a".
    # "aaa", not "aa" (the AA battery).
    hesitation_sounds=["ă", "aaa", "ee", "eh", "ehm", "ahm", "hm", "mm", "mhm"],
    digit_words=_ROMANIAN_DIGIT_WORDS,
    number_words=NUMBER_WORDS,
    plus_word="plus",
    # Currency codes and acronyms are read as words ("RON", "ANAF"), and "RON" is not "lei".
    expand_all_caps_letter_by_letter=False,
    # Roman numerals only in capitals ("Capitolul VII"): "vii" (you come), "vi" ("vi se
    # pare") and "ii" written without diacritics are everyday words.
    roman_numerals_uppercase_only=True,
    degree_words={
        "°": ("grad", "grade"),
        "°C": ("grad celsius", "grade celsius"),
        "°F": ("grad fahrenheit", "grade fahrenheit"),
    },
    spoken_symbols={
        "-": "minus",
        "×": "ori",
        "÷": "împărțit la",
        "±": "plus minus",
        "≥": "mai mare sau egal cu",
        "≤": "mai mic sau egal cu",
        "~": "aproximativ",
        "&": "și",
    },
    # ă, â, î, ș and ț are letters of the Romanian alphabet: 'fată' is not 'fata'.
    kept_letters="ăâîșț",
    # The cedilla forms are an older spelling of ș and ț.
    letter_variants={"ş": "ș", "ţ": "ț"},
    # The decimal word is written folded above, which gladia-3 reads.
    inserted_word_spellings={"virgula": "virgulă"},
    clock_time_words_before=CLOCK_TIME_WORDS_BEFORE,
    clock_time_prepositions=CLOCK_TIME_PREPOSITIONS,
    clock_full_hour_cues=CLOCK_FULL_HOUR_CUES,
    clock_minutes_joiners=CLOCK_MINUTES_JOINERS,
    clock_hour_numbers=CLOCK_HOUR_NUMBERS,
    clock_minutes_after_hour=CLOCK_MINUTES_AFTER_HOUR,
    clock_range_starts=CLOCK_RANGE_STARTS,
    clock_range_ends=CLOCK_RANGE_ENDS,
)


@register_language
class RomanianOperators(LanguageOperators):
    def __init__(self) -> None:
        super().__init__(ROMANIAN_CONFIG)
        self._time_normalizer = RomanianTimeNormalizer()
        self._number_normalizer = RomanianNumberNormalizer(
            ROMANIAN_CONFIG.currency_symbol_to_word,
            ROMANIAN_CONFIG.decimal_word or "virgula",
        )
        # gladia-4 writes currency symbols with convert_currency_symbols_to_words, after
        # the whole amount, and agrees the word with it: its expansion leaves them.
        self._number_normalizer_leaving_currency = RomanianNumberNormalizer(
            None,
            ROMANIAN_CONFIG.decimal_word or "virgula",
            read_ordinal_contexts=True,
            keep_de_before_non_nouns=True,
        )

    def normalize_numeric_time_formats(self, text: str) -> str:
        """Spoken and dotted clock times to H:MM (e.g. la opt și un sfert → la 8:15).

        Romanian says times with words ("opt și jumătate", "opt fără un sfert"); they are
        converted here, before the time-colon protection, so they end up exactly like a
        written "8:30".
        """
        return self._time_normalizer(text)

    def normalize_time_formats_keeping_quantities(self, text: str) -> str:
        """No-op: in gladia-4, convert_clock_times reads Romanian clock times from the
        clock time data, as in every language, and asks clock_time_is_quantity which
        of them are quantities."""
        return text

    def clock_time_is_quantity(self, before: str, cue: str, after: str) -> bool:
        """A quantity said like a time ("la opt zece oameni", "după trei și jumătate de
        ani", "costă la trei și douăzeci", "la 8 la sută", "la 1 decembrie")."""
        return self._time_normalizer.is_quantity(before, cue, after)

    def expand_written_numbers(self, text: str) -> str:
        """Convert Romanian spelled-out numbers to digits (e.g. douăzeci și cinci → 25)."""
        return self._number_normalizer(text)

    def expand_written_numbers_protecting_ordinals(self, text: str) -> str:
        """expand_written_numbers for gladia-4, which also reads an ordinal after
        "de-al"/"de-a" ("cel de-al doilea" → "cel de-al 2") and "întâi" after a noun
        ("Liga întâi" → "Liga 1"), and keeps the "de" after a number before a word that
        is not a counted noun ("am 20 de făcut", "în 2024 de Crăciun"). Leaves currency
        symbols to gladia-4's currency steps."""
        return self._number_normalizer_leaving_currency(
            self.join_years_said_in_pairs(text)
        )

    def get_word_replacements(self) -> dict[str, str]:
        from normalization.languages.romanian.replacements import ROMANIAN_REPLACEMENTS

        return ROMANIAN_REPLACEMENTS
