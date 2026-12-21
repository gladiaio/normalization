"""Conservative matching for compound Vietnamese cardinal numbers."""

import re
import unicodedata

_DIGITS = dict(
    zip("không một hai ba bốn năm sáu bảy tám chín".split(), range(10), strict=True)
)
_TAILS = {**_DIGITS, "mốt": 1, "tư": 4, "lăm": 5}
_SCALES = {
    "nghìn": 1_000,
    "ngàn": 1_000,
    "triệu": 1_000_000,
    "tỷ": 1_000_000_000,
    "tỉ": 1_000_000_000,
}
_VOCABULARY = _SCALES.keys() | _TAILS.keys() | {"mười", "mươi", "trăm", "linh", "lẻ"}
_WORD = re.compile(r"[\w\u0300-\u036f]+")
_SPACE = re.compile(r"[ \t\u00a0]+")
# Leave these constructions to their own normalizers rather than half converting them.
_KEEP_AFTER = {
    "âm",
    "chấm",
    "chừng",
    "cụm",
    "cỡ",
    "dăm",
    "độ",
    "gần",
    "khoảng",
    "phẩy",
    "tầm",
    "thứ",
    "vài",
}
_KEEP_AFTER_PHRASES = {("xấp", "xỉ"), ("ước", "tính")}
_KEEP_BEFORE = {"chấm", "độ", "phẩy"}
_QUOTED = re.compile(r"""(?<!\w)'[^'\n]+'(?!\w)|"[^"\n]+"|‘[^’\n]+’|“[^”\n]+”""")


def _small(words: list[str]) -> int | None:
    hundreds = 0
    if len(words) >= 2 and words[1] == "trăm" and words[0] in _DIGITS:
        hundreds = _DIGITS[words[0]] * 100
        words = words[2:]
        if not words:
            return hundreds if hundreds else None
        if words[0] in {"linh", "lẻ"}:
            unit = _DIGITS.get(words[1]) if len(words) == 2 else None
            return hundreds + unit if unit else None
        if len(words) == 1 and words[0] in _DIGITS:
            # "ba trăm năm" might mean three hundred years; don't guess.
            return None
    if len(words) == 1 and words[0] in _DIGITS:
        return _DIGITS[words[0]]
    if words and words[0] == "mười":
        tens, rest = 10, words[1:]
        endings = (_DIGITS.keys() - {"không", "năm"}) | {"lăm"}
    elif len(words) >= 2 and words[1] == "mươi" and _DIGITS.get(words[0], 0) >= 2:
        tens, rest = _DIGITS[words[0]] * 10, words[2:]
        endings = _TAILS.keys() - {"không", "năm", "một"}
    else:
        return None
    if not rest:
        return hundreds + tens
    if len(rest) == 1 and rest[0] in endings:
        return hundreds + tens + _TAILS[rest[0]]
    return None


def _compound(words: list[str]) -> int | None:
    if len(words) < 2:
        return None
    total, previous_scale, start = 0, 10**12, 0
    for end, word in enumerate(words):
        scale = _SCALES.get(word)
        if scale is None:
            continue
        group = _small(words[start:end])
        if not group or scale >= previous_scale:
            return None
        total += group * scale
        previous_scale, start = scale, end + 1
    if start == len(words):
        return total
    tail = words[start:]
    if start and len(tail) == 1 and tail[0] in _DIGITS:
        # A bare tail can be shorthand ("một triệu hai") or text ("bốn nghìn năm").
        return None
    group = _small(tail)
    return total + group if group is not None else None


def expand_compound_cardinals(text: str) -> str:
    """Expand unambiguous compound spans; leave bare number words and invalid spans alone."""
    parts: list[str] = []
    words: list[str] = []
    start = end = cursor = previous_end = 0
    previous_word = left_context = previous_left = ""
    approximate = False
    quotes = iter(_QUOTED.finditer(text))
    quote = next(quotes, None)

    def flush(right_context: str = "") -> None:
        nonlocal cursor, quote
        while quote is not None and quote.end() <= start:
            quote = next(quotes, None)
        quoted = quote is not None and quote.start() < start < quote.end()
        if (
            not quoted
            and not approximate
            and left_context not in _KEEP_AFTER
            and right_context not in _KEEP_BEFORE
        ):
            value = _compound(words)
            if value is not None:
                parts.extend((text[cursor:start], str(value)))
                cursor = end
        words.clear()

    for match in _WORD.finditer(text):
        word = unicodedata.normalize("NFC", match.group()).casefold()
        adjacent = _SPACE.fullmatch(text[previous_end : match.start()]) is not None
        if words and (word not in _VOCABULARY or not adjacent):
            flush(word if adjacent else "")
        if word in _VOCABULARY:
            if not words:
                start = match.start()
                left_context = previous_word if adjacent else ""
                approximate = (
                    adjacent and (previous_left, previous_word) in _KEEP_AFTER_PHRASES
                )
            words.append(word)
            end = match.end()
        previous_left = previous_word if adjacent else ""
        previous_word, previous_end = word, match.end()
    if words:
        flush()
    parts.append(text[cursor:])
    return "".join(parts)
