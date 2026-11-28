import re

from normalization.languages.base import LanguageOperators
from normalization.steps.base import TextStep
from normalization.steps.registry import register_step


@register_step
class ConvertDigitWordSequencesToDigitsStep(TextStep):
    """Convert sequences of 3+ digit words to actual digits.

    'two one three four' -> '2134', 'seven zero' stays (only 2 words).
    Delegates the word-to-digit mapping to operators.config.digit_words.
    """

    name = "convert_digit_word_sequences_to_digits"

    def __call__(self, text: str, operators: LanguageOperators) -> str:
        digit_words = operators.config.digit_words
        if not digit_words:
            return text

        # Sort longest first so alternation prefers longer matches (e.g. "oh" before "o")
        sorted_words = sorted(digit_words, key=lambda w: len(w), reverse=True)
        word_pattern = "|".join(re.escape(w) for w in sorted_words)
        pattern = (
            rf"\b(?:{word_pattern})"
            rf"(?:\s+(?:{word_pattern})){{2,}}\b"
        )

        def _convert(match: re.Match) -> str:
            words = match.group(0).lower().split()
            digits = []
            for word in words:
                if word in digit_words:
                    digits.append(digit_words[word])
                else:
                    return match.group(0)
            return "".join(digits)

        return re.sub(pattern, _convert, text, flags=re.IGNORECASE)


# Words before a run that may hold the compound its first digit word ends:
# "fifty" in "fifty three zero zero", "cincuenta y" in "cincuenta y tres cero cero".
_MAX_COMPOUND_PREFIX_WORDS = 2
_RE_DIGITS = re.compile(r"\d+")


@register_step
class ConvertDigitWordSequencesToDigitsKeepingCompoundUnitsStep(
    ConvertDigitWordSequencesToDigitsStep
):
    """Convert sequences of 3+ digit words to digits, leaving out the unit of a compound.

    Same as convert_digit_word_sequences_to_digits, except that a first digit word
    that ends a compound number with the words before it ("fifty three", fr
    "cinquante trois", es "cincuenta y tres", ro "douăzeci și trei") is left to the
    number expansion: "fifty three zero zero" -> "fifty three zero zero" (then
    "53 0 0" -> "5300"), where convert_digit_word_sequences_to_digits gives
    "fifty 300" (then "50300"). The language's own number expansion tells whether
    the words make one number.
    """

    name = "convert_digit_word_sequences_to_digits_keeping_compound_units"

    def __call__(self, text: str, operators: LanguageOperators) -> str:
        if not operators.config.digit_words:
            return text
        digit_words: dict[str, str] = operators.config.digit_words

        sorted_words = sorted(digit_words, key=lambda w: len(w), reverse=True)
        word_pattern = "|".join(re.escape(w) for w in sorted_words)
        pattern = re.compile(
            rf"\b(?:{word_pattern})(?:\s+(?:{word_pattern})){{2,}}\b", re.IGNORECASE
        )

        def _convert(match: re.Match) -> str:
            words = match.group(0).split()
            if any(w.lower() not in digit_words for w in words):
                return match.group(0)
            before = text[: match.start()].split()
            if not _ends_compound(before, words[0], operators):
                return _to_digits(words, digit_words)
            rest = words[1:]
            if len(rest) < _MIN_RUN_WORDS:
                return match.group(0)
            return f"{words[0]} {_to_digits(rest, digit_words)}"

        return pattern.sub(_convert, text)


# Digit words a run needs to be converted (as in convert_digit_word_sequences_to_digits).
_MIN_RUN_WORDS = 3


def _to_digits(words: list[str], digit_words: dict[str, str]) -> str:
    return "".join(digit_words[w.lower()] for w in words)


def _ends_compound(before: list[str], word: str, operators: LanguageOperators) -> bool:
    for size in range(1, _MAX_COMPOUND_PREFIX_WORDS + 1):
        if len(before) < size:
            break
        expanded = operators.expand_written_numbers(" ".join([*before[-size:], word]))
        if _RE_DIGITS.fullmatch(expanded.strip()):
            return True
    return False
