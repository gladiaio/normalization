"""Read a digit count before an Indian scale word (``5 लाख`` -> ``500000``).

Shared by the Hindi and Bengali modules. ``words2num2`` reads these scales after a
spelled-out count (``पांच लाख`` -> ``500000``), but after digits it reads the scale word
on its own (``5 लाख`` -> ``5 100000``).
"""

from __future__ import annotations

import re
from collections.abc import Callable, Mapping
from decimal import Decimal

from normalization.constants import ProtectPlaceholder

_DECIMAL = ProtectPlaceholder.DECIMAL_SEPARATOR.value
# A count in digits, with the sign that may be glued before it ("₹5", "¶3").
_RE_DIGIT_COUNT = re.compile(rf"([^\w\s]*)([0-9]+(?:{_DECIMAL}[0-9]+)?)")
_RE_WORD_AND_PUNCTUATION = re.compile(r"(.*?)([,.;:!?।\"')\]]*)")
# Digits after the last scale ("2 हजार 500"): a longer run is another number.
_RE_DIGIT_REMAINDER = re.compile(r"[0-9]{1,3}")
# The most words a remainder below a thousand takes.
_MAX_REMAINDER_WORDS = 3


def _split_punctuation(token: str) -> tuple[str, str]:
    match = _RE_WORD_AND_PUNCTUATION.fullmatch(token)
    return (match.group(1), match.group(2)) if match else (token, "")


def read_digit_scales(
    text: str, scales: Mapping[str, int], read_words: Callable[[str], str]
) -> str:
    """Write each number that has a digit count before a scale word in digits.

    The parts of one number are added, whether their counts are digits or words
    (``दो लाख 50 हजार`` -> ``250000``), and a scale word after a smaller one multiplies
    (``50 हजार करोड़`` -> ``500000000000``), as ``read_words`` does for a number in
    words. A number with no digit count is left for ``read_words``.
    """
    tokens = text.split(" ")
    output: list[str] = []
    i = 0
    while i < len(tokens):
        number, used = _read_number(tokens, i, scales, read_words)
        output.append(number if used else tokens[i])
        i += used or 1
    return " ".join(output)


def _read_number(
    tokens: list[str],
    start: int,
    scales: Mapping[str, int],
    read_words: Callable[[str], str],
) -> tuple[str, int]:
    """Return the number starting at a token and the tokens it takes (0 if none)."""
    prefix, suffix = "", ""
    total = Decimal(0)
    last_scale = 0
    has_digit_count = False
    i = start

    while i < len(tokens) and not suffix:
        word, punctuation = _split_punctuation(tokens[i])
        if last_scale and scales.get(word, 0) > last_scale:
            total *= scales[word]
            last_scale, suffix = scales[word], punctuation
            i += 1
            continue
        if i + 1 == len(tokens):
            break
        scale_word, punctuation = _split_punctuation(tokens[i + 1])
        scale = scales.get(scale_word)
        if scale is None or (last_scale and scale >= last_scale):
            break
        count = _RE_DIGIT_COUNT.fullmatch(tokens[i])
        if count and (i == start or not count.group(1)):
            prefix = prefix or count.group(1)
            total += Decimal(count.group(2).replace(_DECIMAL, ".")) * scale
            has_digit_count = True
        else:
            value = read_words(f"{tokens[i]} {scale_word}")
            if tokens[i] in scales or not value.isdigit():
                break
            total += int(value)
        last_scale, suffix = scale, punctuation
        i += 2

    if not has_digit_count or total != total.to_integral_value():
        return "", 0
    if not suffix:
        remainder, used, suffix = _read_remainder(
            tokens, i, last_scale, scales, read_words
        )
        total += remainder
        i += used
    return f"{prefix}{int(total)}{suffix}", i - start


def _read_remainder(
    tokens: list[str],
    start: int,
    last_scale: int,
    scales: Mapping[str, int],
    read_words: Callable[[str], str],
) -> tuple[int, int, str]:
    """Return what follows the last scale, the tokens it takes and its punctuation."""
    for length in range(min(_MAX_REMAINDER_WORDS, len(tokens) - start), 0, -1):
        words = tokens[start : start + length]
        words[-1], punctuation = _split_punctuation(words[-1])
        following = tokens[start + length : start + length + 1]
        if (
            not punctuation
            and following
            and _split_punctuation(following[0])[0] in scales
        ):
            continue  # The count of another number ("5 लाख 6 लाख").
        if length == 1 and _RE_DIGIT_REMAINDER.fullmatch(words[0]):
            value = words[0]
        elif any(character.isascii() for word in words for character in word):
            continue
        else:
            value = read_words(" ".join(words))
        if value.isdigit() and int(value) < last_scale:
            return int(value), length, punctuation
    return 0, 0, ""
