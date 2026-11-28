# Presets

A preset declares which steps run in each stage and in what order.

## Built-in

| Name | Package path | What it adds |
| --- | --- | --- |
| `gladia-3` | `normalization/presets/gladia-3.yaml` | The preset behind Gladia's published WER figures |
| `gladia-4` | `normalization/presets/gladia-4.yaml` | `gladia-3`, plus digit and spelled ordinals normalized to the same form (`premier` and `1re` → `1er`), and separate numbers kept apart (`July 4, 1976` → `july 4 1976`), clock times written one way (`12.30 Uhr`, `14h30`, `half past three` → `H:MM`), dotted dates and abbreviations read without a dot word, and e-mail addresses kept whole |

```python
load_pipeline("gladia-3", language="en")
```

### `gladia-4`

`gladia-4` is `gladia-3` with ordinals normalized alike, whether written with digits or spelled out. As in English (`first` and `1st` both give `1st`), both forms become the digits plus one suffix per language, glued to the digits:

| Language | Canonical form | Example |
| --- | --- | --- |
| French | `1er`, then `2e`, `3e`, … | `premier`, `première`, `1re`, `1ère` → `1er`; `deuxième`, `2ème`, `2nd` → `2e` |
| Danish, Norwegian, German | `1.` | `første`, `1ste`, `1.` → `1.`; `ersten`, `1ten`, `1.` → `1.` |
| English | unchanged (`1st`) | `first`, `1st` → `1st` |
| Swedish | `1:a`, `2:a`, then `3:e`, … (`:a` after 1 and 2 but not 11 and 12) | `första`, `1:a` → `1:a`; `tredje`, `3:e`, `3:a` → `3:e` |
| Dutch | `1e` | `eerste`, `1ste`, `1e` → `1e` |
| Spanish, Italian, Portuguese | `1º` (masculine and feminine) | `primero`, `primera`, `1º`, `1.º`, `1ª` → `1º` |

An ordinal is never a bare number, so it is not glued to a number next to it: da `den 1. 2 maj` gives `den 1. 2 maj` and en `the first 2 May` gives `the 1st 2 may` (`gladia-3`: `den 12 maj`, `the 12 may`). In English this also changes `eleventh 2000 and twelve` from `112012` to `11th 2012`.

| Language | Input | `gladia-3` | `gladia-4` |
| --- | --- | --- | --- |
| fr | `le premier mai` | `le premier mai` | `le 1er mai` |
| fr | `le 1er mai` | `le 1 e r mai` | `le 1er mai` |
| fr | `au 3e étage` | `au 3 e etage` | `au 3e etage` |
| da | `den første 2 maj` | `den 12 maj` | `den 1. 2 maj` |
| de | `am 1ten Mai` | `am 1 t e n mai` | `am 1. mai` |
| sv | `på 3:a våningen` | `pa 3 a vaningen` | `pa 3:e vaningen` |
| en | `the first 2 May` | `the 12 may` | `the 1st 2 may` |
| nl | `de 1ste mei` | `de 1 is het e mei` | `de 1e mei` |
| es | `el 1.º de mayo` | `el 1 o de mayo` | `el 1º de mayo` |

Words that are also something else stay words: sv `andra` and no `andre` (also "other"), fr `seconde`, es `segundo` and `cuarto`, it `secondo` and `prima`, pt `segundo` and `segunda`, de `Erstens`. A number followed by a period is read as an ordinal in Danish, Norwegian and German only when another word follows it (`am 1. Mai`), not at the end of the text (`Ich habe 3.` → `ich habe 3`). 
#### Separate numbers stay apart

`gladia-3` removes every space between two digit groups, so two numbers that stand next to each other become one number that nobody said. `gladia-4` joins digit groups only when they make one number:

- A comma or a sentence end followed by a space, a hyphen or dash, a slash, a colon and an apostrophe between two numbers keep them apart (`July 4, 1976`, `2-3 days`, `3-0`, `3/4`, `05/02/2024`, `2:1`, `5'10`): ranges, scores, ratios, fractions and dates keep their parts as separate tokens. A hyphen between exactly two groups always keeps them apart (`500-1000`, `555-1234` → `555 1234`), unless an area code in parentheses comes just before (`(619) 981-0181`). Three groups or more joined by hyphens that are not a date are one number: a phone number or a code (`555-123-4567`).
- Digit groups separated by spaces only are joined when they are three groups or more (a number dictated digit by digit or in pairs: `one two three four` → `1234`, `06 12 34 56 78` → `0612345678`), two groups the first of which starts with a zero or a phone plus (`zero six` → `06`), or a number with a thousands space in a language that writes one (fr `10 000` → `10000`). Two other numbers side by side stay apart, whether written as digits (`in 2020 50 people`) or spoken (`two three days` → `2 3 days`, de `zwanzig dreißig Euro` → `20 30 euro`). A year said in two pairs is one year: in Danish, German, Dutch, Norwegian and Swedish, a word of 10 to 20 followed by a compound word of 21 to 99 (de `neunzehn vierundachtzig`, da `nitten fireogfirs`, nl `negentien vierentachtig`, sv `nitton åttiofyra` → `1984`), as English already reads `nineteen eighty four`. A range keeps its word or mark between the numbers (`zwanzig bis dreißig` → `20 bis 30`, `20-30` → `20 30`), and a round second number is not a year (`zwanzig dreißig Euro` → `20 30 euro`).
- A comma between spoken digit words keeps them apart, as it does between digits: `one, two, three` and `1, 2, 3` → `1 2 3` (`gladia-3`: `123` and `one23`). In English, a `1` next to another number across a comma, a hyphen, a slash, a colon, `and` or `to` is a digit, typed or spoken (`one to one` and `1 to 1` → `1 to 1`); a lone `1` is written `one` as in `gladia-3`, typed or spoken (`I have 1 dog` and `I have one dog` → `i have one dog`).
- A run of digit words that starts on the unit of a compound number is read with that compound: `fifty-three zero zero` → `5300` (`gladia-3`: `50300`).
- A number written with commas or dots between its groups is read whole, by one rule for every language: with both separators, the last one is the decimal separator (`1,234.56`, `1.234,56`); one separator repeated between groups of three digits separates thousands (`$1,200,000,000`); a lone comma before exactly three digits separates thousands (`1,000 pesos` → `1000 pesos`), unless the number starts with 0 (`0,125`); commas between three short groups are a list (`1,2,3` → `1 2 3`). An IP address keeps all its groups (`192.168.1.1`). A comma between two single digits stays a decimal (`3,4`), even before `y 5`.

| Language | Input | `gladia-3` | `gladia-4` |
| --- | --- | --- | --- |
| en | `He was born on July 4, 1976.` | `he was born on july 41976` | `he was born on july 4 1976` |
| en | `I was born in 1984. Nineteen people came.` | `i was born in 198419 people came` | `i was born in 1984 19 people came` |
| en | `It takes 2-3 days.` | `it takes 23 days` | `it takes 2 3 days` |
| en | `in 2020 50 people died` | `in 202050 people died` | `in 2020 50 people died` |
| es | `3/4` | `34` | `3 4` |
| en | `05/02/2024` | `05022024` | `05 02 2024` |
| da | `to tre gange` | `23 gange` | `2 3 gange` |
| en | `Call 06 12 34 56 78.` | `call 0612345678` | `call 0612345678` |
| en | `Call 555-123-4567.` | `call 5551234567` | `call 5551234567` |
| fr | `10 000 personnes` | `10000 personnes` | `10000 personnes` |
| fr | `cinquante-trois zéro zéro` | `50300` | `5300` |
| en | `$1,200,000,000` | `1200000 dollars 000` | `1200000000 dollars` |
| es | `192.168.1.1` | `192168 punto 1 punto 1` | `192 punto 168 punto 1 punto 1` |
| es | `cuesta 1,000 pesos` | `cuesta 1 coma 000 pesos` | `cuesta 1000 pesos` |
| es | `$1,234.56` | `1 coma 234 dólares 56` | `1234 coma 56 dólares` |
| en | `1.234,56` | `1 point 23456` | `1234 point 56` |

Every other output is the same as `gladia-3`, except where a digit collapse glued two numbers that other steps left side by side (`12 Millionen` → `12 1000000` instead of `121000000`; `5 + 5` → `5 5` instead of `55`).

#### Clock times, dates, dots and e-mail addresses

One canonical form per clock time in every language: `H:MM`, the hour without a leading zero and the minutes on two digits. A whole hour keeps its `:00` (`8:00`), as `gladia-3` writes `ten o'clock` → `10:00`; a word written after the time goes (de `12:30 Uhr` → `12:30`, nl `uur`, es `h`), so every written form of one time meets.

- A whole hour after a clock time word or a preposition is one time whatever its form: with an hour word (fr `à 8 heures`, `à 8h`, `à huit heures`; de `um 8 Uhr`, `um acht Uhr`; nl `om 8 uur`; en `at eight o'clock`), with `.00` (`um 8.00`), as `8:00`, or alone after a word that only marks a clock time (es `a las ocho`, `a la una`; it `alle otto`, `all'una`; pt `às oito`; da `klokken otte`; sv `klockan åtta`; no `klokka åtte`; fi `klo 8`) → `8:00`. Without a preposition an hour word stays as typed (`pendant 8 heures`, `8 Stunden`, `8 Uhr morgens`). `en at eight`, with no hour word, is not read.
- A range of hours reads both ends: after a word that opens it (fr `de`, `entre`; de `von`, `zwischen`; nl `van`; es `de`, `de las`; it `dalle`; pt `das`; en `from`, `between`; da, no `fra`; sv `från`) and before a word that closes it (`à`, `bis`, `tot`, `a`, `alle`, `às`, `to`, `til`, `till`), `de 9h à 17h` → `de 9:00 a 17:00`, `von 9 bis 17 Uhr` → `von 9:00 bis 17:00`. With no hour word, minutes or word after it, only at the end of a sentence and when it wraps round the clock or ends on an afternoon hour (`from 9 to 5`, `fra 9 til 17`): `de 3 à 4 ans`, `from 1 to 10` stay numbers.
- Named hours after a preposition are whole hours: fr `midi`, `minuit`; en `noon`, `midnight`; de `Mitternacht`; nl `middernacht`; es `mediodía`, `medianoche`; it `mezzogiorno`, `mezzanotte`; pt `meio-dia`, `meia-noite` → `12:00`, `0:00` (`à midi et demi` → `à 12:30`). Elsewhere they stay words (`le Midi`). es, it `una`, pt `uma`, fr `une` are the hour 1 only right after a clock time word (`a la una`), never an article after a time (`às 3 uma pessoa` → `as 3:00 uma pessoa`).

- An hour of 0-23 and two-digit minutes joined by a dot are a time next to a word that marks a clock time (de `Uhr`; nl `uur`; da `kl.`, `klokken`; sv `klockan`; no `klokka`; fi `klo`; it `alle`; es `las`, `h`; pt `às`), unless an amount follows (`klokken 5.25 procent`). A preposition that also comes before amounts and years (de `um`, `bis`; nl `om`; fr `à`; en `at`) does not make a dotted number a time (`um 2.50 Meter`). Elsewhere a dot before one or two digits that end the number is a decimal in every language (`3.5 Prozent` → `3 komma 5 prozent`, see #53).
- An hour and minutes around an hour word are a time, digits or words (`14h30`, `14 heures 30`, `quatorze heures trente` → `14:30`; nl `14u30` → `14:30`; de `zwölf Uhr dreißig` → `12:30`).
- Spoken minutes with a fixed meaning are read: after the hour, next to a clock time word or an hour word (fr `et quart`, `et demie`, `moins le quart`; es `y media`, `y cuarto`, `menos cuarto`; it `e mezza`, `e un quarto`, `meno un quarto`; pt `e meia`, `e um quarto`); before the hour (en `half past`, `quarter past`, `quarter to`; de `viertel nach`, `viertel vor`; nl `kwart over`, `kwart voor`; da, no, sv `kvart over`/`över`, `kvart i`/`på`), and `halb`, `half`, `halv` after a clock time word only (`um halb zehn` → `um 9:30`). An hour and minutes said as words after a clock time word are a time (da `klokken nitten tredive` → `klokken 19:30`); after a preposition, a clock hour of 1-12 only, so a year said in two pairs stays a year (en `at eight thirty` → `at 8:30`, de `ab zwanzig fünfundzwanzig` → `ab 2025`), and en `five o clock` → `5:00`.
- A number before `am`/`pm` is a time only with an hour of 1-12 and minutes of 00-59 (`in 2020 am I right` keeps its year).
- Three dotted digit groups that form a valid date (`D.M.YYYY`, `DD.MM.YY`) are a date, kept apart like `24/12/2023`; five or more dotted groups of two digits are a phone number, joined like `06 12 34 56 78`. The dot word is written in domains, file names, IP addresses and versions only: a dotted abbreviation loses its dots (`a.k.a.`, `t.ex.`, `G.m.b.H.`), and two words joined by a dot are a sentence end unless the second is a domain ending or a file extension (`home.Then` → `home then`, `example.com` → `example dot com`).
- An e-mail address does not take the full stop after it, and is read as one token: capitals and digits are not spelled out (`JOHN.DOE@EXAMPLE.COM` → `john dot doe at example dot com`, `john123@example.com` → `john123 at example dot com`). The dot word at the end of a sentence is kept (`il fait le point`).

| Language | Input | `gladia-3` | `gladia-4` |
| --- | --- | --- | --- |
| de | `12.30 Uhr` | `1230 uhr` | `12:30` |
| fr | `à 8 heures` / `à 8h` / `à 8:00` | `a 8 heures` / `a 8 h` / `a 8:00` | `a 8:00` |
| es | `a las ocho` / `a las 8:00` | `a las 8` / `a las 8:00` | `a las 8:00` |
| fr | `à midi` | `a midi` | `a 12:00` |
| de | `um 09:30 Uhr` | `um 09:30 uhr` | `um 9:30` |
| de | `um halb zehn` | `um halb 10` | `um 9:30` |
| fr | `il est 14h30` | `il est 14 h 30` | `il est 14:30` |
| fr | `à huit heures et quart` | `a 8 heures et quart` | `a 8:15` |
| es | `a las tres y media` | `a las 3 y media` | `a las 3:30` |
| en | `half past three` | `half past 3` | `3:30` |
| en | `in 2020 am I right` | `in 20:20 am i right` | `in 2020 am i right` |
| de | `am 24.12.2023` | `am 24 punkt 12 punkt 2023` | `am 24 12 2023` |
| fr | `06.12.34.56.78` | `06 point 12 point 34 point 5678` | `0612345678` |
| en | `I went home.Then I slept` | `i went home dot then i slept` | `i went home then i slept` |
| sv | `t.ex.` | `t punkt ex` | `t ex` |
| en | `write to john@example.com. Thanks` | `write to john at example dot com dot thanks` | `write to john at example dot com thanks` |
| fr | `il fait le point` | `il fait le` | `il fait le point` |

## Custom preset

```yaml
name: my-preset-v1

stages:
  text_pre:
    - protect_email_symbols
    - expand_contractions
    - casefold_text
    - remove_symbols
    - remove_diacritics

  word:
    - apply_word_replacements

  text_post:
    - restore_email_at_symbol_with_word
    - restore_email_dot_symbol_with_word
```

```python
from normalization import load_pipeline

pipeline = load_pipeline("path/to/my-preset.yaml", language="en")
```

## Rules

- Step names must match a registered step's `name` attribute — see [Step reference](reference/steps.md)
- List order = execution order
- Every `protect_*` in `text_pre` needs a matching `restore_*` in `text_post` (validated at load)
- **Published presets are immutable** — change behavior by shipping a new versioned file, never by editing an existing one
