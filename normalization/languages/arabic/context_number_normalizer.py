"""Arabic number normalizer of gladia-4: reads a number word with its neighbours.

``ArabicNumberNormalizer`` (gladia-3) reads each number word on its own. This
subclass, used by ``ArabicOperators.expand_written_numbers_protecting_ordinals``
only, adds what needs the words around it:

- a compound ordinal stays words: in ``الثانية عشرة`` (12th) the ``عشرة`` is not the
  cardinal 10, as Arabic ordinals are never written as digits here;
- the dual in construct before a noun: ``ألفا دولار`` = 2000, ``مائتا دولار`` = 200,
  ``مليونا شخص`` = 2000000 (``عشرون ألفا`` stays 20000: there ``ألفا`` is the count's
  singular), and ``مئتا`` before a scale word (``مئتا ألف`` = 200000);
- a number word behind a glued preposition, conjunction or article: ``بخمسة`` →
  ``ب5``, ``لثلاثة`` → ``ل3``, ``الخمسة والعشرين`` → ``ال25``, ``و«ستة»`` → ``و«6»``; a word
  that is also an ordinary word with that prefix is not read (``لست``, ``كمية``,
  ``الاثنين``);
- digits after a scale group: ``3 آلاف و500`` = 3500, ``ألف و500`` = 1500;
- a half or a quarter of a scale word: ``مليون ونصف`` = 1500000,
  ``نصف مليون`` = 500000, ``ربع مليون`` = 250000. A half of a smaller number
  (``ثلاثة ونصف``) is not a whole number and stays as written;
- a short form that is also a noun stays a word before a definite noun or after
  the vocative ``يا``: ``ست البيت`` (the lady of the house), ``خمس السكان`` (a fifth
  of the population), ``يا ست الكل``; ``ست سنوات`` is still 6.
"""

from __future__ import annotations

import re

from normalization.languages.arabic.number_normalizer import (
    ArabicNumberNormalizer,
    _Token,
)

# Dual in construct (the ن is dropped before a noun), with its value and scale.
# Followed by another number word, ألفا is the singular accusative instead
# (عشرون ألفا = 20000, ألفا وخمسمئة = 1500), which the base class reads.
_DUAL_CONSTRUCT_SCALES: dict[str, tuple[int, int]] = {
    "ألفا": (2_000, 1_000),
    "مليونا": (2_000_000, 1_000_000),
    "مليارا": (2_000_000_000, 1_000_000_000),
}

# 200 in construct. Once its hamza is folded, مئتا is written ميتا, also "dead"
# (عثر عليه ميتا) and a brand name: it is read only before a scale word
# (مئتا ألف). مائتا has no such homograph and is also read before a noun.
_DUAL_CONSTRUCT_HUNDREDS: dict[str, int] = {"مئتا": 200, "مائتا": 200}
_UNAMBIGUOUS_DUAL_HUNDREDS = ("مائتا",)

# Fractions of a scale word, by denominator: نصف مليون = 1000000 / 2.
_SCALE_FRACTIONS: dict[str, int] = {"نصف": 2, "ربع": 4}

_HALF = "نصف"

# Short number forms that are also common nouns without their vowels: ست (lady),
# سبع (lion, a seventh), خمس / تسع / عشر (a fifth, a ninth, a tenth).
_NOUN_HOMOGRAPHS = ("ست", "سبع", "خمس", "تسع", "عشر")

# Number words never read behind a glued prefix: the noun homographs above, and
# مئة, whose colloquial spelling مية is also "water" (كمية = quantity, بمية = with
# water). A lone word for one (الأحد, لأحد) stays a word, as without a prefix.
_NOT_PREFIXED = (*_NOUN_HOMOGRAPHS, "مئة", "مائة", "مية")

# Number words never read behind the article: الاثنين, الاتنين and الثنين are
# Monday, التلات and الأربع are Tuesday and Wednesday in dialect, الألف the letter.
_NOT_AFTER_ARTICLE = ("اثنين", "اثنان", "اتنين", "ثنين", "تلات", "أربع", "ألف")

# A one-letter preposition or conjunction, or the article (لل is ل + ال), glued
# to the word, optionally after the conjunction و.
_PREFIX = r"و?(?:لل|ال|[بكلف])"
_RE_PREFIX = re.compile(rf"^({_PREFIX})(.+)$", re.DOTALL)

_ARTICLES = ("ال", "لل")

_AND_ARTICLE = "وال"

# Ordinal units that, followed by عشر / عشرة, form the ordinals 11th to 19th.
_ORDINAL_UNITS = (
    "حادي",
    "ثاني",
    "ثالث",
    "رابع",
    "خامس",
    "سادس",
    "سابع",
    "ثامن",
    "تاسع",
)

_VOCATIVE = "يا"

# Length and position of the long vowel of a plural of the pattern أفعال (ألوان,
# ألعاب, ألقاب) once the hamza is folded: it then starts like a definite noun
# (الوان), but a number counts it (سبع ألوان = 7).
_AFAAL_LENGTH = 5
_AFAAL_ALEF_INDEX = 3
_ALEF = "ا"


class _PrefixedToken(_Token):
    """A number word behind a glued prefix: it starts a number, never continues one."""


class ArabicContextNumberNormalizer(ArabicNumberNormalizer):
    """gladia-4's Arabic number normalizer (see the module docstring)."""

    def __init__(self, character_replacements: dict[str, str] | None = None) -> None:
        super().__init__(character_replacements)
        fold = self._fold
        self._dual_scales = {fold(k): v for k, v in _DUAL_CONSTRUCT_SCALES.items()}
        dual_hundreds = {fold(k): v for k, v in _DUAL_CONSTRUCT_HUNDREDS.items()}
        self._dual_hundreds = dual_hundreds
        self._unambiguous_dual_hundreds = {fold(w) for w in _UNAMBIGUOUS_DUAL_HUNDREDS}
        self._fractions = {fold(k): v for k, v in _SCALE_FRACTIONS.items()}
        self._half = fold(_HALF)
        self._noun_homographs = {fold(w) for w in _NOUN_HOMOGRAPHS}
        self._lexicon = self._lexicon | {*self._dual_scales, *dual_hundreds}
        not_prefixed = {fold(w) for w in _NOT_PREFIXED} | set(dual_hundreds)
        self._prefixable = self._lexicon - not_prefixed
        # After _prefixable: نصف and ربع are read before a scale word only.
        self._lexicon = self._lexicon | set(self._fractions)
        self._not_after_article = {fold(w) for w in _NOT_AFTER_ARTICLE}
        self._articles = tuple(fold(a) for a in _ARTICLES)
        stems = "|".join(fold(u) for u in _ORDINAL_UNITS)
        self._re_ordinal_unit = re.compile(rf"^(?:{_PREFIX})?(?:{stems}){fold('ة')}?$")
        # Singular scale words (ألف, مليون, مليار), which a fraction can apply to.
        self._single_scales = {
            word: value
            for word, (value, scale) in self._standalone_scales.items()
            if value == scale
        }

    @staticmethod
    def _joinable(toks: list[_Token], i: int) -> bool:
        """A prefixed word starts a number and continues none, except a definite
        compound: in الخمسة والعشرين (the 25) والعشرين continues الخمسة."""
        if not ArabicNumberNormalizer._joinable(toks, i):
            return False
        tok, prev = toks[i], toks[i - 1]
        return not isinstance(tok, _PrefixedToken) or (
            tok.conj == _AND_ARTICLE
            and isinstance(prev, _PrefixedToken)
            and prev.conj == _ARTICLES[0]
        )

    def _tokenize(self, words: list[str]) -> list[_Token]:
        toks = [
            self._prefixed(tok) if tok.word is None else tok
            for tok in super()._tokenize(words)
        ]
        return [
            _Token(tok.raw)
            if tok.word is not None
            and (self._ends_ordinal(toks, k) or self._is_noun_homograph(toks, k))
            else tok
            for k, tok in enumerate(toks)
        ]

    def _prefixed(self, tok: _Token) -> _Token:
        """Split a glued prefix (ب, ل, ك, ف, ال, و«) off a number word."""
        lead, word, trail = self._split(tok.raw)
        match = _RE_PREFIX.match(word)
        if match is not None:
            prefix, rest = match.groups()
            if rest in self._prefixable and not (
                prefix.endswith(self._articles) and rest in self._not_after_article
            ):
                return _PrefixedToken(tok.raw, lead, trail, rest, prefix)
        # و glued to a quoted number word: و«ستة».
        if word.startswith("و") and not lead:
            inner_lead, inner, _ = self._split(word[1:])
            if inner_lead and inner in self._prefixable:
                return _PrefixedToken(tok.raw, lead, trail, inner, "و" + inner_lead)
        return tok

    def _word_at(self, toks: list[_Token], k: int) -> str:
        """The folded word of toks[k] without its punctuation, "" out of range."""
        return self._split(toks[k].raw)[1] if 0 <= k < len(toks) else ""

    def _ends_ordinal(self, toks: list[_Token], k: int) -> bool:
        """The second word of a compound ordinal, after an ordinal unit: عشر / عشرة
        (الثانية عشرة is the 12th) or a definite tens word (الحادي والعشرين, 21st)."""
        tok = toks[k]
        second_word = (tok.word in self._ten and not tok.conj) or (
            isinstance(tok, _PrefixedToken)
            and tok.conj.endswith(self._articles)
            and tok.word in self._tens
        )
        return (
            second_word
            and k > 0
            and not toks[k - 1].trail
            and not tok.lead
            and self._re_ordinal_unit.match(self._word_at(toks, k - 1)) is not None
        )

    def _is_noun_homograph(self, toks: list[_Token], k: int) -> bool:
        """ست / خمس / عشر ... as a noun: after يا, or before a definite noun."""
        tok = toks[k]
        if tok.word not in self._noun_homographs or isinstance(tok, _PrefixedToken):
            return False
        if tok.conj and k > 0 and toks[k - 1].word is not None:
            return False  # continues a number: مئة وخمس
        if not tok.conj and self._word_at(toks, k - 1) == _VOCATIVE:
            return True
        if k + 1 >= len(toks) or tok.trail or toks[k + 1].lead:
            return False
        nxt = toks[k + 1]
        nxt_word = self._word_at(toks, k + 1)
        return (
            nxt.word is None
            and nxt_word.startswith(self._articles[0])
            and not (
                len(nxt_word) == _AFAAL_LENGTH and nxt_word[_AFAAL_ALEF_INDEX] == _ALEF
            )
        )

    def _parse_number(self, toks: list[_Token], i: int) -> tuple[int, int] | None:
        term = self._parse_scale_fraction(toks, i) or self._parse_term(toks, i)
        if term is None:
            return None
        end, total, scale = term
        while scale > 1 and self._joinable(toks, end) and toks[end].conj:
            half = self._parse_and_a_half(toks, end, scale)
            if half is not None:
                return half, total + scale // 2
            nxt = self._parse_term(toks, end) or self._parse_digits(toks, end, scale)
            if nxt is None or nxt[2] >= scale:
                break
            end, value, scale = nxt
            total += value
        return end, total

    def _parse_term(self, toks: list[_Token], i: int) -> tuple[int, int, int] | None:
        word = toks[i].word or ""
        nxt = i + 1
        before_word = self._joinable(toks, nxt) and not toks[nxt].conj
        before_noun = before_word and toks[nxt].word is None
        if word in self._dual_scales and before_noun:
            value, scale = self._dual_scales[word]
            return nxt, value, scale
        if word in self._dual_hundreds:
            value = self._dual_hundreds[word]
            if self._is_multiplier(toks, nxt):
                mult = self._multipliers[toks[nxt].word or ""]
                return nxt + 1, value * mult, mult
            if word in self._unambiguous_dual_hundreds and before_noun:
                return nxt, value, 1
            return None
        return super()._parse_term(toks, i)

    @staticmethod
    def _parse_digits(
        toks: list[_Token], i: int, scale: int
    ) -> tuple[int, int, int] | None:
        """ASCII digits below the scale, joined by و after it: ألف و500."""
        word = toks[i].word or ""
        if word.isascii() and word.isdigit() and int(word) < scale:
            return i + 1, int(word), 1
        return None

    def _parse_scale_fraction(
        self, toks: list[_Token], i: int
    ) -> tuple[int, int, int] | None:
        """نصف مليون = 500000, ربع مليون = 250000."""
        denominator = self._fractions.get(toks[i].word or "")
        nxt = i + 1
        if (
            denominator is None
            or toks[i].lead
            or isinstance(toks[i], _PrefixedToken)
            or not self._joinable(toks, nxt)
            or toks[nxt].conj
        ):
            return None
        scale = self._single_scales.get(toks[nxt].word or "")
        if scale is None:
            return None
        return nxt + 1, scale // denominator, scale

    def _parse_and_a_half(self, toks: list[_Token], i: int, scale: int) -> int | None:
        """End of ونصف after a scale word, past the scale word said again with or
        without the article (مليون ونصف مليون, مليون ونصف المليون)."""
        if toks[i].word != self._half:
            return None
        end = i + 1
        echoed = self._word_at(toks, end)
        article = self._articles[0]
        if echoed.startswith(article) and echoed not in self._single_scales:
            echoed = echoed[len(article) :]
        if (
            end < len(toks)
            and not toks[i].trail
            and not toks[end].lead
            and self._single_scales.get(echoed) == scale
        ):
            end += 1
        return end
