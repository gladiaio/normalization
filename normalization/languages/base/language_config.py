from dataclasses import dataclass, field
from typing import TypeAlias

# Semantic type aliases for LanguageConfig dict fields.
# All are dict[str, str] structurally, but named to convey intent and
# make the config contract self-documenting for new language contributors.

TimeWords: TypeAlias = dict[str, str]
"""Maps spoken time values to digit strings.
Covers clock hours (1-12) and minute-worth values (13-50).
Example: {'one': '1', ..., 'twelve': '12', 'thirteen': '13', ..., 'fifty': '50'}

Compound minute expressions (e.g. 'twenty-one') are language-specific behavior
and are NOT stored here — see LanguageOperators.get_compound_minutes().
"""

SentenceReplacements: TypeAlias = dict[str, str]
"""Maps multi-word phrases to their normalized replacements.
Applied longest-match first. Example: {'good bye': 'goodbye'}
"""

DigitWords: TypeAlias = dict[str, str]
"""Maps word forms of single digits (0-9) to their digit characters.
Include both canonical forms and common spoken aliases.
Example (English): {'zero': '0', 'oh': '0', 'o': '0', 'one': '1', ..., 'nine': '9'}
"""

CurrencySymbols: TypeAlias = dict[str, str]
"""Maps currency symbols to their corresponding words."""

SpelledOrdinals: TypeAlias = dict[str, str]
"""Maps spelled-out ordinal words to the digits of their number.
Matched as whole words, case-insensitively. Example (German): {'ersten': '1', 'zweite': '2'}
"""

CharacterReplacements: TypeAlias = dict[str, str]
"""Maps single characters to their canonical replacement (possibly empty to delete).
Applied character by character, before any other text step.
Example (Arabic): {'أ': 'ا', 'ـ': '', '٣': '3'}
"""


@dataclass
class LanguageConfig:
    code: str
    """ISO language code (e.g. 'en', 'fr') or 'default' for the language-neutral fallback."""
    decimal_separator: str = "."
    """Decimal separator character."""
    thousand_separator: str = ","
    """Thousands separator character."""
    decimal_word: str | None = None
    """Word used for decimal separator (e.g. 'point' in English, 'virgule' in French).
    None = decimal-word steps are skipped."""
    symbols_to_words: dict[str, str] = field(default_factory=dict)
    """Maps symbols to their corresponding words. Example: {'@': 'at', '.': 'dot', '+': 'plus'}"""
    currency_symbol_to_word: CurrencySymbols = field(default_factory=dict)
    """Maps currency symbols to their corresponding words. Example: {'€': 'euros', '$': 'dollars', '£': 'pounds', '¢': 'cents', '¥': 'yens'}"""
    filler_words: list[str] = field(default_factory=list)
    """Words to ignore during parsing."""
    oclock_word: str | None = None
    """The word or phrase meaning 'o'clock' in this language (e.g. "o'clock" for English).
    Used by convert_oclock_to_numeric_time. None = step is skipped."""
    time_words: TimeWords | None = None
    """Maps spoken time values to digit strings (hours 1-12 and minute values 13-50).
    Used by time normalization steps (o'clock patterns and word-based time patterns).
    Compound minute forms like 'twenty-one' are NOT included here — define them
    in LanguageOperators.get_compound_minutes() instead.
    None = time word steps are skipped."""
    sentence_replacements: SentenceReplacements | None = None
    """Multi-word phrase replacements applied before word splitting.
    Applied longest-match first. Used by apply_sentence_level_replacements. None = step is skipped."""
    digit_words: DigitWords | None = None
    """Maps word forms of single digits (0-9) to their digit characters.
    Used by steps that recognize isolated digit words in sequences or
    adjacent to special tokens (e.g. 'dot' in IP addresses / versions).
    Example (English): {'zero': '0', 'oh': '0', 'o': '0', 'one': '1', ..., 'nine': '9'}
    None = steps requiring digit word recognition are skipped."""
    number_words: list[str] | None = None
    """All number-related words for this language (digits, teens, tens, multipliers).
    Used by steps that need to identify number words in context (e.g. punctuation normalization).
    Example (English): ["zero", "oh", "o", "one", ..., "hundred", "thousand", "million"]
    None = steps requiring number word recognition are skipped."""
    plus_word: str | None = None
    """The word for 'plus' in this language (e.g. "plus" for English).
    Used by protect_plus_word_before_digit_words. None = step is skipped."""
    ordinal_suffixes: list[str] | None = None
    """Ordinal number suffixes for this language (e.g. ["st", "nd", "rd", "th"] for English).
    Used by steps that need to detect ordinal numbers. None = ordinal detection is skipped."""
    digit_ordinal_suffixes: list[str] | None = None
    """Suffixes of a digit ordinal in this language (fr '1er', '2ème'; sv '1:a'; da '1.').
    Read by protect_digit_ordinals, which writes the ordinal in its canonical form
    (see ``canonical_ordinal_suffix``). A suffix with no letter ('.') only counts
    before another word, so a sentence-final number ('ich habe 3.') is not read as an
    ordinal. Kept apart from ``ordinal_suffixes``, which steps of earlier presets read.
    None = step is skipped (English writes both 'first' and '1st' as '1st')."""
    canonical_ordinal_suffix: str | None = None
    """The one suffix every ordinal of this language is written with, glued to its digits
    (fr 'e': '2e'; da '.': '2.'; sv ':a': '2:a'). Read by restore_ordinals.
    None = ordinals are left as the steps before wrote them."""
    canonical_ordinal_suffix_by_number: dict[str, str] | None = None
    """Numbers whose canonical suffix differs from ``canonical_ordinal_suffix``
    (fr {'1': 'er'}: '1er', but '21e'). Read by restore_ordinals."""
    canonical_ordinal_suffix_by_ending: dict[str, str] | None = None
    """Endings of the digits whose canonical suffix differs from
    ``canonical_ordinal_suffix``, the longest ending that matches winning
    (sv {'1': ':a', '2': ':a', '11': ':e', '12': ':e'}: '1:a', '22:a', '11:e', '3:e').
    Read by restore_ordinals after ``canonical_ordinal_suffix_by_number``."""
    spelled_ordinals: SpelledOrdinals | None = None
    """Spelled ordinals the language's number expansion leaves as words, mapped to their digits.
    Used by fold_spelled_ordinals so a spelled ordinal and its digit form normalize alike
    (both end as digits plus ``canonical_ordinal_suffix``).
    Words that also mean something else (sv 'andra' = other, fr 'seconde' = the time unit)
    are left out. None = step is skipped."""
    roman_numerals_uppercase_only: bool = False
    """When True, only treat Roman numerals as digits if they appear in ALL CAPS (e.g. VI, VIII).

    Avoids collisions with Nordic pronouns spelled ``vi``/``Vi``. Default False preserves
    legacy case-insensitive matching for other languages."""
    expand_all_caps_letter_by_letter: bool = True
    """When False, pure letter ALL-CAPS tokens (e.g. SMS) are not spaced into letters.

    Nordic STT hypotheses often keep acronyms as one word; default True preserves
    English-style letter-by-letter expansion for CAPS-only tokens."""
    reads_years_said_in_pairs: bool = False
    """When True, a year said as two numbers, a word of 10 to 20 then a compound
    word of 21 to 99, is read as one year (de "neunzehn vierundachtzig" -> "1984"),
    where the number expansion alone gives two numbers ("19 84"). A round second
    number stays apart ("zwanzig dreißig" -> "20 30"). Read only by
    expand_written_numbers_protecting_ordinals (gladia-4); earlier presets keep the
    expansion as it is."""
    clock_time_words_before: list[str] | None = None
    """Words written right before a clock time and nothing else, as typed (da
    ["klokken", "kl."], it ["alle"]). After one of them, an hour of 0-23 and two-digit
    minutes joined by a dot ("kl. 19.30") are a time, and so are an hour and minutes
    said as words ("klokken nitten tredive"). Read by convert_clock_times (gladia-4).
    None = only the forms that need no such word are read."""
    clock_time_prepositions: list[str] | None = None
    """Prepositions often written before a clock time, as typed (de ["um", "bis"],
    en ["at"]). They also come before amounts and years, so after one of them only
    spoken minutes with a fixed meaning ("um halb zehn") and a clock hour of 1-12
    with its minutes said as words ("at eight thirty") are read. Read by
    convert_clock_times (gladia-4)."""
    clock_full_hour_cues: list[str] | None = None
    """Words after which a bare hour is a whole hour, as typed (es ["a las", "a la"],
    da ["klokken"]): "a las ocho" -> "a las 8:00". Read by convert_clock_times
    (gladia-4)."""
    clock_time_words_after: list[str] | None = None
    """Words written right after a clock time, as typed (de ["Uhr"], nl ["uur"]):
    "12.30 Uhr" is a time, written "12:30" like "12:30". Read by convert_clock_times
    (gladia-4)."""
    clock_hour_words: list[str] | None = None
    """Words written after the hour, before its minutes or alone (fr ["h", "heures"],
    de ["Uhr"]): "14h30" -> "14:30", "à 8 heures" -> "à 8:00". Alone, only after a
    clock time word or a preposition ("pendant 8 heures" is a duration). Read by
    convert_clock_times (gladia-4)."""
    clock_range_starts: list[str] | None = None
    """Words that open a range of hours, as typed (fr ["de", "entre"], de ["von"]):
    "de 9h à 17h" -> "de 9:00 à 17:00". Read by convert_clock_times (gladia-4)."""
    clock_range_ends: list[str] | None = None
    """Words between the two hours of a range, as typed (fr ["à", "et"], de ["bis"]).
    Read by convert_clock_times (gladia-4)."""
    clock_hour_numbers: dict[str, int] | None = None
    """Words read as an hour in a clock time only (es {"una": 1}: "a la una"). Read
    by convert_clock_times (gladia-4)."""
    clock_named_hours: dict[str, int] | None = None
    """Names of an hour, read as that whole hour after a clock time word or a
    preposition only (fr {"midi": 12, "minuit": 0}: "à midi" -> "à 12:00", "le Midi"
    stays). Read by convert_clock_times (gladia-4)."""
    clock_full_hour_words: list[str] | None = None
    """Words that make the hour before them a full hour ("o clock" in English:
    "five o clock" -> "5:00"). Read by convert_clock_times (gladia-4)."""
    clock_minutes_after_hour: dict[str, int] | None = None
    """Spoken minutes said after the hour, mapped to the minutes they add (negative:
    take away): fr {"et quart": 15, "moins le quart": -15}, es {"y media": 30}. Read
    after a clock time word or a clock hour word only ("a las tres y media",
    "huit heures et quart"). Read by convert_clock_times (gladia-4)."""
    clock_minutes_before_hour: dict[str, int] | None = None
    """Spoken minutes said before the hour, mapped to the minutes they add to it
    (negative: take away): en {"half past": 30, "quarter to": -15}, de {"halb": -30}
    ("halb zehn" -> "9:30"). A one-word phrase is read after a clock time word only
    ("um halb zehn"). Read by convert_clock_times (gladia-4)."""
    am_word: str | None = None
    """Canonical AM time designator (e.g. "am" for English).
    Used by am/pm time formatting steps. None = am/pm steps are skipped."""
    pm_word: str | None = None
    """Canonical PM time designator (e.g. "pm" for English).
    Used by am/pm time formatting steps. None = am/pm steps are skipped."""
    character_replacements: CharacterReplacements | None = None
    """Maps single characters to their canonical form; an empty value deletes the character.
    Used by apply_character_replacements to unify script-level variants (letter forms,
    native digits, vowel marks) before any other step sees the text.
    None = step is skipped."""
