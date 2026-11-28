# Step Reference

Auto-generated — do not edit by hand. Run `scripts/generate_step_docs.py` to update.

## Text Steps

### `apply_character_replacements`

**Base class:** `TextStep`

Replace or delete single characters using ``character_replacements`` from the language config.

Runs first in the pipeline so that script-level variants (letter forms, native
digits, vowel marks) are unified before protection, numeric, and symbol steps.
Skipped when the language does not define ``character_replacements``.

### `apply_folded_sentence_level_replacements_keeping_standard_words`

**Base class:** `TextStep`

Apply multi-word phrase replacements, matching case and accents alike.

Same table as apply_sentence_level_replacements_keeping_standard_words, but a
phrase matches whatever its case and accents: a phrase written without accents
matches the accented text (fr "super predateur" matches "super prédateur"), as it
would once remove_diacritics has run. The text is not folded: only the matched
phrase is replaced. Applies longest match first. No effect when no table is set.

### `apply_folded_word_replacements_across_words`

**Base class:** `TextStep`

Apply the word-table entries whose key folds to several words.

A key written with a hyphen, a slash or an apostrophe (fr "week-end", da "km/t")
is split into several words by remove_symbols, so no single token of the word
stage can match it. Reads the table of
apply_folded_word_replacements_keeping_standard_words, folded like the text, and
replaces those keys longest first, between spaces. Runs after the folds of
text_pre, before the word stage.

### `apply_sentence_level_replacements`

**Base class:** `TextStep`

Apply multi-word phrase replacements (e.g. 'good bye' -> 'goodbye').

Reads operators.config.sentence_replacements. Applies longest match first so that more specific phrases take priority over shorter overlapping ones.
No effect when the dict is empty.

### `apply_sentence_level_replacements_keeping_standard_words`

**Base class:** `TextStep`

Apply multi-word phrase replacements, leaving standard words as they are.

Same as apply_sentence_level_replacements, but reads
operators.config.sentence_replacements_keeping_standard_words, the table without
the entries that rewrite a standard word into another word (nl 'checks' ->
'cheques'). Falls back to operators.config.sentence_replacements when a language
does not set it. Applies longest match first. No effect when neither is set.

### `casefold_text`

**Base class:** `TextStep`

Lowercase all text using str.casefold().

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

### `convert_dots_to_words_in_technical_contexts`

**Base class:** `TextStep`

Convert dots in domains, IPs, versions, file extensions to the language dot word, defined in language config in operator.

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

### `expand_contractions`

**Base class:** `TextStep`

Expand contractions (it's -> it is, can't -> cannot).

Delegates to operators.expand_contractions().

### `expand_contractions_and_short_forms`

**Base class:** `TextStep`

Expand contractions and the short forms expand_contractions leaves alone.

Same as expand_contractions, plus the short forms written with an apostrophe inside
or after a word, or glued to a number (nl "zo'n" -> "zo een", "foto's" -> "fotos",
"14u30" -> "14 uur 30"), so a later step does not split them into stray letters.
Delegates to operators.expand_contractions_and_short_forms().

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

### `fix_dot_adjacent_number_words_matching_folded_words`

**Base class:** `TextStep`

Convert number words back to digits next to the dot word, in folded spelling.

Same as fix_dot_adjacent_number_words ('zero dot one' -> '0 dot 1'), which runs
after remove_diacritics, but with operators.config.digit_words and the dot word
folded like the text (casefold, symbols, diacritics), so a digit word written with
an accent matches (fr "deux point zéro" -> "2 point 0"). Single-character digit
words are skipped, as there.

### `fix_one_word_in_numeric_contexts`

**Base class:** `TextStep`

Convert the word for 'one' to its digit when adjacent to other digits.

Example (English): '10 one one' -> '10 1 1', 'one 5' -> '1 5'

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

### `protect_decimal_separator`

**Base class:** `ProtectStep`

Protect the decimal separator from being removed by RemoveSymbolsStep.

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

### `apply_folded_word_replacements_keeping_standard_words`

**Base class:** `WordStep`

Apply single-word replacements written in natural spelling to the folded words.

Same table as apply_word_replacements_keeping_standard_words, with every key and
value folded like the text before the word stage (casefold, symbols, diacritics):
a key written with a capital, an accent or a "²" matches (es "núm", da
"grøntsager", "dB", "m²"), and a value never brings back an accent the text lost
(es "etcétera" -> "etcetera", da "og så videre" -> "og sa videre"). A key written
with a dot is an abbreviation read with its dot and is left out, and so is a key
that folds onto a standard word (sv "sånt" onto "sant"). Keys that fold to
several words ("week-end") are applied by apply_folded_word_replacements_across_words.
Skips email tokens.

### `apply_word_replacements`

**Base class:** `WordStep`

Apply single-word replacements from the language operators.

Skips email tokens. Uses a cached Replacer keyed on the language code.

### `apply_word_replacements_keeping_standard_words`

**Base class:** `WordStep`

Apply single-word replacements, leaving letters and standard words as they are.

Same as apply_word_replacements, but reads
operators.get_word_replacements_keeping_standard_words(): the table without the
entries that rewrite a single letter or a standard word into another word (nl 'k' ->
'ik', 'u' -> 'je'), which a token seen without its context cannot tell apart.
Skips email tokens.
