import re

from normalization.languages.base.language_config import LanguageConfig

# A year said in two pairs: a first number of 10 to 20 ("neunzehn", "tyve"), then a
# compound of 21 to 99 that is not a round ten ("vierundachtzig", "fireogfirs").
_YEAR_PREFIX_MIN = 10
_YEAR_PREFIX_MAX = 20
_YEAR_SUFFIX_MIN = 21
_YEAR_SUFFIX_MAX = 99
_TEN = 10
_RE_LETTER_WORD = re.compile(r"[^\W\d_]+")
_RE_WHITESPACE = re.compile(r"\s+")
_RE_DIGITS = re.compile(r"\d+")

_DEFAULT_CONFIG = LanguageConfig(
    code="default",
    # Read by remove_hesitation_sounds (gladia-4) only, for every language without a
    # module: sounds that are a word in none of them, each also matching its lengthened
    # forms ("hmmm", "eeee"). Letters repeated three times, so a letter or a two-letter
    # word is never matched.
    hesitation_sounds=["hmm", "mhm", "mmm", "eee", "yyy"],
)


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

    def fold_spelling_variants(self, text: str) -> str:
        """Write the spellings of one word that differ by convention one way, where a
        letter is read with its neighbours (Arabic: a hamza before "و" on its waw seat,
        "مسئول" -> "مسؤول"; Hindi: a nasal consonant before a consonant of its class
        as anusvara, "केन्द्रीय" -> "केंद्रीय"). Single-character folds belong in
        ``LanguageConfig.character_replacements``. Read by fold_spelling_variants
        (gladia-5). No-op by default."""
        return text

    def expand_contractions(self, text: str) -> str:
        """Expand contractions (e.g. it's -> it is). No-op by default."""
        return text

    def expand_contractions_without_slang(self, text: str) -> str:
        """Expand contractions, leaving chat abbreviations and slang as written.

        Read by expand_contractions_without_slang (gladia-4). Same as
        expand_contractions by default; a language whose expansion also rewrites
        slang overrides it.
        """
        return self.expand_contractions(text)

    def expand_abbreviations_around_names(self, text: str) -> str:
        """
        Expand the abbreviations whose reading depends on the words around them, read
        from their case before casefolding (en "St. Paul" -> "saint", "Main St." ->
        "street", "No. 1" -> "number 1"). Read by expand_abbreviations_around_names
        (gladia-4). No-op by default.
        """
        return text

    def expand_contractions_and_short_forms(self, text: str) -> str:
        """
        Expand contractions like expand_contractions, plus the short forms written with
        an apostrophe or glued to a number that expand_contractions leaves alone
        (nl "zo'n" -> "zo een", "foto's" -> "fotos", "14u30" -> "14 uur 30").

        Only a language with such short forms overrides this; the rest expand as
        expand_contractions_without_slang does.
        """
        return self.expand_contractions_without_slang(text)

    def expand_contractions_and_short_forms_keeping_regional_spellings(
        self, text: str
    ) -> str:
        """
        Like expand_contractions_and_short_forms, without respelling a word from the
        words around it (gladia-5). Only a language whose
        expand_contractions_and_short_forms respells words in context overrides this
        (pt "a equipe" -> "a equipa"); the rest expand as
        expand_contractions_and_short_forms does.
        """
        return self.expand_contractions_and_short_forms(text)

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

    def clock_time_is_quantity(self, before: str, cue: str, after: str) -> bool:
        """
        Whether a clock time that convert_clock_times (gladia-4) found after ``cue`` is
        rather a quantity said the same way, from the text ``before`` the cue and the
        text ``after`` the time (ro "la opt zece oameni", "a crescut la trei și
        jumătate"). ``cue`` is empty when the time has none.

        Only a language whose clock cues also come before amounts often enough to need
        it overrides this; the rest read every clock time the step finds.
        """
        return False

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

    def expand_compound_cardinals(self, text: str) -> str:
        """Expand compounds for a preset requesting this optional step."""
        return text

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
        (Danish: "første" -> the placeholder of 1); the rest expand as usual, after
        join_years_said_in_pairs.
        """
        return self.expand_written_numbers(self.join_years_said_in_pairs(text))

    def join_years_said_in_pairs(self, text: str) -> str:
        """Write a year said as two numbers as its digits ("neunzehn vierundachtzig"
        -> "1984") when ``config.reads_years_said_in_pairs`` is set: a word of 10 to 20
        followed by one word of 21 to 99 that is not a round ten. A range keeps its
        word or mark between the numbers ("zwanzig bis dreißig"), and a round second
        number stays apart ("zwanzig dreißig" -> "20 30"). Each word's value comes
        from the language's own expand_written_numbers."""
        if not self.config.reads_years_said_in_pairs:
            return text
        words = list(_RE_LETTER_WORD.finditer(text))
        pieces: list[str] = []
        done = 0
        i = 0
        while i < len(words) - 1:
            first, second = words[i], words[i + 1]
            year = self._year_of_pair(text, first, second)
            if year is None:
                i += 1
                continue
            pieces.append(text[done : first.start()])
            pieces.append(year)
            done = second.end()
            i += 2
        pieces.append(text[done:])
        return "".join(pieces)

    def _year_of_pair(self, text: str, first: re.Match, second: re.Match) -> str | None:
        if not _RE_WHITESPACE.fullmatch(text[first.end() : second.start()]):
            return None
        # Only a listed number word can start a year: no expansion of every word.
        if first.group(0).lower() not in (self.config.number_words or ()):
            return None
        prefix = self._value_of_word(first.group(0))
        if prefix is None or not _YEAR_PREFIX_MIN <= prefix <= _YEAR_PREFIX_MAX:
            return None
        suffix = self._value_of_word(second.group(0))
        if suffix is None or not _YEAR_SUFFIX_MIN <= suffix <= _YEAR_SUFFIX_MAX:
            return None
        if suffix % _TEN == 0:
            return None
        return f"{prefix}{suffix}"

    def _value_of_word(self, word: str) -> int | None:
        expanded = self.expand_written_numbers(word).strip()
        return int(expanded) if _RE_DIGITS.fullmatch(expanded) else None
