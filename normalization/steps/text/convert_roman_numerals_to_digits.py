import re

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
# A one-letter numeral can be a numeral only after a name: "I" alone never is, as it
# is a word in several languages (en "I", da "I" = you, it "I" = the), but it is with
# an ordinal suffix (fr "François Ier"). L, C, D and M never are ("Marine Le Pen").
_SINGLE_LETTER_NUMERALS = "VX"
_SINGLE_LETTER_NUMERALS_WITH_SUFFIX = "IVX"
# The numerals of two or three letters that hold L, C, D or M are left as words:
# they are acronyms and words far more often than numbers (CD, DC, MD, CV, XL, CC,
# MIX, DIX, LIV, CLI, MMM).
_LETTERS_OF_SHORT_ACRONYMS = set("LCDM")
_MIN_LENGTH_WITH_LCDM = 4
# A two-letter numeral next to a word in capitals is read as part of a text in
# capitals, where it is more likely a word (da "VI GÅR HJEM", es "VI A TU HERMANO").
_LENGTH_SKIPPED_IN_CAPITALS = 2
_RE_PREVIOUS_TOKEN = re.compile(r"(?:(\S+)\s+)?(\S+)\s+$")
# A word after one of these, or first in the text, starts a sentence: a capital
# there marks the sentence, not a name ("The V sign", "Das V steht").
_SENTENCE_ENDS = ".!?"
# A letter glued to a word by a hyphen is a letter ("X-ray", "V-shaped", ro "V-am").
_RE_HYPHEN_WORD = re.compile(r"^-[^\W\d_]")
_RE_NEXT_TOKEN = re.compile(r"^\s+(\S+)")
_RE_NON_LETTERS = re.compile(r"[\W\d_]+")


def _roman_value(numeral: str) -> int:
    """'XIV' -> 14: a letter worth less than the next one is subtracted."""
    values = [_ROMAN_VALUES[letter] for letter in numeral]
    return sum(
        -value if i + 1 < len(values) and values[i + 1] > value else value
        for i, value in enumerate(values)
    )


def _is_numeral(word: str) -> bool:
    return bool(word) and _RE_CANONICAL_ROMAN.fullmatch(word) is not None


def _is_name(token: str) -> bool:
    """A word with a capital then small letters only, with no punctuation after it."""
    return (
        len(token) > 1
        and token.isalpha()
        and token[0].isupper()
        and token[1:].islower()
    )


def _starts_sentence(word_before: str | None) -> bool:
    return word_before is None or word_before[-1] in _SENTENCE_ENDS


def _is_word_in_capitals(token: str) -> bool:
    """A word in capitals that is not a numeral, one letter long too ('A', 'GÅR')."""
    letters = _RE_NON_LETTERS.sub("", token)
    return bool(letters) and letters.isupper() and not _is_numeral(letters)


@register_step
class ConvertUppercaseRomanNumeralsToDigitsStep(TextStep):
    """Convert Roman numerals written in capitals to digits, up to MMMCMXCIX.

    Same as convert_roman_numerals_to_digits, but reads any well-formed numeral
    ('Louis XIV' -> 'Louis 14', 'siglo XXI' -> 'siglo 21', 'Super Bowl LVIII' ->
    'Super Bowl 58') and only one written in capitals, so a word is never read as a
    numeral (da 'vi', cs 'v', tr 'ııı'). A numeral is converted when it has:

    - two letters or more, made of I, V and X ('II', 'XIV', 'XXI');
    - four letters or more when it holds L, C, D or M ('LVIII', 'MCMLXXXIV'): the
      shorter ones are acronyms or words ('CD', 'DC', 'CV', 'XL', 'MIX', 'DIX');
    - one letter, V or X, right after a name ('Charles V', 'Karl X'), or I with an
      ordinal suffix (fr 'François Ier'). 'I' is never converted on its own. A word
      in capitals that starts a sentence is not a name ('The V sign', 'Das V'), so a
      numeral of one letter after the first word of a sentence stays a letter
      ('Louis V' alone too), and so does a letter after a small word ('la lettre
      V') or before a hyphen ('X-ray', ro 'V-am').

    A two-letter numeral next to a word in capitals, one letter long too, is left
    alone (da 'VI GÅR HJEM', es 'VI A TU HERMANO').
    A numeral glued to a letter suffix of ``operators.config.digit_ordinal_suffixes``
    is written as a digit ordinal (fr 'XXe' -> '20e'), which protect_digit_ordinals
    then holds. Runs before expand_alphanumeric_codes_keeping_digit_runs.
    """

    name = "convert_uppercase_roman_numerals_to_digits"

    def __call__(self, text: str, operators: LanguageOperators) -> str:
        suffixes = [
            s for s in operators.config.digit_ordinal_suffixes or [] if s.isalpha()
        ]
        suffix_group = ""
        if suffixes:
            alternatives = "|".join(
                re.escape(s)
                for s in sorted(suffixes, key=lambda s: len(s), reverse=True)
            )
            suffix_group = rf"(?P<suffix>{alternatives})?"
        pattern = re.compile(rf"(?<!\w)(?P<numeral>[IVXLCDM]+){suffix_group}(?!\w)")

        def _convert(match: re.Match) -> str:
            numeral = match.group("numeral")
            suffix = match.groupdict().get("suffix") or ""
            if not _is_numeral(numeral):
                return match.group(0)
            before = _RE_PREVIOUS_TOKEN.search(text[: match.start()])
            after = _RE_NEXT_TOKEN.search(text[match.end() :])
            previous = before.group(2) if before else ""
            following = after.group(1) if after else ""
            if len(numeral) == 1:
                letters = (
                    _SINGLE_LETTER_NUMERALS_WITH_SUFFIX
                    if suffix
                    else _SINGLE_LETTER_NUMERALS
                )
                after_name = (
                    before is not None
                    and _is_name(previous)
                    and not _starts_sentence(before.group(1))
                )
                hyphenated = _RE_HYPHEN_WORD.match(text[match.end() :]) is not None
                if numeral not in letters or not after_name or hyphenated:
                    return match.group(0)
            elif set(numeral) & _LETTERS_OF_SHORT_ACRONYMS:
                if len(numeral) < _MIN_LENGTH_WITH_LCDM:
                    return match.group(0)
            if len(numeral) == _LENGTH_SKIPPED_IN_CAPITALS and (
                _is_word_in_capitals(previous) or _is_word_in_capitals(following)
            ):
                return match.group(0)
            return f"{_roman_value(numeral)}{suffix}"

        return pattern.sub(_convert, text)
