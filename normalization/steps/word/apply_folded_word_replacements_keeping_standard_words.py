import re
from dataclasses import dataclass, field

from normalization.languages.base import LanguageOperators
from normalization.steps.base import WordStep
from normalization.steps.registry import register_step
from normalization.steps.text.casefold_text import CasefoldTextStep
from normalization.steps.text.remove_diacritics import RemoveDiacriticsStep
from normalization.steps.text.remove_symbols import RemoveSymbolsStep

_RE_EMAIL = re.compile(r"^[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}$")

# The folds the text has gone through when the word stage reads it, in their order.
_FOLDS = (CasefoldTextStep(), RemoveSymbolsStep(), RemoveDiacriticsStep())

# A key written with a dot is an abbreviation read with its dot (de "u.", "st."). The
# folds remove every dot, and the bare letters left ("u", "st") are other words.
_ABBREVIATION_DOT = "."


def fold_like_text(text: str, operators: LanguageOperators) -> str:
    """Fold ``text`` as the gladia-4 text is folded before the word stage.

    Casefold, symbols to spaces, diacritics removed, whitespace collapsed: a table
    entry folded here is spelled as the words it is meant to match.
    """
    for fold in _FOLDS:
        text = fold(text, operators)
    return " ".join(text.split())


@dataclass
class FoldedWordTable:
    """A word table compiled to the folded spelling of the text.

    ``single``: folded keys of one word, for the word stage.
    ``multi``: folded keys of several words (a key written with a hyphen, a slash or an
    apostrophe: "week-end", "km/t"), longest first, for a text step.
    """

    single: dict[str, str] = field(default_factory=dict)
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
    value folded like the text before the word stage (casefold, symbols, diacritics):
    a key written with a capital, an accent or a "²" matches (es "núm", da
    "grøntsager", "dB", "m²"), and a value never brings back an accent the text lost
    (es "etcétera" -> "etcetera", da "og så videre" -> "og sa videre"). A key written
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
        return get_folded_word_table(operators).single.get(stripped, stripped)
