import re
from functools import lru_cache

from normalization.constants.protectors import ordinal_placeholder
from normalization.languages.base import LanguageOperators
from normalization.steps.base import TextStep
from normalization.steps.registry import register_step

_ROMAN_REPLACEMENTS: dict[str, str] = {
    "ii": "2",
    "iii": "3",
    "iv": "4",
    "v": "5",
    "vi": "6",
    "vii": "7",
    "viii": "8",
    "ix": "9",
}


@register_step
class ConvertRomanNumeralsToDigitsStep(TextStep):
    """Convert simple Roman numerals (II-IX) to Arabic digits in full text.

    Runs before expand_alphanumeric_codes to prevent 'VIII' -> 'V I I I'.
    Only converts ii-ix to avoid false positives with single letters like 'I'.
    Skips 'v' when adjacent to digits (version-like contexts: v2, v 12).

    When ``operators.config.roman_numerals_uppercase_only`` is True, multi-letter
    numerals match only in ALL CAPS (so Swedish/Norwegian ``vi`` / ``Vi`` are not
    read as 6). Standalone ``V`` still matches as 5 for titles like ``Louis V``.
    """

    name = "convert_roman_numerals_to_digits"

    def __call__(self, text: str, operators: LanguageOperators) -> str:
        upper_only = operators.config.roman_numerals_uppercase_only
        for roman, arabic in _ROMAN_REPLACEMENTS.items():
            if roman == "v":
                if upper_only:
                    text = re.sub(
                        r"(?<!\d )(?<!\d)\bV\b(?!\s*\d)",
                        arabic,
                        text,
                    )
                else:
                    text = re.sub(
                        r"(?<!\d )(?<!\d)\bv\b(?!\s*\d)",
                        arabic,
                        text,
                        flags=re.IGNORECASE,
                    )
            elif upper_only:
                token = roman.upper()
                text = re.sub(rf"\b{re.escape(token)}\b", arabic, text)
            else:
                text = re.sub(rf"\b{roman}\b", arabic, text, flags=re.IGNORECASE)
        return text


# Every well-formed Roman numeral from I to MMMCMXCIX, in its canonical form only:
# "IIII", "VX" or "IC" are not numerals.
_RE_CANONICAL_ROMAN = re.compile(
    r"M{0,3}(?:CM|CD|D?C{0,3})(?:XC|XL|L?X{0,3})(?:IX|IV|V?I{0,3})"
)
_ROMAN_VALUES = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100, "D": 500, "M": 1000}
# The one-letter numerals that are read: L, C, D and M alone are letters or units
# ("vitamin C", "Marine Le Pen").
_SINGLE_LETTER_NUMERALS = "IVX"
# The numerals of two or three letters that hold L, C, D or M are acronyms and words far
# more often than numbers (CD, DC, MD, CV, XL, CC, MIX, DIX, LIV, CLI, MMM): they are
# read only after a numeral noun or a regnal name.
_LETTERS_OF_SHORT_ACRONYMS = set("LCDM")
_MIN_LENGTH_WITH_LCDM = 4
# Without a list of the language's roman-shaped words, a two-letter numeral next to a
# word in capitals is read as part of a text in capitals, where it is more likely a
# word (da "VI GÅR HJEM").
_LENGTH_SKIPPED_IN_CAPITALS = 2
_RE_PREVIOUS_TOKEN = re.compile(r"(\S+)\s+$")
_RE_NEXT_TOKEN = re.compile(r"^\s+(\S+)")
_RE_NON_LETTERS = re.compile(r"[\W\d_]+")
# A word after one of these, or first in the text, starts a sentence.
_SENTENCE_ENDS = ".!?"


def _roman_value(numeral: str) -> int:
    """'XIV' -> 14: a letter worth less than the next one is subtracted."""
    values = [_ROMAN_VALUES[letter] for letter in numeral]
    return sum(
        -value if i + 1 < len(values) and values[i + 1] > value else value
        for i, value in enumerate(values)
    )


def _is_numeral(word: str) -> bool:
    return bool(word) and _RE_CANONICAL_ROMAN.fullmatch(word) is not None


def _starts_sentence(text_before: str) -> bool:
    stripped = text_before.rstrip()
    return not stripped or stripped[-1] in _SENTENCE_ENDS


def _is_word_in_capitals(token: str) -> bool:
    """A word in capitals that is not a numeral, one letter long too ('A', 'GÅR')."""
    letters = _RE_NON_LETTERS.sub("", token)
    return bool(letters) and letters.isupper() and not _is_numeral(letters)


def numbering_words_alternatives(words: list[str]) -> str:
    """An alternation of ``words``, longest first, in which a space or a hyphen inside
    an entry matches either ('Jean-Paul', 'Jean Paul')."""
    return "|".join(
        re.sub(r"\\[ -]", r"[\\s-]+", re.escape(word))
        for word in sorted(words, key=lambda word: len(word), reverse=True)
    )


@lru_cache
def numbering_words_pattern(words: tuple[str, ...]) -> re.Pattern[str] | None:
    """Matches text that ends with one of ``words`` then spaces, whatever the case."""
    if not words:
        return None
    alternatives = numbering_words_alternatives(list(words))
    return re.compile(rf"(?<!\w)(?:{alternatives})\s+$", re.IGNORECASE)


@register_step
class ConvertUppercaseRomanNumeralsToDigitsStep(TextStep):
    """Convert Roman numerals written in capitals to digits, up to MMMCMXCIX.

    Same as convert_roman_numerals_to_digits, but reads any well-formed numeral
    ('Louis XIV' -> 'Louis 14', 'siglo XXI' -> 'siglo 21', 'Super Bowl LVIII' ->
    'Super Bowl 58') and only one written in capitals, so a word in small letters is
    never read as a numeral (da 'vi', cs 'v', tr 'ııı').

    A numeral right after a numeral noun (``operators.config.numeral_nouns``: en
    'chapter', 'world war'; fr 'tome') or a regnal name (``operators.config.
    regnal_names``: 'Henri', 'John Paul') is always read ('chapitre V', 'Henry V',
    'WORLD WAR II'). After a regnal name, a number up to
    ``operators.config.regnal_ordinal_max`` is written as an ordinal, as it is said
    ('Henry V' -> 'Henry 5th', es 'Felipe VI' -> 'Felipe 6º', but 'Alfonso XIII' ->
    'Alfonso 13'). Elsewhere:

    - a numeral of two letters or more made of I, V and X is read ('XIV', 'XXI'),
      unless it is a word of the language (``operators.config.roman_shaped_words``:
      es 'VI A TU HERMANO'); a language with no such list leaves a two-letter numeral
      next to a word in capitals alone (da 'VI GÅR HJEM');
    - one holding L, C, D or M is read from four letters ('LVIII', 'MCMLXXXIV'); the
      shorter ones are acronyms ('CD', 'DC', 'CV', 'XL', 'MIX');
    - one letter, I, V or X, is read only with an ordinal suffix and not at the start
      of a sentence ('le Ve siècle' -> 'le 5e siècle'); otherwise it stays a letter
      ('Malcolm X', 'the letter V', 'vitamin C', 'V-am').

    A numeral glued to a letter suffix of ``operators.config.digit_ordinal_suffixes``
    is written as a digit ordinal (fr 'XXe' -> '20e'), which protect_digit_ordinals
    then holds. Runs before expand_alphanumeric_codes_keeping_digit_runs.
    """

    name = "convert_uppercase_roman_numerals_to_digits"

    def __call__(self, text: str, operators: LanguageOperators) -> str:
        config = operators.config
        suffixes = [s for s in config.digit_ordinal_suffixes or [] if s.isalpha()]
        suffix_group = ""
        if suffixes:
            alternatives = "|".join(
                re.escape(s)
                for s in sorted(suffixes, key=lambda s: len(s), reverse=True)
            )
            suffix_group = rf"(?P<suffix>{alternatives})?"
        pattern = re.compile(rf"(?<!\w)(?P<numeral>[IVXLCDM]+){suffix_group}(?!\w)")
        numbering_words = numbering_words_pattern(
            tuple((config.numeral_nouns or []) + (config.regnal_names or []))
        )
        regnal_names = numbering_words_pattern(tuple(config.regnal_names or []))
        regnal_ordinal_max = config.regnal_ordinal_max
        roman_shaped_words = (
            None
            if config.roman_shaped_words is None
            else {word.lower() for word in config.roman_shaped_words}
        )

        def _convert(match: re.Match) -> str:
            numeral = match.group("numeral")
            suffix = match.groupdict().get("suffix") or ""
            if not _is_numeral(numeral):
                return match.group(0)
            if len(numeral) == 1 and numeral not in _SINGLE_LETTER_NUMERALS:
                return match.group(0)
            text_before = text[: match.start()]
            if numbering_words is not None and numbering_words.search(text_before):
                value = _roman_value(numeral)
                if (
                    regnal_ordinal_max is not None
                    and value <= regnal_ordinal_max
                    and regnal_names is not None
                    and regnal_names.search(text_before)
                ):
                    return ordinal_placeholder(str(value))
                return f"{value}{suffix}"
            if len(numeral) == 1:
                if not suffix or _starts_sentence(text_before):
                    return match.group(0)
            elif set(numeral) & _LETTERS_OF_SHORT_ACRONYMS:
                if len(numeral) < _MIN_LENGTH_WITH_LCDM:
                    return match.group(0)
            elif roman_shaped_words is not None:
                if numeral.lower() in roman_shaped_words:
                    return match.group(0)
            elif len(numeral) == _LENGTH_SKIPPED_IN_CAPITALS:
                before = _RE_PREVIOUS_TOKEN.search(text_before)
                after = _RE_NEXT_TOKEN.search(text[match.end() :])
                if (before and _is_word_in_capitals(before.group(1))) or (
                    after and _is_word_in_capitals(after.group(1))
                ):
                    return match.group(0)
            return f"{_roman_value(numeral)}{suffix}"

        return pattern.sub(_convert, text)
