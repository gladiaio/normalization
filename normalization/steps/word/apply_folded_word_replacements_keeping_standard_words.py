import re
from dataclasses import dataclass, field

from normalization.languages.base import LanguageOperators
from normalization.steps.base import WordStep
from normalization.steps.registry import register_step
from normalization.steps.text.casefold_text import CasefoldTextStep
from normalization.steps.text.casefold_text_with_language_letters import (
    CasefoldTextWithLanguageLettersStep,
)
from normalization.steps.text.expand_alphanumeric_codes import (
    ExpandAlphanumericCodesKeepingDigitRunsStep,
)
from normalization.steps.text.fold_compatibility_characters import (
    FoldCompatibilityCharactersStep,
)
from normalization.steps.text.remove_diacritics import RemoveDiacriticsStep
from normalization.steps.text.remove_diacritics_keeping_letters import (
    RemoveDiacriticsKeepingLettersStep,
)
from normalization.steps.text.remove_symbols import RemoveSymbolsStep
from normalization.steps.text.remove_symbols_keeping_combining_marks import (
    RemoveSymbolsKeepingCombiningMarksStep,
)

_RE_EMAIL = re.compile(r"^[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}$")

# The folds the gladia-4 text has gone through when the word stage reads it, in their
# order: "m²" is "m2", then "m 2", as in the text, and the letters of the language
# (``config.kept_letters``) are kept.
_FOLDS = (
    FoldCompatibilityCharactersStep(),
    ExpandAlphanumericCodesKeepingDigitRunsStep(),
    CasefoldTextWithLanguageLettersStep(),
    RemoveSymbolsKeepingCombiningMarksStep(),
    RemoveDiacriticsKeepingLettersStep(),
)
# The folds of gladia-3, which remove every accent. The tables were written for them, so
# a key may be written folded (da "sa" for "så"): in a language that keeps letters, a
# word no key matches as written is looked up in its fully folded form too.
_FULL_FOLDS = (CasefoldTextStep(), RemoveSymbolsStep(), RemoveDiacriticsStep())

# A key written with a dot is an abbreviation read with its dot (de "u.", "st."). The
# folds remove every dot, and the bare letters left ("u", "st") are other words.
_ABBREVIATION_DOT = "."


def fold_like_text(text: str, operators: LanguageOperators) -> str:
    """Fold ``text`` as the gladia-4 text is folded before the word stage.

    Compatibility characters folded and letters split from digits ("m²" -> "m 2"),
    casefold, symbols to spaces, the accents removed but the letters of the language
    kept (da "å", es "ñ", de "ä ö ü"), whitespace collapsed: a table entry folded here is
    spelled as the words it is meant to match.
    """
    for fold in _FOLDS:
        text = fold(text, operators)
    return " ".join(text.split())


def fold_fully(text: str, operators: LanguageOperators) -> str:
    """Fold ``text`` as gladia-3 does, every accent removed (da "så" -> "sa")."""
    for fold in _FULL_FOLDS:
        text = fold(text, operators)
    return " ".join(text.split())


@dataclass
class FoldedWordTable:
    """A word table compiled to the folded spelling of the text.

    ``single``: folded keys of one word, for the word stage.
    ``multi``: folded keys of several words (a key written with a hyphen, a slash or an
    apostrophe: "week-end", "km/t"), longest first, for a text step.
    ``fully_folded``: in a language that keeps letters, the keys of one word folded as
    gladia-3 folds them, for a word ``single`` does not hold.
    """

    single: dict[str, str] = field(default_factory=dict)
    fully_folded: dict[str, str] = field(default_factory=dict)
    multi: list[tuple[re.Pattern[str], str]] = field(default_factory=list)


def compile_folded_word_table(
    table: dict[str, str], operators: LanguageOperators
) -> FoldedWordTable:
    """Fold every key and value of ``table`` like the text (see ``fold_like_text``).

    Leaves out a key written with a dot, a key that folds to nothing and a key that
    folds onto a standard word (``config.standard_words_matching_folded_keys``). When
    two keys fold to the same spelling, the first one in the table wins.
    """
    compiled = FoldedWordTable()
    multi: dict[str, str] = {}
    standard_words = operators.config.standard_words_matching_folded_keys or frozenset()
    for key, value in table.items():
        if _ABBREVIATION_DOT in key:
            continue
        folded_key = fold_like_text(key, operators)
        if not folded_key or folded_key in standard_words:
            continue
        folded_value = fold_like_text(value, operators)
        target = compiled.single if " " not in folded_key else multi
        target.setdefault(folded_key, folded_value)
        if operators.config.kept_letters:
            fully_folded_key = fold_fully(key, operators)
            if " " not in fully_folded_key and fully_folded_key not in standard_words:
                compiled.fully_folded.setdefault(fully_folded_key, folded_value)
    compiled.multi = [
        (re.compile(rf"(?<!\S){re.escape(key)}(?!\S)"), value)
        for key, value in sorted(multi.items(), key=lambda kv: len(kv[0]), reverse=True)
    ]
    return compiled


# Its own cache: the other word steps cache their own tables under the same code.
_TABLE_CACHE: dict[str, FoldedWordTable] = {}


def get_folded_word_table(operators: LanguageOperators) -> FoldedWordTable:
    """The folded form of operators.get_word_replacements_keeping_standard_words()."""
    code = operators.config.code
    if code not in _TABLE_CACHE:
        _TABLE_CACHE[code] = compile_folded_word_table(
            operators.get_word_replacements_keeping_standard_words(), operators
        )
    return _TABLE_CACHE[code]


@register_step
class ApplyFoldedWordReplacementsKeepingStandardWordsStep(WordStep):
    """Apply single-word replacements written in natural spelling to the folded words.

    Same table as apply_word_replacements_keeping_standard_words, with every key and
    value folded like the text before the word stage (see ``fold_like_text``): a key
    written with a capital, an accent or a "²" matches (es "núm", da "grøntsager",
    "dB", "m²"), and a value never brings back an accent the text lost (es "etcétera"
    -> "etcetera"), while it keeps the letters of the language (da "og så videre"). In
    a language that keeps letters, a word no key matches as spelled is looked up in its
    fully folded form, as the tables were written for gladia-3 (fi "mä" matches "ma"
    -> "minä"). A key written
    with a dot is an abbreviation read with its dot and is left out, and so is a key
    that folds onto a standard word (sv "sånt" onto "sant"). Keys that fold to
    several words ("week-end") are applied by apply_folded_word_replacements_across_words.
    Skips email tokens.
    """

    name = "apply_folded_word_replacements_keeping_standard_words"

    def __call__(self, word: str, operators: LanguageOperators) -> str:
        if _RE_EMAIL.match(word):
            return word
        stripped = word.strip()
        table = get_folded_word_table(operators)
        if stripped in table.single:
            return table.single[stripped]
        if table.fully_folded:
            return table.fully_folded.get(fold_fully(stripped, operators), stripped)
        return stripped
