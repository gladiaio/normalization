from normalization.languages.base.language_config import LanguageConfig

_DEFAULT_CONFIG = LanguageConfig(code="default")


class LanguageOperators:
    """
    Base language operator and language-neutral fallback.

    Directly instantiable: when no config is provided, uses a minimal
    language-neutral config (code="default") with empty symbol/currency
    mappings and all optional fields set to None.

    Adding a new language = subclassing this and implementing the relevant
    methods. Each method is intentionally fine-grained so contributors can
    override only what they need. Default implementations are all no-ops.

    Number-related *data* (digit_words, number_words) lives in LanguageConfig.
    Override expand_written_numbers when the expansion *algorithm* differs.
    """

    def __init__(self, config: LanguageConfig | None = None):
        self.config = config if config is not None else _DEFAULT_CONFIG

    def expand_contractions(self, text: str) -> str:
        """Expand contractions (e.g. it's -> it is). No-op by default."""
        return text

    def expand_contractions_and_short_forms(self, text: str) -> str:
        """
        Expand contractions like expand_contractions, plus the short forms written with
        an apostrophe or glued to a number that expand_contractions leaves alone
        (nl "zo'n" -> "zo een", "foto's" -> "fotos", "14u30" -> "14 uur 30").

        Only a language with such short forms overrides this; the rest expand as usual.
        """
        return self.expand_contractions(text)

    def normalize_numeric_time_formats(self, text: str) -> str:
        """Normalize numeric time formats (e.g. 05:45pm -> 5:45 pm). No-op by default."""
        return text

    def normalize_time_formats_keeping_quantities(self, text: str) -> str:
        """
        Normalize time formats like normalize_numeric_time_formats, leaving the quantities
        a time-like phrase can also be (ro "la opt zece oameni") as they are.

        Only a language whose time reading tells times from quantities overrides this;
        the rest normalize as usual.
        """
        return self.normalize_numeric_time_formats(text)

    def fix_one_word_in_numeric_contexts(self, text: str) -> str:
        """
        Convert the language word for 'one' to its digit when adjacent to other digits.

        Example (English): '10 one one' -> '10 1 1', 'one 5' -> '1 5'
        No-op by default.
        """
        return text

    def get_word_replacements(self) -> dict[str, str]:
        """Return the word-level replacement dict for this language. Empty by default."""
        return {}

    def get_word_replacements_keeping_standard_words(self) -> dict[str, str]:
        """
        Return the word-level replacement dict without the entries that rewrite a single
        letter or a standard word into another word (nl "k" -> "ik", "u" -> "je").

        Read by apply_word_replacements_keeping_standard_words. Only a language whose
        table has such entries overrides this; the rest return get_word_replacements().
        """
        return self.get_word_replacements()

    def get_compound_minutes(self) -> dict[str, str]:
        """Build compound minute expressions for this language (e.g. 'twenty-one' → '21').

        Called by word-based time pattern steps to match spoken compound minute values
        such as 'two twenty-one p.m' → '2:21 pm'.

        Compound minute formation is language-specific: English uses 'twenty-one' /
        'twenty one', but other languages may form these differently (or not at all).
        Return an empty dict if the language does not use compound minute expressions.
        """
        return {}

    def expand_written_numbers(self, text: str) -> str:
        """
        Expand written-out number expressions to digit form.

        Example: "twenty three" -> "23", "fifty" -> "50", "one hundred" -> "100"
        Return the text unchanged if not applicable for this language.
        """
        return text

    def expand_written_numbers_protecting_ordinals(self, text: str) -> str:
        """
        Expand written-out numbers like expand_written_numbers, writing each ordinal
        the expansion reads as an ordinal placeholder (restored by restore_ordinals).

        Only a language whose number expansion itself reads ordinals overrides this
        (Danish: "første" -> the placeholder of 1); the rest expand as usual.
        """
        return self.expand_written_numbers(text)
