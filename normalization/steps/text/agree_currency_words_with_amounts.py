import re

from normalization.constants import ProtectPlaceholder
from normalization.constants.currencies import CENT
from normalization.languages.base import LanguageOperators
from normalization.steps.base import TextStep
from normalization.steps.registry import register_step
from normalization.steps.text._currency_words import currency_word
from normalization.steps.text.casefold_text_with_language_letters import (
    CasefoldTextWithLanguageLettersStep,
)
from normalization.steps.text.remove_diacritics import RemoveDiacriticsStep
from normalization.steps.text.remove_diacritics_keeping_letters import (
    RemoveDiacriticsKeepingLettersStep,
)

# An amount after casefold: digits, with the decimals protect_decimal_separator held.
_RE_AMOUNT = re.compile(
    rf"(\d+)(?:{ProtectPlaceholder.DECIMAL_SEPARATOR.value.casefold()}(\d+))?"
)
# The subunits said after the currency word ('5 euros 50'): one or two digits.
_RE_SUBUNITS = re.compile(r"\d{1,2}")
# Decimals written as subunits: exactly two digits ('5,50 €'; '1,5 €' stays a decimal).
_SUBUNIT_DIGITS = 2
# An amount under 1: its subunits are said with the subunit word ('0,50 €' -> '50 centimes').
_NO_UNITS = "0"
_FOLD = RemoveDiacriticsStep()
_CASEFOLD = CasefoldTextWithLanguageLettersStep()
_KEEP_LETTERS = RemoveDiacriticsKeepingLettersStep()


def _written(word: str, operators: LanguageOperators) -> str:
    """A config word written as the steps before this one write the text."""
    replacements = operators.config.character_replacements
    if replacements:
        word = word.translate(str.maketrans(replacements))
    return _KEEP_LETTERS(_CASEFOLD(word, operators), operators)


def _folded_words(
    words: list[str] | None, operators: LanguageOperators
) -> frozenset[str]:
    return frozenset(_FOLD(_written(w, operators), operators) for w in words or [])


def _subunits(digits: str) -> str | None:
    """'05' -> '5', '00' -> None: the subunits as they are said."""
    return str(int(digits)) if int(digits) else None


class _Language:
    """The words of the language, folded, as this step reads them."""

    def __init__(self, operators: LanguageOperators) -> None:
        config = operators.config
        self.forms: dict[tuple[str, ...], str] = {}
        variants = dict(config.currency_word_variants or {})
        for code, (singular, other) in (config.currency_words or {}).items():
            variants.setdefault(singular, code)
            variants.setdefault(other, code)
        for word, code in variants.items():
            key = tuple(_FOLD(_written(word, operators), operators).split())
            self.forms.setdefault(key, code)
        self.longest = max((len(k) for k in self.forms), default=0)
        self.linkers = _folded_words(config.currency_amount_linkers, operators)
        self.subunits = _folded_words(config.currency_subunit_words, operators)
        self.and_words = _folded_words(config.currency_and_words, operators)
        self.joiners = _folded_words(config.currency_cents_joiners, operators)
        self.digit_words = {
            _FOLD(_written(w, operators), operators): d
            for w, d in (config.digit_words or {}).items()
        }

    def form_at(self, folded: list[str], start: int) -> tuple[str, int] | None:
        """The code of the currency word starting at ``start`` and where it ends."""
        for size in range(min(self.longest, len(folded) - start), 0, -1):
            code = self.forms.get(tuple(folded[start : start + size]))
            if code is not None:
                return code, start + size
        return None


@register_step
class AgreeCurrencyWordsWithAmountsStep(TextStep):
    """Write an amount of money in one form, whichever way it was written or said.

    After an amount, every form of a currency word (``operators.config.currency_words``
    and ``currency_word_variants``, matched folded) becomes the singular after 1 and
    the other form after any other number ('fem dollars' -> '5 dollar', '15 euro' ->
    '15 euros' in English). Subunits are written after the word, as they are said:
    '5,50 €' (two decimals), '5 euros 50', '5 euros et 50 centimes' and, with a joiner
    of ``currency_cents_joiners``, es '5 euros con 50' all give '5 euros 50'; a word of
    ``currency_amount_linkers`` before the currency word is left out ('1000000 d euros').
    Other decimals stay a decimal ('1,5 €' -> '1,5 euros'). A digit word is read as its
    digit before a currency word ('one dollar' -> '1 dollar').
    None (``currency_words``) = step is skipped.
    """

    name = "agree_currency_words_with_amounts"

    def __call__(self, text: str, operators: LanguageOperators) -> str:
        if not operators.config.currency_words:
            return text
        language = _Language(operators)
        words = text.split(" ")
        folded = [_FOLD(w, operators) for w in words]
        output: list[str] = []
        i = 0
        while i < len(words):
            written = self._amount(words, folded, i, language, operators)
            if written is None:
                output.append(words[i])
                i += 1
                continue
            amount_words, i = written
            output.extend(amount_words)
        return " ".join(output)

    def _amount(
        self,
        words: list[str],
        folded: list[str],
        i: int,
        language: _Language,
        operators: LanguageOperators,
    ) -> tuple[list[str], int] | None:
        """The words of the amount at ``i`` in their one form, and where it ends."""
        match = _RE_AMOUNT.fullmatch(words[i])
        if match is not None:
            integer, decimals = match.groups()
        elif folded[i] in language.digit_words:
            integer, decimals = language.digit_words[folded[i]], None
        else:
            return None
        start = i + 1
        if start < len(words) and folded[start] in language.linkers:
            if language.form_at(folded, start + 1) is not None:
                start += 1
        form = language.form_at(folded, start)
        if form is None:
            return None
        code, end = form
        if decimals is not None and len(decimals) != _SUBUNIT_DIGITS:
            return [words[i], currency_word(code, words[i], operators)], end
        subunits = _subunits(decimals) if decimals is not None else None
        if decimals is None:
            subunits, end = self._subunits_after(words, folded, end, language)
        if integer == _NO_UNITS and subunits and code != CENT:
            # '0,50 €' is said '50 centimes'.
            return [subunits, currency_word(CENT, subunits, operators)], end
        written = [integer, currency_word(code, integer, operators)]
        return [*written, subunits] if subunits else written, end

    @staticmethod
    def _subunits_after(
        words: list[str], folded: list[str], end: int, language: _Language
    ) -> tuple[str | None, int]:
        """The subunits joined to the currency word ending at ``end`` ('et 50 centimes',
        'con 50'), and where they end; None when the next words are not those."""
        joined = (
            end < len(words) and folded[end] in language.and_words | language.joiners
        )
        digits_at = end + 1 if joined else end
        if digits_at >= len(words) or not _RE_SUBUNITS.fullmatch(words[digits_at]):
            return None, end
        if digits_at + 1 < len(words) and folded[digits_at + 1] in language.subunits:
            return _subunits(words[digits_at]), digits_at + 2
        if language.form_at(folded, digits_at + 1) is not None:
            return None, end  # another amount: '5 dollari e 10 dollari'
        if joined and folded[end] in language.joiners:
            return _subunits(words[digits_at]), digits_at + 1
        return None, end
