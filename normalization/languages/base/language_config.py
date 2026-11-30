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

DottedAbbreviations: TypeAlias = dict[str, str]
"""Maps an abbreviation written with its dot (or other mark) to its full word.
Matched case-sensitively, as a whole token followed by another word.
Example (Spanish): {'D.': 'don', 'Dña.': 'doña', 'Tel.': 'teléfono'}
"""

CharacterReplacements: TypeAlias = dict[str, str]
"""Maps single characters to their canonical replacement (possibly empty to delete).
Applied character by character, before any other text step.
Example (Arabic): {'أ': 'ا', 'ـ': '', '٣': '3'}
"""

CurrencyWords: TypeAlias = dict[str, tuple[str, str]]
"""Maps a currency code ('EUR', 'USD', or 'CENT' for the cent sign) to its word after
the number 1 and after any other number. Example (Finnish): {'EUR': ('euro', 'euroa')}
"""

DegreeWords: TypeAlias = dict[str, tuple[str, str]]
"""Maps a degree sign ('°', '°C', '°F') to its words after the number 1 and after
any other number. Example (English): {'°C': ('degree celsius', 'degrees celsius')}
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
    currency_symbol_to_singular_word: CurrencySymbols | None = None
    """The singular of each word of ``currency_symbol_to_word``, written after an amount
    of 1 by replace_currency_with_singular_after_one (gladia-4): '$1' -> '1 dollar'.
    None, or a symbol it does not list = the word of ``currency_symbol_to_word``."""
    filler_words: list[str] = field(default_factory=list)
    """Words to ignore during parsing."""
    hesitation_sounds: list[str] | None = None
    """The hesitations remove_hesitation_sounds deletes: sounds that are never a word of
    the language (en 'um', fr 'euh', de 'äh', da 'øh'), written as the speaker writes them,
    diacritics included. A word with a meaning ('yeah', 'bueno', 'halt', 'bare') is never
    one, even as a discourse marker. Each entry also matches its lengthened forms ('ehh',
    'ummm'), never a shorter one. Kept apart from ``filler_words``, which steps of earlier
    presets read. None = that step reads ``filler_words``."""
    hesitation_units: list[str] = field(default_factory=lambda: ["mm"])
    """Hesitations that are also a unit symbol ('mm', the millimetre). remove_hesitation_sounds
    keeps them after a number ('a 5 mm screw')."""
    oclock_word: str | None = None
    """The word or phrase meaning 'o'clock' in this language (e.g. "o'clock" for English).
    Used by convert_oclock_to_numeric_time. None = step is skipped."""
    oclock_spellings: list[str] | None = None
    """Other spellings of ``oclock_word`` (e.g. "oclock" for English), rewritten to it by
    spell_oclock_word_as_written (gladia-4) before convert_oclock_to_numeric_time reads
    it. None = step is skipped."""
    time_words: TimeWords | None = None
    """Maps spoken time values to digit strings (hours 1-12 and minute values 13-50).
    Used by time normalization steps (o'clock patterns and word-based time patterns).
    Compound minute forms like 'twenty-one' are NOT included here — define them
    in LanguageOperators.get_compound_minutes() instead.
    None = time word steps are skipped."""
    sentence_replacements: SentenceReplacements | None = None
    """Multi-word phrase replacements applied before word splitting.
    Applied longest-match first. Used by apply_sentence_level_replacements. None = step is skipped."""
    sentence_replacements_keeping_standard_words: SentenceReplacements | None = None
    """The phrase replacements of apply_sentence_level_replacements_keeping_standard_words:
    ``sentence_replacements`` without the entries that rewrite a standard word into
    another word (nl 'checks' -> 'cheques'). Kept apart from ``sentence_replacements``,
    which steps of earlier presets read. None = that step reads ``sentence_replacements``."""
    dotted_abbreviations: DottedAbbreviations | None = None
    """Abbreviations written with their dot, expanded while the dot is still there
    (es 'D. Juan' -> 'don Juan', 'Tel. 912' -> 'teléfono 912'), so the same letters
    without a dot ('me da igual', 'vitamina D') stay as they are.
    Used by expand_dotted_abbreviations. None = step is skipped."""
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
    dotted_ordinal_words_after: list[str] | None = None
    """Words that make a number followed by a dot an ordinal when they come right after
    it, whatever their case: the months and the nouns an ordinal is often written
    before (de 'Mai', 'Platz'; da 'Verdenskrig'). Read by
    protect_digit_ordinals_reading_sentence_ends (gladia-5). None = only its other cues
    are read."""
    dotted_ordinal_words_before: list[str] | None = None
    """Words that make a number followed by a dot an ordinal when they come right before
    it: the articles and contracted prepositions an ordinal follows (de 'der', 'am',
    'zum'), so 'die 2. Frau' is an ordinal though 'Frau' starts with a capital. Read by
    protect_digit_ordinals_reading_sentence_ends (gladia-5). None = only its other cues
    are read."""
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
    numeral_nouns: list[str] | None = None
    """Words after which a Roman numeral is read, one letter long too, in small letters
    and with their plurals (en 'chapter', 'chapters', 'world war'; fr 'chapitre',
    'tome'). Matched whatever their case. Read by
    convert_uppercase_roman_numerals_to_digits (gladia-4).
    None = a one-letter numeral is read only after a regnal name or with a suffix."""
    regnal_names: list[str] | None = None
    """First names of monarchs and popes, after which a Roman numeral is read, one
    letter long too (en 'Henry', 'John Paul'; fr 'Henri', 'Jean-Paul'). Matched
    whatever their case. Read by convert_uppercase_roman_numerals_to_digits (gladia-4).
    None = a one-letter numeral is read only after a numeral noun or with a suffix."""
    roman_shaped_words: list[str] | None = None
    """Words of the language written with Roman numeral letters only, in small letters
    (es 'vi', 'mi'; it 'vi', 'di'). In capitals they stay words ('VI A TU HERMANO')
    unless a numeral noun or a regnal name comes before them ('Fernando VI'). Read by
    convert_uppercase_roman_numerals_to_digits (gladia-4).
    None = a two-letter numeral next to a word in capitals stays a word."""
    regnal_ordinal_max: int | None = None
    """The highest number said as an ordinal after a regnal name (en 'Henry the
    Fifth': all of them; es 'Felipe sexto' but 'Alfonso trece': 10; fr 'François
    premier' but 'Louis quatorze': 1). A Roman numeral after a name of
    ``regnal_names`` up to this number is written as an ordinal ('Henry V' -> '5th',
    es 'Felipe VI' -> '6º'), so that it meets the spoken form. Read by
    convert_uppercase_roman_numerals_to_digits and read_regnal_ordinals (gladia-4).
    None = a regnal numeral is written as a cardinal."""
    regnal_articles: list[str] | None = None
    """Articles said between a regnal name and its ordinal (en 'the', de 'der', sv
    'den'), dropped there so that 'Henry the Fifth' meets 'Henry V'. Read by
    read_regnal_ordinals (gladia-4). None = nothing is dropped."""
    regnal_spelled_ordinals: SpelledOrdinals | None = None
    """Spelled ordinals read after a regnal name only, as they mean something else
    elsewhere (es 'segundo' = second, the time unit; sv 'andre' = other; fi ordinals,
    which the number expansion leaves as words). Read by read_regnal_ordinals
    (gladia-4). None = only the ordinals the expansion reads are found."""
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
    clock_minutes_joiners: list[str] | None = None
    """Words said between the hour and its minutes after a clock time word or a
    preposition, as typed (ro ["și"]): "la opt și treizeci" -> "la 8:30", like "la opt
    treizeci". Minutes of 1-9 only after a clock time word ("la ora opt și trei").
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
    clock_time_prepositions_added: list[str] | None = None
    """More prepositions read like ``clock_time_prepositions`` (nl 'rond'). Read by
    convert_clock_times_with_added_cues (gladia-5) only. None = none."""
    clock_full_hour_cues_added: list[str] | None = None
    """More cues read like ``clock_full_hour_cues`` (es 'hacia las', it 'verso le', pt
    'por volta das'). Read by convert_clock_times_with_added_cues (gladia-5) only.
    None = none."""
    clock_dotted_time_prepositions: list[str] | None = None
    """Prepositions after which a dotted 'H.MM' is a clock time unless an amount or a
    measure follows (nl 'om', de 'um'). Read by convert_clock_times_with_added_cues
    (gladia-5). None = a dotted time needs a word that only marks a clock time."""
    measure_words: list[str] | None = None
    """Units written after a number ('meter', 'kilo'): a dotted number before one is a
    measure, not a clock time. Read by convert_clock_times_with_added_cues (gladia-5).
    None = only the unit symbols."""
    clock_dotted_time_suffixes: list[str] | None = None
    """Temporal suffixes written right after a dotted 'H.MM' with a hyphen or space
    (hu ['kor']: '8.15-kor' -> '8:15 kor'), keeping the suffix. Read by
    convert_clock_times_with_added_cues (gladia-5) only. None = none."""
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
    degree_words: DegreeWords | None = None
    """The words of '°', '°C' and '°F' after a number, singular after 1 and plural
    after any other number (fr {'°': ('degré', 'degrés')}), so '20 °C', '20°C' and
    '20 degrés Celsius' give the same text. Read by convert_degree_signs_to_words
    (gladia-4); earlier presets read ``symbols_to_words``.
    None = the words of ``symbols_to_words`` are used for every number."""
    spoken_symbols: dict[str, str] | None = None
    """Words for the symbols that gladia-4 reads aloud instead of deleting them:
    '-' (the minus sign before a number), '×', '÷', '±', '≥', '≤', '~' (about, before
    a number), '&' (en 'and': 'R&D' -> 'R and D') and '#' after a letter
    (en 'sharp': 'C#'). '+', '>' and '<' are read from ``symbols_to_words``.
    Read by convert_math_signs_to_words and convert_signs_in_names_to_words
    (gladia-4). None = both steps are skipped."""
    lowercase_letters: CharacterReplacements | None = None
    """Capital letters whose lowercase in this language is not the one of
    ``str.casefold()`` (tr {'I': 'ı', 'İ': 'i'}). Read by
    casefold_text_with_language_letters (gladia-4) before it lowers the rest.
    None = ``str.casefold()`` alone."""
    kept_letters: str | None = None
    """The lowercase letters with a mark that this language reads as letters of their
    own, kept whole by remove_diacritics_keeping_letters (gladia-4): da 'æøå',
    de 'äöü', tr 'çğıöşü'. Every other mark is folded as an accent ('é' -> 'e').
    None = every accent of a Latin, Greek or Cyrillic letter is folded."""
    letter_variants: CharacterReplacements | None = None
    """Lowercase letters written two ways, mapped to the one form
    remove_diacritics_keeping_letters keeps (ro {'ş': 'ș', 'ţ': 'ț'}: the cedilla
    forms to the comma forms). None = no mapping."""
    joined_hyphen_prefixes: list[str] | None = None
    """Prefixes written both with a hyphen and closed (en 'e', 'co', 'non': 'e-mail'
    and 'email'), joined to the next word across a hyphen by
    join_hyphenated_compounds (gladia-4). None = no prefix is joined."""
    joined_hyphen_compounds: list[str] | None = None
    """Compounds written both with a hyphen and closed (fr 'week-end', en 'good-bye'),
    written with their hyphen; join_hyphenated_compounds (gladia-4) writes them closed.
    None = no compound is joined."""
    joined_gender_suffixes: list[str] | None = None
    """Suffixes of a gender-inclusive form, joined to the word across '*', ':' or '_'
    (de 'innen', 'in': 'Kund*innen' -> 'Kundinnen') by join_hyphenated_compounds
    (gladia-4). None = those signs are left to remove_symbols."""
    inserted_word_spellings: dict[str, str] | None = None
    """Words that the steps after remove_diacritics_keeping_letters insert from a config
    value written folded (ro decimal word 'virgula'), mapped to their spelling with the
    language's kept letters ('virgulă'), so a typed '3,5' meets a spoken 'trei virgulă
    cinci'. Applied by spell_inserted_words_with_kept_letters (gladia-4). None = none."""
    elision_prefixes: list[str] | None = None
    """Elided words written with an apostrophe before the next word (fr 'l', 'qu',
    'jusqu'; it 'dell', 'quest'): an apostrophe after one of them, at the start of a
    word, is a space ('l'ordinateur' -> 'l ordinateur'), where join_words_at_apostrophes
    (gladia-4) removes any other apostrophe between two letters. None = no elision."""
    spelled_symbols_to_words: dict[str, str] | None = None
    """gladia-4's words for the symbols whose ``symbols_to_words`` value is stored
    folded (no '>': 'større enn', stored 'storre enn'), which earlier presets read
    as stored: the gladia-4 steps that read a symbol's word take these first, so a
    typed '>' meets the spoken word with its letters. None = ``symbols_to_words``."""
    currency_words: CurrencyWords | None = None
    """The words of each currency after an amount: the singular after 1, and the form
    said after any other number (fi {'EUR': ('euro', 'euroa')}; de {'EUR': ('euro',
    'euro')}). A language whose word changes with more than that (ar, pl, ro) gives the
    one form a reader expects most after a number other than 1, and lists the others in
    ``currency_word_variants``. Read by gladia-4's convert_currency_symbols_to_words, which
    writes a symbol or code next to an amount as the word ('£5' -> '5 pund'), and
    agree_currency_words_with_amounts, which writes every form of the word after an
    amount as the one of this table ('fem dollars' -> '5 dollar').
    None = a symbol or code is written as its code in lowercase ('500 ₽' -> '500 rub')."""
    currency_word_variants: dict[str, str] | None = None
    """Other spellings of the words of ``currency_words``, mapped to their currency code
    (nl {'euros': 'EUR'}; ar {'دولارات': 'USD'}). Matched folded, after an amount only.
    None = only the words of ``currency_words``."""
    currency_symbols: dict[str, str] | None = None
    """The language's own currency symbols and abbreviations, mapped to their code, read
    like the shared ones (da {'kr.': 'DKK', 'kr': 'DKK'}; pl {'zł': 'PLN'}).
    None = the shared symbols only."""
    currency_amount_linkers: list[str] | None = None
    """Words that may stand between an amount and its currency word and are left out
    (fr 'd', 'de': '1000000 d euros' -> '1000000 euros'; it 'di'). None = none."""
    currency_subunit_words: list[str] | None = None
    """Words of a currency's hundredth (fr 'centime', 'centimes'): '5 euros et 50
    centimes' is the amount '5 euros 50'. None = no subunit is read."""
    currency_and_words: list[str] | None = None
    """Words that join an amount to its subunits (en 'and': '5 dollars and 50 cents' ->
    '5 dollars 50'). None = only '5 dollars 50 cents' is read."""
    currency_cents_joiners: list[str] | None = None
    """Words that join an amount to its subunits said without their word (es 'con':
    '5 euros con 50' -> '5 euros 50'). None = none."""
    currency_word_homographs: list[str] | None = None
    """Forms of ``currency_words`` that are also ordinary words (en 'real', 'won'; fr
    'livre', 'franc'): written for a symbol or code, but left as they are when spelled
    ('the 3 real problems', 'un livre'). None = every form is read as money."""
    standard_words_matching_folded_keys: frozenset[str] | None = None
    """Standard words that a key of the word table spells once folded (sv 'sant', the
    folded 'sånt'; 'nat', the folded 'nät'). Folded, the text cannot tell them apart,
    so apply_folded_word_replacements_keeping_standard_words leaves those keys out.
    None = no key is left out."""
    fraction_denominator_words: dict[str, int] | None = None
    """Words that say the denominator of a fraction after its numerator, with that
    denominator (en 'quarters' -> 4, 'thirds' -> 3; de 'Viertel' -> 4). Only words that
    mean a fraction after a number. Read by read_spoken_fractions (gladia-5).
    None = step is skipped."""
    fraction_whole_joiners: list[str] | None = None
    """Words between a whole number and its fraction (en 'and': '29 and 3/4' -> '29 3/4').
    Read by read_spoken_fractions (gladia-5). None = none."""
    unit_abbreviation_variants: dict[str, str] | None = None
    """Spellings of one unit abbreviation -> the one the language reads (da 'km/h' ->
    'km/t', which the word table reads as 'kilometer i timen'; no 'km/t' -> 'km/h').
    Read by fold_unit_abbreviation_variants (gladia-5). None = step is skipped."""
