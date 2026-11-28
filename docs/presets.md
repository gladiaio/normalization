# Presets

A preset declares which steps run in each stage and in what order.

## Built-in

| Name | Package path | What it adds |
| --- | --- | --- |
| `gladia-3` | `normalization/presets/gladia-3.yaml` | The preset behind Gladia's published WER figures |
| `gladia-4` | `normalization/presets/gladia-4.yaml` | `gladia-3`, plus digit and spelled ordinals normalized to the same form (`premier` and `1re` → `1er`), separate numbers kept apart (`July 4, 1976` → `july 4 1976`), symbols, apostrophes and Unicode forms read the same in every spelling (`20 °C` → `20 degres celsius`, `Ankara'da` → `ankarada`), the letters of each language kept (`schön` ≠ `schon`), hyphenated compounds closed (`e-mail` → `email`) and amounts of money written in one form (`15 €`, `€15`, `15 EUR` and `quinze euros` → `15 euros`) |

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
| sv | `på 3:a våningen` | `pa 3 a vaningen` | `på 3:e våningen` |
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

Every other output is the same as `gladia-3`, except where a digit collapse glued two numbers that other steps left side by side (`12 Millionen` → `12 1000000` instead of `121000000`).

#### Symbols, apostrophes and Unicode forms

`gladia-4` reads a symbol, an apostrophe or a Unicode variant the same way in every spelling:

- **Compatibility characters** are folded (NFKC) before any other step, so fullwidth digits and punctuation, ligatures, superscripts and signs read like their plain spelling (`１４：３０` → `14:30`, `№ 5` → `no 5`, `m²` → `m 2` like `m2`). The ordinal signs `º` and `ª` are kept.
- **Placeholders** that the pipeline uses internally (`§`, `†`, `‡`, `¤`, `¶`, `XPLUSX`...) are removed from the input before any step runs, so a section sign is a symbol like any other (`§ 5` → `5`, never `: 5`).
- **An apostrophe between two letters** is removed without a space, after the contractions a language expands (`it's` → `it is`): tr `Ankara'da` → `ankarada`, uk `п'ять` → `пять`, de `geht's` → `gehts`, en `John's` → `johns`. After an elided word that the language lists (fr `l' d' j' qu' jusqu'`…, it `l' dell' all' quest'`…, ca `l' d'`…, pt `d'`), it is a space, since the elided word is a word of its own: fr `l'avion` → `l avion`, it `dell'anno` → `dell anno`. `'`, `’`, `‘`, `ʼ` and `` ` `` are the same character. An apostrophe around a word (a quote) is a space.
- **Turkish** lowers `I` to `ı` and `İ` to `i`, and keeps `ı` and `i` apart (`Irak` and `ırak` → `ırak`; `İstanbul` → `istanbul`).
- **Combining marks** are removed only on Latin, Greek, Cyrillic, Hebrew and Arabic letters, and the output is composed (NFC): kana voicing marks, Indic vowel signs and Russian `й` are kept, and Hangul is not decomposed into jamo (`한국` stays 2 characters).
- **Degrees** are read with or without a space and with the plural after any number but 1 (`20 °C`, `20°C`, `20 ºC` and `20 degrés Celsius` → `20 degres celsius`; `1 °C` → `1 degre celsius`). In Italian, Spanish and Portuguese a `°` glued to a number and followed by a word is the ordinal sign (`il 1° maggio` → `il 1º maggio`).
- **Arithmetic signs** are read with the language's words: `+`, `×`, `÷`, `−` between two numbers (`5 + 5` → `5 plus 5`), a minus sign before a number (`-5 °C` → `minus 5 degrees celsius`), and `>`, `<`, `≥`, `≤`, `±`, `~` before one (`>50` → `greater than 50`). A hyphen between two numbers stays a range.
- **The plus word** becomes `+` only before a dictated phone number (two groups and three digits or more: `plus three three one...`); elsewhere it stays a word (`two plus two` → `2 plus 2`, fr `en plus cinq personnes` → `en plus 5 personnes`).
- **Signs in names** are read: `&` with the language's `and` (`R&D` → `r and d`, de `Müller & Söhne` → `muller und sohne`), a `+` glued to the end of a word (`Canal+` → `canal plus`, `C++` → `c plus plus`), and English `#` after a letter (`C#` → `c sharp`).
- **Chinese and Japanese** lose every space between two of their characters, the ones punctuation leaves included (`東京、大阪` → `東京大阪`). A space next to a Latin word or a number is kept.

| Language | Input | `gladia-3` | `gladia-4` |
| --- | --- | --- | --- |
| de | `gemäß § 5 Abs. 2 BGB` | `gemass : 5 abs 2 b g b` | `gemäss 5 abs 2 b g b` |
| tr | `Türkiye'nin 81 ili` | `turkiye nin 81 ili` | `türkiyenin 81 ili` |
| uk | `обʼєкт` / `об'єкт` | `обʼєкт` / `об єкт` | `обєкт` |
| tr | `Irak ve ırak` | `irak ve ırak` | `ırak ve ırak` |
| fr | `il fait 20 °C` | `il fait 20 c` | `il fait 20 degres celsius` |
| fr | `il fait -5 degrés` | `il fait 5 degres` | `il fait moins 5 degres` |
| en | `two plus two is four` | `2 +2 is 4` | `2 plus 2 is 4` |
| en | `I code in C++ and C#` | `i code in c and c` | `i code in c plus plus and c sharp` |
| ja | `１４：３０に` | `1430に` | `14:30に` |
| ko | `한국` | 6 code points | 2 code points |
| ja | `東京、大阪、京都` | `東京 大阪 京都` | `東京大阪京都` |

#### Letters kept per language, hyphenated compounds

`gladia-3` removes every accent in every language, so different words become one (`schön` and `schon`, da `hår` and `har`, vi `bán`, `bạn`, `bàn` and `ban`). `gladia-4` keeps the letters with a mark that a language's alphabet counts as letters of their own, and folds the marks that are optional accents:

| Language | Letters kept | Folded |
| --- | --- | --- |
| vi | every vowel with its tone, `ă â ê ô ơ ư đ` | none |
| da, no | `æ ø å` | other accents (`é`) |
| sv, fi | `å ä ö` | other accents (`é`, `š`) |
| de | `ä ö ü` | other accents; `ß` is written `ss` |
| tr | `ç ğ ı ö ş ü` | the circumflex (`â î û`): `kâr` is `kar` |
| ro | `ă â î ș ț` (cedilla `ş ţ` written `ș ț`) | none |
| pl | `ą ć ę ł ń ó ś ź ż` | none |
| cs | `á č ď é ě í ň ó ř š ť ú ů ý ž` | none |
| hu | `á é í ó ö ő ú ü ű` | none |
| es | `ñ`: `año` is not `ano` | the accents (`él habló` is `el hablo`) |
| fr, it, pt, en, nl, ar and the other languages | none | every accent, as in `gladia-3` (`mangé` is `mange`, `ç` is `c`) |

A symbol word stored in folded form for earlier presets has its own spelled word in `gladia-4` (no `>` → `større enn`, ro decimal word `virgulă`), so a typed sign meets the spoken word. The filler lists and word tables of these languages are written in folded form: a word still matches them in its folded form, exactly as in `gladia-3`, and keeps its letters when nothing matches.

A hyphen between two letters is still a space (`well-known` and `well known` meet, `Jean-Pierre` and `Jean Pierre`, and Portuguese and Romanian clitics stay apart), except in the compounds a language spells both with a hyphen and closed, which are written closed: after a listed prefix (`e-mail` → `email`, fr `micro-ondes` → `microondes`, en `non-profit` → `nonprofit`), in a listed compound (`week-end` → `weekend`, `good-bye` → `goodbye`, `T-shirt` → `tshirt`, de `Make-up` → `makeup`), and German gender-inclusive forms (`Kund*innen`, `Kund:innen`, `Kund_innen` → `kundinnen`).

| Language | Input | `gladia-3` | `gladia-4` |
| --- | --- | --- | --- |
| de | `schön und schon` | `schon und schon` | `schön und schon` |
| vi | `bán bạn bàn ban` | `ban ban ban ban` | `bán bạn bàn ban` |
| da | `hår` | `har` | `hår` |
| ro | `ţară şi țară și` | `tara si tara si` | `țară și țară și` |
| fr | `il a mangé` | `il a mange` | `il a mange` |
| en | `e-mail` | `e mail` | `email` |
| fr | `le week-end` | `le week end` | `le weekend` |
| de | `Kund*innen` | `kund innen` | `kundinnen` |

### Amounts of money

`gladia-4` writes an amount of money in one form, whichever way it is written or said:

- A currency symbol or ISO code next to an amount becomes the language's word after the whole amount, with or without a space, before or after the amount: `15 €`, `15€`, `€ 15`, `€15`, `15 EUR` and `quinze euros` give `15 euros`. The symbols of other currencies (`₹`, `₩`, `₫`, `₪`, `₺`, `₴`, `R$`, `A$`, `Rs.`) and the language's own (da `kr.`, pl `zł`) are read too. A language with no word for a currency writes its code in lowercase (`500 ₽` → `500 rub`). A symbol with no amount is still removed.
- The word is the language's own, in the singular after 1 and in the form the language says after any other number (`£5` → sv `5 pund`, fi `5 €` → `5 euroa`, de `100 €` → `100 euro`, `1€` → `1 euro`). A language whose word takes more forms than two (ar, pl, cs) writes one form after every number but 1.
- Cents are written after the currency word, as they are said: `5,50 €`, `€ 5,50`, `15€50`, `cinq euros cinquante` and `5 euros et 50 centimes` give `5 euros 50`; an amount under 1 is said in cents (`$0.99` → `99 cents`). Other decimals stay a decimal (`1,5 €` → `1 virgule 5 euros`), and a decimal before a scale word is that number (`$1.2 billion` and `one point two billion dollars` → `1200000000 dollars`).
- A currency word that is also an ordinary word (en `real`, `won`, fr `livre`, `franc`) is read as money only when a symbol or code is written (`the 3 real problems` is left as it is).

| Language | Input | `gladia-3` | `gladia-4` |
| --- | --- | --- | --- |
| fr | `ça coûte 15 €` | `ca coute 15` | `ca coute 15 euros` |
| fr | `cinq euros cinquante` | `5 euros 50` | `5 euros 50` |
| es | `3,50 €` | `3 coma 50` | `3 euros 50` |
| de | `£50` | `50 pounds` | `50 pfund` |
| sv | `£5` | `5 pounds` | `5 pund` |
| fi | `$5` | `5 dollars` | `5 dollaria` |
| nl | `€ 5,50` | `5 euro komma 50` | `5 euro 50` |
| pt | `R$100` | `r 100 dolar` | `100 reais` |
| en | `100 USD` | `100 u s d` | `100 dollars` |
| en | `₹500` | `500` | `500 rupees` |
| da | `fem dollars` | `5 dollars` | `5 dollar` |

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
