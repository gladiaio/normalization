import re

from normalization.languages.base import LanguageOperators
from normalization.steps.base import TextStep
from normalization.steps.registry import register_step
from normalization.steps.text.casefold_text_with_language_letters import (
    CasefoldTextWithLanguageLettersStep,
)
from normalization.steps.text.remove_diacritics_keeping_letters import (
    RemoveDiacriticsKeepingLettersStep,
)

# The folds of the gladia-4 text: the letters of the language (da "å", es "ñ") are kept.
_CASEFOLD = CasefoldTextWithLanguageLettersStep()
_REMOVE_DIACRITICS = RemoveDiacriticsKeepingLettersStep()

# Its own caches: the compiled patterns of one language's phrase table, and the
# folded form of each character, per language code.
_PATTERN_CACHE: dict[str, list[tuple[re.Pattern[str], str]]] = {}
_CHAR_CACHE: dict[tuple[str, str], str] = {}


def _fold_char(char: str, operators: LanguageOperators) -> str:
    key = (operators.config.code, char)
    if key not in _CHAR_CACHE:
        _CHAR_CACHE[key] = _REMOVE_DIACRITICS(_CASEFOLD(char, operators), operators)
    return _CHAR_CACHE[key]


def _fold(text: str, operators: LanguageOperators) -> tuple[str, list[int]]:
    """Casefold and remove the diacritics of ``text``, character by character, keeping
    the letters of the language.

    Returns the folded text and, for each folded character, the index of the
    character of ``text`` it comes from.
    """
    folded: list[str] = []
    origin: list[int] = []
    for index, char in enumerate(text):
        for folded_char in _fold_char(char, operators):
            folded.append(folded_char)
            origin.append(index)
    return "".join(folded), origin


def _patterns(operators: LanguageOperators) -> list[tuple[re.Pattern[str], str]]:
    code = operators.config.code
    if code not in _PATTERN_CACHE:
        replacements = operators.config.sentence_replacements_keeping_standard_words
        if replacements is None:
            replacements = operators.config.sentence_replacements or {}
        patterns: dict[str, tuple[re.Pattern[str], str]] = {}
        for phrase, replacement in sorted(
            replacements.items(), key=lambda x: len(x[0]), reverse=True
        ):
            folded, _ = _fold(phrase, operators)
            patterns.setdefault(
                folded, (re.compile(rf"\b{re.escape(folded)}\b"), replacement)
            )
        _PATTERN_CACHE[code] = list(patterns.values())
    return _PATTERN_CACHE[code]


@register_step
class ApplyFoldedSentenceLevelReplacementsKeepingStandardWordsStep(TextStep):
    """Apply multi-word phrase replacements, matching case and accents alike.

    Same table as apply_sentence_level_replacements_keeping_standard_words, but a
    phrase matches whatever its case and accents: a phrase written without accents
    matches the accented text (fr "super predateur" matches "super prédateur"), as it
    would once remove_diacritics has run. The text is not folded: only the matched
    phrase is replaced. Applies longest match first. No effect when no table is set.
    """

    name = "apply_folded_sentence_level_replacements_keeping_standard_words"

    def __call__(self, text: str, operators: LanguageOperators) -> str:
        patterns = _patterns(operators)
        if not patterns:
            return text
        folded, origin = _fold(text, operators)
        for pattern, replacement in patterns:
            spans = []
            for match in pattern.finditer(folded):
                start, end = match.start(), match.end()
                # Match whole characters only (a key "ss" is not half of a "ß").
                if start > 0 and origin[start - 1] == origin[start]:
                    continue
                if end < len(origin) and origin[end] == origin[end - 1]:
                    continue
                text_start = origin[start]
                text_end = origin[end - 1] + 1
                # Take the combining marks that follow the last letter along.
                while text_end < len(text) and not _fold_char(
                    text[text_end], operators
                ):
                    text_end += 1
                spans.append((text_start, text_end))
            if not spans:
                continue
            for text_start, text_end in reversed(spans):
                text = text[:text_start] + replacement + text[text_end:]
            folded, origin = _fold(text, operators)
        return text
