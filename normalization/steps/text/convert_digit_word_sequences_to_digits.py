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
# The last words before a run, each with the spaces after it.
_RE_WORD_WITH_SPACES = re.compile(r"\S+\s+")


@register_step
class ConvertDigitWordSequencesToDigitsKeepingCompoundUnitsStep(
    ConvertDigitWordSequencesToDigitsStep
):
    """Convert sequences of 3+ digit words to digits, reading the unit of a compound
    with its compound.

    Same as convert_digit_word_sequences_to_digits, except when the first digit
    word ends a compound number with the one or two words before it ("fifty three",
    fr "cinquante trois", es "cincuenta y tres", ro "douăzeci și trei"): the
    compound is written as its number, followed by the digits of the rest of the
    run, "fifty three zero zero" -> "5300", where convert_digit_word_sequences_to_digits
    gives "fifty 300" (then "50300"). The language's own number expansion tells
    whether the words make one number.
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

        pieces: list[str] = []
        done = 0
        for match in pattern.finditer(text):
            words = match.group(0).split()
            if any(w.lower() not in digit_words for w in words):
                continue
            between = text[done : match.start()]
            compound = _compound_before(between, words[0], operators)
            if compound is None:
                pieces.append(between)
                pieces.append(_to_digits(words, digit_words))
            else:
                prefix_start, number = compound
                pieces.append(between[:prefix_start])
                pieces.append(number + _to_digits(words[1:], digit_words))
            done = match.end()
        pieces.append(text[done:])
        return "".join(pieces)


def _to_digits(words: list[str], digit_words: dict[str, str]) -> str:
    return "".join(digit_words[w.lower()] for w in words)


def _compound_before(
    before: str, word: str, operators: LanguageOperators
) -> tuple[int, str] | None:
    """Where the compound that ``word`` ends starts in ``before``, and its number."""
    tails = [m.start() for m in _RE_WORD_WITH_SPACES.finditer(before)]
    if not before[-1:].isspace():
        return None
    for size in range(1, _MAX_COMPOUND_PREFIX_WORDS + 1):
        if len(tails) < size:
            break
        start = tails[-size]
        expanded = operators.expand_written_numbers(f"{before[start:]}{word}").strip()
        if _RE_DIGITS.fullmatch(expanded):
            return start, expanded
    return None
