# Step Reference

Auto-generated — do not edit by hand. Run `scripts/generate_step_docs.py` to update.

## Text Steps

### `agree_currency_words_with_amounts`

**Base class:** `TextStep`

Write an amount of money in one form, whichever way it was written or said.

After an amount, every form of a currency word (``operators.config.currency_words``
and ``currency_word_variants``, matched folded) becomes the singular after 1 and
the other form after any other number ('fem dollars' -> '5 dollar', '15 euro' ->
'15 euros' in English). Subunits are written after the word, as they are said:
'5,50 €' (two decimals), '5 euros 50', '5 euros et 50 centimes' and, with a joiner
of ``currency_cents_joiners``, es '5 euros con 50' all give '5 euros 50'; a word of
``currency_amount_linkers`` before the currency word is left out ('1000000 d euros').
Other decimals stay a decimal ('1,5 €' -> '1,5 euros'). A digit word is read as its
digit before a currency word ('one dollar' -> '1 dollar'). A form of
``currency_word_homographs`` (en 'real', 'won') is an ordinary word when spelled
and is left as it is. The words are written as the language's spoken words are
after remove_diacritics_keeping_letters (es 'dólares' -> 'dolares').
None (``currency_words``) = step is skipped.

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

### `casefold_text_with_language_letters`

**Base class:** `TextStep`

Lowercase all text, with the language's own lowercase for the letters it lists.

Reads ``operators.config.lowercase_letters`` (tr {'I': 'ı', 'İ': 'i'}), applied
before ``str.casefold()``, so Turkish 'Irak' gives 'ırak' like 'ırak', and
'İstanbul' gives 'istanbul' with no combining dot. Placeholders are lowered by
``str.casefold()`` alone. With no such letters it is casefold_text.

### `convert_clock_times`

**Base class:** `TextStep`

Write a clock time as the hour, the time colon and two-digit minutes.

One rule for every language, read from its clock time data
(``clock_time_words_before``, ``clock_time_prepositions``, ``clock_full_hour_cues``,
``clock_range_starts``, ``clock_range_ends``, ``clock_minutes_joiners``,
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
  a joiner may come between them, digits then too (ro "la opt și treizeci",
  "la 7 și 15" -> "8:30", "7:15"), minutes of 1-9 after a joiner only after a
  word that only marks a clock time ("la ora opt și trei" -> "8:03");
- a whole hour after a clock time word or a preposition: with an hour word
  ("à 8 heures", "um acht Uhr", "at eight o'clock" -> "8:00"), with ".00"
  ("um 8.00"), alone after a full-hour cue ("a las ocho", "klokken otte"), or
  named ("à midi" -> "12:00", "by midnight" -> "0:00").

- both ends of a range of hours, between ``clock_range_starts`` and
  ``clock_range_ends`` ("de 9h à 17h" -> "de 9:00 à 17:00", "from 9 to 5"), or
  said with a word that only marks a clock time ("de la ora 9 la ora 12"). The
  ends of a range of numbers are not read on their own ("de la 1 la 10").

A word written after a time goes ("12:30 Uhr" -> "12:30"), so every written
form of one time meets.

Not read: a time followed by an amount's unit (a currency or "%": "um 3.50
Euro"), an hour or minutes out of range, an hour word without a clock time word
or a preposition ("pendant 8 heures", which may be a duration), a named hour
elsewhere ("le Midi"), a time the language reads as a quantity from the words
around it (operators.clock_time_is_quantity: ro "la opt zece oameni", "la 8 la
sută"). Hours and minutes said as words are read with the
language's number expansion. The colon is the time-colon placeholder, which
restore_time_colon writes back. Runs before every number step.

### `convert_clock_times_with_added_cues`

**Base class:** `TextStep`

convert_clock_times, with more clock time cues, dotted times after a time
preposition, and dotted times before a temporal suffix.

- The cues of ``clock_time_prepositions_added`` count as prepositions and those of
  ``clock_full_hour_cues_added`` as full-hour cues (nl "rond 12 uur" -> "rond
  12:00"; es "hacia las 8", it "verso le 8", pt "por volta das 8" -> "8:00").
- After a preposition of ``clock_dotted_time_prepositions`` (nl "om", de "um",
  pl "o", tr "saat"), an hour of 0-23, a dot and two-digit minutes of 00-59 is a
  clock time ("om 11.35" -> "om 11:35", like "om 11:35 uur"), unless an amount or a
  measure follows: a currency, a percent, a unit symbol or a word of
  ``measure_words`` ("um 2.50 Meter", "om 3.50 euro" stay numbers). The list holds
  only the prepositions that mark a time (not nl "tot", de "bis"), in languages
  whose decimal separator is a comma.
- Before a suffix of ``clock_dotted_time_suffixes`` joined by a hyphen or space
  (hu "-kor": "8.15-kor" -> "8:15 kor"), an hour of 0-23, a dot and two-digit
  minutes of 00-59 is a clock time, keeping the suffix.

A bare hour with an hour word is read after a cue only, as before ("het duurde 12
uur" stays). convert_clock_times reads none of these.

### `convert_comparison_operators_to_words`

**Base class:** `TextStep`

Convert >, <, = to language-specific words in numeric contexts using language config from operators.

### `convert_comparison_operators_to_words_with_spelled_words`

**Base class:** `TextStep`

Convert >, <, = between numbers to the language's words, spelled with its letters.

convert_comparison_operators_to_words, reading ``config.spelled_symbols_to_words``
before ``symbols_to_words``: no '5 > 3' -> '5 større enn 3', where the stored
value is 'storre enn', so a typed '>' meets the spoken 'større enn' once
remove_diacritics_keeping_letters keeps 'ø'.

### `convert_currency_symbols_to_words`

**Base class:** `TextStep`

Write a currency symbol or ISO code next to an amount as the language's word,
after the whole amount.

'15 €', '15€', '€ 15', '€15' and '15 EUR' all give '15' and the word of
``operators.config.currency_words`` for the euro, the singular after 1 and the other
form after any other number; the code in lowercase when the language has no word
for it ('500 ₽' -> '500 rub'). The word goes after the decimals ('€ 5,50' -> '5,50
euros'), a decimal before a scale the number expansion wrote is multiplied by it
('$1.2 billion' -> '1200000000 dollars', like 'one point two billion dollars'), and a symbol
between two numbers stays between them ('15€50' -> '15 euros 50', the shop notation
of 15,50 €). The symbols are the shared ones of ``constants.currencies`` and the
language's ``currency_symbols`` ('kr.'); the codes are written in capitals.
A symbol with no amount next to it is left to remove_standalone_currency_symbols.

### `convert_decimal_periods_to_decimal_word`

**Base class:** `TextStep`

Convert remaining decimal periods to the language decimal word, defined in language config from operators.

'10.5' -> '10 point 5' (English).
Avoids patterns already converted to 'dot' (IPs, versions).

### `convert_degree_signs_to_words`

**Base class:** `TextStep`

Read a degree sign after a number with the language's words, written in any spacing.

'20°C', '20 °C', '20 ºC' and '20 ° C' give the same words ('20 degrés celsius'),
the singular after 1 and the plural after any other number, from
``operators.config.degree_words`` (the words of ``symbols_to_words``, or of
``spelled_symbols_to_words``, when it is None). In a language whose digit
ordinals are written with 'º' (it, es, pt), a
degree sign glued to a number and followed by a word is that ordinal sign
('il 1° maggio' -> 'il 1º maggio'), read by the second run of protect_digit_ordinals.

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

### `convert_math_signs_to_words`

**Base class:** `TextStep`

Read aloud the arithmetic and comparison signs of numbers, with the language's words.

- '+', '×', '÷' and the minus sign '−' between two numbers: '5 + 5' -> '5 plus 5',
  where remove_symbols leaves '5 5'. A hyphen between two numbers stays a range
  ('10-12').
- '-' or '−' before a number that no number precedes, at the start, after a space
  or a bracket: '-5 °C' -> 'minus 5 °C', so it does not equal '5 °C'.
- '>' and '<' before a number that no number precedes ('>50' -> 'greater than 50';
  between two numbers convert_comparison_operators_to_words reads them), and
  '≥', '≤', '±', '~' before a number.

Words come from ``operators.config.spoken_symbols``, and for '+', '>' and '<'
from ``symbols_to_words``. A sign with no word is left to remove_symbols.
None = step is skipped.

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

### `convert_signs_in_names_to_words`

**Base class:** `TextStep`

Read aloud the signs that are part of a name, with the language's words.

- '&' anywhere: 'R&D' -> 'R and D', 'Müller & Söhne' -> 'Müller und Söhne'.
- '+' glued to the end of a word, once per sign: 'Canal+' -> 'Canal plus',
  'C++' -> 'C plus plus'; and glued to the start of a word ('+and', which the
  English number expansion writes for 'plus and').
- '#' glued to a letter where the language has a word: 'C#' -> 'C sharp'.

remove_symbols deletes them, so 'C', 'C++' and 'C#' all give 'c'. Runs after the
number expansion, which would read a 'plus' it writes as a sign. Words come from
``operators.config.spoken_symbols`` ('&', '#') and ``symbols_to_words`` ('+').
None = step is skipped.

### `convert_uppercase_roman_numerals_to_digits`

**Base class:** `TextStep`

Convert Roman numerals written in capitals to digits, up to MMMCMXCIX.

Same as convert_roman_numerals_to_digits, but reads any well-formed numeral
('Louis XIV' -> 'Louis 14', 'siglo XXI' -> 'siglo 21', 'Super Bowl LVIII' ->
'Super Bowl 58') and only one written in capitals, so a word in small letters is
never read as a numeral (da 'vi', cs 'v', tr 'ııı').

A numeral right after a numeral noun (``operators.config.numeral_nouns``: en
'chapter', 'world war'; fr 'tome') or a regnal name (``operators.config.
regnal_names``: 'Henri', 'John Paul') is always read ('chapitre V', 'Henry V',
'WORLD WAR II'). After a regnal name, a number up to
``operators.config.regnal_ordinal_max`` is written as an ordinal, as it is said
('Henry V' -> 'Henry 5th', es 'Felipe VI' -> 'Felipe 6º', but 'Alfonso XIII' ->
'Alfonso 13'). Elsewhere:

- a numeral of two letters or more made of I, V and X is read ('XIV', 'XXI'),
  unless it is a word of the language (``operators.config.roman_shaped_words``:
  es 'VI A TU HERMANO'); a language with no such list leaves a two-letter numeral
  next to a word in capitals alone (da 'VI GÅR HJEM');
- one holding L, C, D or M is read from four letters ('LVIII', 'MCMLXXXIV'); the
  shorter ones are acronyms ('CD', 'DC', 'CV', 'XL', 'MIX');
- one letter, I, V or X, is read only with an ordinal suffix and not at the start
  of a sentence ('le Ve siècle' -> 'le 5e siècle'); otherwise it stays a letter
  ('Malcolm X', 'the letter V', 'vitamin C', 'V-am').

A numeral glued to a letter suffix of ``operators.config.digit_ordinal_suffixes``
is written as a digit ordinal (fr 'XXe' -> '20e'), which protect_digit_ordinals
then holds. Runs before expand_alphanumeric_codes_keeping_digit_runs.

### `convert_word_based_time_patterns`

**Base class:** `TextStep`

Convert word-based time patterns (two p.m -> 2 pm, two thirty p.m -> 2:30 pm).

Reads operators.config.time_words, operators.config.am_word,
operators.config.pm_word, operators.config.oclock_word, and
operators.get_compound_minutes().
No-op when required config is None.

Regex patterns are compiled once per operators config instance and cached
on the step to avoid recompilation on every call.

### `expand_abbreviations_around_names`

**Base class:** `TextStep`

Expand the abbreviations whose reading depends on the words around them.

A word table sees one lowercase token and cannot tell "St. Paul" (saint) from
"Main St." (street), or "Gen. Patton" (general) from "Gen Z". This step reads the
capitals around the abbreviation, so it runs before casefold_text. Delegates to
operators.expand_abbreviations_around_names(); no-op for a language without such
abbreviations.

### `expand_alphanumeric_codes`

**Base class:** `TextStep`

Space out uppercase words and alphanumeric codes.

'ABC123' -> 'A B C 1 2 3'. When ``operators.config.expand_all_caps_letter_by_letter``
is False, pure letter ALL-CAPS tokens (e.g. SMS) are left intact for Nordic-style
acronym handling. Skips pure numbers, ordinals (1st, 2nd), and protection markers.
Must run before casefold_text.

### `expand_alphanumeric_codes_keeping_digit_runs`

**Base class:** `TextStep`

Split a token that mixes letters and digits where letters meet digits.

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

### `expand_contractions_and_short_forms_keeping_regional_spellings`

**Base class:** `TextStep`

Expand contractions and short forms, and leave a word's regional spelling as it
is.

Same as expand_contractions_and_short_forms, except that no word is respelled from
the words around it: pt 'equipe' and 'controle' stay as written after any word
('a equipe', 'era equipe'), where expand_contractions_and_short_forms writes them
'equipa' and 'controlo' after a determiner or a preposition only, so one noun came
out in two spellings. Delegates to
operators.expand_contractions_and_short_forms_keeping_regional_spellings().

### `expand_contractions_without_slang`

**Base class:** `TextStep`

Expand contractions (it's -> it is, can't -> cannot), leaving slang as written.

Same as expand_contractions, which in English also expands a chat abbreviation or
a contraction written without its apostrophe, whatever its case, where it is a
word or an acronym ('500 BC' -> '500 because', 'SOS' -> 'so is', 'the garden
shed' -> 'the garden she would'). Delegates to
operators.expand_contractions_without_slang().

### `expand_dotted_abbreviations`

**Base class:** `TextStep`

Expand abbreviations written with their dot (es 'D. Juan' -> 'don Juan').

Reads ``operators.config.dotted_abbreviations``. An abbreviation is matched
case-sensitively, as a whole token followed by a space and another word, so
'Tel. 912 345 678' expands and a sentence-final 'tel.' does not. Runs before the
dot is removed: without it the abbreviation cannot be told from an ordinary word
or letter ('da' = gives, 'vitamina D'), which
apply_word_replacements_keeping_standard_words leaves as they are.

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

### `fix_version_number_v_prefix_before_dotted_numbers`

**Base class:** `TextStep`

Collapse the space between 'v' and a dotted number only (v 2.0 -> v2.0).

Same as fix_version_number_v_prefix, which glues 'v' to any number, also where
'v' is a word (cs 'v 5 hodin' = at 5 o'clock, en '2 v 2' = versus). A version
is only read where the number has a dot: a protected decimal ('v 2.0') or
groups joined by the language's dot word ('v 1 dot 2 dot 3', from
convert_dots_to_words_in_technical_contexts).

### `fold_compatibility_characters`

**Base class:** `TextStep`

Fold compatibility characters to their plain form (NFKC) before any other step.

Fullwidth digits and punctuation ('１４：３０' -> '14:30'), ligatures ('ﬁ' -> 'fi'),
superscripts and subscripts ('m²' -> 'm2', 'CO₂' -> 'CO2') and signs such as
'№' -> 'No' and '℃' -> '°C' are read by the steps after it like their plain
spelling: the time, decimal and number steps see the plain characters, and
casefold_text lowers the letters they give. The ordinal indicators 'º' and 'ª'
are kept. gladia-3 folds them inside remove_symbols, after those steps ran.

### `fold_spelled_ordinals`

**Base class:** `TextStep`

Hold spelled ordinals as ordinal placeholders (fr 'premier' -> the ordinal 1).

Reads ``operators.config.spelled_ordinals``: whole words, matched case-insensitively,
longest first, so a glued compound ('tjugoförsta') is read whole. Runs after
expand_written_numbers_to_digits, so a compound the expansion reads
('vingt-deuxième' -> '22ème') is not split into a cardinal and an ordinal.
restore_ordinals writes the placeholder as digits plus the language's canonical
suffix ('1er'), the same form a digit ordinal ('1re') gets.

### `fold_spelling_variants`

**Base class:** `TextStep`

Write the spellings of one word that differ by convention one way. Delegates to operators.fold_spelling_variants().

For the folds that read a letter with its neighbours, which a table of
single characters (``character_replacements``) cannot do: Arabic writes a
hamza before ``و`` on its waw seat (``مسئول`` and ``رءوس`` as ``مسؤول``,
``رؤوس``); Hindi and Bengali write a nasal consonant before a consonant of its
class as anusvara (``केन्द्रीय`` -> ``केंद्रीय``); Japanese writes katakana as
hiragana, expands ``々``, drops a word-final ``ー`` and writes the counter ``ヶ``
as ``か`` (``コンピューター`` and ``コンピュータ`` -> ``こんぴゅーた``). Runs after the compatibility fold and before
apply_character_replacements, which folds each seat to its letter. A no-op
for a language that does not override the operator method.

### `fold_unit_abbreviation_variants`

**Base class:** `TextStep`

Write each spelling of a unit abbreviation the one way the language reads it.

Reads ``operators.config.unit_abbreviation_variants`` (da 'km/h' -> 'km/t', which
the Danish word table reads as 'kilometer i timen'; no and sv 'km/t' -> 'km/h'),
whatever the case, as a whole token. Runs before protect_unit_slash, which holds
'km/h' as it is.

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

### `join_hyphenated_compounds`

**Base class:** `TextStep`

Write a compound that is spelled both with a hyphen and closed in its closed form.

- a prefix of ``operators.config.joined_hyphen_prefixes`` joins the next word across
  a hyphen ('e-mail' -> 'email', fr 'micro-ondes' -> 'microondes');
- a compound of ``joined_hyphen_compounds`` written with its hyphen is written closed
  ('week-end' -> 'weekend', 'good-bye' -> 'goodbye', 'T-shirt' -> 'Tshirt');
- a suffix of ``joined_gender_suffixes`` joins the word across '*', ':' or '_'
  (de 'Kund*innen' -> 'Kundinnen').

Any other hyphen between two letters is left to remove_symbols, which writes a
space: 'well-known' meets 'well known', 'Jean-Pierre' meets 'Jean Pierre', and the
clitics written with a hyphen (pt 'diga-me', ro 's-a') stay apart. Matched in any
case, as whole words.

### `join_thousands_groups_written_with_spaces`

**Base class:** `TextStep`

Join a number written with a space between its thousands, in every language.

'40 000', '1 234 567' and '10 000,5' are one number, as '40.000' and '40,000' are:
a first group of 1 to 3 digits, then groups of exactly 3 digits, each after one
space. Only digits typed in the text are read, before the number words are
expanded, so two numbers said one after the other stay apart ('zwanzig dreihundert'
-> '20 300'), and so do a year and a number ('in 2020 50 people', 'en 1976 300
personas': the first group has four digits) and any run of groups that is not one
number with thousands ('620 911 3040' is left to the digit collapse). A group of
four digits or more before a number with thousands stays apart from it ('en 2019
40 000 personas' -> 'en 2019 40000 personas'). Runs after
fold_compatibility_characters, which writes a no-break space as a space.
gladia-4 joins a thousands space only in the languages whose thousands separator
is a space (remove_spaces_within_digit_sequences).

### `join_words_at_apostrophes`

**Base class:** `TextStep`

Remove an apostrophe between two letters without a space, so the word stays whole,
except after an elided word of the language, which is a word of its own.

tr "Ankara'da" -> "Ankarada", uk "п'ять" -> "пять", de "geht's" -> "gehts",
en "John's" -> "Johns", fr "p'tit" -> "ptit": remove_symbols replaces it with a
space and cuts the word in two. After a word of
``operators.config.elision_prefixes`` at the start of a word, the apostrophe is a
space: fr "l'avion" -> "l avion", "jusqu'à" -> "jusqu à", it "dell'anno" ->
"dell anno". The apostrophes
"'", "’", "‘", "ʼ" and "`" are the same character: any other one becomes "'",
which remove_symbols turns into a space (quotes around a word, "5'10").
Runs after expand_contractions, which reads the contractions of the language
with their apostrophe ("it's" -> "it is").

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

### `normalize_time_formats_keeping_quantities`

**Base class:** `TextStep`

Normalize time formats, leaving quantities that look like a time as they are.

Same as normalize_numeric_time_formats, except in a language whose clock times
convert_clock_times reads, telling them from the quantities said the same way (ro
"la opt zece oameni", "după trei și jumătate de ani"): there it leaves the text as
it is. Delegates to operators.normalize_time_formats_keeping_quantities().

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

### `protect_decimal_separator_in_either_convention_keeping_dotted_dates`

**Base class:** `ProtectStep`

protect_decimal_separator_in_either_convention, leaving a day and a month
written with dots alone, as protect_decimal_separator_keeping_dotted_dates does.

### `protect_decimal_separator_keeping_dotted_dates`

**Base class:** `ProtectStep`

protect_decimal_separator, leaving a day and a month written with dots alone.

In a language whose decimal separator is ".", a day and a month written with a
dot after each (cs "dne 3.5. přijde", pl "3.5. rano") are a date when the next
word starts with a small letter or a digit: they keep their dots, and read as
two numbers like "3. 5.". A decimal before a sentence end ("6.5. Then") is still
a decimal.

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

### `protect_digit_ordinals_reading_sentence_ends`

**Base class:** `TextStep`

Hold digit ordinals, and read a number followed by a dot as a sentence end
unless a cue says it is an ordinal.

Same as protect_digit_ordinals for a suffix with letters (fr '2ème', da '1ste').
A suffix with no letter (da, de, no '1.') is an ordinal only when the number has
at most three digits and one of these holds:

- the next word is in ``operators.config.dotted_ordinal_words_after``, whatever its
  case: a month or a noun an ordinal is written before ('am 1. Mai', 'den 2.
  Verdenskrig');
- the word before the number is in ``operators.config.dotted_ordinal_words_before``:
  an article or a contracted preposition ('die 2. Frau', 'im 20. Jahrhundert');
- the next word starts with a small letter ('på 11. pladsen', 'Ludwig XIV. war')
  or a digit ('am 1. 2. Mai').

Otherwise the dot ends a sentence: 'Han kom i 1976. Det var godt.' and 'Er wurde
25. Dann ...' keep the bare number, like 'Han kom i 1976, det var godt.'. A year
is never an ordinal, so a text written in small letters ('i 1976. det var') reads
the same. protect_digit_ordinals reads every '1.' before a word as an ordinal.
Uses TextStep directly, as protect_digit_ordinals does.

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

### `protect_fractions`

**Base class:** `TextStep`

Hold a typed fraction as a fraction placeholder ('3/4', '3 / 4' -> the fraction
3/4), which restore_fractions writes back as '3/4'.

A fraction is two groups of 1 to 3 digits around one slash, with or without spaces,
that no letter, other slash or decimal group touches, with no leading zero and a
numerator smaller than the denominator: '3/4', '1/2 kg', '18/20' and the fraction
of '29 3/4' are held. A day and month or a ratio ('02/05', '12/03', '24/7'), a date
of three groups ('03/05/2024', '5/5-2020'), a unit ('km/h', 'l/100') and a longer
number ('2020/2021') are left to the steps after, which keep their parts apart. A
score or a range with a hyphen ('2-1') is not
read. Runs after split_vulgar_fractions_from_whole_numbers, which writes '¾' as
'3/4'. Uses TextStep directly: the placeholder carries both numbers.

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

### `protect_plus_word_before_phone_numbers`

**Base class:** `TextStep`

Turn the plus word into the phone plus placeholder only before a dictated phone number.

The number after the word must be a run of digit words or digit groups of at
least two groups and three digits ('plus three three one ...', 'plus 33 6 12 ...'),
or a single group of seven digits or more ('plus 33612345678').
Anywhere else the word stays a word: a sum ('two plus two'), the adverb
(fr 'en plus cinq personnes', 'en plus 500 euros'), 'a plus one', 'C plus plus'.
gladia-3's protect_plus_word_before_digit_words takes any digit word after it.
Reads operators.config.plus_word and operators.config.digit_words.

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

### `read_regnal_ordinals`

**Base class:** `TextStep`

Write the ordinal said after a regnal name the way its Roman numeral is written.

A regnal number is said as an ordinal in most languages ('Henry the Fifth', de
'Ludwig der Vierzehnte', sv 'Karl den tolfte'), and
convert_uppercase_roman_numerals_to_digits writes the numeral as that ordinal
('Henry V' -> 'Henry 5th'). After a name of ``operators.config.regnal_names``:

- the article between the name and its ordinal is dropped
  (``operators.config.regnal_articles``: 'Henry the 5th' -> 'Henry 5th');
- a spelled ordinal that the number expansion leaves as a word, as it also means
  something else, is read (``operators.config.regnal_spelled_ordinals``: es
  'Felipe segundo' -> 'Felipe 2º'; fi 'Kaarle kahdestoista' -> 'Kaarle 12'), as an
  ordinal up to ``operators.config.regnal_ordinal_max`` and as a cardinal above.

Runs after the number expansion and fold_spelled_ordinals, which write the other
spelled ordinals as ordinals ('Fifth' -> '5th', 'Vierzehnte' -> '14.').

### `read_spoken_fractions`

**Base class:** `TextStep`

Read a spoken fraction as the fraction placeholder restore_fractions writes '3/4'.

Reads ``operators.config.fraction_denominator_words`` (en 'quarters' -> 4, fr
'tiers' -> 3, de 'Viertel' -> 4): a number the expansion wrote in digits, then one of
those words, is a fraction when the number is smaller than the denominator ('3
quarters' -> '3/4', from 'three quarters'). A fraction word with no number before it
stays a word (fr 'un quart d'heure', en 'a quarter past'). Then a whole number, a
word of ``operators.config.fraction_whole_joiners`` and a fraction lose the joiner
('29 and 3/4' -> '29 3/4'), as '29¾' is written. Runs after the number expansion.
None = step is skipped.

### `remove_acronym_periods`

**Base class:** `TextStep`

Remove periods from acronyms (U.S.A. -> USA, U.S. -> US).

### `remove_acronym_periods_any_length`

**Base class:** `TextStep`

Remove the periods of an acronym of any length (S.N.C.F. -> SNCF, U.S. -> US).

Same as remove_acronym_periods, which only joins two or three letters, for any
number of capitals, of any alphabet ('Ł.K.S.'). Small letters are left as they
are ('e.g.').

### `remove_diacritics`

**Base class:** `TextStep`

Normalize text by removing diacritics and converting special accented letters to their ASCII equivalents. (é -> e, ê -> e, etc.)

### `remove_diacritics_keeping_letters`

**Base class:** `TextStep`

Remove the accents of a letter, keep the letters a language reads as its own, and
write the result in composed form (NFC).

remove_diacritics, except that:

- the letters of ``operators.config.kept_letters`` are kept whole (de 'schön' is not
  'schon', da 'hår' is not 'har', vi 'bán' is not 'ban'), after the variants of
  ``letter_variants`` are mapped to them (ro 'ş' -> 'ș'). The other accents are
  folded ('café' -> 'cafe').
- a nonspacing mark is removed only on a Latin, Greek, Cyrillic, Hebrew or Arabic
  letter (accents, niqqud, harakat). In the other scripts it is part of the letter
  and is kept (Hindi "लूना", Bengali "বাংলা", Japanese "です"), and so is the breve
  of Russian "й". A mark on no letter is removed.
- the output is composed (NFC): Hangul syllables are not left as their jamo
  ("한국" stays 2 code points, not 6), and a letter that keeps its mark is one
  code point where Unicode has one.

### `remove_filler_words`

**Base class:** `TextStep`

Remove filler words defined in the language config (um, uh, euh, etc.).

### `remove_filler_words_matching_folded_words`

**Base class:** `TextStep`

Remove filler words, matching each word in its fully folded form.

The filler lists are matched against text that remove_diacritics folded, so they
are written folded (da 'oh' for 'øh'). In a language whose letters
remove_diacritics_keeping_letters keeps (``config.kept_letters``), a word is a
filler when its fully folded form is in the list as written, exactly as with
remove_filler_words after remove_diacritics: da 'øh' is removed, and an entry
written with a kept letter (no 'nå') still matches nothing. Without kept letters it
is remove_filler_words.

### `remove_format_characters`

**Base class:** `TextStep`

Remove the invisible format characters (Unicode category Cf).

A direction mark, a zero-width space or joiner, a byte order mark or a soft
hyphen is a display hint, not a letter, so a word that carries one meets the
same word without it (``\u200fمرحبا`` -> ``مرحبا``, ``مرحبا\u200bبك`` ->
``مرحبابك``). Runs first, in every language.

### `remove_hash_before_numbers`

**Base class:** `TextStep`

Remove # symbol before numbers (#1 -> 1).

### `remove_hesitation_sounds`

**Base class:** `TextStep`

Remove hesitation sounds (um, euh, äh, øh) and their lengthened forms (ummm, euhhh).

Reads operators.config.hesitation_sounds, the sounds that are never a word of the
language, or operators.config.filler_words when a language does not set it, or the
language-neutral sounds ('hmm', 'eee', 'yyy') when it sets neither. Each
sound also matches its lengthened forms, each letter repeated ('eh' matches 'ehhh'),
never a shorter form. Runs before remove_diacritics, on the speaker's spelling, so a
sound is never matched against a word it folds into (da 'øh', es 'está'). A sound
listed in operators.config.hesitation_units ('mm') is kept after a number, where it is
the unit ('5 mm').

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

### `remove_placeholder_characters_from_input`

**Base class:** `TextStep`

Remove from the input every character and token the protect steps use as a placeholder.

The protect steps hold a time colon, a unit slash or a number separator as one
symbol ('§', '†', '‡', '¤', '¶') and an e-mail sign or a phone plus as a word
('XATX', 'XPLUSX'), and the restore steps turn each one back into a ':', a '/',
a decimal word or a '+'. Removed here, before the first protect step, those
characters can only come from a protect step: a section sign in the text
('§ 5') is a symbol like any other and becomes a space, never ':'.

### `remove_spaces_between_adjacent_digits`

**Base class:** `TextStep`

Collapse spaces between adjacent digits (1 2 3 -> 123).

Preserves spaces around 'point' (decimal word) and before ordinals.
Handles ¤ markers by processing segments separately.

### `remove_spaces_between_cjk_characters`

**Base class:** `TextStep`

Remove every space between two Chinese or Japanese characters.

Chinese and Japanese are written without spaces, so the punctuation that
remove_symbols turned into a space, and a space typed between two words, are
removed: '東京、大阪' and '東京大阪' give '東京大阪', '你好，世界' gives '你好世界'.
A space between such a character and a Latin word or a number is kept as it is
written. Hangul is written with spaces and is left alone.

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

### `remove_symbols_keeping_combining_marks`

**Base class:** `TextStep`

Replace symbols and punctuation with spaces, keeping combining marks on their letter.

remove_symbols, except that:

- combining marks are kept, where remove_symbols turns each one into a space and
  cuts the word ("İstanbul" -> "i stanbul", Hindi and Bengali words at each vowel
  sign): remove_diacritics_keeping_letters removes or keeps each one with its letter.
- a geresh or gershayim between two Hebrew letters is removed ('צה"ל' -> 'צהל').

### `remove_symbols_keeping_combining_marks_in_symbol_words`

**Base class:** `TextStep`

remove_symbols_keeping_combining_marks, keeping the marks of the percent word too.

remove_symbols writes ``%`` after a number as the language's word after the marks
of the text were set aside, so the marks of that word became spaces (hi ``50%`` ->
``50 प रत शत``). This step writes the word first: hi ``50%`` -> ``50 प्रतिशत``, like
the spoken ``पचास प्रतिशत``.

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

### `replace_currency_with_singular_after_one`

**Base class:** `TextStep`

Replace currency symbols with their words next to amounts, singular after 1.

Same as replace_currency, except that an amount of exactly 1 takes the singular
of ``operators.config.currency_symbol_to_singular_word`` ("$1" -> "1 dollar", as
"one dollar" and "1 dollar" are read), where replace_currency writes "1 dollars".
A symbol without a singular keeps the word of ``currency_symbol_to_word``.

### `restore_decimal_separator_with_word`

**Base class:** `RestoreStep`

Restore XDECIMALX placeholder with the language-specific decimal word.

### `restore_decimal_separator_with_word_or_separator`

**Base class:** `RestoreStep`

Restore XDECIMALX placeholder with the decimal word, or with the separator.

A language with no decimal word gets its own decimal separator back ("6.5"
and "6,5" both give "6.5" in a language that writes "."), where
restore_decimal_separator_with_word writes a space and the decimal reads as
two numbers ("6 5").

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

### `restore_fractions`

**Base class:** `TextStep`

Write each fraction placeholder as its numerator, a slash and its denominator
('xfrcxdxex' -> '3/4'). Runs last, so no later step can remove the slash.
Uses TextStep directly: the digits come from the placeholder.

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

### `restore_unit_decimal_with_word_or_separator`

**Base class:** `RestoreStep`

Restore ‡ placeholder with the decimal word, or with the separator.

A language with no decimal word gets its own decimal separator back
("9.8 m/s" stays "9.8 m/s"), as restore_decimal_separator_with_word_or_separator
does for the other decimals, where restore_unit_decimal_as_word writes "9 8".

### `restore_unit_slash`

**Base class:** `RestoreStep`

Restore † placeholder back to /.

### `spell_inserted_words_with_kept_letters`

**Base class:** `TextStep`

Write the words the restore steps insert with the letters the language keeps.

The restore steps write config values that earlier presets wrote folded, after
remove_diacritics ran (ro decimal word 'virgula'). In gladia-4, where
remove_diacritics_keeping_letters keeps ro 'ă', a spoken 'virgulă' keeps it too,
so ``operators.config.inserted_word_spellings`` maps the inserted word to that
spelling ('3,5' -> '3 virgulă 5', like 'trei virgulă cinci'). Whole words only.
None = step is skipped.

### `spell_oclock_word_as_written`

**Base class:** `TextStep`

Rewrite the other spellings of the o'clock word to it (en 'oclock' -> "o'clock").

Reads operators.config.oclock_spellings and operators.config.oclock_word, so that
convert_oclock_to_numeric_time, which runs next, reads "five oclock" as it reads
"five o'clock". No operation when either field is None.

### `split_dotted_codes_glued_to_letters`

**Base class:** `TextStep`

Read a dotted code glued to a letter as a code, not as a decimal.

'802.11n' is written '802 11n', so it meets '802-11n', '802 11n' and '802 11 n'
(all '802 11 n' once expand_alphanumeric_codes_keeping_digit_runs splits the
letter), where the decimal steps read it '802 coma 11n'. The shape of the code
is its whole test: three digits or more, a dot, two digits or more but not
exactly three, then one or two small letters ending the token. A decimal with a
unit ('2.4GHz', '3.5m', '12.5kg'), a number with a dot between thousands glued to
its unit ('100.000km') and a dotted number with no letter ('802.11') keep their
reading.

### `split_vulgar_fractions_from_whole_numbers`

**Base class:** `TextStep`

Write a vulgar fraction character as its digits and a slash, apart from a whole
number before it.

'29¾', '29 ¾' and '29 3/4' are written '29 3/4', and the fraction slash between
digits ('3⁄4') as '/': protect_fractions then holds '3/4' whole, so the three
spellings of one number give '29 3/4'. Runs before fold_compatibility_characters, whose NFKC
turns '29¾' into '293⁄4', where the whole number and the numerator can no longer
be told apart.

## Word Steps

### `apply_folded_word_replacements_keeping_standard_words`

**Base class:** `WordStep`

Apply single-word replacements written in natural spelling to the folded words.

Same table as apply_word_replacements_keeping_standard_words, with every key and
value folded like the text before the word stage (see ``fold_like_text``): a key
written with a capital, an accent or a "²" matches (es "núm", da "grøntsager",
"dB", "m²"), and a value never brings back an accent the text lost (es "etcétera"
-> "etcetera"), while it keeps the letters of the language (da "og så videre"). In
a language that keeps letters, a word no key matches as spelled is looked up in its
fully folded form, as the tables were written for gladia-3 (fi "mä" matches "ma"
-> "minä"). A key written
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

### `apply_word_replacements_matching_folded_words`

**Base class:** `WordStep`

Apply single-word replacements, matching each word in its fully folded form.

Reads the table of apply_word_replacements_keeping_standard_words (without the
entries that rewrite a letter or a standard word into another word). The word
tables are matched against words that remove_diacritics folded. In a language whose
letters remove_diacritics_keeping_letters keeps (``config.kept_letters``), a word is
replaced when its fully folded form matches, exactly as after remove_diacritics; a
word that no entry matches keeps its letters. Without kept letters it is
apply_word_replacements_keeping_standard_words.
