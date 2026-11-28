import re

from normalization.constants.protectors import ProtectPlaceholder
from normalization.constants.technical_names import FILE_EXTENSIONS, TOP_LEVEL_DOMAINS
from normalization.languages.base import LanguageOperators
from normalization.steps.registry import register_step
from normalization.steps.text.convert_dots_to_words_in_technical_contexts import (
    ConvertDotsToWordsInTechnicalContextsStep,
)

# A dotted abbreviation: a single letter, then groups of one to three letters,
# each followed by its dot ("a.k.a.", "t.ex.", "G.m.b.H.", "ș.a.m.d.").
_RE_DOTTED_ABBREVIATION = re.compile(r"(?<![\w.@])[^\W\d_]\.(?:[^\W\d_]{1,3}\.)+")
# Two words joined by a dot and nothing more ("home.Then", "casa.luego").
_RE_TWO_DOTTED_WORDS = re.compile(r"(?<![\w.@])([^\W\d_]+)\.([^\W\d_]+)(?![\w@]|\.\w)")
# A country domain or a short file extension ("example.de", "photo.js").
_TWO_LETTER_ENDING = 2

# Digit groups joined by dots and nothing more ("24.12.2023", "06.12.34.56.78").
_RE_DOTTED_DIGIT_GROUPS = re.compile(r"(?<![\w.,])\d+(?:\.\d+){2,}(?![\w]|[.,]\d)")
_DATE_GROUPS = 3
_FULL_YEAR_DIGITS = 4
_SHORT_YEAR_DIGITS = 2
_DAY_MONTH_DIGITS = 2
_MAX_DAY = 31
_MAX_MONTH = 12
# A phone number written with dots: five groups or more of two digits ("06.12.34.56.78").
_MIN_PHONE_GROUPS = 5
_PHONE_GROUP_DIGITS = 2


def _is_date(groups: list[str]) -> bool:
    """D.M.YYYY or DD.MM.YY with a valid day and month."""
    if len(groups) != _DATE_GROUPS:
        return False
    day, month, year = groups
    if len(year) == _SHORT_YEAR_DIGITS:
        if len(day) != _DAY_MONTH_DIGITS or len(month) != _DAY_MONTH_DIGITS:
            return False
    elif len(year) != _FULL_YEAR_DIGITS:
        return False
    if len(day) > _DAY_MONTH_DIGITS or len(month) > _DAY_MONTH_DIGITS:
        return False
    return 1 <= int(day) <= _MAX_DAY and 1 <= int(month) <= _MAX_MONTH


def _is_phone_number(groups: list[str]) -> bool:
    return len(groups) >= _MIN_PHONE_GROUPS and all(
        len(g) == _PHONE_GROUP_DIGITS for g in groups
    )


def _is_technical_ending(word: str) -> bool:
    lowered = word.lower()
    return (
        len(word) == _TWO_LETTER_ENDING
        or lowered in TOP_LEVEL_DOMAINS
        or lowered in FILE_EXTENSIONS
    )


@register_step
class ConvertDotsToWordsInTechnicalContextsKeepingDatesAndSentencesStep(
    ConvertDotsToWordsInTechnicalContextsStep
):
    """Write the dot word only in a technical name, not in a date, a phone number or a sentence.

    Before convert_dots_to_words_in_technical_contexts reads what is left, one rule
    for every language:

    - a dotted abbreviation loses its dots, in lower case as in upper case
      ("a.k.a." -> "a k a", "t.ex." -> "t ex", "G.m.b.H." -> "G m b H");
    - two words joined by a dot are a sentence written without its space when the
      second one starts with a capital ("home.Then", "M.Dupont") or is neither a
      domain ending nor a file extension ("casa.luego"): the dot becomes a space.
      A two-letter ending is a country domain ("example.de");
    - three digit groups that form a valid date, D.M.YYYY or DD.MM.YY, are kept
      apart like a date written with slashes ("24.12.2023" -> "24 12 2023");
    - five groups or more of two digits are a phone number, joined like the
      spaced form ("06.12.34.56.78" -> "0612345678").

    Domains, file names, IP addresses and versions keep the dot word
    ("example.com", "report.pdf", "192.168.1.1", "1.2.3").
    """

    name = "convert_dots_to_words_in_technical_contexts_keeping_dates_and_sentences"

    def __call__(self, text: str, operators: LanguageOperators) -> str:
        text = _RE_DOTTED_DIGIT_GROUPS.sub(_read_digit_groups, text)
        text = _RE_DOTTED_ABBREVIATION.sub(
            lambda m: m.group(0).replace(".", " "), text
        )
        text = _RE_TWO_DOTTED_WORDS.sub(_split_sentences, text)
        return super().__call__(text, operators)


def _read_digit_groups(match: re.Match) -> str:
    groups = match.group(0).split(".")
    if _is_date(groups):
        marker = ProtectPlaceholder.NUMBER_LIST_COMMA.value
        return f" {marker}".join(groups)
    if _is_phone_number(groups):
        return "".join(groups)
    return match.group(0)


def _split_sentences(match: re.Match) -> str:
    left, right = match.group(1), match.group(2)
    # A capital then lower-case letters ("Then"); "ASP.NET" stays a name.
    starts_sentence = right[0].isupper() and (len(right) == 1 or right[1:].islower())
    if starts_sentence or not _is_technical_ending(right):
        return f"{left}. {right}"
    return match.group(0)
