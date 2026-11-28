"""Read Spanish spelled numbers up to the billones, for the gladia-4 preset.

Reads what ``SpanishNumberNormalizer`` (gladia-3) reads, plus:

- ``millón``/``millones`` and ``billón``/``billones``, with a spelled multiplier
  (``dos millones``, ``mil millones``, ``un millón``) or a digit one (``2 millones``);
  a digit multiplier before ``mil`` is read the same way (``10 mil`` -> ``10000``);
- a leading ``mil`` (``mil novecientos noventa y dos`` -> ``1992``);
- the apocopated and feminine forms inside a number: ``veintiún``, ``veintiuna``,
  ``treinta y un``, ``ciento una``, ``doscientas``. A bare ``un``/``una`` stays a word
  unless a scale word follows (``un millón``);
- a number word with punctuation attached (``veinte,``, ``veinte.``): the punctuation
  ends the number and stays after its digits.

Two complete numbers in a row are not added: in ``tres mil cuatro mil`` the second
``mil`` starts a new number. The two are written with the list marker between them
(the one ``60, 70`` gets), so the digit collapse keeps them apart and
restore_number_list_commas writes a space: ``3000 4000``.
"""

from __future__ import annotations

import re
import unicodedata

from normalization.constants import ProtectPlaceholder

# Punctuation that may be glued to a number word ("veinte,", "(veinte", "¿veinte?").
_PUNCTUATION = ",.;:!?¡¿\"'()«»…"
_PLAIN_INTEGER = re.compile(r"[0-9]+")
# The words read between the two parts of a spoken decimal ("dos coma cinco").
_DECIMAL_WORDS = {"coma", "punto"}


def _fold(word: str) -> str:
    word = word.lower()
    return "".join(
        c for c in unicodedata.normalize("NFD", word) if unicodedata.category(c) != "Mn"
    )


_ONES: dict[str, int] = {
    "uno": 1,
    "dos": 2,
    "tres": 3,
    "cuatro": 4,
    "cinco": 5,
    "seis": 6,
    "siete": 7,
    "ocho": 8,
    "nueve": 9,
}

# "un"/"una" are the number one only inside a number ("treinta y un", "ciento una")
# or before a scale word ("un millón"): alone they are the article.
_ONE_INSIDE_A_NUMBER: dict[str, int] = {"un": 1, "una": 1}

_TEENS: dict[str, int] = {
    "diez": 10,
    "once": 11,
    "doce": 12,
    "trece": 13,
    "catorce": 14,
    "quince": 15,
    "dieciseis": 16,
    "diecisiete": 17,
    "dieciocho": 18,
    "diecinueve": 19,
}

_VEINTI: dict[str, int] = {
    "veintiuno": 21,
    "veintiun": 21,
    "veintiuna": 21,
    "veintidos": 22,
    "veintitres": 23,
    "veinticuatro": 24,
    "veinticinco": 25,
    "veintiseis": 26,
    "veintisiete": 27,
    "veintiocho": 28,
    "veintinueve": 29,
}

_TENS: dict[str, int] = {
    "treinta": 30,
    "cuarenta": 40,
    "cincuenta": 50,
    "sesenta": 60,
    "setenta": 70,
    "ochenta": 80,
    "noventa": 90,
}

_HUNDREDS: dict[str, int] = {
    "cien": 100,
    "ciento": 100,
    **{
        stem + ending: value
        for stem, value in {
            "doscient": 200,
            "trescient": 300,
            "cuatrocient": 400,
            "quinient": 500,
            "seiscient": 600,
            "setecient": 700,
            "ochocient": 800,
            "novecient": 900,
        }.items()
        for ending in ("os", "as")
    },
}

_THOUSAND = "mil"
_MILLION = {"millon", "millones"}
_BILLION = {"billon", "billones"}
_SCALE_WORDS = {_THOUSAND, *_MILLION, *_BILLION}
# The scales above "mil", highest first, each read with a multiplier below a million
# and a tail read at the scale below it.
_LARGE_SCALES: list[tuple[set[str], int]] = [
    (_BILLION, 10**12),
    (_MILLION, 10**6),
]

_Parsed = tuple[int, int] | None
"""(exclusive end index, value) of a number read from a start index, or None."""


class SpanishScaledNumberNormalizer:
    def __call__(self, text: str) -> str:
        if not text.strip():
            return text
        tokens = text.split()
        self._prefix: list[str] = []
        self._core: list[str] = []
        self._suffix: list[str] = []
        for token in tokens:
            core = token.lstrip(_PUNCTUATION)
            prefix = token[: len(token) - len(core)]
            stripped = core.rstrip(_PUNCTUATION)
            self._prefix.append(prefix)
            self._suffix.append(core[len(stripped) :])
            self._core.append(stripped)

        out: list[str] = []
        previous_was_scaled = False
        i = 0
        while i < len(tokens):
            self._start = i
            self._after_decimal = (
                i > 0
                and not self._suffix[i - 1]
                and _fold(self._core[i - 1]) in _DECIMAL_WORDS
            )
            parsed = self._number(i)
            if parsed is None:
                out.append(tokens[i])
                previous_was_scaled = False
                i += 1
                continue
            end, value = parsed
            scaled = any(self._word(j) in _SCALE_WORDS for j in range(i, end))
            if scaled and previous_was_scaled:
                out.append(ProtectPlaceholder.NUMBER_LIST_COMMA.value)
            out.append(f"{self._prefix[i]}{value}{self._suffix[end - 1]}")
            previous_was_scaled = scaled and not self._suffix[end - 1]
            i = end
        return " ".join(out)

    def _word(self, j: int) -> str | None:
        """The folded word at j, or None when it cannot belong to the number being read.

        A word is out of the number past the end of the text, when punctuation
        stands before it, or when punctuation ends the word before it.
        """
        if j >= len(self._core):
            return None
        if j > self._start and (self._prefix[j] or self._suffix[j - 1]):
            return None
        return _fold(self._core[j])

    def _number(self, i: int) -> _Parsed:
        if self._word(i) == "cero":
            return i + 1, 0
        return self._large(i, 0)

    def _large(self, i: int, level: int) -> _Parsed:
        """Read a number below the scale above ``_LARGE_SCALES[level]``.

        The decimal part of a spoken decimal ("dos coma cinco millones") takes no scale
        above "mil": gladia-4 leaves a decimal before a scale word as gladia-3 does,
        spelled ("2 coma 5 millones") or in digits ("2,5 millones").
        """
        if level == len(_LARGE_SCALES) or self._after_decimal:
            return self._below_million(i)
        scale_words, factor = _LARGE_SCALES[level]
        multiplier = self._multiplier(i)
        if multiplier is not None:
            j, value = multiplier
            if self._word(j) in scale_words:
                tail = self._large(j + 1, level + 1)
                return self._with_tail(j + 1, value * factor, tail)
        return self._large(i, level + 1)

    def _multiplier(self, i: int) -> _Parsed:
        """The multiplier of a scale above "mil": a number below a million, "un", digits."""
        below = self._below_million(i)
        if below is not None:
            return below
        word = self._word(i)
        if word == "un":
            return i + 1, 1
        if word is not None and _PLAIN_INTEGER.fullmatch(word):
            return i + 1, int(word)
        return None

    def _with_tail(self, j: int, value: int, tail: _Parsed) -> tuple[int, int]:
        """Add the tail read at j below the scale just read, unless it starts a new number.

        "dos millones quinientos mil" -> 2500000; in "tres mil cuatro mil" the "cuatro"
        is followed by its own "mil", so it starts a second number.
        """
        if tail is None or self._word(tail[0]) in _SCALE_WORDS:
            return j, value
        return tail[0], value + tail[1]

    def _below_million(self, i: int) -> _Parsed:
        word = self._word(i)
        if word == _THOUSAND:
            if i == self._start and self._follows_digits(i):
                # The digits are its multiplier, left as written after a decimal word
                # ("2 coma 5 mil"): "mil" is not a second number.
                return None
            return self._thousands(i + 1, 1)
        if word is not None and _PLAIN_INTEGER.fullmatch(word):
            if self._word(i + 1) == _THOUSAND and not self._after_decimal:
                return self._thousands(i + 2, int(word))
            return None
        below = self._below_thousand(i)
        if below is None:
            return None
        j, value = below
        if self._word(j) == _THOUSAND:
            return self._thousands(j + 1, value)
        return below

    def _follows_digits(self, i: int) -> bool:
        return (
            i > 0
            and not self._suffix[i - 1]
            and not self._prefix[i]
            and _PLAIN_INTEGER.fullmatch(self._core[i - 1]) is not None
        )

    def _thousands(self, j: int, multiplier: int) -> tuple[int, int]:
        """``multiplier`` thousands, the "mil" read before j, plus the hundreds after it."""
        return self._with_tail(j, multiplier * 1000, self._below_thousand(j))

    def _below_thousand(self, i: int) -> _Parsed:
        """A hundreds word with an optional 1-99 after it, or 0-99 alone."""
        word = self._word(i) or ""
        hundreds = _HUNDREDS.get(word)
        if hundreds is None:
            return self._below_hundred(i, one_inside=False)
        # "ciento un", "doscientas una"; "cien" takes no "un" ("cien una vez" = 100 once).
        rest = self._below_hundred(i + 1, one_inside=word != "cien")
        if rest is None:
            return i + 1, hundreds
        return rest[0], hundreds + rest[1]

    def _ones(self, j: int, one_inside: bool) -> int | None:
        word = self._word(j) or ""
        if word in _ONES:
            return _ONES[word]
        if one_inside:
            return _ONE_INSIDE_A_NUMBER.get(word)
        return None

    def _below_hundred(self, i: int, one_inside: bool) -> _Parsed:
        word = self._word(i)
        if word is None:
            return None
        if word == "veinte":
            ones = self._ones(i + 1, one_inside=False)
            if ones is not None:
                return i + 2, 20 + ones
            return i + 1, 20
        for table in (_VEINTI, _TEENS):
            if word in table:
                return i + 1, table[word]
        ones = self._ones(i, one_inside)
        if ones is not None:
            return i + 1, ones
        tens = _TENS.get(word)
        if tens is None:
            return None
        if self._word(i + 1) == "y":
            ones = self._ones(i + 2, one_inside=True)
            if ones is not None:
                return i + 3, tens + ones
        ones = self._ones(i + 1, one_inside=False)
        if ones is not None:
            return i + 2, tens + ones
        return i + 1, tens
