"""Swedish surface forms that gladia-3 otherwise splits, merges or drops.

These rewrites run from Swedish operator methods that gladia-3 already calls,
so the published preset YAML stays unchanged.
"""

from __future__ import annotations

import re

from normalization.constants.protectors import ProtectPlaceholder

# Letter token that survives symbol removal and digit collapse, then becomes a
# space at the end of the pipeline. This branch has no list-comma marker.
_LIST_MARKER = "xnumgapx"
_FRACTION_SLASH = ProtectPlaceholder.UNIT_SLASH.value
_TIME_PLACEHOLDER = ProtectPlaceholder.TIME_COLON.value

REGNAL_NAMES = (
    "Karl",
    "Gustav",
    "Gustaf",
    "Oscar",
    "Oskar",
    "Erik",
    "Johan",
    "Kristina",
    "Kristian",
    "Fredrik",
    "Carl",
)

_LETTER = r"[^\W\d_]"
_HYPHENS = "-‐‑"
_APOSTROPHES = "'’‘`"
_DASHES = "-‐‑–—"

# Dotted abbreviations, longest first. The trailing dot is part of the token,
# so a sentence-final form still expands ("t.ex." -> "till exempel").
_DOTTED_ABBREVIATIONS: tuple[tuple[str, str], ...] = (
    ("t.ex.", "till exempel"),
    ("bl.a.", "bland annat"),
    ("o.s.v.", "och så vidare"),
    ("osv.", "och så vidare"),
    ("m.m.", "med mera"),
    ("m.fl.", "med flera"),
    ("fr.o.m.", "från och med"),
    ("t.o.m.", "till och med"),
    ("p.g.a.", "på grund av"),
    ("d.v.s.", "det vill säga"),
    ("kl.", "klockan"),
    ("dr.", "doktor"),
    ("nr.", "nummer"),
)

_ONES_ORDINALS = (
    "",
    "första",
    "andra",
    "tredje",
    "fjärde",
    "femte",
    "sjätte",
    "sjunde",
    "åttonde",
    "nionde",
)
_TEEN_ORDINALS = {
    10: "tionde",
    11: "elfte",
    12: "tolfte",
    13: "trettonde",
    14: "fjortonde",
    15: "femtonde",
    16: "sextonde",
    17: "sjuttonde",
    18: "artonde",
    19: "nittonde",
}
_TENS_ORDINALS = {
    20: "tjugonde",
    30: "trettionde",
    40: "fyrtionde",
    50: "femtionde",
    60: "sextionde",
    70: "sjuttionde",
    80: "åttionde",
    90: "nittionde",
}
_TENS_PREFIXES = {
    20: "tjugo",
    30: "trettio",
    40: "fyrtio",
    50: "femtio",
    60: "sextio",
    70: "sjuttio",
    80: "åttio",
    90: "nittio",
}

_DIGIT_PLURALS = {
    0: "nollor",
    1: "ettor",
    2: "tvåor",
    3: "treor",
    4: "fyror",
    5: "femmor",
    6: "sexor",
    7: "sjuor",
    8: "åttor",
    9: "nior",
    10: "tior",
}

_SPELLED_ORDINAL_TO_DIGITS: dict[str, str] = {}

_REGNAL_ALT = "|".join(
    re.escape(name) for name in sorted(REGNAL_NAMES, key=len, reverse=True)
)
_SPELLED_ORDINAL_ALT = ""

_RE_DOTTED_ABBREVIATION = re.compile(
    r"(?<!\w)(" + "|".join(re.escape(src) for src, _ in _DOTTED_ABBREVIATIONS) + r")",
    re.IGNORECASE,
)
_ABBREVIATION_MAP = {src.lower(): dst for src, dst in _DOTTED_ABBREVIATIONS}

_RE_HESITATION = re.compile(r"(?<!\w)(?:öhm|ehm|öh|äh)(?!\w)", re.IGNORECASE)
_RE_LETTER_HYPHEN = re.compile(rf"({_LETTER})[{_HYPHENS}](?={_LETTER})")
_RE_APOSTROPHE_IN_WORD = re.compile(rf"(?<={_LETTER})[{_APOSTROPHES}](?={_LETTER})")
_RE_COLON_ORDINAL = re.compile(r"\b(\d{1,3}):([ae])\b", re.IGNORECASE)
_RE_COLON_PLURAL = re.compile(r"\b(\d{1,2}):or\b", re.IGNORECASE)
_RE_ACRONYM_GENITIVE = re.compile(rf"\b({_LETTER}{{2,}}):s\b")
_RE_STANDALONE_KR = re.compile(r"\bkr\b", re.IGNORECASE)
_RE_ST_AFTER_NUMBER = re.compile(r"\b(\d+)\s*st\b", re.IGNORECASE)
_RE_SECTION = re.compile(r"(?<!\d)§(?!\d)")
_RE_SPACED_DEGREE = re.compile(r"(\d+)\s*°\s*([CF])\b", re.IGNORECASE)
_RE_DEGREE = re.compile(r"(\d+)\s+°(?!\s*[CF]\b)")
_RE_IPV4 = re.compile(r"\b\d{1,3}(?:\.\d{1,3}){3}\b")
_RE_DOTTED_DATE = re.compile(r"\b\d{1,2}\.\d{1,2}\.\d{2,4}\b")
_RE_THOUSANDS_DOT = re.compile(r"\b\d{1,3}(?:\.\d{3})+(?:,\d+)?\b")
_RE_VERSION = re.compile(r"\b\d+(?:\.\d+){2,}\b")
_RE_CLOCK_CUE = re.compile(
    r"\b(?:kl\.?|klockan)\s+(\d{1,2})\.(\d{2})\b",
    re.IGNORECASE,
)
_RE_DOTTED_HM = re.compile(r"\b(\d{1,2})\.(\d{2})\b")
_RE_PERIOD_DECIMAL = re.compile(r"\b(\d+)\.(\d{1,2})\b")
_RE_NUMBER_RANGE = re.compile(rf"\b(\d+)\s*[{_DASHES}]\s*(\d+)\b")
_RE_FRACTION = re.compile(r"\b(\d{1,2})\s*/\s*(\d{1,2})\b")
_RE_VULGAR_HALF = re.compile(r"½")
_RE_VULGAR_QUARTER = re.compile(r"¼")
_RE_VULGAR_THREE_QUARTERS = re.compile(r"¾")
_RE_REGNAL_ROMAN = re.compile(
    rf"\b({_REGNAL_ALT})\s+([IVXLCDM]+)\b",
    re.IGNORECASE,
)
_RE_REGNAL_SPELLED = re.compile(
    rf"\b({_REGNAL_ALT})\s+(?:den\s+)?({_SPELLED_ORDINAL_ALT})\b",
    re.IGNORECASE,
)

_NUMBER_WORDS = frozenset(
    {
        "noll",
        "ett",
        "en",
        "två",
        "tre",
        "fyra",
        "fem",
        "sex",
        "sju",
        "åtta",
        "nio",
        "tio",
        "elva",
        "tolv",
        "tretton",
        "fjorton",
        "femton",
        "sexton",
        "sjutton",
        "arton",
        "aderton",
        "nitton",
        "tjugo",
        "trettio",
        "fyrtio",
        "femtio",
        "sextio",
        "sjuttio",
        "åttio",
        "attio",
        "nittio",
        "hundra",
        "tusen",
    }
)
_RE_NUMBER_WORD_COMMA = re.compile(
    r"\b("
    + "|".join(sorted(_NUMBER_WORDS, key=len, reverse=True))
    + r")\s*,\s*(?=(?:"
    + "|".join(sorted(_NUMBER_WORDS, key=len, reverse=True))
    + r")\b)",
    re.IGNORECASE,
)

_ROMAN_VALUES = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100, "D": 500, "M": 1000}
_RE_CANONICAL_ROMAN = re.compile(
    r"^M{0,3}(?:CM|CD|D?C{0,3})(?:XC|XL|L?X{0,3})(?:IX|IV|V?I{0,3})$"
)


def ordinal_word(number: int) -> str | None:
    """Return the Swedish ordinal word for ``number``, or None if unsupported."""
    if number == 100:
        return "hundrade"
    if 1 <= number <= 9:
        return _ONES_ORDINALS[number]
    if 10 <= number <= 19:
        return _TEEN_ORDINALS[number]
    if 20 <= number <= 99:
        tens, ones = divmod(number, 10)
        tens *= 10
        if ones == 0:
            return _TENS_ORDINALS[tens]
        return _TENS_PREFIXES[tens] + _ONES_ORDINALS[ones]
    return None


def _fill_spelled_ordinals() -> None:
    for number in range(1, 101):
        word = ordinal_word(number)
        if word:
            _SPELLED_ORDINAL_TO_DIGITS[word] = str(number)
    _SPELLED_ORDINAL_TO_DIGITS["andre"] = "2"
    _SPELLED_ORDINAL_TO_DIGITS["förste"] = "1"


_fill_spelled_ordinals()
_SPELLED_ORDINAL_ALT = "|".join(
    re.escape(word)
    for word in sorted(_SPELLED_ORDINAL_TO_DIGITS, key=len, reverse=True)
)
_RE_REGNAL_SPELLED = re.compile(
    rf"\b({_REGNAL_ALT})\s+(?:den\s+)?({_SPELLED_ORDINAL_ALT})\b",
    re.IGNORECASE,
)


def _roman_to_int(token: str) -> int | None:
    text = token.upper()
    if not _RE_CANONICAL_ROMAN.fullmatch(text):
        return None
    total = 0
    previous = 0
    for char in reversed(text):
        value = _ROMAN_VALUES[char]
        if value < previous:
            total -= value
        else:
            total += value
            previous = value
    return total


def _protect_spans(text: str, pattern: re.Pattern[str]) -> tuple[str, list[str]]:
    held: list[str] = []

    def _hold(match: re.Match[str]) -> str:
        held.append(match.group(0))
        return f"\x00{len(held) - 1}\x00"

    return pattern.sub(_hold, text), held


def _restore_spans(text: str, held: list[str]) -> str:
    for index, value in enumerate(held):
        text = text.replace(f"\x00{index}\x00", value)
    return text


def rewrite_numeric_surface_forms(text: str) -> str:
    """Rewrite Swedish numeric surface forms before later gladia-3 cleanup.

    Clock periods, English-style decimals, ranges, fractions, spaced degrees
    and the section sign are handled here because those characters are gone
    after the later symbol and digit-collapse steps.
    """
    text = _RE_SPACED_DEGREE.sub(lambda m: f"{m.group(1)}°{m.group(2).upper()}", text)
    text = _RE_DEGREE.sub(r"\1°", text)
    text = _RE_SECTION.sub("paragraf", text)

    held_text, held = _protect_spans(text, _RE_IPV4)
    held_text, dates = _protect_spans(held_text, _RE_DOTTED_DATE)
    held_text, thousands = _protect_spans(held_text, _RE_THOUSANDS_DOT)
    held_text, versions = _protect_spans(held_text, _RE_VERSION)

    def _clock_after_cue(match: re.Match[str]) -> str:
        hour = int(match.group(1))
        minute = int(match.group(2))
        if 0 <= hour <= 23 and 0 <= minute <= 59:
            return re.sub(
                r"\d{1,2}\.\d{2}$",
                f"{hour}:{match.group(2)}",
                match.group(0),
            )
        return match.group(0)

    held_text = _RE_CLOCK_CUE.sub(_clock_after_cue, held_text)

    def _bare_clock_or_decimal(match: re.Match[str]) -> str:
        hour = int(match.group(1))
        minute = int(match.group(2))
        raw = match.group(0)
        # Two-digit minutes and an hour of 13-23 are the Swedish clock form
        # ("23.35"). Morning hours stay decimals unless a clock cue is present,
        # so "3.14" is not read as a time.
        if 13 <= hour <= 23 and 0 <= minute <= 59:
            return f"{hour}:{match.group(2)}"
        return raw

    held_text = _RE_DOTTED_HM.sub(_bare_clock_or_decimal, held_text)
    held_text = _RE_PERIOD_DECIMAL.sub(r"\1,\2", held_text)

    held_text = _restore_spans(held_text, versions)
    held_text = _restore_spans(held_text, thousands)
    held_text = _restore_spans(held_text, dates)
    text = _restore_spans(held_text, held)

    text = _RE_NUMBER_RANGE.sub(rf"\1 {_LIST_MARKER} \2", text)
    text = _RE_NUMBER_WORD_COMMA.sub(rf"\1 {_LIST_MARKER} ", text)
    text = _RE_VULGAR_HALF.sub(f"1{_FRACTION_SLASH}2", text)
    text = _RE_VULGAR_QUARTER.sub(f"1{_FRACTION_SLASH}4", text)
    text = _RE_VULGAR_THREE_QUARTERS.sub(f"3{_FRACTION_SLASH}4", text)
    text = _RE_FRACTION.sub(rf"\1{_FRACTION_SLASH}\2", text)
    return text


def rewrite_linguistic_surface_forms(text: str) -> str:
    """Rewrite Swedish abbreviations, compounds and colon forms for gladia-3."""
    text = _RE_HESITATION.sub(" ", text)
    text = _RE_DOTTED_ABBREVIATION.sub(
        lambda m: _ABBREVIATION_MAP[m.group(1).lower()],
        text,
    )
    text = _RE_STANDALONE_KR.sub("kronor", text)
    text = _RE_ST_AFTER_NUMBER.sub(r"\1 stycken", text)

    previous = None
    while previous != text:
        previous = text
        text = _RE_LETTER_HYPHEN.sub(r"\1", text)

    text = _RE_APOSTROPHE_IN_WORD.sub("", text)
    text = _RE_COLON_PLURAL.sub(_plural_digit, text)
    text = _RE_COLON_ORDINAL.sub(_ordinal_digits, text)
    text = _RE_ACRONYM_GENITIVE.sub(r"\1s", text)
    text = _RE_REGNAL_ROMAN.sub(_regnal_roman, text)
    text = _RE_REGNAL_SPELLED.sub(_regnal_spelled, text)
    # Protected clock colons use "§"; leave those alone. Any remaining section
    # sign is the legal marker, not a time placeholder.
    text = re.sub(rf"(?<!\d){re.escape(_TIME_PLACEHOLDER)}(?!\d)", "paragraf", text)
    return text


def _plural_digit(match: re.Match[str]) -> str:
    number = int(match.group(1))
    return _DIGIT_PLURALS.get(number, match.group(0))


def _ordinal_digits(match: re.Match[str]) -> str:
    word = ordinal_word(int(match.group(1)))
    return word if word is not None else match.group(0)


def _regnal_roman(match: re.Match[str]) -> str:
    value = _roman_to_int(match.group(2))
    if value is None:
        return match.group(0)
    return f"{match.group(1)} {value}"


def _regnal_spelled(match: re.Match[str]) -> str:
    digits = _SPELLED_ORDINAL_TO_DIGITS.get(match.group(2).lower())
    if digits is None:
        return match.group(0)
    return f"{match.group(1)} {digits}"
