import re
import unicodedata

from normalization.constants.protectors import ProtectPlaceholder
from normalization.languages.base import LanguageOperators
from normalization.steps.base import TextStep
from normalization.steps.registry import register_step

_PROTECTION_MARKERS = [
    ProtectPlaceholder.DECIMAL_SEPARATOR.value,
    ProtectPlaceholder.EMAIL_AT.value,
    ProtectPlaceholder.EMAIL_DOT.value,
    ProtectPlaceholder.PHONE_PLUS.value,
]


@register_step
class ExpandAlphanumericCodesStep(TextStep):
    """Space out uppercase words and alphanumeric codes.

    'ABC123' -> 'A B C 1 2 3'. When ``operators.config.expand_all_caps_letter_by_letter``
    is False, pure letter ALL-CAPS tokens (e.g. SMS) are left intact for Nordic-style
    acronym handling. Skips pure numbers, ordinals (1st, 2nd), and protection markers.
    Must run before casefold_text.
    """

    name = "expand_alphanumeric_codes"

    def __call__(self, text: str, operators: LanguageOperators) -> str:
        ordinal_suffixes = operators.config.ordinal_suffixes
        if ordinal_suffixes:
            suffix_pattern = re.compile(
                r"^\d+(" + "|".join(re.escape(s) for s in ordinal_suffixes) + r")$",
                re.IGNORECASE,
            )
        else:
            suffix_pattern = None

        def _expand_word(match: re.Match) -> str:
            word = match.group(0)
            has_digit = any(c.isdigit() for c in word)
            if word.isupper():
                return self._space_out(word)
            if has_digit:
                return self._space_out(word.upper())
            return word

        def _should_process(match: re.Match) -> str:
            word = match.group(0)

            if word.isdigit():
                return word

            if suffix_pattern and suffix_pattern.match(word):
                return word

            word_upper = word.upper()
            if any(marker in word_upper for marker in _PROTECTION_MARKERS):
                return word

            has_digit = any(c.isdigit() for c in word)
            if (
                not operators.config.expand_all_caps_letter_by_letter
                and word.isupper()
                and not has_digit
            ):
                return word
            if word.isupper() or has_digit:
                return _expand_word(match)

            return word

        return re.sub(r"\b[A-Za-z0-9]{2,}\b", _should_process, text)

    def _space_out(self, word: str) -> str:
        return " ".join(word)


@register_step
class ExpandAlphanumericCodesKeepingDigitRunsStep(TextStep):
    """Split a token that mixes letters and digits where letters meet digits.

    '5km' -> '5 km', '1min30' -> '1 min 30', 'covid19' -> 'covid 19', 'AF447' ->
    'AF 447', 'A1B2' -> 'A 1 B 2': each run of letters and each run of digits becomes
    a word, whatever the case of the letters, so the glued and the spaced spellings
    meet ('5km' and '5 km', 'MP3' and 'mp3'). A word made of letters only is left
    whole, in capitals too ('NASA', 'WICHTIG'), and casefold_text lowercases it.
    expand_alphanumeric_codes spaces out every letter of a code and of a word in
    capitals ('5km' -> '5 K M', 'NASA' -> 'N A S A').

    Only Latin, Greek and Cyrillic letters are split from their digits: a token with
    a letter of another script (Japanese 'iPhone15を', Arabic) is left as it is, and so are ordinals of ``operators.config.ordinal_suffixes``
    ('1st'), fractions and superscripts ('2½', 'm²'), e-mail addresses and tokens
    holding a protection marker.
    """

    name = "expand_alphanumeric_codes_keeping_digit_runs"

    def __call__(self, text: str, operators: LanguageOperators) -> str:
        ordinal_suffixes = operators.config.ordinal_suffixes
        ordinal = (
            re.compile(
                r"^\d+(" + "|".join(re.escape(s) for s in ordinal_suffixes) + r")$",
                re.IGNORECASE,
            )
            if ordinal_suffixes
            else None
        )

        def _split(match: re.Match) -> str:
            word = match.group(0)
            if word.isalpha() or word.isdecimal():
                return word
            if not all(c.isdecimal() or c.isalpha() for c in word):
                return word
            if ordinal and ordinal.match(word):
                return word
            word_upper = word.upper()
            if any(marker in word_upper for marker in _PROTECTION_MARKERS):
                return word
            if not all(_is_in_spaced_script(c) for c in word if c.isalpha()):
                return word
            return " ".join(_RE_LETTER_OR_DIGIT_RUN.findall(word))

        parts = re.split(r"(\s+)", text)
        chunks = parts[::2]
        for i, chunk in enumerate(chunks):
            neighbours = " ".join(chunks[max(i - 1, 0) : i + 2])
            if "@" in chunk or any(m in neighbours for m in _EMAIL_MARKERS):
                continue
            chunks[i] = _RE_ALPHANUMERIC_TOKEN.sub(_split, chunk)
        parts[::2] = chunks
        return "".join(parts)


# A word next to these is part of an e-mail address, which is left whole: the address
# is written with "@" or, once protected, with these markers between its words.
_EMAIL_MARKERS = (
    ProtectPlaceholder.EMAIL_AT.value,
    ProtectPlaceholder.EMAIL_DOT.value,
)
# A run of letters or digits, with no underscore.
_RE_ALPHANUMERIC_TOKEN = re.compile(r"[^\W_]+")
_RE_LETTER_OR_DIGIT_RUN = re.compile(r"\d+|[^\W\d_]+")
# Scripts whose words are separated by spaces, so that a number glued to a word
# of theirs is a typing variant of the spaced form.
_SPACED_SCRIPTS = ("LATIN", "GREEK", "CYRILLIC")


def _is_in_spaced_script(letter: str) -> bool:
    return unicodedata.name(letter, "").startswith(_SPACED_SCRIPTS)
