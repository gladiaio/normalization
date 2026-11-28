# Step Reference

Auto-generated — do not edit by hand. Run `scripts/generate_step_docs.py` to update.

## Text Steps

### `apply_character_replacements`

**Base class:** `TextStep`

Replace or delete single characters using ``character_replacements`` from the language config.

Runs first in the pipeline so that script-level variants (letter forms, native
digits, vowel marks) are unified before protection, numeric, and symbol steps.
Skipped when the language does not define ``character_replacements``.

### `apply_sentence_level_replacements`

**Base class:** `TextStep`

Apply multi-word phrase replacements (e.g. 'good bye' -> 'goodbye').

Reads operators.config.sentence_replacements. Applies longest match first so that more specific phrases take priority over shorter overlapping ones.
No effect when the dict is empty.

### `casefold_text`

**Base class:** `TextStep`

Lowercase all text using str.casefold().

### `convert_clock_times`

**Base class:** `TextStep`

Write a clock time as the hour, the time colon and two-digit minutes.

One rule for every language, read from its clock time data
(``clock_time_words_before``, ``clock_time_prepositions``, ``clock_full_hour_cues``,
``clock_range_starts``, ``clock_range_ends``,
``clock_time_words_after``, ``clock_hour_words``, ``clock_hour_numbers``,
``clock_named_hours``,
``clock_full_hour_words``, ``clock_minutes_after_hour``,
``clock_minutes_before_hour``):

- an hour of 0-23 and two-digit minutes joined by a dot, next to a word that
  marks a clock time ("12.30 Uhr", "kl. 19.30", "alle 15.45"), as "9:30" is; a
  preposition that also comes before amounts ("um 2.50 Meter") is not enough;
- an hour and minutes around a clock hour word ("14h30", "14 heures 30",
  "zwölf Uhr dreißig" -> "12:30"), digits or words;
- an hour before a full hour word ("five o clock" -> "5:00");
- spoken minutes with a fixed meaning: after the hour, next to a clock time word
  or a clock hour word ("a las tres y media" -> "3:30", "huit heures et quart"
  -> "8:15"); before the hour ("half past three" -> "3:30", "um halb zehn" ->
  "9:30"), a one-word phrase only after a clock time word;
- an hour and minutes said as words after a clock time word ("klokken nitten
  tredive" -> "19:30"), or a clock hour of 1-12 and its minutes after a
  preposition ("at eight thirty" -> "8:30"; "ab zwanzig fünfundzwanzig" is a
  year), unless the words read together are another number (fr "quatre vingt");
- a whole hour after a clock time word or a preposition: with an hour word
  ("à 8 heures", "um acht Uhr", "at eight o'clock" -> "8:00"), with ".00"
  ("um 8.00"), alone after a full-hour cue ("a las ocho", "klokken otte"), or
  named ("à midi" -> "12:00", "by midnight" -> "0:00").

- both ends of a range of hours, between ``clock_range_starts`` and
  ``clock_range_ends`` ("de 9h à 17h" -> "de 9:00 à 17:00", "from 9 to 5").

A word written after a time goes ("12:30 Uhr" -> "12:30"), so every written
form of one time meets.

Not read: a time followed by an amount's unit (a currency or "%": "um 3.50
Euro"), an hour or minutes out of range, an hour word without a clock time word
or a preposition ("pendant 8 heures", which may be a duration), a named hour
elsewhere ("le Midi"). Hours and minutes said as words are read with the
language's number expansion. The colon is the time-colon placeholder, which
restore_time_colon writes back. Runs before every number step.

### `convert_comparison_operators_to_words`

**Base class:** `TextStep`

Convert >, <, = to language-specific words in numeric contexts using language config from operators.

### `convert_decimal_periods_to_decimal_word`

**Base class:** `TextStep`

Convert remaining decimal periods to the language decimal word, defined in language config from operators.

'10.5' -> '10 point 5' (English).
Avoids patterns already converted to 'dot' (IPs, versions).

### `convert_degree_symbols_to_words`

**Base class:** `TextStep`

Convert °C and °F to language-specific words using language config from operators.

### `convert_digit_word_sequences_to_digits`

**Base class:** `TextStep`

Convert sequences of 3+ digit words to actual digits.

'two one three four' -> '2134', 'seven zero' stays (only 2 words).
Delegates the word-to-digit mapping to operators.config.digit_words.

### `convert_digit_word_sequences_to_digits_keeping_compound_units`

**Base class:** `TextStep`

Convert sequences of 3+ digit words to digits, reading the unit of a compound
with its compound.

Same as convert_digit_word_sequences_to_digits, except when the first digit
word ends a compound number with the one or two words before it ("fifty three",
fr "cinquante trois", es "cincuenta y tres", ro "douăzeci și trei"): the
compound is written as its number, followed by the digits of the rest of the
run, "fifty three zero zero" -> "5300", where convert_digit_word_sequences_to_digits
gives "fifty 300" (then "50300"). The language's own number expansion tells
whether the words make one number.

### `convert_dots_to_words_in_technical_contexts`

**Base class:** `TextStep`

Convert dots in domains, IPs, versions, file extensions to the language dot word, defined in language config in operator.

### `convert_dots_to_words_in_technical_contexts_keeping_dates_and_sentences`

**Base class:** `TextStep`

Write the dot word only in a technical name, not in a date, a phone number or a sentence.

Before convert_dots_to_words_in_technical_contexts reads what is left, one rule
for every language:

- a dotted abbreviation loses its dots, in lower case as in upper case
  ("a.k.a." -> "a k a", "t.ex." -> "t ex", "G.m.b.H." -> "G m b H");
- two words joined by a dot are a sentence written without its space when the
  second one starts with a capital ("home.Then", "M.Dupont") or is neither a
  domain ending nor a file extension ("casa.luego"): the dot becomes a space.
  A two-letter ending is a country domain ("example.de");
- three digit groups that form a valid date, D.M.YYYY or DD.MM.YY, are kept
  apart like a date written with slashes ("24.12.2023" -> "24 12 2023");
- five groups or more of two digits are a phone number, joined like the
  spaced form ("06.12.34.56.78" -> "0612345678").

Domains, file names, IP addresses and versions keep the dot word
("example.com", "report.pdf", "192.168.1.1", "1.2.3").

### `convert_oclock_to_numeric_time`

**Base class:** `TextStep`

Convert 'ten o'clock' -> '10:00'.

Reads operators.config.oclock_word and operators.config.time_words.
Only processes time_words entries with numeric values 1-12. Values above 12 (minute expressions like "twenty", "thirty") are skipped because o'clock only applies to full hours.
No operation when either field is None.

### `convert_roman_numerals_to_digits`

**Base class:** `TextStep`

Convert simple Roman numerals (II-IX) to Arabic digits in full text.

Runs before expand_alphanumeric_codes to prevent 'VIII' -> 'V I I I'.
Only converts ii-ix to avoid false positives with single letters like 'I'.
Skips 'v' when adjacent to digits (version-like contexts: v2, v 12).

When ``operators.config.roman_numerals_uppercase_only`` is True, multi-letter
numerals match only in ALL CAPS (so Swedish/Norwegian ``vi`` / ``Vi`` are not
read as 6). Standalone ``V`` still matches as 5 for titles like ``Louis V``.

### `convert_word_based_time_patterns`

**Base class:** `TextStep`

Convert word-based time patterns (two p.m -> 2 pm, two thirty p.m -> 2:30 pm).

Reads operators.config.time_words, operators.config.am_word,
operators.config.pm_word, operators.config.oclock_word, and
operators.get_compound_minutes().
No-op when required config is None.

Regex patterns are compiled once per operators config instance and cached
on the step to avoid recompilation on every call.

### `expand_alphanumeric_codes`

**Base class:** `TextStep`

Space out uppercase words and alphanumeric codes.

'ABC123' -> 'A B C 1 2 3'. When ``operators.config.expand_all_caps_letter_by_letter``
is False, pure letter ALL-CAPS tokens (e.g. SMS) are left intact for Nordic-style
acronym handling. Skips pure numbers, ordinals (1st, 2nd), and protection markers.
Must run before casefold_text.

### `expand_alphanumeric_codes_keeping_digit_runs`

**Base class:** `TextStep`

Space out uppercase words and alphanumeric codes, keeping each run of digits whole.

'ABC123' -> 'A B C 123', '80kg' -> '80 K G'. Same as expand_alphanumeric_codes
otherwise. That step writes '8 0 K G' and leaves the digits to be joined by
remove_spaces_between_adjacent_digits; remove_spaces_within_digit_sequences
keeps two groups of digits apart, so the run is kept whole here.

### `expand_contractions`

**Base class:** `TextStep`

Expand contractions (it's -> it is, can't -> cannot).

Delegates to operators.expand_contractions().

### `expand_written_numbers_to_digits`

**Base class:** `TextStep`

Convert written numbers to digits (fifty -> 50, twenty three -> 23). Delegates to operators.expand_written_numbers().

### `expand_written_numbers_to_digits_protecting_ordinals`

**Base class:** `TextStep`

Convert written numbers to digits, holding the ordinals it reads as placeholders.

Same as expand_written_numbers_to_digits, except that an ordinal the expansion
reads (da 'første', 'enogtyvende') becomes an ordinal placeholder, which
restore_ordinals writes with the language's canonical suffix ('1.', '21.').
Delegates to operators.expand_written_numbers_protecting_ordinals().

### `expand_written_numbers_to_digits_protecting_ordinals_keeping_emails`

**Base class:** `TextStep`

Convert written numbers to digits, leaving e-mail addresses as they are.

Same as expand_written_numbers_to_digits_protecting_ordinals, run on the text
between the addresses that protect_email_symbols_keeping_sentence_end holds as
one token: an expansion that splits letters from digits ("john123" ->
"john 123") would cut the address apart.

### `expand_www_abbreviation`

**Base class:** `TextStep`

Expand 'www' to 'W W W'.

### `fix_ampm_letter_spacing`

**Base class:** `TextStep`

Collapse 'a m' / 'p m' into 'am' / 'pm' after time digits.

Reads operators.config.am_word and operators.config.pm_word.
No-op when either is None.

### `fix_dot_adjacent_number_words`

**Base class:** `TextStep`

Convert number words back to digits when adjacent to 'dot' (IPs/versions).

'zero dot one dot two' -> '0 dot 1 dot 2'.
Single-character entries (e.g. 'o') are excluded to avoid false positives
in non-numeric contexts.

### `fix_one_word_in_numeric_contexts`

**Base class:** `TextStep`

Convert the word for 'one' to its digit when adjacent to other digits.

Example (English): '10 one one' -> '10 1 1', 'one 5' -> '1 5'

### `fix_one_word_in_numeric_contexts_across_number_separators`

**Base class:** `TextStep`

Convert the word for 'one' to its digit when adjacent to other digits,
seeing through the list marker glued to a number.

protect_number_separators_keeping_numbers_apart writes "2:1" as "2 ¶1"; a number
expansion that spells a lone 1 (en "one") makes it "2 ¶one", which
fix_one_word_in_numeric_contexts does not see as next to a digit. This step
runs the language's fix with the glued markers taken out, then puts them back
on the same words ("2 ¶1"). A marker with a space on both sides (a comma or a
sentence end, "2023, uma pessoa") stays a boundary. When the fix changes the
number of words, the markers cannot be put back and the text is fixed as is.
A clock time ("às 3:00 uma pessoa") is not a number next to the word: it is
held while the fix runs.

### `fix_version_number_v_prefix`

**Base class:** `TextStep`

Collapse space between 'v' and digit (v 2 -> v2). 'v' must be followed by a digit.

### `fold_spelled_ordinals`

**Base class:** `TextStep`

Hold spelled ordinals as ordinal placeholders (fr 'premier' -> the ordinal 1).

Reads ``operators.config.spelled_ordinals``: whole words, matched case-insensitively,
longest first, so a glued compound ('tjugoförsta') is read whole. Runs after
expand_written_numbers_to_digits, so a compound the expansion reads
('vingt-deuxième' -> '22ème') is not split into a cardinal and an ordinal.
restore_ordinals writes the placeholder as digits plus the language's canonical
suffix ('1er'), the same form a digit ordinal ('1re') gets.

### `format_time_patterns_with_ampm`

**Base class:** `TextStep`

Format '5 45 p m' -> '5:45 pm' and '545 pm' -> '5:45 pm'.

Reads operators.config.am_word and operators.config.pm_word.
No-op when either is None.

### `format_time_patterns_with_ampm_reading_clock_hours`

**Base class:** `TextStep`

Format '5 45 p m' -> '5:45 pm' and '545 pm' -> '5:45 pm', for a valid clock time only.

Same as format_time_patterns_with_ampm, except that the hour must be 1 to 12
and the minutes 00 to 59: a year or a count before the word "am" ("in 2020 am
I right", "the 1950 AM radio") stays a number, where format_time_patterns_with_ampm
writes "20:20 am". Reads operators.config.am_word and operators.config.pm_word.
No-op when either is None.

### `normalize_numeric_time_formats`

**Base class:** `TextStep`

Normalize numeric time formats (05:45pm -> 5:45 pm, 5.45 p.m. -> 5:45 pm).

Delegates to operators.normalize_numeric_time_formats().

### `normalize_punctuation_between_number_words`

**Base class:** `TextStep`

Normalize punctuation between spelled number words.

- Hyphens between any number_words: 'ninety-nine' -> 'ninety nine',
  'two-one-three' -> 'two one three'.
- Commas after scale words: 'thousand, two' -> 'thousand two' (British
  long form).
- Commas / dots / ellipsis / Arabic comma only between digit_words (0-9):
  'seven, zero' -> 'seven zero'. Tens like 'sixty, seventy' keep their
  comma so expand + list-comma protect yield '60 70', not '6070'.

Falls back to number_words for the digit comma/dot class when digit_words
is unset. No-op when number_words is empty.

### `normalize_punctuation_between_number_words_keeping_lists`

**Base class:** `TextStep`

Normalize punctuation between spelled number words, keeping a list apart.

Same as normalize_punctuation_between_number_words, except that a comma
between digit words stays, spaced off the words so the number
expansion reads each of them ("uno, dos" -> "uno , dos"): "one, two, three" is a list, as
"1, 2, 3" is, and gives "1 2 3" (normalize_punctuation_between_number_words
removes it, and the digit words are read as the one number "123"). A dot or an
ellipsis is still removed, as speech recognition writes one between dictated
digits ("un. Deux. Trois."), and so is the Arabic comma, for the same reason
(the typed "٠، ٥، ١" is read as one number too).

### `protect_decimal_separator`

**Base class:** `ProtectStep`

Protect the decimal separator from being removed by RemoveSymbolsStep.

### `protect_decimal_separator_in_either_convention`

**Base class:** `ProtectStep`

Protect the decimal separator, and the other separator before one or two digits.

Same as protect_decimal_separator, which protects the language's own decimal
separator between any two digit groups. The other separator ("." when the
language writes ",", and the reverse) is protected too when one or two digits
follow it and the number goes no further ("3.5 Prozent" in German): such a
group cannot be a thousands group, and it would otherwise be read as two
numbers. Numbers with more groups ("1.2.3", "192.168.1.1") and a number glued
to a letter ("v1.5") are left alone, and so is one followed by a dot, a day
and a month ("am 3.5." in German). A clock time ("12.30 Uhr") is held
before this step runs. This is the rule of the open fix for #53 (PR #62),
which changes protect_decimal_separator itself; gladia-4 takes it under this
name so that gladia-3 does not change.

### `protect_digit_ordinals`

**Base class:** `TextStep`

Hold digit ordinals as ordinal placeholders (fr '2ème' -> the ordinal 2).

Uses TextStep directly: the placeholder carries the ordinal's number, spelled in
letters, so it is built per match. Reads ``operators.config.digit_ordinal_suffixes``.
The token must be digits then a suffix, alone: a digit or letter before it ('AF1er')
or a letter after it ('1e5') leaves it a code. A suffix with no letter ('.') only
counts before another word: '3. maj' is an ordinal, a sentence-final '3.' is not.
Runs before expand_alphanumeric_codes, which would space the suffix out letter by
letter, and before remove_diacritics, which turns 'º' into 'o'. restore_ordinals
writes the placeholder back with the language's canonical suffix.

### `protect_email_symbols`

**Base class:** `TextStep`

Replace @ and . inside email addresses with placeholders.

A single email match requires protecting two different symbols (@ → EMAIL_AT, . → EMAIL_DOT) in one pass. ProtectStep handles exactly one placeholder per substitution.

### `protect_email_symbols_keeping_sentence_end`

**Base class:** `TextStep`

Hold an e-mail address as one token, its @ and dots as placeholders.

Same placeholders as protect_email_symbols, with two differences:

- the address cannot end with a dot, so the full stop of the sentence after
  it stays punctuation ("john@example.com. Thanks" -> "... dot com thanks",
  where protect_email_symbols writes "... dot com dot thanks");
- the address is lower-cased and its placeholders are glued to its parts, so
  it is one token, which expand_alphanumeric_codes leaves whole
  ("JOHN.DOE@EXAMPLE.COM" and "john123@example.com" are not spelled out).

Uses TextStep directly: one match holds two different placeholders.

### `protect_hyphenated_letter_spelling`

**Base class:** `TextStep`

Mark single-letter-hyphen sequences to prevent false conversions.

Uses TextStep directly: the replacement is a per-match function that splits on '-' and suffixes each individual letter. Example: "b-o-b" → "bxltrx oxltrx bxltrx".

### `protect_number_separator_commas`

**Base class:** `TextStep`

Protect commas/dots between digits before remove_symbols.

- Multi-digit list commas ("60, 70") -> ¶ (restored as space after digit
  collapsing, so the groups stay separate).
- Single-digit / mixed lists ("1, 2, 3") and spaced dots -> ¤ (stripped so
  the groups join).

### `protect_number_separators_keeping_numbers_apart`

**Base class:** `TextStep`

Keep two numbers apart when a separator stands between them.

A comma or a sentence end followed by a space ("July 4, 1976", "1984. 19"),
a hyphen or dash ("2-3 days", "2024-05-02"), a slash ("3/4", "05/02/2024"),
a colon ("2:1"; a time such as "10:30" is protected before) and an apostrophe
("5'10") are replaced by the list marker, which the digit collapse never
crosses and which is restored as a space at the end. Between the groups of a
hyphen, slash, colon or apostrophe chain the marker is glued to the next group
("2 ¶1"), which tells fix_one_word_in_numeric_contexts_across_number_separators
that the two sides were digits.

A number written with hyphens that is a phone number or a code (three groups
or more that are not a date, or two groups after an area code in parentheses,
"(619) 981-0181"), and a
number written with an apostrophe between thousands (1'000), are joined here:
their separator is removed.

Uses TextStep directly: one pass handles several separators, and what a hyphen
becomes depends on the whole chain of groups.

### `protect_phone_plus_symbol`

**Base class:** `TextStep`

Replace "+" when it appears right before a digit (like in phone numbers) with a special placeholder.

The regex pattern "\+(?=\d)" means:
- Match a literal "+" character
- But only if it is immediately followed by a number (0-9)
- The digit is NOT included in the match (it stays untouched)

For example:
"+123456" → the "+" is replaced, but "123456" stays the same.

Note: The pattern uses a lookahead (?=\d), which checks what comes next
without capturing it as part of the match.

### `protect_plus_word_before_digit_words`

**Base class:** `TextStep`

Convert the plus word to XPLUSX before digit words (phone number context).

Reads operators.config.plus_word and operators.config.digit_words.
No-op when plus_word is None or digit_words is empty/None.

### `protect_space_separated_letter_spelling`

**Base class:** `TextStep`

Mark sequences of 3+ single letters to prevent false conversions.

Uses TextStep directly: same reason as ProtectHyphenatedLetterSpellingStep —
the replacement is a per-match function that suffixes each individual letter.

### `protect_time_colon`

**Base class:** `ProtectStep`

Protect the colon used in time expressions like HH:MM.
Matches times written with one or two digits for the hour and exactly two digits for the minutes (e.g., "9:30", "12:05").
The colon between them is temporarily replaced with a placeholder so it is not modified or removed by later text-processing steps.

Example:
"9:30" → "9§30"  (colon replaced with placeholder)

### `protect_unit_decimal`

**Base class:** `ProtectStep`

Replace . in decimal unit expressions with ‡ placeholder (e.g. 9.8 m/s → 9‡8 m/s).

### `protect_unit_slash`

**Base class:** `ProtectStep`

Replace / in unit expressions with † placeholder (e.g. km/h → km†h).

### `remove_acronym_periods`

**Base class:** `TextStep`

Remove periods from acronyms (U.S.A. -> USA, U.S. -> US).

### `remove_diacritics`

**Base class:** `TextStep`

Normalize text by removing diacritics and converting special accented letters to their ASCII equivalents. (é -> e, ê -> e, etc.)

### `remove_filler_words`

**Base class:** `TextStep`

Remove filler words defined in the language config (um, uh, euh, etc.).

### `remove_hash_before_numbers`

**Base class:** `TextStep`

Remove # symbol before numbers (#1 -> 1).

### `remove_leading_zero_from_clock_times`

**Base class:** `TextStep`

Write the hour of a clock time without its leading zero ("09:30" -> "9:30").

A time is written the same whether it was typed with two hour digits or said
("nine thirty" -> "9:30"). Runs after restore_time_colon.

### `remove_letter_spelling_markers`

**Base class:** `TextStep`

Strip xltrx suffix markers from letters.

Uses TextStep directly: the suffix is a token-embedded string (not a
standalone token), so removal requires a regex word-boundary match.
Example: "bxltrx oxltrx bxltrx" → "b o b"

### `remove_non_numeric_trailing_dots`

**Base class:** `TextStep`

Remove dots that are not between digits (.X -> ' X', trailing .).

### `remove_number_separator_markers`

**Base class:** `TextStep`

Strip ¤ markers from the text.

Uses TextStep directly: the marker is deleted entirely (not restored to a
character or word). RestoreStep replaces with a non-empty string; here the
surrounding whitespace must also be collapsed to nothing.

### `remove_spaces_between_adjacent_digits`

**Base class:** `TextStep`

Collapse spaces between adjacent digits (1 2 3 -> 123).

Preserves spaces around 'point' (decimal word) and before ordinals.
Handles ¤ markers by processing segments separately.

### `remove_spaces_within_digit_sequences`

**Base class:** `TextStep`

Join digit groups separated by spaces only when they make one number.

Unlike remove_spaces_between_adjacent_digits, two numbers that stand next to
each other stay apart ("in 2020 50 people", "2 3 days" from "two three days").
A run of groups is joined when it is:

- three groups or more: a number dictated digit by digit or in pairs
  ("1 2 3" -> "123", "06 12 34 56 78" -> "0612345678");
- two groups the first of which starts with a zero or a phone plus: digits of
  a code, as a number never starts with a zero ("0 6" -> "06",
  "+33 612345678");
- a number written with a space between thousands, in a language whose
  thousands separator is a space ("10 000" -> "10000" in French).

Never crosses the list marker (written by
protect_number_separators_keeping_numbers_apart for a comma, a sentence end,
a hyphen, a slash, a colon or an apostrophe between two numbers) or the joining
separator marker.

### `remove_standalone_currency_symbols`

**Base class:** `TextStep`

Remove currency symbols that are not adjacent to numbers.

Single-character symbols use the classic between/start/end patterns (not
between two digits). Multi-character keys (e.g. ``kr``) are matched only as
whole tokens (``\b...\b``) and are skipped when a digit is nearby with
only whitespace in between, so ordinary words are not corrupted.

### `remove_symbols`

**Base class:** `TextStep`

Replace markers, symbols, and punctuation with spaces.

Preserves letters, digits, and all placeholder characters. When
``symbols_to_words`` defines a word for ``%``, expands ``%`` only when it
follows a decimal or integer literal (e.g. ``8,75%``), so other ``%`` uses
stay unchanged.

### `remove_thousand_separators`

**Base class:** `TextStep`

Remove thousand separators based on the language config.

English uses comma (1,234 -> 1234), European languages use period (1.234 -> 1234).

### `remove_thousand_separators_in_either_convention`

**Base class:** `TextStep`

Remove thousands separators written with a comma or a dot, in any language.

Each number written with dots or commas between digit groups is read whole,
by one rule for every language:

- both a dot and a comma: the last one is the decimal separator, the others
  separate thousands ("1,234.56" and "1.234,56" -> 1234 and 56, written with
  the language's decimal separator);
- one separator repeated between groups of three digits: thousands, however
  many groups ("$1,200,000,000" -> "$1200000000", "1.000.000" -> "1000000");
- a lone comma before exactly three digits: thousands ("1,000 pesos" ->
  "1000 pesos"), unless the number starts with 0 ("0,125");
- a lone separator that is the language's thousands separator, before exactly
  three digits: thousands, as remove_thousand_separators does; where that
  separator is a space, only after a group of one to three digits ("15 000"
  -> "15000", "en 2020 500" unchanged);
- commas between three groups or more that are not thousands: a list written
  without spaces ("1,2,3" -> "1, 2, 3"), which
  protect_number_separators_keeping_numbers_apart then keeps apart.

Anything else is left to the decimal and technical steps: a decimal ("3,5",
"2.5"), an IP address ("192.168.1.1"), a version ("1.2.3").

### `remove_trailing_apostrophe_space`

**Base class:** `TextStep`

Remove space before apostrophe (' s -> 's).

### `remove_trailing_dot_word_from_emails`

**Base class:** `TextStep`

Remove trailing 'dot' after email-like words at end of text.

### `remove_trailing_period`

**Base class:** `TextStep`

Remove trailing period from text.

### `remove_zero_minutes_from_time`

**Base class:** `TextStep`

Remove :00 from time expressions (10:00 pm -> 10 pm).

Reads operators.config.am_word and operators.config.pm_word.
No-op when either is None.

### `replace_currency`

**Base class:** `TextStep`

Replace currency symbols with their corresponding words next to amounts.

Reads ``operators.config.currency_symbol_to_word``. Multi-character symbols
(e.g. ``kr``) are matched with word boundaries so amounts already written as
``… kronor`` are not parsed as ``… kr`` + ``onor``.

### `restore_decimal_separator_with_word`

**Base class:** `RestoreStep`

Restore XDECIMALX placeholder with the language-specific decimal word.

### `restore_email_at_symbol_with_word`

**Base class:** `TextStep`

Restore XATX placeholder with the language-specific 'at' word.

When no word is configured for '@', restores the original '@' character
so that placeholders never leak into the final output.

### `restore_email_dot_symbol_with_word`

**Base class:** `TextStep`

Restore XDOTX placeholder with the language-specific 'dot' word.

When no word is configured for '.', restores the original '.' character
so that placeholders never leak into the final output.

### `restore_number_list_commas`

**Base class:** `TextStep`

Restore ¶ list-comma markers as a single space after digit collapsing.

### `restore_ordinals`

**Base class:** `TextStep`

Write each ordinal placeholder as digits plus the language's canonical suffix.

Uses TextStep directly: the digits come from the placeholder and the suffix from
``operators.config.canonical_ordinal_suffix``, ``canonical_ordinal_suffix_by_number``
and ``canonical_ordinal_suffix_by_ending`` (fr 'xordxbx' -> '1er', 'xordxcx' -> '2e').
Runs last, so no later step can space out, strip or glue the suffix.

### `restore_phone_plus_symbol`

**Base class:** `TextStep`

Restore XPLUSX placeholder back to + and collapse trailing space.

Beyond the plain replace, it must also collapse "+ <digit>" → "+<digit>" (e.g. after casefold splits the token). RestoreStep only does plain string replacement.

### `restore_time_colon`

**Base class:** `RestoreStep`

Restore § placeholder back to colon.

### `restore_unit_decimal_as_word`

**Base class:** `RestoreStep`

Restore ‡ placeholder with the language-specific decimal word.

### `restore_unit_slash`

**Base class:** `RestoreStep`

Restore † placeholder back to /.

## Word Steps

### `apply_word_replacements`

**Base class:** `WordStep`

Apply single-word replacements from the language operators.

Skips email tokens. Uses a cached Replacer keyed on the language code.
