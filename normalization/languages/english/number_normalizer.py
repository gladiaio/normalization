import re
from fractions import Fraction
from typing import Iterator, Match

from words2num2 import words2num_sentence

from normalization.constants.protectors import ProtectPlaceholder

# A lone 1, which postprocess writes "one" ("1s" -> "ones").
_RE_LONE_ONE = re.compile(r"\b1(s?)\b")
# A 1 that is the hour of a clock time held with the time colon ("1§30"): a number.
_RE_LONE_ONE_NOT_HOUR = re.compile(
    rf"\b1(s?)\b(?!{re.escape(ProtectPlaceholder.TIME_COLON.value)})"
)
# A word that is only a 1, with a separator glued to it ("1,", "¶1").
_RE_ONE_WORD = re.compile(r"[¶]?1[,;:/\-\u2013]?")
# What may stand between two numbers of one run: a list, a range, a score, a ratio.
_RUN_SEPARATORS = frozenset({"¶", ",", "-", "\u2013", "/", ":", "and", "to"})
_GLUED_SEPARATORS = "¶,;:/-\u2013"
_RE_NUMBER = re.compile(r"\d+(?:\.\d+)?")
# A lone 1 that is not part of a decimal ("1.5", "2.1"), of an amount ("$1", "1%"),
# which keep_one_in_amounts leaves a digit, nor the hour of a clock time ("1§30").
_RE_LONE_ONE_OUTSIDE_AMOUNTS_NOT_HOUR = re.compile(
    r"(?<![\d.,€£$¥¢])\b1(s?)\b"
    rf"(?![.,]\d|%|{re.escape(ProtectPlaceholder.TIME_COLON.value)})"
)
# Punctuation glued to the end of a word ("five.", "dollar,").
_RE_TRAILING_PUNCTUATION = re.compile(r"^(.*?[a-z])([.,;:!?]+)$", re.IGNORECASE)
# Starts the token that holds the punctuation split off a number word: it ends the
# number, and is glued back to the word before it once the words are read.
_PUNCTUATION_MARK = "\u0000"
# The words that only stand as signs: keep_sign_and_point_words writes them as said.
_SIGN_WORDS = frozenset({"minus", "negative", "positive"})
# The words after which "point" is the noun, not a decimal mark: "at this point two
# people", "my point one is this", "a good point two". After any other word, or at the
# start, "point five" is the decimal 0.5, as ".5" is.
_POINT_NOUN_LEADS = frozenset(
    {
        "a",
        "another",
        "any",
        "each",
        "every",
        "fair",
        "final",
        "good",
        "her",
        "his",
        "its",
        "key",
        "last",
        "main",
        "my",
        "next",
        "no",
        "our",
        "same",
        "that",
        "the",
        "their",
        "this",
        "turning",
        "valid",
        "which",
        "whose",
        "your",
    }
)
# A decimal written without its 0 (".5"), read as "0.5" by keep_sign_and_point_words.
_RE_BARE_DECIMAL = re.compile(r"(?<![\w.,])\.(\d)")
# A scale abbreviation after a currency amount ("$1M", "€3bn", "$20k"), spelled out by
# keep_one_in_amounts so it meets "$1 million" and "one million dollars".
_SCALE_ABBREVIATIONS = {
    "k": "thousand",
    "m": "million",
    "mn": "million",
    "b": "billion",
    "bn": "billion",
}
_RE_SCALED_AMOUNT = re.compile(
    r"([€£$¥]\d+)\s?(" + "|".join(_SCALE_ABBREVIATIONS) + r")\b(?![.,]?\d)",
    re.IGNORECASE,
)


class EnglishNumberNormalizer:
    """Convert any spelled-out numbers into arabic numbers, while handling:

    - remove any commas
    - keep the suffixes such as: `1960s`, `274th`, `32nd`, etc.
    - spell out currency symbols after the number
        e.g. `$20 million` -> `20000000 dollars`
    - spell out `one` and `ones`
    - interpret successive single-digit numbers as nominal: `one oh one` -> `101`

    Derived from OpenAI Whisper's EnglishNumberNormalizer. This is a standalone
    class living in the English language folder.
    """

    def __init__(
        self,
        *,
        keep_ordinal_before_number: bool = False,
        keep_one_in_number_runs: bool = False,
        keep_sign_and_point_words: bool = False,
        keep_and_between_numbers: bool = False,
        keep_one_in_amounts: bool = False,
        split_hyphens_after_number_words: bool = False,
    ):
        # keep_sign_and_point_words: "minus", "negative" and "positive" before a number
        # stay words ("it is minus two" -> "it is minus 2"), and "point" is a decimal
        # mark only after a number ("at this point two people" keeps its noun). Off by
        # default: gladia-3 writes "-2" and "+5", whose sign remove_symbols drops, and
        # reads "point two" as ".2".
        self._keep_sign_and_point_words = keep_sign_and_point_words
        # keep_and_between_numbers: "and" joins only the parts of one number ("one
        # hundred and five", "two thousand and twelve"); between two numbers it stays a
        # word ("five and six" -> "5 and 6"). Off by default: gladia-3 glues them ("56").
        self._keep_and_between_numbers = keep_and_between_numbers
        # keep_one_in_amounts: a 1 in a decimal or an amount stays a digit ("one point
        # five" -> "1.5", "one dollar" -> "$1", "1%"), and so does a 1 before a currency
        # or percent word ("1 dollar"). Off by default: gladia-3 writes "one.5", "$one"
        # and "one%", which later steps read as "one 5", "one" and "one%".
        self._keep_one_in_amounts = keep_one_in_amounts
        # split_hyphens_after_number_words: a number word hyphenated to the word after it
        # is read apart from it ("a three-year-old" -> "a 3 year-old"). Off by default:
        # gladia-3 reads "three-year-old" as one word and leaves "three" spelled out.
        self._split_hyphens_after_number_words = split_hyphens_after_number_words

        # keep_one_in_number_runs: a 1, typed or spoken, next to another number across
        # a separator stays "1" ("1, 2, 3" and "one, two, three" -> "1, 2, 3"); a lone 1
        # is written "one" as before ("I have 1 dog" -> "I have one dog"), but not the
        # hour of a clock time ("1:30"). Off by
        # default: gladia-3 writes every lone 1 "one".
        self._keep_one_in_number_runs = keep_one_in_number_runs
        # keep_ordinal_before_number: "the first 2 May" -> "the 1st 2 May". Off by
        # default: gladia-3 keeps the cardinal so digit collapsing forms "112012" from
        # "eleventh 2000 and twelve", and a published preset keeps its output.
        self._keep_ordinal_before_number = keep_ordinal_before_number
        self.zeros = {"o", "oh", "zero"}
        self.ones: dict[str, int] = {
            name: i
            for i, name in enumerate(
                [
                    "one",
                    "two",
                    "three",
                    "four",
                    "five",
                    "six",
                    "seven",
                    "eight",
                    "nine",
                    "ten",
                    "eleven",
                    "twelve",
                    "thirteen",
                    "fourteen",
                    "fifteen",
                    "sixteen",
                    "seventeen",
                    "eighteen",
                    "nineteen",
                ],
                start=1,
            )
        }
        self.ones_plural = {
            "sixes" if name == "six" else name + "s": (value, "s")
            for name, value in self.ones.items()
        }
        self.ones_ordinal = {
            "zeroth": (0, "th"),
            "first": (1, "st"),
            "second": (2, "nd"),
            "third": (3, "rd"),
            "fifth": (5, "th"),
            "ninth": (9, "th"),
            "twelfth": (12, "th"),
            **{
                name + ("h" if name.endswith("t") else "th"): (value, "th")
                for name, value in self.ones.items()
                if value > 3 and value not in (5, 9, 12)
            },
        }
        self.ones_suffixed: dict[str, tuple[int, str]] = {
            **self.ones_plural,
            **self.ones_ordinal,
        }

        self.tens = {
            "twenty": 20,
            "thirty": 30,
            "forty": 40,
            "fifty": 50,
            "sixty": 60,
            "seventy": 70,
            "eighty": 80,
            "ninety": 90,
        }
        self.tens_plural = {
            name.replace("y", "ies"): (value, "s") for name, value in self.tens.items()
        }
        self.tens_ordinal = {
            name.replace("y", "ieth"): (value, "th")
            for name, value in self.tens.items()
        }
        self.tens_suffixed = {**self.tens_plural, **self.tens_ordinal}

        self.multipliers = {
            "hundred": 100,
            "thousand": 1_000,
            "million": 1_000_000,
            "billion": 1_000_000_000,
            "trillion": 1_000_000_000_000,
            "quadrillion": 1_000_000_000_000_000,
            "quintillion": 1_000_000_000_000_000_000,
            "sextillion": 1_000_000_000_000_000_000_000,
            "septillion": 1_000_000_000_000_000_000_000_000,
            "octillion": 1_000_000_000_000_000_000_000_000_000,
            "nonillion": 1_000_000_000_000_000_000_000_000_000_000,
            "decillion": 1_000_000_000_000_000_000_000_000_000_000_000,
        }
        self.multipliers_plural = {
            name + "s": (value, "s") for name, value in self.multipliers.items()
        }
        self.multipliers_ordinal = {
            name + "th": (value, "th") for name, value in self.multipliers.items()
        }
        self.multipliers_suffixed = {
            **self.multipliers_plural,
            **self.multipliers_ordinal,
        }
        self.decimals = {*self.ones, *self.tens, *self.zeros}

        self.preceding_prefixers = {
            "minus": "-",
            "negative": "-",
            "plus": "+",
            "positive": "+",
            "zero": "0",
        }
        self.following_prefixers = {
            "pound": "£",
            "pounds": "£",
            "euro": "€",
            "euros": "€",
            "yen": "¥",
            "yens": "¥",
            "dollar": "$",
            "dollars": "$",
            "cent": "¢",
            "cents": "¢",
        }
        self.prefixes = set(
            list(self.preceding_prefixers.values())
            + list(self.following_prefixers.values())
        )
        self.suffixers = {
            "per": {"cent": "%"},
            "percent": "%",
        }
        self.specials = {"and", "double", "triple", "point"}

        self.words = {
            key
            for mapping in [
                self.zeros,
                self.ones,
                self.ones_suffixed,
                self.tens,
                self.tens_suffixed,
                self.multipliers,
                self.multipliers_suffixed,
                self.preceding_prefixers,
                self.following_prefixers,
                self.suffixers,
                self.specials,
            ]
            for key in mapping
        }
        self.literal_words = {"one", "ones"}
        # The written numbers themselves, without the glue ("and", "point", "double") and
        # without the literals this class turns a trailing digit into ("2.5.1" -> "2.5.one"):
        # what the second pass has left to read, if anything (see __call__).
        written = {
            key
            for mapping in [
                self.zeros,
                self.ones,
                self.ones_suffixed,
                self.tens,
                self.tens_suffixed,
                self.multipliers,
                self.multipliers_suffixed,
            ]
            for key in mapping
        } - self.literal_words
        # longest first, so that "seventeen" is tried before "seven"
        alternatives: list[str] = sorted(
            (re.escape(word) for word in written),
            key=lambda word: len(word),
            reverse=True,
        )
        self._written_number = re.compile(
            r"\b(?:" + "|".join(alternatives) + r")\b", re.IGNORECASE
        )
        # A cardinal number word hyphenated to a word ("three-year-old", "one-way"):
        # read by split_hyphens_after_number_words. Not "o" ("o-ring").
        cardinals = sorted(
            {*self.ones, *self.tens, *self.multipliers, "zero"},
            key=lambda word: len(word),
            reverse=True,
        )
        self._number_word_before_hyphen = re.compile(
            r"\b(" + "|".join(cardinals) + r")-(?=[a-z])", re.IGNORECASE
        )

    def process_words(self, words: list[str]) -> Iterator[str]:  # noqa: C901
        prefix: str | None = None
        value: str | int | None = None
        skip = False

        def to_fraction(s: str | float):
            try:
                return Fraction(s)
            except ValueError:
                return None

        def output(result: str | int):
            nonlocal prefix, value
            result = str(result)
            if prefix is not None:
                result = prefix + result
            value = None
            prefix = None
            return result

        if len(words) == 0:
            return

        for i, current in enumerate(words):
            prev = words[i - 1] if i != 0 else None
            next = words[i + 1] if i != len(words) - 1 else None  # noqa: A001
            if skip:
                skip = False
                continue
            if current.startswith(_PUNCTUATION_MARK):
                if value is not None:
                    yield output(value)
                yield current
                continue

            current_lower = current.lower()
            prev_lower = prev.lower() if prev is not None else None
            next_lower = next.lower() if next is not None else None

            next_is_numeric = next is not None and re.match(r"^\d+(\.\d+)?$", next)
            next_next = words[i + 2] if i + 2 < len(words) else None
            next_next_lower = next_next.lower() if next_next is not None else None

            # ASR homophone: "40 for point 5" → "40 four point 5" → 44.5
            if (
                current_lower == "for"
                and next_lower == "point"
                and (
                    value is not None or (prev is not None and re.match(r"^\d+$", prev))
                )
            ):
                current = "four"
                current_lower = "four"

            look_next = next_lower
            if next_lower == "for" and next_next_lower == "point":
                look_next = "four"

            def next_continues_number() -> bool:
                return bool(
                    next_is_numeric
                    or next_lower in self.ones
                    or next_lower in self.tens
                    or next_lower in self.zeros
                    or next_lower in self.multipliers
                    or next_lower in self.ones_suffixed
                    or next_lower in self.tens_suffixed
                    or next_lower == "and"
                    or (next_lower == "for" and next_next_lower == "point")
                )

            if re.match(r"^\d+$", current):
                if value is not None:
                    # "44." + "5" → "44.5" (digit after spoken/decimal point)
                    if isinstance(value, str) and value.endswith("."):
                        value = str(value) + current
                        continue
                    yield output(value)
                    value = None
                # "10 thousand" / "25 hundred" → 10000 / 2500, not bare digits
                # then a leftover multiplier.
                if look_next in self.multipliers:
                    value = int(current)
                    continue
                # "44 point 5" → keep 44 in value so "point" can append "."
                if look_next == "point":
                    value = current
                    continue
                # "1 per cent" → "1%", as "one per cent" is read.
                # "1 per cent" → "1%", as "one per cent" is read; "5 pound" → "£5", as
                # "five pound" and "£5" are.
                if self._keep_one_in_amounts and (
                    look_next in self.suffixers or look_next in self.following_prefixers
                ):
                    value = int(current)
                    continue
                # "2000 and twelve" → keep digits for the following connector.
                if look_next == "and":
                    value = int(current)
                    continue
                # Ones 1–9 after a digit: keep as int so "40 four" → 44.
                # Teens / tens / zeros: keep as string so "20 thirteen" → 2013.
                if look_next in self.ones:
                    if self.ones[look_next] < 10:
                        value = int(current)
                    else:
                        value = current
                    continue
                if look_next in self.tens or look_next in self.zeros:
                    value = current
                    continue
                yield output(current)
                continue

            has_prefix = current[0] in self.prefixes
            current_without_prefix = current[1:] if has_prefix else current
            if re.match(r"^\d+(\.\d+)?$", current_without_prefix):
                f = to_fraction(current_without_prefix)
                if f is None:
                    raise ValueError("Converting the fraction failed")

                if value is not None:
                    if isinstance(value, str) and value.endswith("."):
                        value = str(value) + str(current)
                        continue
                    else:
                        yield output(value)

                prefix = current[0] if has_prefix else prefix
                if f.denominator == 1:
                    value = f.numerator
                else:
                    value = current_without_prefix
            elif current_lower not in self.words:
                if value is not None:
                    yield output(value)
                yield output(current)
            elif current_lower in self.zeros:
                value = str(value or "") + "0"
            elif current_lower in self.ones:
                ones = self.ones[current_lower]

                if value is None:
                    value = ones
                elif isinstance(value, str) or prev_lower in self.ones:
                    if prev_lower in self.tens and ones < 10:
                        value = value[:-1] + str(ones)  # type: ignore
                    else:
                        value = str(value) + str(ones)
                elif ones < 10:
                    if value % 10 == 0:
                        value += ones
                    else:
                        value = str(value) + str(ones)
                else:
                    if value % 100 == 0:
                        value += ones
                    else:
                        value = str(value) + str(ones)
            elif current_lower in self.ones_suffixed:
                ones, suffix = self.ones_suffixed[current_lower]
                # "eleventh 2000 and twelve" → keep cardinal 11 in-phrase so
                # later digit collapsing can form IDs like 112012.
                if (
                    value is None
                    and next_continues_number()
                    and not self._keep_ordinal_before_number
                ):
                    value = ones
                    continue
                if value is None:
                    yield output(str(ones) + suffix)
                elif isinstance(value, str) or prev_lower in self.ones:
                    if prev_lower in self.tens and ones < 10:
                        yield output(value[:-1] + str(ones) + suffix)  # type: ignore
                    else:
                        yield output(str(value) + str(ones) + suffix)
                elif ones < 10:
                    if value % 10 == 0:
                        yield output(str(value + ones) + suffix)
                    else:
                        yield output(str(value) + str(ones) + suffix)
                else:
                    if value % 100 == 0:
                        yield output(str(value + ones) + suffix)
                    else:
                        yield output(str(value) + str(ones) + suffix)
                value = None
            elif current_lower in self.tens:
                tens = self.tens[current_lower]
                if value is None:
                    value = tens
                elif isinstance(value, str):
                    value = str(value) + str(tens)
                else:
                    if value % 100 == 0:
                        value += tens
                    else:
                        value = str(value) + str(tens)
            elif current_lower in self.tens_suffixed:
                tens, suffix = self.tens_suffixed[current_lower]
                if value is None:
                    yield output(str(tens) + suffix)
                elif isinstance(value, str):
                    yield output(str(value) + str(tens) + suffix)
                else:
                    if value % 100 == 0:
                        yield output(str(value + tens) + suffix)
                    else:
                        yield output(str(value) + str(tens) + suffix)
            elif current_lower in self.multipliers:
                multiplier = self.multipliers[current_lower]
                if value is None:
                    value = multiplier
                elif isinstance(value, str) or value == 0:
                    f = to_fraction(value)
                    p = f * multiplier if f is not None else None
                    if p is not None and p.denominator == 1:
                        value = p.numerator
                    else:
                        yield output(value)
                        value = multiplier
                else:
                    before = value // 1000 * 1000
                    residual = value % 1000
                    value = before + residual * multiplier
            elif current_lower in self.multipliers_suffixed:
                multiplier, suffix = self.multipliers_suffixed[current_lower]
                if value is None:
                    yield output(str(multiplier) + suffix)
                elif isinstance(value, str):
                    f = to_fraction(value)
                    p = f * multiplier if f is not None else None
                    if p is not None and p.denominator == 1:
                        yield output(str(p.numerator) + suffix)
                    else:
                        yield output(value)
                        yield output(str(multiplier) + suffix)
                else:
                    before = value // 1000 * 1000
                    residual = value % 1000
                    value = before + residual * multiplier
                    yield output(str(value) + suffix)
                value = None
            elif current_lower in self.preceding_prefixers:
                if value is not None:
                    yield output(value)

                if self._keep_sign_and_point_words and current_lower in _SIGN_WORDS:
                    yield output(current)
                    continue

                if next_lower in self.words or next_is_numeric:
                    prefix = self.preceding_prefixers[current_lower]
                else:
                    yield output(current)
            elif current_lower in self.following_prefixers:
                if value is not None:
                    prefix = self.following_prefixers[current_lower]
                    yield output(value)
                else:
                    yield output(current)
            elif current_lower in self.suffixers:
                if value is not None:
                    suffix = self.suffixers[current_lower]
                    if isinstance(suffix, dict):
                        if next in suffix:
                            yield output(str(value) + suffix[next])
                            skip = True
                        else:
                            yield output(value)
                            yield output(current)
                    else:
                        yield output(str(value) + suffix)
                else:
                    yield output(current)
            elif current_lower in self.specials:
                if next_lower not in self.words and not next_is_numeric:
                    if value is not None:
                        yield output(value)
                    yield output(current)
                elif current_lower == "and":
                    # Keep "and" inside a number phrase after multipliers
                    # ("two thousand and twelve") or bare digits
                    # ("2000 and twelve" → 2012).
                    keeps_number_phrase = prev_lower in self.multipliers or (
                        value is not None
                        and isinstance(value, int)
                        and (
                            next_lower in self.ones
                            or next_lower in self.tens
                            or next_lower in self.zeros
                        )
                        # "2000 and twelve" is one number, "five and six" two.
                        and (
                            not self._keep_and_between_numbers
                            or (value >= 100 and value % 100 == 0)
                        )
                    )
                    # "one hundred and two hundred" is two numbers ("two hundred and
                    # fifty thousand" one): the multiplier comes back after "and".
                    if (
                        keeps_number_phrase
                        and self._keep_and_between_numbers
                        and prev_lower in self.multipliers
                        and self._multiplier_comes_back(words, i)
                    ):
                        keeps_number_phrase = False
                    if not keeps_number_phrase:
                        if value is not None:
                            yield output(value)
                        yield output(current)
                elif current_lower == "double" or current_lower == "triple":
                    if next_lower in self.ones or next_lower in self.zeros:
                        repeats = 2 if current_lower == "double" else 3
                        ones = self.ones.get(next_lower, 0)
                        value = str(value or "") + str(ones) * repeats
                        skip = True
                    else:
                        if value is not None:
                            yield output(value)
                        yield output(current)
                elif current_lower == "point":
                    if (
                        value is None
                        and self._keep_sign_and_point_words
                        and (
                            current != current_lower
                            or prev_lower in _POINT_NOUN_LEADS
                            or not (next_lower in self.decimals or next_is_numeric)
                        )
                    ):
                        yield output(current)
                    elif value is None and self._keep_sign_and_point_words:
                        value = "0."
                    elif next_lower in self.decimals or next_is_numeric:
                        value = str(value or "") + "."
                else:
                    raise ValueError(f"Unexpected token: {current}")
            else:
                raise ValueError(f"Unexpected token: {current}")

        if value is not None:
            yield output(value)

    def preprocess(self, s: str) -> str:
        results = []
        segments = re.split(r"\band\s+a\s+half\b", s)
        for i, segment in enumerate(segments):
            if len(segment.strip()) == 0:
                continue
            if i == len(segments) - 1:
                results.append(segment)
            else:
                results.append(segment)
                last_word = segment.rsplit(maxsplit=2)[-1]
                if last_word in self.decimals or last_word in self.multipliers:
                    results.append("point five")
                else:
                    results.append("and a half")

        s = " ".join(results)
        if self._keep_sign_and_point_words:
            s = _RE_BARE_DECIMAL.sub(r"0.\1", s)
            # "nought point five" is "zero point five" (not "all for nought").
            s = re.sub(r"\bnought(?=\s+point\b)", "zero", s, flags=re.IGNORECASE)
        if self._keep_one_in_amounts:
            s = _RE_SCALED_AMOUNT.sub(
                lambda m: f"{m.group(1)} {_SCALE_ABBREVIATIONS[m.group(2).lower()]}", s
            )
        if self._split_hyphens_after_number_words:
            s = self._number_word_before_hyphen.sub(r"\1 ", s)
        # Common ASR misspelling of "thousand".
        s = re.sub(r"\bthousaond\b", "thousand", s, flags=re.IGNORECASE)
        s = re.sub(r"([a-z])([0-9])", r"\1 \2", s)
        s = re.sub(r"([0-9])([a-z])", r"\1 \2", s)
        s = re.sub(r"([0-9])\s+(st|nd|rd|th|s)\b", r"\1\2", s)
        return s

    def postprocess(self, s: str) -> str:
        def combine_cents(m: Match):
            try:
                currency = m.group(1)
                integer = m.group(2)
                cents = int(m.group(3))
                return f"{currency}{integer}.{cents:02d}"
            except ValueError:
                return m.string

        def extract_cents(m: Match):
            try:
                return f"¢{int(m.group(1))}"
            except ValueError:
                return m.string

        s = re.sub(r"([€£$¥])([0-9]+) (?:and )?¢([0-9]{1,2})\b", combine_cents, s)
        s = re.sub(r"[€£$¥]0.([0-9]{1,2})\b", extract_cents, s)
        if not self._keep_one_in_number_runs:
            return _RE_LONE_ONE.sub(r"one\1", s)
        words = s.split(" ")
        lone_one = (
            _RE_LONE_ONE_OUTSIDE_AMOUNTS_NOT_HOUR
            if self._keep_one_in_amounts
            else _RE_LONE_ONE_NOT_HOUR
        )
        return " ".join(
            word
            if _RE_ONE_WORD.fullmatch(word)
            and (
                _in_number_run(words, i)
                or (self._keep_one_in_amounts and self._before_amount_word(words, i))
            )
            else lone_one.sub(r"one\1", word)
            for i, word in enumerate(words)
        )

    def _multiplier_comes_back(self, words: list[str], i: int) -> bool:
        """Whether the number after the "and" at words[i] holds the multiplier before it."""
        multiplier = words[i - 1].lower()
        for word in words[i + 1 :]:
            word = word.lower()
            if word == multiplier:
                return True
            if not (
                word in self.ones
                or word in self.tens
                or word in self.zeros
                or word in self.multipliers
            ):
                return False
        return False

    def _split_trailing_punctuation(self, words: list[str]) -> list[str]:
        """Split the punctuation off a number word ("five." -> "five", mark + ".")."""
        result: list[str] = []
        for word in words:
            match = _RE_TRAILING_PUNCTUATION.match(word)
            if (
                match is not None
                and match.group(1).lower() in self.words
                # A multiplier alone keeps gladia-4's earlier reading ("$4.5 billion,"),
                # left to the symbol-first amounts.
                and match.group(1).lower() not in self.multipliers
                and match.group(1).lower() not in self.multipliers_suffixed
            ):
                result += [match.group(1), _PUNCTUATION_MARK + match.group(2)]
            else:
                result.append(word)
        return result

    def _before_amount_word(self, words: list[str], i: int) -> bool:
        """Whether words[i] is followed by a currency or percent word ("1 dollar")."""
        following = [word.lower().rstrip(".,;:!?") for word in words[i + 1 : i + 3]]
        return bool(following) and (
            following[0] in self.following_prefixers
            or following[0] in self.suffixers
            and (following[0] != "per" or following[1:] == ["cent"])
        )

    def __call__(self, s: str) -> str:
        s = self.preprocess(s)
        words = s.split()
        if self._keep_sign_and_point_words:
            # "minus five." and "at this point two." are read as without their dot,
            # which words2num_sentence would otherwise read below ("0.2").
            words = self._split_trailing_punctuation(words)
        s = " ".join(word for word in self.process_words(words) if word is not None)
        s = s.replace(" " + _PUNCTUATION_MARK, "")
        s = self.postprocess(s)
        # What this class leaves alone because of the punctuation around it, or because two
        # written numbers sit side by side, words2num2's sentence mode still reads ("that is
        # fifty." -> "that is 50.", "sixty, seventy" -> "60, 70"). It runs on this class's
        # output, so the mixed digit-and-word forms it does not read ("20 thirteen" -> 2013,
        # "25 hundred" -> 2500) keep the value this class gave them. It only runs when a
        # written number is left: on digits and punctuation alone it reads a version or an IP
        # address as a decimal ("2 dot 5 dot 1" -> "2 dot 50 point 1").
        if self._written_number.search(s) is None:
            return s
        return words2num_sentence(s)


def _is_number(word: str) -> bool:
    return _RE_NUMBER.fullmatch(word.strip(_GLUED_SEPARATORS)) is not None


def _in_number_run(words: list[str], i: int) -> bool:
    """Whether a number stands next to words[i], at most one separator between."""
    for step in (-1, 1):
        j = i + step
        if 0 <= j < len(words) and words[j].lower() in _RUN_SEPARATORS:
            j += step
        if 0 <= j < len(words) and _is_number(words[j]):
            return True
    return False
