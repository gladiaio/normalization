"""All protect/restore placeholder step pairs.

Every protect step in Stage 1 has a matching restore step in Stage 3.
They live together in this file to keep the dependency explicit.
"""

import re

from normalization.constants.protectors import (
    FRACTION_PLACEHOLDER_END,
    FRACTION_PLACEHOLDER_PREFIX,
    FRACTION_PLACEHOLDER_SEPARATOR,
    ORDINAL_DIGIT_LETTERS,
    ORDINAL_PLACEHOLDER_END,
    ORDINAL_PLACEHOLDER_PREFIX,
    ProtectPlaceholder,
    fraction_placeholder,
    ordinal_placeholder,
    ordinal_placeholder_digits,
)
from normalization.languages.base import LanguageOperators
from normalization.steps.base import ProtectStep, RestoreStep, TextStep
from normalization.steps.registry import register_step

# ---------------------------------------------------------------------------
# Email symbols
# ---------------------------------------------------------------------------

_RE_EMAIL = re.compile(r"[a-zA-Z0-9_.+\-]+@[a-zA-Z0-9\-]+\.[a-zA-Z0-9.\-]+")


@register_step
class ProtectEmailSymbolsStep(TextStep):
    """Replace @ and . inside email addresses with placeholders.

    A single email match requires protecting two different symbols (@ → EMAIL_AT, . → EMAIL_DOT) in one pass. ProtectStep handles exactly one placeholder per substitution.
    """

    name = "protect_email_symbols"

    def __call__(self, text: str, operators: LanguageOperators) -> str:
        def _replace_email(match: re.Match) -> str:
            email = match.group(0)
            email = email.replace("@", f" {ProtectPlaceholder.EMAIL_AT.value} ")
            email = email.replace(".", f" {ProtectPlaceholder.EMAIL_DOT.value} ")
            return email

        return _RE_EMAIL.sub(_replace_email, text)


# An address whose domain ends on a letter or digit: a full stop right after it
# ends the sentence ("write to john@example.com. Thanks").
_RE_EMAIL_KEEPING_SENTENCE_END = re.compile(
    r"[a-zA-Z0-9_.+\-]+@[a-zA-Z0-9\-]+(?:\.[a-zA-Z0-9\-]+)+"
)


@register_step
class ProtectEmailSymbolsKeepingSentenceEndStep(TextStep):
    """Hold an e-mail address as one token, its @ and dots as placeholders.

    Same placeholders as protect_email_symbols, with two differences:

    - the address cannot end with a dot, so the full stop of the sentence after
      it stays punctuation ("john@example.com. Thanks" -> "... dot com thanks",
      where protect_email_symbols writes "... dot com dot thanks");
    - the address is lower-cased and its placeholders are glued to its parts, so
      it is one token, which expand_alphanumeric_codes leaves whole
      ("JOHN.DOE@EXAMPLE.COM" and "john123@example.com" are not spelled out).

    Uses TextStep directly: one match holds two different placeholders.
    """

    name = "protect_email_symbols_keeping_sentence_end"

    def __call__(self, text: str, operators: LanguageOperators) -> str:
        def _replace_email(match: re.Match) -> str:
            email = match.group(0).lower()
            email = email.replace("@", ProtectPlaceholder.EMAIL_AT.value)
            return email.replace(".", ProtectPlaceholder.EMAIL_DOT.value)

        return _RE_EMAIL_KEEPING_SENTENCE_END.sub(_replace_email, text)


@register_step
class RestoreEmailAtSymbolWithWordStep(TextStep):
    """Restore XATX placeholder with the language-specific 'at' word.

    When no word is configured for '@', restores the original '@' character
    so that placeholders never leak into the final output.
    """

    name = "restore_email_at_symbol_with_word"

    def __call__(self, text: str, operators: LanguageOperators) -> str:
        at_word = operators.config.symbols_to_words.get("@")
        if at_word is None:
            return text
        text = re.sub(
            rf"\s*{re.escape(ProtectPlaceholder.EMAIL_AT.value)}\s*",
            f" {at_word} ",
            text,
            flags=re.IGNORECASE,
        )
        return text


@register_step
class RestoreEmailDotSymbolWithWordStep(TextStep):
    """Restore XDOTX placeholder with the language-specific 'dot' word.

    When no word is configured for '.', restores the original '.' character
    so that placeholders never leak into the final output.
    """

    name = "restore_email_dot_symbol_with_word"

    def __call__(self, text: str, operators: LanguageOperators) -> str:
        dot_word = operators.config.symbols_to_words.get(".")
        if dot_word is None:
            return text
        text = re.sub(
            rf"\s*{re.escape(ProtectPlaceholder.EMAIL_DOT.value)}\s*",
            f" {dot_word} ",
            text,
            flags=re.IGNORECASE,
        )
        return text


# ---------------------------------------------------------------------------
# Phone plus symbol
# ---------------------------------------------------------------------------

_RE_PLUS_DIGIT = re.compile(r"\+(?=\d)")
_RE_PLUS_SPACE_DIGIT = re.compile(r"\+\s+(\d)")


@register_step
class ProtectPhonePlusSymbolStep(TextStep):
    """Replace "+" when it appears right before a digit (like in phone numbers) with a special placeholder.

    The regex pattern "\\+(?=\\d)" means:
    - Match a literal "+" character
    - But only if it is immediately followed by a number (0-9)
    - The digit is NOT included in the match (it stays untouched)

    For example:
    "+123456" → the "+" is replaced, but "123456" stays the same.

    Note: The pattern uses a lookahead (?=\\d), which checks what comes next
    without capturing it as part of the match.
    """

    name = "protect_phone_plus_symbol"

    def __call__(self, text: str, operators: LanguageOperators) -> str:
        return _RE_PLUS_DIGIT.sub(ProtectPlaceholder.PHONE_PLUS.value, text)


@register_step
class RestorePhonePlusSymbolStep(TextStep):
    """Restore XPLUSX placeholder back to + and collapse trailing space.

    Beyond the plain replace, it must also collapse "+ <digit>" → "+<digit>" (e.g. after casefold splits the token). RestoreStep only does plain string replacement.
    """

    name = "restore_phone_plus_symbol"

    def __call__(self, text: str, operators: LanguageOperators) -> str:
        text = text.replace(ProtectPlaceholder.PHONE_PLUS.value.lower(), "+")
        text = text.replace(ProtectPlaceholder.PHONE_PLUS.value, "+")
        text = _RE_PLUS_SPACE_DIGIT.sub(r"+\1", text)
        return text


# ---------------------------------------------------------------------------
# Time colon
# ---------------------------------------------------------------------------

_RE_TIME_COLON = re.compile(r"(\d{1,2}):(\d{2})")


@register_step
class ProtectTimeColonStep(ProtectStep):
    """Protect the colon used in time expressions like HH:MM.
    Matches times written with one or two digits for the hour and exactly two digits for the minutes (e.g., "9:30", "12:05").
    The colon between them is temporarily replaced with a placeholder so it is not modified or removed by later text-processing steps.

    Example:
    "9:30" → "9§30"  (colon replaced with placeholder)
    """

    name = "protect_time_colon"
    placeholder = ProtectPlaceholder.TIME_COLON

    def _pattern(self, operators: LanguageOperators) -> re.Pattern:
        return _RE_TIME_COLON


@register_step
class RestoreTimeColonStep(RestoreStep):
    """Restore § placeholder back to colon."""

    name = "restore_time_colon"
    placeholder = ProtectPlaceholder.TIME_COLON

    def _replacement(self, operators: LanguageOperators) -> str:
        return ":"


# ---------------------------------------------------------------------------
# Unit decimal  (9.8 m/s -> 9‡8 m/s)
# ---------------------------------------------------------------------------

_RE_DECIMAL_IN_UNIT = re.compile(r"(\d+)\.(\d+)(?=\s*(?:km|m)/[hs]\b)")


@register_step
class ProtectUnitDecimalStep(ProtectStep):
    """Replace . in decimal unit expressions with ‡ placeholder (e.g. 9.8 m/s → 9‡8 m/s)."""

    name = "protect_unit_decimal"
    placeholder = ProtectPlaceholder.UNIT_DECIMAL

    def _pattern(self, operators: LanguageOperators) -> re.Pattern:
        return _RE_DECIMAL_IN_UNIT


# ---------------------------------------------------------------------------
# Unit slash  (km/h, m/s -> km†h, m†s)
# ---------------------------------------------------------------------------

_RE_UNIT_SLASH = re.compile(r"\b(km|m)/([hs])\b")


@register_step
class ProtectUnitSlashStep(ProtectStep):
    """Replace / in unit expressions with † placeholder (e.g. km/h → km†h)."""

    name = "protect_unit_slash"
    placeholder = ProtectPlaceholder.UNIT_SLASH

    def _pattern(self, operators: LanguageOperators) -> re.Pattern:
        return _RE_UNIT_SLASH


@register_step
class RestoreUnitSlashStep(RestoreStep):
    """Restore † placeholder back to /."""

    name = "restore_unit_slash"
    placeholder = ProtectPlaceholder.UNIT_SLASH

    def _replacement(self, operators: LanguageOperators) -> str:
        return "/"


@register_step
class RestoreUnitDecimalAsWordStep(RestoreStep):
    """Restore ‡ placeholder with the language-specific decimal word."""

    name = "restore_unit_decimal_as_word"
    placeholder = ProtectPlaceholder.UNIT_DECIMAL

    def _replacement(self, operators: LanguageOperators) -> str:
        if operators.config.decimal_word is None:
            return " "
        return f" {operators.config.decimal_word} "


@register_step
class RestoreUnitDecimalWithWordOrSeparatorStep(RestoreUnitDecimalAsWordStep):
    """Restore ‡ placeholder with the decimal word, or with the separator.

    A language with no decimal word gets its own decimal separator back
    ("9.8 m/s" stays "9.8 m/s"), as restore_decimal_separator_with_word_or_separator
    does for the other decimals, where restore_unit_decimal_as_word writes "9 8".
    """

    name = "restore_unit_decimal_with_word_or_separator"

    def _replacement(self, operators: LanguageOperators) -> str:
        if operators.config.decimal_word is None:
            return operators.config.decimal_separator
        return super()._replacement(operators)


# ---------------------------------------------------------------------------
# Number separator commas  (1, 2, 3 -> 1 ¤ 2 ¤ 3)
# ---------------------------------------------------------------------------

# Multi-digit list commas first ("60, 70") so they are not treated as joinable
# digit-sequence separators.
_RE_MULTI_DIGIT_LIST_COMMA = re.compile(r"(\d{2,}),\s+(?=\d{2,})")
_RE_COMMA_SEP = re.compile(r"(\d+),\s+(?=\d)")
_RE_DOT_SEP = re.compile(r"(\d+)\.\s+(?=\d)")


@register_step
class ProtectNumberSeparatorCommasStep(TextStep):
    """Protect commas/dots between digits before remove_symbols.

    - Multi-digit list commas ("60, 70") -> ¶ (restored as space after digit
      collapsing, so the groups stay separate).
    - Single-digit / mixed lists ("1, 2, 3") and spaced dots -> ¤ (stripped so
      the groups join).
    """

    name = "protect_number_separator_commas"

    def __call__(self, text: str, operators: LanguageOperators) -> str:
        list_sep = ProtectPlaceholder.NUMBER_LIST_COMMA.value
        join_sep = ProtectPlaceholder.NUMBER_SEPARATOR.value
        text = _RE_MULTI_DIGIT_LIST_COMMA.sub(rf"\1 {list_sep} ", text)
        text = _RE_COMMA_SEP.sub(rf"\1 {join_sep} ", text)
        text = _RE_DOT_SEP.sub(rf"\1 {join_sep} ", text)
        return text


# A comma or a sentence end followed by a space, between two numbers
# ("July 4, 1976", "in 1984. 19 people").
_RE_PUNCTUATION_BETWEEN_NUMBERS = re.compile(r"(\d)\s*[,;.!?]\s+(?=\d)")
# Digit groups chained by one kind of hyphen, slash, colon or apostrophe
# ("2-3", "05/02/2024", "2:1", "5'10", "555-123-4567").
_RE_SYMBOL_CHAIN = re.compile(r"(?<!\d)\d+(?:\s*[-\u2013\u2014/:']\s*\d+)+")
_RE_CHAIN_SEPARATOR = re.compile(r"\s*([-\u2013\u2014/:'])\s*")
_HYPHENS = "-\u2013\u2014"
_APOSTROPHE = "'"
# Lengths of the groups of a hyphenated date: year first (2024-05-02) or last
# (02-05-2024, 02-05-24).
_YEAR_DIGITS = 4
_DAY_MONTH_MAX_DIGITS = 2
_SHORT_YEAR_DIGITS = 2
_DATE_GROUPS = 3
# Groups of a phone number or a code written with hyphens (555-123-4567).
_MIN_PHONE_GROUPS = 3
# An area code in parentheses just before a chain: "(619) 981-0181" is one number.
_RE_AREA_CODE_BEFORE = re.compile(r"\(\d+\)\s*$")
# Digits of a thousands group (Swiss 1'000).
_THOUSANDS_GROUP_DIGITS = 3


def _is_hyphenated_date(groups: list[str]) -> bool:
    if len(groups) != _DATE_GROUPS:
        return False
    first, middle, last = (len(g) for g in groups)
    if middle > _DAY_MONTH_MAX_DIGITS:
        return False
    if first == _YEAR_DIGITS:
        return last <= _DAY_MONTH_MAX_DIGITS
    return first <= _DAY_MONTH_MAX_DIGITS and last in (_SHORT_YEAR_DIGITS, _YEAR_DIGITS)


def _is_one_hyphenated_number(groups: list[str]) -> bool:
    """A phone number or a code written with hyphens, not a range or a date."""
    if len(groups) >= _MIN_PHONE_GROUPS:
        return not _is_hyphenated_date(groups)
    return False


@register_step
class ProtectNumberSeparatorsKeepingNumbersApartStep(TextStep):
    """Keep two numbers apart when a separator stands between them.

    A comma or a sentence end followed by a space ("July 4, 1976", "1984. 19"),
    a hyphen or dash ("2-3 days", "2024-05-02"), a slash ("3/4", "05/02/2024"),
    a colon ("2:1"; a time such as "10:30" is protected before) and an apostrophe
    ("5'10") are replaced by the list marker, which the digit collapse never
    crosses and which is restored as a space at the end. Between the groups of a
    hyphen, slash, colon or apostrophe chain the marker is glued to the next group
    ("2 ¶1"), which tells fix_one_word_in_numeric_contexts_across_number_separators
    that the two sides were digits.

    A number written with hyphens that is a phone number or a code (three groups
    or more that are not a date, or two groups after an area code in parentheses,
    "(619) 981-0181"), and a
    number written with an apostrophe between thousands (1'000), are joined here:
    their separator is removed.

    Uses TextStep directly: one pass handles several separators, and what a hyphen
    becomes depends on the whole chain of groups.
    """

    name = "protect_number_separators_keeping_numbers_apart"

    def __call__(self, text: str, operators: LanguageOperators) -> str:
        marker = ProtectPlaceholder.NUMBER_LIST_COMMA.value
        text = _RE_PUNCTUATION_BETWEEN_NUMBERS.sub(rf"\1 {marker} ", text)

        def _mark_chain(match: re.Match) -> str:
            chain = match.group(0)
            separators = set(_RE_CHAIN_SEPARATOR.findall(chain))
            groups = _RE_CHAIN_SEPARATOR.split(chain)[::2]
            if separators <= set(_HYPHENS) and (
                _is_one_hyphenated_number(groups)
                or _RE_AREA_CODE_BEFORE.search(match.string[: match.start()])
            ):
                return "".join(groups)
            if separators == {_APOSTROPHE} and all(
                len(g) == _THOUSANDS_GROUP_DIGITS for g in groups[1:]
            ):
                return "".join(groups)
            return f" {marker}".join(groups)

        return _RE_SYMBOL_CHAIN.sub(_mark_chain, text)


@register_step
class RemoveNumberSeparatorMarkersStep(TextStep):
    """Strip ¤ markers from the text.

    Uses TextStep directly: the marker is deleted entirely (not restored to a
    character or word). RestoreStep replaces with a non-empty string; here the
    surrounding whitespace must also be collapsed to nothing.
    """

    name = "remove_number_separator_markers"

    def __call__(self, text: str, operators: LanguageOperators) -> str:
        return re.sub(
            rf"\s*{re.escape(ProtectPlaceholder.NUMBER_SEPARATOR.value)}\s*",
            "",
            text,
        )


@register_step
class RestoreNumberListCommasStep(TextStep):
    """Restore ¶ list-comma markers as a single space after digit collapsing."""

    name = "restore_number_list_commas"

    def __call__(self, text: str, operators: LanguageOperators) -> str:
        return re.sub(
            rf"\s*{re.escape(ProtectPlaceholder.NUMBER_LIST_COMMA.value)}\s*",
            " ",
            text,
        )


# ---------------------------------------------------------------------------
# Decimal separator  (moved from protect_decimal_separator.py)
# ---------------------------------------------------------------------------


@register_step
class ProtectDecimalSeparatorStep(ProtectStep):
    """Protect the decimal separator from being removed by RemoveSymbolsStep."""

    name = "protect_decimal_separator"
    placeholder = ProtectPlaceholder.DECIMAL_SEPARATOR

    def _pattern(self, operators: LanguageOperators) -> re.Pattern:
        safe_separator = re.escape(operators.config.decimal_separator)
        return re.compile(rf"(\d+){safe_separator}(\d+)")


# The two characters a number is written with as a decimal separator.
_DECIMAL_SEPARATOR_CHARACTERS = (".", ",")


@register_step
class ProtectDecimalSeparatorInEitherConventionStep(ProtectDecimalSeparatorStep):
    """Protect the decimal separator, and the other separator before one or two digits.

    Same as protect_decimal_separator, which protects the language's own decimal
    separator between any two digit groups. The other separator ("." when the
    language writes ",", and the reverse) is protected too when one or two digits
    follow it and the number goes no further ("3.5 Prozent" in German): such a
    group cannot be a thousands group, and it would otherwise be read as two
    numbers. Numbers with more groups ("1.2.3", "192.168.1.1") and a number glued
    to a letter ("v1.5") are left alone, and so is one followed by a dot, a day
    and a month ("am 3.5." in German). A clock time ("12.30 Uhr") is held
    before this step runs. This is the rule of the open fix for #53 (PR #62),
    which changes protect_decimal_separator itself; gladia-4 takes it under this
    name so that gladia-3 does not change.
    """

    name = "protect_decimal_separator_in_either_convention"

    def __call__(self, text: str, operators: LanguageOperators) -> str:
        text = super().__call__(text, operators)
        decimal_separator = operators.config.decimal_separator
        if decimal_separator not in _DECIMAL_SEPARATOR_CHARACTERS:
            return text
        (other,) = set(_DECIMAL_SEPARATOR_CHARACTERS) - {decimal_separator}
        other_decimal = re.compile(
            rf"(?<![\w.,])(\d+){re.escape(other)}(\d{{1,2}})(?![\d.]|,\d)"
        )
        return other_decimal.sub(rf"\1{self.placeholder.value}\2", text)


# A day and a month written with dots ("3.5." in "dne 3.5. přijde") that a decimal
# protect step read as a decimal, the language's own separator being ".": the last
# dot is followed by a word that starts with a small letter or a digit (not a sentence
# end), or protect_number_separators_keeping_numbers_apart already made it a separator
# before a year ("3.5. 2020" -> "3.5 ¶ 2020").
_RE_DOTTED_DAY_MONTH = re.compile(
    rf"(?<![\d.,])(\d{{1,2}}){ProtectPlaceholder.DECIMAL_SEPARATOR.value}(\d{{1,2}})"
    rf"(?=\.\s+(?:\d|[^\W\d_])|(\s*{ProtectPlaceholder.NUMBER_LIST_COMMA.value}\s*\d{{4}}(?!\d)))"
)


_LAST_DAY = 31
_LAST_MONTH = 12


def _keep_dotted_day_month(text: str) -> str:
    """Give back the dot of a day and a month a decimal protect step held."""

    def keep(match: re.Match[str]) -> str:
        day, month = int(match.group(1)), int(match.group(2))
        if not (1 <= day <= _LAST_DAY and 1 <= month <= _LAST_MONTH):
            return match.group(0)
        after = text[match.end() + 1 :].lstrip()
        if match.group(3) or after[:1].isdigit() or after[:1].islower():
            return f"{match.group(1)}.{match.group(2)}"
        return match.group(0)

    return _RE_DOTTED_DAY_MONTH.sub(keep, text)


@register_step
class ProtectDecimalSeparatorKeepingDottedDatesStep(ProtectDecimalSeparatorStep):
    """protect_decimal_separator, leaving a day and a month written with dots alone.

    In a language whose decimal separator is ".", a day and a month written with a
    dot after each (cs "dne 3.5. přijde", pl "3.5. rano") are a date when the next
    word starts with a small letter or a digit: they keep their dots, and read as
    two numbers like "3. 5.". A decimal before a sentence end ("6.5. Then") is still
    a decimal.
    """

    name = "protect_decimal_separator_keeping_dotted_dates"

    def __call__(self, text: str, operators: LanguageOperators) -> str:
        return _keep_dotted_day_month(super().__call__(text, operators))


@register_step
class ProtectDecimalSeparatorInEitherConventionKeepingDottedDatesStep(
    ProtectDecimalSeparatorInEitherConventionStep
):
    """protect_decimal_separator_in_either_convention, leaving a day and a month
    written with dots alone, as protect_decimal_separator_keeping_dotted_dates does."""

    name = "protect_decimal_separator_in_either_convention_keeping_dotted_dates"

    def __call__(self, text: str, operators: LanguageOperators) -> str:
        return _keep_dotted_day_month(super().__call__(text, operators))


@register_step
class RestoreDecimalSeparatorWithWordStep(RestoreStep):
    """Restore XDECIMALX placeholder with the language-specific decimal word."""

    name = "restore_decimal_separator_with_word"
    placeholder = ProtectPlaceholder.DECIMAL_SEPARATOR

    def _replacement(self, operators: LanguageOperators) -> str:
        if operators.config.decimal_word is None:
            return " "
        return f" {operators.config.decimal_word} "


@register_step
class RestoreDecimalSeparatorWithWordOrSeparatorStep(
    RestoreDecimalSeparatorWithWordStep
):
    """Restore XDECIMALX placeholder with the decimal word, or with the separator.

    A language with no decimal word gets its own decimal separator back ("6.5"
    and "6,5" both give "6.5" in a language that writes "."), where
    restore_decimal_separator_with_word writes a space and the decimal reads as
    two numbers ("6 5").
    """

    name = "restore_decimal_separator_with_word_or_separator"

    def _replacement(self, operators: LanguageOperators) -> str:
        if operators.config.decimal_word is None:
            return operators.config.decimal_separator
        return super()._replacement(operators)


# ---------------------------------------------------------------------------
# Hyphenated letter spelling  (b-o-b -> bxltrx oxltrx bxltrx)
# ---------------------------------------------------------------------------


@register_step
class ProtectHyphenatedLetterSpellingStep(TextStep):
    """Mark single-letter-hyphen sequences to prevent false conversions.

    Uses TextStep directly: the replacement is a per-match function that splits on '-' and suffixes each individual letter. Example: "b-o-b" → "bxltrx oxltrx bxltrx".
    """

    name = "protect_hyphenated_letter_spelling"

    def __call__(self, text: str, operators: LanguageOperators) -> str:
        def _add_marker(match: re.Match) -> str:
            letters = match.group(0).split("-")
            suffix = ProtectPlaceholder.SPELLING_SUFFIX.value
            return " ".join(f"{letter}{suffix}" for letter in letters)

        return re.sub(r"\b([a-zA-Z](?:-[a-zA-Z])+)\b", _add_marker, text)


# ---------------------------------------------------------------------------
# Space-separated letter spelling  (j o h a n n -> jxltrx oxltrx ...)
# ---------------------------------------------------------------------------


@register_step
class ProtectSpaceSeparatedLetterSpellingStep(TextStep):
    """Mark sequences of 3+ single letters to prevent false conversions.

    Uses TextStep directly: same reason as ProtectHyphenatedLetterSpellingStep —
    the replacement is a per-match function that suffixes each individual letter.
    """

    name = "protect_space_separated_letter_spelling"

    def __call__(self, text: str, operators: LanguageOperators) -> str:
        def _add_marker(match: re.Match) -> str:
            letters = match.group(0).split()
            suffix = ProtectPlaceholder.SPELLING_SUFFIX.value
            return " ".join(f"{letter}{suffix}" for letter in letters)

        return re.sub(r"\b([a-zA-Z](?:\s+[a-zA-Z]){2,})\b", _add_marker, text)


@register_step
class RemoveLetterSpellingMarkersStep(TextStep):
    """Strip xltrx suffix markers from letters.

    Uses TextStep directly: the suffix is a token-embedded string (not a
    standalone token), so removal requires a regex word-boundary match.
    Example: "bxltrx oxltrx bxltrx" → "b o b"
    """

    name = "remove_letter_spelling_markers"

    def __call__(self, text: str, operators: LanguageOperators) -> str:
        suffix = ProtectPlaceholder.SPELLING_SUFFIX.value
        return re.sub(rf"\b([a-z]){re.escape(suffix)}\b", r"\1", text)


# ---------------------------------------------------------------------------
# Ordinals  (1er -> xordxbx -> 1er; 2ème -> xordxcx -> 2e)
# ---------------------------------------------------------------------------


_RE_ORDINAL_PLACEHOLDER = re.compile(
    rf"{ORDINAL_PLACEHOLDER_PREFIX}([{ORDINAL_DIGIT_LETTERS}]+){ORDINAL_PLACEHOLDER_END}"
)


@register_step
class ProtectDigitOrdinalsStep(TextStep):
    """Hold digit ordinals as ordinal placeholders (fr '2ème' -> the ordinal 2).

    Uses TextStep directly: the placeholder carries the ordinal's number, spelled in
    letters, so it is built per match. Reads ``operators.config.digit_ordinal_suffixes``.
    The token must be digits then a suffix, alone: a digit or letter before it ('AF1er')
    or a letter after it ('1e5') leaves it a code. A suffix with no letter ('.') only
    counts before another word: '3. maj' is an ordinal, a sentence-final '3.' is not.
    Runs before expand_alphanumeric_codes, which would space the suffix out letter by
    letter, and before remove_diacritics, which turns 'º' into 'o'. restore_ordinals
    writes the placeholder back with the language's canonical suffix.
    """

    name = "protect_digit_ordinals"

    def __call__(self, text: str, operators: LanguageOperators) -> str:
        suffixes = operators.config.digit_ordinal_suffixes
        if not suffixes:
            return text
        alternatives = []
        for suffix in sorted(suffixes, key=lambda s: len(s), reverse=True):
            if any(c.isalpha() for c in suffix):
                alternatives.append(rf"{re.escape(suffix)}(?!\w)")
            else:
                alternatives.append(rf"{re.escape(suffix)}(?=\s+\w)")
        pattern = re.compile(
            rf"(?<![\w.,])(\d+)(?:{'|'.join(alternatives)})", re.IGNORECASE
        )
        return pattern.sub(lambda m: ordinal_placeholder(m.group(1)), text)


# Most digits of a number read as an ordinal before a dot: "1976." is a year that ends
# a sentence, whatever the word after it.
_MAX_DOTTED_ORDINAL_DIGITS = 3
_RE_LAST_WORD = re.compile(r"(\w+)\W*$")


@register_step
class ProtectDigitOrdinalsReadingSentenceEndsStep(TextStep):
    """Hold digit ordinals, and read a number followed by a dot as a sentence end
    unless a cue says it is an ordinal.

    Same as protect_digit_ordinals for a suffix with letters (fr '2ème', da '1ste').
    A suffix with no letter (da, de, no '1.') is an ordinal only when the number has
    at most three digits and one of these holds:

    - the next word is in ``operators.config.dotted_ordinal_words_after``, whatever its
      case: a month or a noun an ordinal is written before ('am 1. Mai', 'den 2.
      Verdenskrig');
    - the word before the number is in ``operators.config.dotted_ordinal_words_before``:
      an article or a contracted preposition ('die 2. Frau', 'im 20. Jahrhundert');
    - the next word starts with a small letter ('på 11. pladsen', 'Ludwig XIV. war')
      or a digit ('am 1. 2. Mai').

    Otherwise the dot ends a sentence: 'Han kom i 1976. Det var godt.' and 'Er wurde
    25. Dann ...' keep the bare number, like 'Han kom i 1976, det var godt.'. A year
    is never an ordinal, so a text written in small letters ('i 1976. det var') reads
    the same. protect_digit_ordinals reads every '1.' before a word as an ordinal.
    Uses TextStep directly, as protect_digit_ordinals does.
    """

    name = "protect_digit_ordinals_reading_sentence_ends"

    def __call__(self, text: str, operators: LanguageOperators) -> str:
        config = operators.config
        suffixes = config.digit_ordinal_suffixes
        if not suffixes:
            return text
        after = {w.casefold() for w in config.dotted_ordinal_words_after or []}
        before = {w.casefold() for w in config.dotted_ordinal_words_before or []}
        lettered: list[str] = []
        bare: list[str] = []
        for suffix in sorted(suffixes, key=lambda s: len(s), reverse=True):
            if any(c.isalpha() for c in suffix):
                lettered.append(rf"{re.escape(suffix)}(?!\w)")
            else:
                bare.append(re.escape(suffix))
        alternatives = []
        if lettered:
            alternatives.append(rf"(?P<lettered>{'|'.join(lettered)})")
        if bare:
            alternatives.append(rf"(?:{'|'.join(bare)})(?=\s+(?P<next>\w+))")
        pattern = re.compile(
            rf"(?<![\w.,])(?P<digits>\d+)(?:{'|'.join(alternatives)})", re.IGNORECASE
        )

        def _is_ordinal(match: re.Match[str]) -> bool:
            if match.groupdict().get("lettered"):
                return True
            if len(match["digits"]) > _MAX_DOTTED_ORDINAL_DIGITS:
                return False
            following = match["next"]
            if following.casefold() in after:
                return True
            previous = _RE_LAST_WORD.search(match.string[: match.start()])
            if previous and previous.group(1).casefold() in before:
                return True
            return following[0].isdigit() or following[0].islower()

        return pattern.sub(
            lambda m: (
                ordinal_placeholder(m["digits"]) if _is_ordinal(m) else m.group(0)
            ),
            text,
        )


@register_step
class RestoreOrdinalsStep(TextStep):
    """Write each ordinal placeholder as digits plus the language's canonical suffix.

    Uses TextStep directly: the digits come from the placeholder and the suffix from
    ``operators.config.canonical_ordinal_suffix``, ``canonical_ordinal_suffix_by_number``
    and ``canonical_ordinal_suffix_by_ending`` (fr 'xordxbx' -> '1er', 'xordxcx' -> '2e').
    Runs last, so no later step can space out, strip or glue the suffix.
    """

    name = "restore_ordinals"

    def __call__(self, text: str, operators: LanguageOperators) -> str:
        if ORDINAL_PLACEHOLDER_PREFIX not in text:
            return text
        default = operators.config.canonical_ordinal_suffix or ""
        by_number = operators.config.canonical_ordinal_suffix_by_number or {}
        by_ending = sorted(
            (operators.config.canonical_ordinal_suffix_by_ending or {}).items(),
            key=lambda item: len(item[0]),
            reverse=True,
        )

        def _suffix(digits: str) -> str:
            if digits in by_number:
                return by_number[digits]
            for ending, suffix in by_ending:
                if digits.endswith(ending):
                    return suffix
            return default

        def _restore(match: re.Match) -> str:
            digits = ordinal_placeholder_digits(match.group(1))
            return digits + _suffix(digits)

        return _RE_ORDINAL_PLACEHOLDER.sub(_restore, text)


# ---------------------------------------------------------------------------
# Fractions  (3/4, 3 / 4 -> xfrcxdxex -> 3/4)
# ---------------------------------------------------------------------------

# A typed fraction: two groups of 1 to 3 digits around a slash, spaces allowed, that no
# other digit, letter, slash, hyphen or decimal group touches ("03/05/2024" and
# "5/5-2020" are dates).
_RE_TYPED_FRACTION = re.compile(
    r"(?<![\w/.,])(\d{1,3})\s*/\s*(\d{1,3})(?![\w/]|\s*[/\-\u2013]\s*\d|[.,]\d)"
)
_RE_SLASH_BEFORE = re.compile(r"/\s*$")
_RE_FRACTION_PLACEHOLDER = re.compile(
    rf"{FRACTION_PLACEHOLDER_PREFIX}([{ORDINAL_DIGIT_LETTERS}]+)"
    rf"{FRACTION_PLACEHOLDER_SEPARATOR}([{ORDINAL_DIGIT_LETTERS}]+)"
    rf"{FRACTION_PLACEHOLDER_END}"
)


@register_step
class ProtectFractionsStep(TextStep):
    """Hold a typed fraction as a fraction placeholder ('3/4', '3 / 4' -> the fraction
    3/4), which restore_fractions writes back as '3/4'.

    A fraction is two groups of 1 to 3 digits around one slash, with or without spaces,
    that no letter, other slash or decimal group touches, with no leading zero and a
    numerator smaller than the denominator: '3/4', '1/2 kg', '18/20' and the fraction
    of '29 3/4' are held. A day and month or a ratio ('02/05', '12/03', '24/7'), a date
    of three groups ('03/05/2024', '5/5-2020'), a unit ('km/h', 'l/100') and a longer
    number ('2020/2021') are left to the steps after, which keep their parts apart. A
    score or a range with a hyphen ('2-1') is not
    read. Runs after split_vulgar_fractions_from_whole_numbers, which writes '¾' as
    '3/4'. Uses TextStep directly: the placeholder carries both numbers.
    """

    name = "protect_fractions"

    def __call__(self, text: str, operators: LanguageOperators) -> str:
        def _hold(match: re.Match[str]) -> str:
            if _RE_SLASH_BEFORE.search(match.string[: match.start()]):
                return match.group(0)
            numerator, denominator = match.group(1), match.group(2)
            # A group with a leading zero, or a numerator not below the denominator,
            # is a date, a time or a ratio ("02/05", "24/7", "12/03"), not a fraction.
            if numerator.startswith("0") or denominator.startswith("0"):
                return match.group(0)
            if int(numerator) >= int(denominator):
                return match.group(0)
            return fraction_placeholder(match.group(1), match.group(2))

        return _RE_TYPED_FRACTION.sub(_hold, text)


@register_step
class RestoreFractionsStep(TextStep):
    """Write each fraction placeholder as its numerator, a slash and its denominator
    ('xfrcxdxex' -> '3/4'). Runs last, so no later step can remove the slash.
    Uses TextStep directly: the digits come from the placeholder."""

    name = "restore_fractions"

    def __call__(self, text: str, operators: LanguageOperators) -> str:
        if FRACTION_PLACEHOLDER_PREFIX not in text:
            return text
        return _RE_FRACTION_PLACEHOLDER.sub(
            lambda m: (
                f"{ordinal_placeholder_digits(m.group(1))}/"
                f"{ordinal_placeholder_digits(m.group(2))}"
            ),
            text,
        )
