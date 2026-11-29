"""Finnish number normalizer (STT-oriented).

Finnish is not supported by ``text2num.alpha2digit``, so this module parses
common transcript-style cardinals: 0–999 (including ``kymmentä`` tens),
``tuhat`` / ``tuhatta``, and large multipliers (``miljoona``, ``miljardi``,
``biljoona``). Optionally rewrites currency symbols like the Dutch/Swedish
normalizers, then restores plural currency words from config.
"""

from __future__ import annotations

import re


def _fold(s: str) -> str:
    return s.lower()


def _get(table: dict[str, int], word: str) -> int | None:
    fw = _fold(word)
    for k, v in table.items():
        if _fold(k) == fw:
            return v
    return None


_ONES_2_9: dict[str, int] = {
    "kaksi": 2,
    "kolme": 3,
    "neljä": 4,
    "nelja": 4,
    "viisi": 5,
    "kuusi": 6,
    "seitsemän": 7,
    "seitseman": 7,
    "kahdeksan": 8,
    "yhdeksän": 9,
    "yhdeksan": 9,
}

_ONES_1_9: dict[str, int] = {
    "yksi": 1,
    **_ONES_2_9,
}

_MULT_BEFORE_KYM: dict[str, int] = {
    "yksi": 1,
    "kaksi": 2,
    "kolme": 3,
    "neljä": 4,
    "nelja": 4,
    "viisi": 5,
    "kuusi": 6,
    "seitsemän": 7,
    "seitseman": 7,
    "kahdeksan": 8,
    "yhdeksän": 9,
    "yhdeksan": 9,
}

_TEENS: dict[str, int] = {
    "kymmenen": 10,
    "yksitoista": 11,
    "kaksitoista": 12,
    "kolmetoista": 13,
    "neljätoista": 14,
    "neljatoista": 14,
    "viisitoista": 15,
    "kuusitoista": 16,
    "seitsemäntoista": 17,
    "seitsemantoista": 17,
    "kahdeksantoista": 18,
    "yhdeksäntoista": 19,
    "yhdeksantoista": 19,
}

_KYMENTTA = "kymmentä"
_KYMENTTA_ASCII = "kymmenta"


def _parse_glued_kymmenta(word: str) -> tuple[int, int] | None:
    """Parse a single token like ``kaksikymmentäviisi`` → (25, consumed)."""
    fw = _fold(word)
    key = _KYMENTTA
    if key not in fw:
        key = _KYMENTTA_ASCII
        if key not in fw:
            return None
    idx = fw.index(key)
    left = fw[:idx]
    right = fw[idx + len(key) :]
    tens_m = _get(_MULT_BEFORE_KYM, left)
    if tens_m is None:
        return None
    base = tens_m * 10
    if not right:
        return base, 1
    unit = _get(_ONES_1_9, right)
    if unit is None:
        return None
    return base + unit, 1


_DIGIT_TO_FINNISH: dict[str, str] = {
    "0": "nolla",
    "1": "yksi",
    "2": "kaksi",
    "3": "kolme",
    "4": "neljä",
    "5": "viisi",
    "6": "kuusi",
    "7": "seitsemän",
    "8": "kahdeksan",
    "9": "yhdeksän",
}

_RE_MIXED_NUMBER = re.compile(
    r"\b(\d+)\s+("
    r"miljoona|miljoonaa|miljoonan|"
    r"miljardi|miljardia|miljardin|"
    r"biljoona|biljoonaa|biljoonan|"
    r"tuhat|tuhatta"
    r")\b",
    re.IGNORECASE,
)

_BIG_MULT: dict[str, int] = {
    "tuhat": 1000,
    "tuhatta": 1000,
    "miljoona": 1_000_000,
    "miljoonaa": 1_000_000,
    "miljoonan": 1_000_000,
    "miljardi": 1_000_000_000,
    "miljardia": 1_000_000_000,
    "miljardin": 1_000_000_000,
    "biljoona": 1_000_000_000_000,
    "biljoonaa": 1_000_000_000_000,
    "biljoonan": 1_000_000_000_000,
}


def _normalize_mixed_numbers(text: str) -> str:
    """Convert ``3 miljardi`` → ``kolme miljardi`` so the word parser yields 3e9."""

    def replace(match: re.Match[str]) -> str:
        number = match.group(1)
        multiplier = match.group(2)
        if len(number) == 1 and number in _DIGIT_TO_FINNISH:
            return f"{_DIGIT_TO_FINNISH[number]} {multiplier}"
        return match.group(0)

    return _RE_MIXED_NUMBER.sub(replace, text)


def _singular_spoken_unit(trailing_word: str) -> str:
    t = trailing_word.lower()
    if t == "euros":
        return "euro"
    if t == "dollars":
        return "dollar"
    if t == "pounds":
        return "pound"
    if t == "yens":
        return "yen"
    return trailing_word


def _normalize_currency_symbols(
    text: str,
    currency_symbol_to_word: dict[str, str] | None,
) -> str:
    if not currency_symbol_to_word:
        return text
    num = r"\d+(?:[.,]\d+)?"
    for symbol, trailing in currency_symbol_to_word.items():
        singular = _singular_spoken_unit(trailing)
        esc = re.escape(symbol)
        sym = rf"\b{esc}\b" if len(symbol) > 1 else esc
        text = re.sub(rf"{sym}\s*({num})", rf"\1 {singular}", text, flags=re.IGNORECASE)
        text = re.sub(rf"({num})\s*{sym}", rf"\1 {singular}", text, flags=re.IGNORECASE)
    return text


def _currency_plural_fix_patterns(
    currency_symbol_to_word: dict[str, str] | None,
) -> tuple[tuple[re.Pattern[str], str], ...]:
    if not currency_symbol_to_word:
        return ()
    amount = r"(\d+(?:[.,]\d+)?)"
    seen: set[str] = set()
    out: list[tuple[re.Pattern[str], str]] = []
    for _symbol, trailing in currency_symbol_to_word.items():
        tl = trailing.lower()
        if tl in seen:
            continue
        seen.add(tl)
        singular = _singular_spoken_unit(trailing)
        if singular.lower() == tl:
            continue
        if tl == "euros":
            pat = re.compile(rf"\b{amount}\s+euro(?:'s)?\b", re.IGNORECASE)
            out.append((pat, rf"\1 {trailing}"))
        else:
            pat = re.compile(
                rf"\b{amount}\s+{re.escape(singular)}\b",
                re.IGNORECASE,
            )
            out.append((pat, rf"\1 {trailing}"))
    return tuple(out)


def _apply_currency_plural_fixes(
    text: str,
    fixers: tuple[tuple[re.Pattern[str], str], ...],
) -> str:
    for pattern, repl in fixers:
        text = pattern.sub(repl, text)
    return text


def _hundred_multiplier(word: str) -> int | None:
    if _fold(word) == "yksi":
        return 1
    return _get(_ONES_2_9, word)


# Read with read_compound_numbers only (gladia-4).
# The genitive of each part of a number, written as its nominative so the parser reads
# it: "kahden" (of two), "kahdenkymmenen" (of twenty), "sadan", "tuhannen". "kymmenen",
# "sadan" and "tuhannen" after a multiplier are "kymmentä", "sataa", "tuhatta".
_GENITIVE_TO_NOMINATIVE: dict[str, str] = {
    "yhden": "yksi",
    "kahden": "kaksi",
    "kolmen": "kolme",
    "neljän": "neljä",
    "neljan": "nelja",
    "viiden": "viisi",
    "kuuden": "kuusi",
    "sadan": "sata",
    "tuhannen": "tuhat",
}
_AFTER_MULTIPLIER: dict[str, str] = {
    "kymmenen": _KYMENTTA,
    "sata": "sataa",
    "tuhat": "tuhatta",
}
_TOISTA = "toista"
# The parts a number written as one word is made of ("kaksisataa", "kahdenkymmenen").
_GLUED_PARTS: frozenset[str] = frozenset(
    {
        *_ONES_1_9,
        *_GENITIVE_TO_NOMINATIVE,
        "kymmenen",
        _KYMENTTA,
        _KYMENTTA_ASCII,
        _TOISTA,
        "sata",
        "sataa",
        "tuhat",
        "tuhatta",
    }
)
# A number in another case: its stem, then the case ending, written apart as after a
# digit ("viidellä" → "5 llä", as "5:llä"). Not "yhde-": "yhdessä" is "together".
_CASE_STEMS: dict[str, int] = {
    "kahde": 2,
    "kolme": 3,
    "neljä": 4,
    "nelja": 4,
    "viide": 5,
    "kuude": 6,
    "seitsemä": 7,
    "seitsema": 7,
    "kahdeksa": 8,
    "yhdeksä": 9,
    "yhdeksa": 9,
    "kymmene": 10,
    "sada": 100,
    "tuhanne": 1000,
}
_CASE_ENDINGS = ("llä", "lla", "ssä", "ssa", "stä", "sta", "lle", "ltä", "lta")
_RE_CASE_FORM = re.compile(
    rf"^({'|'.join(sorted(_CASE_STEMS, key=lambda s: len(s), reverse=True))})"
    rf"({'|'.join(_CASE_ENDINGS)})$"
)


def _split_into_parts(word: str) -> list[str] | None:
    """Split a lowercase word into the fewest number parts it is made of, or None."""
    # best[k]: the fewest parts word[:k] splits into.
    best: list[list[str] | None] = [None] * (len(word) + 1)
    best[0] = []
    for end in range(1, len(word) + 1):
        for start in range(end):
            head = best[start]
            if head is None or word[start:end] not in _GLUED_PARTS:
                continue
            candidate = [*head, word[start:end]]
            current = best[end]
            if current is None or len(candidate) < len(current):
                best[end] = candidate
    return best[len(word)]


def _as_nominative(parts: list[str]) -> list[str]:
    """Write genitive parts as nominative ones and join a unit to its "toista"."""
    out: list[str] = []
    for part in parts:
        part = _GENITIVE_TO_NOMINATIVE.get(part, part)
        after_multiplier = bool(out) and _get(_ONES_1_9, out[-1]) is not None
        if after_multiplier and part in _AFTER_MULTIPLIER:
            part = _AFTER_MULTIPLIER[part]
        if part == _TOISTA and after_multiplier:
            out[-1] += part
            continue
        out.append(part)
    return out


class FinnishNumberNormalizer:
    """Convert Finnish spelled-out numbers to digits.

    ``read_compound_numbers`` also reads the numbers gladia-3 leaves as words:
    hundreds and thousands written as one word ("kaksisataa" → 200, "kaksituhatta" →
    2000), the genitive ("kahden viikon" → "2 viikon", "kahdenkymmenen" → 20) and the
    other cases of 2 to 1000, written as after a digit ("viidellä" → "5 llä", as
    "5:llä"). Off by default: the gladia-3 preset reads them as words, and a published
    preset keeps its output.
    """

    def __init__(
        self,
        currency_symbol_to_word: dict[str, str] | None = None,
        *,
        read_compound_numbers: bool = False,
    ) -> None:
        self._currency_symbol_to_word = currency_symbol_to_word
        self._read_compound_numbers = read_compound_numbers
        self._currency_plural_fixes = _currency_plural_fix_patterns(
            currency_symbol_to_word,
        )

    def __call__(self, text: str) -> str:
        if not text.strip():
            return text
        text = _normalize_currency_symbols(text, self._currency_symbol_to_word)
        text = _normalize_mixed_numbers(text)
        words = text.split()
        if self._read_compound_numbers:
            words = [part for word in words for part in self._split_compound(word)]
        out: list[str] = []
        i = 0
        n = len(words)
        while i < n:
            parsed = self._parse_number(words, i, n)
            if parsed is not None:
                end, value = parsed
                out.append(str(value))
                i = end
            else:
                out.append(words[i])
                i += 1
        text = " ".join(out)
        text = _apply_currency_plural_fixes(text, self._currency_plural_fixes)
        return text

    def _split_compound(self, word: str) -> list[str]:
        """Split a number written as one word or inflected into words the parser reads:
        "kolmesataaviisikymmentä" → "kolme", "sataa", "viisi", "kymmentä"; "kahden" →
        "kaksi"; "viidellä" → "5", "llä". Any other word is returned whole."""
        fw = _fold(word)
        case_form = _RE_CASE_FORM.match(fw)
        if case_form:
            return [str(_CASE_STEMS[case_form.group(1)]), case_form.group(2)]
        parts = _split_into_parts(fw)
        if parts is None or (len(parts) < 2 and fw not in _GENITIVE_TO_NOMINATIVE):
            return [word]
        parts = _as_nominative(parts)
        parsed = self._parse_number(parts, 0, len(parts))
        if parsed is None or parsed[0] != len(parts):
            return [word]
        return parts

    def _parse_number(self, words: list[str], i: int, n: int) -> tuple[int, int] | None:
        if i >= n:
            return None

        fw = _fold(words[i])

        if fw in ("tuhat", "tuhatta"):
            j = i + 1
            tail = self._parse_number(words, j, n)
            if tail is not None:
                end, v2 = tail
                return end, 1000 + v2
            return j, 1000

        if i + 1 < n and fw == "yksi" and _fold(words[i + 1]) in ("tuhat", "tuhatta"):
            j = i + 2
            tail = self._parse_number(words, j, n)
            base = 1000
            if tail is not None:
                end, v2 = tail
                return end, base + v2
            return j, base

        if i + 1 < n and fw == "yksi" and _fold(words[i + 1]) == "miljoona":
            j = i + 2
            tail = self._parse_number(words, j, n)
            base = 1_000_000
            if tail is not None:
                end, v2 = tail
                return end, base + v2
            return j, base

        if (
            i + 1 < n
            and fw == "yksi"
            and _fold(words[i + 1])
            in (
                "miljardi",
                "miljardia",
            )
        ):
            j = i + 2
            tail = self._parse_number(words, j, n)
            base = 1_000_000_000
            if tail is not None:
                end, v2 = tail
                return end, base + v2
            return j, base

        if (
            i + 1 < n
            and fw == "yksi"
            and _fold(words[i + 1])
            in (
                "biljoona",
                "biljoonaa",
            )
        ):
            j = i + 2
            tail = self._parse_number(words, j, n)
            base = 1_000_000_000_000
            if tail is not None:
                end, v2 = tail
                return end, base + v2
            return j, base

        sub999 = self._parse_0_999(words, i, n)
        if sub999 is None:
            return None
        j, v = sub999
        if j >= n:
            return j, v

        next_fw = _fold(words[j])
        if next_fw in ("tuhat", "tuhatta"):
            j += 1
            prod = v * 1000
            if j >= n:
                return j, prod
            tail = self._parse_number(words, j, n)
            if tail is not None:
                end, v2 = tail
                return end, prod + v2
            return j, prod

        mult = _BIG_MULT.get(next_fw)
        if mult is not None and mult >= 1_000_000:
            j += 1
            prod = v * mult
            if j >= n:
                return j, prod
            tail = self._parse_number(words, j, n)
            if tail is not None:
                end, v2 = tail
                return end, prod + v2
            return j, prod

        return j, v

    def _parse_0_999(self, words: list[str], i: int, n: int) -> tuple[int, int] | None:
        if i >= n:
            return None

        if _fold(words[i]) == "nolla":
            if i + 1 < n and self._continues_number(words[i + 1]):
                return None
            return i + 1, 0

        if _fold(words[i]) == "sata":
            tail = self._parse_0_99(words, i + 1, n)
            if tail is not None:
                je, tv = tail
                return je, 100 + tv
            return i + 1, 100

        if i + 1 < n and _fold(words[i + 1]) in ("sata", "sataa"):
            m = _hundred_multiplier(words[i])
            if m is None:
                m = _get(_ONES_2_9, words[i])
            if m is None:
                return None
            next_w = _fold(words[i + 1])
            if m == 1 and next_w == "sata":
                base = 100
            else:
                base = m * 100
            j = i + 2
            tail = self._parse_0_99(words, j, n)
            if tail is not None:
                je, tv = tail
                return je, base + tv
            return j, base

        return self._parse_0_99(words, i, n)

    def _continues_number(self, word: str) -> bool:
        fw = _fold(word)
        if fw in ("sata", "sataa", "tuhat", "tuhatta"):
            return True
        if fw in _BIG_MULT:
            return True
        if _get(_TEENS, word) is not None:
            return True
        if _get(_MULT_BEFORE_KYM, word) is not None:
            return True
        if fw in (_KYMENTTA, _KYMENTTA_ASCII):
            return True
        if _get(_ONES_2_9, word) is not None:
            return True
        if fw == "yksi":
            return True
        if _parse_glued_kymmenta(word) is not None:
            return True
        return False

    def _multiplies_next(self, words: list[str], j: int, n: int) -> bool:
        """With read_compound_numbers, whether words[j] is "kymmentä", "sata" or
        "sataa", so the unit before it starts a new number ("tuhatta" multiplies the
        whole: "kaksikymmentä viisi tuhatta" = 25000)."""
        if not self._read_compound_numbers or j >= n:
            return False
        return _fold(words[j]) in (_KYMENTTA, _KYMENTTA_ASCII, "sata", "sataa")

    def _parse_ones_1_9(
        self, words: list[str], i: int, n: int
    ) -> tuple[int, int] | None:
        if i >= n:
            return None
        v = _get(_ONES_1_9, words[i])
        if v is None or v == 0:
            return None
        return i + 1, v

    def _parse_0_99(self, words: list[str], i: int, n: int) -> tuple[int, int] | None:
        if i >= n:
            return None

        glued = _parse_glued_kymmenta(words[i])
        if glued is not None:
            val, consumed = glued
            return i + consumed, val

        v = _get(_TEENS, words[i])
        if v is not None:
            return i + 1, v

        fw = _fold(words[i])
        if i + 1 < n:
            nxt = _fold(words[i + 1])
            if nxt in (_KYMENTTA, _KYMENTTA_ASCII):
                tens_m = _get(_MULT_BEFORE_KYM, words[i])
                if tens_m is not None:
                    base = tens_m * 10
                    j = i + 2
                    ones = self._parse_ones_1_9(words, j, n)
                    if ones is not None and self._multiplies_next(words, ones[0], n):
                        # "viisi kymmentä kuusi kymmentä": 50, then 60, not 56.
                        ones = None
                    if ones is not None:
                        je, ov = ones
                        return je, base + ov
                    return j, base

        v = _get(_ONES_2_9, words[i])
        if v is not None:
            return i + 1, v

        if fw == "yksi":
            return i + 1, 1

        return None
