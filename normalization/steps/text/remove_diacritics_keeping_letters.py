import unicodedata

from normalization.languages.base import LanguageOperators
from normalization.steps.base import TextStep
from normalization.steps.registry import register_step
from normalization.steps.text.remove_diacritics import ADDITIONAL_DIACRITICS

# Scripts whose combining marks are accents or vowel points on a complete letter:
# dropping them folds "é" to "e", "ё" to "е", "שָׁ" to "ש" and "مُ" to "م". In every
# other script (Devanagari, Bengali and the other Indic scripts, kana, Thai...) a
# combining mark is part of the letter or the syllable (a vowel sign, a virama, a
# voicing mark), and dropping it changes the word.
_FOLDING_SCRIPTS = frozenset({"LATIN", "GREEK", "CYRILLIC", "HEBREW", "ARABIC"})

# A mark kept on a base of a folding script: the breve of Cyrillic "й" (и + U+0306)
# makes another letter, not an accented "и".
_KEPT_MARKS = {"̆": frozenset("иИ")}


def _script(char: str) -> str:
    """The script of a letter, read from its Unicode name ("LATIN SMALL LETTER E" -> "LATIN")."""
    return unicodedata.name(char, "").split(" ", 1)[0]


def _drops(mark: str, base: str | None) -> bool:
    """Whether the nonspacing ``mark`` is a diacritic of ``base``, the character it sits on."""
    if base is None or not base.isalpha():
        return True  # a mark on nothing, a space or a digit is noise
    if base in _KEPT_MARKS.get(mark, ()):
        return False
    return _script(base) in _FOLDING_SCRIPTS


@register_step
class RemoveDiacriticsKeepingLettersStep(TextStep):
    """Remove the accents of a letter, keep the letters a language reads as its own, and
    write the result in composed form (NFC).

    remove_diacritics, except that:

    - the letters of ``operators.config.kept_letters`` are kept whole (de 'schön' is not
      'schon', da 'hår' is not 'har', vi 'bán' is not 'ban'), after the variants of
      ``letter_variants`` are mapped to them (ro 'ş' -> 'ș'). The other accents are
      folded ('café' -> 'cafe').
    - a nonspacing mark is removed only on a Latin, Greek, Cyrillic, Hebrew or Arabic
      letter (accents, niqqud, harakat). In the other scripts it is part of the letter
      and is kept (Hindi "लूना", Bengali "বাংলা", Japanese "です"), and so is the breve
      of Russian "й". A mark on no letter is removed.
    - the output is composed (NFC): Hangul syllables are not left as their jamo
      ("한국" stays 2 code points, not 6), and a letter that keeps its mark is one
      code point where Unicode has one.
    """

    name = "remove_diacritics_keeping_letters"

    def __call__(self, text: str, operators: LanguageOperators) -> str:
        kept = frozenset(operators.config.kept_letters or "")
        text = unicodedata.normalize("NFC", text)
        if operators.config.letter_variants:
            text = text.translate(str.maketrans(operators.config.letter_variants))
        parts: list[str] = []
        base: str | None = None  # the last character that is not a combining mark
        for char in text:
            if char in kept:
                base = char
                parts.append(char)
                continue
            for c in unicodedata.normalize("NFKD", char):
                if unicodedata.category(c)[0] == "M":
                    if unicodedata.category(c) == "Mn" and _drops(c, base):
                        continue
                    parts.append(c)
                    continue
                base = c
                parts.append(ADDITIONAL_DIACRITICS.get(c, c))
        return unicodedata.normalize("NFC", "".join(parts))
