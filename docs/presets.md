# Presets

A preset declares which steps run in each stage and in what order.

## Built-in

| Name | Package path | What it adds |
| --- | --- | --- |
| `gladia-3` | `normalization/presets/gladia-3.yaml` | The preset behind Gladia's published WER figures |
| `gladia-4` | `normalization/presets/gladia-4.yaml` | `gladia-3`, plus digit and spelled ordinals normalized to the same form (`premier` and `1re` → `1er`), separate numbers kept apart (`July 4, 1976` → `july 4 1976`), words in capitals and Roman numerals read as words and numbers (`NASA` → `nasa`, `Louis XIV` → `louis 14`), English contractions, word tables, signs, `and` and amounts of one read as said (`it's been` → `it has been`, `Main St.` → `main street`, `five and six` → `5 and 6`, `one dollar` → `1 dollar`), symbols, apostrophes and Unicode forms read the same in every spelling (`20 °C` → `20 degres celsius`, `Ankara'da` → `ankarada`), the letters of each language kept (`schön` ≠ `schon`), hyphenated compounds closed (`e-mail` → `email`), amounts of money written in one form (`15 €`, `€15`, `15 EUR` and `quinze euros` → `15 euros`), clock times written one way (`12.30 Uhr`, `14h30`, `half past three` → `H:MM`), dotted dates and abbreviations read without a dot word and e-mail addresses kept whole, Dutch letters, standard words and short forms kept apart (`vitamine K`, `u`, `foto's`), Spanish abbreviations and spelled numbers read in more cases, Danish, Swedish, Norwegian and Finnish standard words kept and compound numbers read (`jeg vil ha det`, `nitten hundrede og halvfems` → `1990`), Arabic numbers read with the words around them, only hesitation sounds removed as fillers (`euhhh`, `øh`), never a word (`bueno`, `halt`, `yeah`), German, French, Italian, Portuguese and Romanian standard words kept and numbers read in context (`eines`, `Monsieur` → `monsieur`, `l'otto marzo` → `l 8 marzo`, `la opt și treizeci` → `la 8:30`), regional language codes read as their language (`en-US` → `en`), and replacement tables matched in the spelling of the text (`etc.` → `etcetera`) |
| `gladia-5` | `normalization/presets/gladia-5.yaml` | `gladia-4`, plus a thousands space read as one number in every language (`40 000` → `40000`), a fraction written with its slash in every spelling (`29¾`, `29 ¾`, `29 3/4`, `29 3 / 4`, `twenty-nine and three quarters` → `29 3/4`), a dotted code read as a code (`802.11n` → `802 11 n`), a dotted clock time read after a time preposition (nl `om 11.35` → `om 11:35`, `rond 12 uur` → `rond 12:00`), a number followed by a full stop read as a sentence end before a new sentence (da `i 1976. Det var` → `i 1976 det var`), the spellings of one unit read alike (da `km/h` and `km/t`), Portuguese nouns kept in the spelling they are written with (`a equipe`, `era equipe`), a decimal kept as a decimal in a language with no decimal word (`6,5` and `6.5` → `6.5`, where `gladia-4` writes `6 5`), invisible format characters removed (`\u200f`, zero-width space, soft hyphen), the two seats of an Arabic hamza before `و` read alike (`مسئول`, `مسؤول`), and the language modules added after `gladia-4`: Russian, Hebrew, Hindi, Bengali, Japanese |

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
| Spanish, Italian, Portuguese | `1º` (masculine and feminine) | `primero`, `primera`, `1º`, `1.º`, `1ª` → `1º`; `vigésimo primero`, `vigesimoprimera`, `21.º` → `21º` |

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

Apart from the changes below, every other output is the same as `gladia-3`, except where a digit collapse glued two numbers that other steps left side by side (`12 Millionen` → `12 1000000` instead of `121000000`; `5 + 5` → `5 5` instead of `55`).

#### Codes, capitals and Roman numerals

- A word in capitals is a word: it is lowercased like any other, never spelled out letter by letter, so `NASA`, `Nasa` and `nasa` meet, and a text in capitals reads as the same text in small letters (`I AM HERE` → `i am here`). An acronym written with periods is one word too, whatever its length (`S.N.C.F.` → `sncf`, `U.S.` → `us`).
- A token that mixes letters and digits is split where letters meet digits, and only there, whatever the case of its letters: `5km` and `5 km` → `5 km`, `1min30` → `1 min 30`, `covid19` → `covid 19`, `MP3` and `mp3` → `mp 3`, `AF447` and `AF 447` → `af 447`. A code whose letters and digits alternate stays spelled out (`A1B2` → `a 1 b 2`). Ordinals, fractions (`2½`) and e-mail addresses are left whole.
- A Roman numeral is read only in capitals, from `II` to `MMMCMXCIX`, so a word in small letters is never a numeral (da `vi`, cs `v`). After a numeral noun or a regnal name of the language, it is always read, one letter long too, in a text in capitals too (`chapitre V` → `chapitre 5`, `acte III, scène I`, `Henri V`, `Jean-Paul II`, `WORLD WAR II` → `world war 2`, `KAPITEL VI` → `kapitel 6`). Elsewhere, a numeral of two letters or more made of `I`, `V` and `X` is read (`el siglo XXI` → `el siglo 21`) unless it is a word of the language (es `VI A TU HERMANO`, it `VI HO VISTO`); one holding `L`, `C`, `D` or `M` from four letters (`Super Bowl LVIII` → `super bowl 58`; `CD`, `CV`, `MIX` stay words); a single letter only with an ordinal suffix (`le Ve siècle` → `le 5e siecle`). Any other single letter stays a letter (`Malcolm X`, `vitamin C`, `the letter V`). A numeral is read as its digits are (fr `XXe` as `20e`, ro `XX-lea` as `20-lea`, de `XX.` as `20.`).
- English leaves chat abbreviations and slang as written when they can be a word, an acronym or a single letter (`500 BC` → `500 bc`, `SOS` → `sos`, `U` → `u`, `the garden shed` → `the garden shed`, `he lets me` → `he lets me`), where `gladia-3` rewrites them (`500 because`, `so is`, `you`, `she would`, `let us`). Contractions and slang that cannot be a word are still expanded (`don't` and `dont` → `do not`, `gonna` → `going to`, `lemme` → `let me`).
- A regnal number is written the way the language says it, so the numeral and the spoken form meet: as an ordinal in English, German, Dutch, Danish, Swedish and Norwegian (`Henry V`, `Henry the Fifth` and `Henry 5th` → `henry 5th`; de `Ludwig XIV.` and `Ludwig der Vierzehnte` → `ludwig 14.`; sv `Karl XII` and `Karl den tolfte` → `karl 12:e`; da `Christian X` and `Christian den tiende` → `christian 10.`), the article between the name and the ordinal dropped; as an ordinal up to ten and a cardinal above in Spanish, Italian and Portuguese (`Felipe VI` and `Felipe sexto` → `felipe 6º`, `Alfonso XIII` and `Alfonso trece` → `alfonso 13`); as a cardinal except the first in French (`Louis XIV` and `Louis quatorze` → `louis 14`, `François Ier` and `François premier` → `francois 1er`); as a cardinal in Romanian and Finnish (ro `Carol I` and `Carol întâi` → `carol 1`, fi `Kaarle XII` and `Kaarle kahdestoista` → `kaarle 12`). This applies only after a regnal name of the language's list.
- `v` is glued to a number only when the number has a dot, as a version (`v 2.0` → `v2 point 0`); otherwise it is a word (cs `v 5 hodin`, `2 v 2`).

| Language | Input | `gladia-3` | `gladia-4` |
| --- | --- | --- | --- |
| en | `I AM HERE AND IT IS FINE` | `i a m h e r e a n d i t i s f i n e` | `i am here and it is fine` |
| fr | `la NASA` | `la n a s a` | `la nasa` |
| fr | `la S.N.C.F.` | `la s n c f` | `la sncf` |
| pl | `Mam 10km do domu i 10 km do pracy.` | `mam 10 k m do domu i 10 km do pracy` | `mam 10 km do domu i 10 km do pracy` |
| de | `3mal` | `3 m a l` | `3 mal` |
| en | `flight AF447` | `flight a f 447` | `flight af 447` |
| fr | `Louis XIV` | `louis x i v` | `louis 14` |
| es | `el siglo XXI` | `el siglo x x i` | `el siglo 21` |
| fr | `chapitre V` | `chapitre 5` | `chapitre 5` |
| en | `WORLD WAR II` | `w o r l d w a r 2` | `world war 2` |
| en | `Malcolm X` | `malcolm x` | `malcolm x` |
| en | `Henry V` / `Henry the Fifth` | `henry 5` / `henry the 5th` | `henry 5th` / `henry 5th` |
| es | `Felipe VI` / `Felipe sexto` | `felipe 6` / `felipe sexto` | `felipe 6º` / `felipe 6º` |
| da | `vi går hjem` | `6 gar hjem` | `vi går hjem` |
| cs | `Bydlím v Praze.` | `bydlim 5 praze` | `bydlim v praze` |
| cs | `v 5 hodin` | `v5 hodin` | `v 5 hodin` |
| en | `500 BC` | `500 b e c a u s e` | `500 bc` |
| en | `the garden shed is old` | `the garden she would is old` | `the garden shed is old` |

#### English contractions, tables and numbers

- `'s` is read `has` and `'d` `had` before a participle only those take, so the contracted and the expanded forms meet (`it's been` and `it has been` → `it has been`, `he'd gone` → `he had gone`, `you'd better` → `you had better`). Before any other word they stay `is` and `would` (`it's called`, `it's made of wood`, `I'd need`, `he'd come`). `oclock` reads as `o'clock` (`five oclock` → `5:00`).
- The word table no longer makes two different words equal: `can't` → `cannot`, never `could not`; `talk`, `solution`, `peoples`, `tonnes`, `pound`, `because` and `telephone` stay as said, and `cuz` meets `because`. `all right` and `alright` meet as `all right`, also before a hyphenated word (`all right-handed`). The one-off phrase entries are gone (`fire fire`).
- `St` is `saint` before a capitalised name (`St. Paul`, `St.Louis`) and `street` after a capitalised name or a number (`Main St.`, `10 Downing St`, `42nd St`); before a name wins. `Rep`, `Gen`, `Gov`, `Col`, `Hon` and `Pres` are expanded only before a capitalised name (`Gen. Patton` → `general patton`, but `Gen Z`, `a rep`, `.gov` stay). `No.` before a number is `number` (`No. 1` → `number one`). A text without capitals gives nothing to read: `st paul` stays `st paul`.
- `minus`, `negative` and `positive` before a number stay words (`it is minus two` → `it is minus 2`, `tested positive five days ago` → `tested positive 5 days ago`); `point` before a number is a decimal mark, except after a word that makes it the noun (`at this point two people`, `my point one`, `West Point`): `two point five` → `2 point 5`, and `point five`, `.5`, `0.5` and `zero point five` all give `0 point 5`.
- `and` joins only the parts of one number (`one hundred and five` → `105`, `two thousand and twelve` → `2012`); between two numbers it stays a word, as typed (`five and six` and `5 and 6` → `5 and 6`, `chapters one, four and seven` → `chapters 1 4 and 7`, `one hundred and two hundred` → `100 and 200`). A number word hyphenated to the next word is read apart from it (`a three-year-old` → `a 3 year old`, `twenty-one-year-old` → `21 year old`).
- A 1 in a decimal or an amount is a digit, typed or spoken (`one point five` and `1.5` → `1 point 5`; `one dollar`, `1 dollar` and `$1` → `1 dollar`; `one percent` and `1%` → `1 percent`; `£1` → `1 pound`). A number followed by a currency word is an amount, so `5 pound`, `five pounds` and `£5` meet as `5 pounds`, and a scale after a currency amount is read (`$1M`, `$1 million` and `one million dollars` → `1000000 dollars`). A lone 1 is still written `one` (`I have 1 dog` → `i have one dog`, `No. 1` → `number one`).

| Language | Input | `gladia-3` | `gladia-4` |
| --- | --- | --- | --- |
| en | `it's been a long day` | `it is been a long day` | `it has been a long day` |
| en | `he'd gone home` | `he would gone home` | `he had gone home` |
| en | `five oclock` | `5 of the clock` | `5:00` |
| en | `I can't swim` | `i could not swim` | `i cannot swim` |
| en | `we need to talk` | `we need to talked` | `we need to talk` |
| en | `on Main St.` | `on main saint` | `on main street` |
| en | `gen z` | `general z` | `gen z` |
| en | `it is minus two outside` | `it is 2 outside` | `it is minus 2 outside` |
| en | `at this point two people left` | `at this 2 people left` | `at this point 2 people left` |
| en | `five and six` | `56` | `5 and 6` |
| en | `one point five` | `15` | `1 point 5` |
| en | `I gave him one dollar` | `i gave him one` | `i gave him 1 dollar` |
| en | `1% of the people` | `one% of the people` | `1 percent of the people` |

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
| de | `gemäß § 5 Abs. 2 BGB` | `gemass : 5 abs 2 b g b` | `gemäss 5 abs 2 bgb` |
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

#### Amounts of money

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

#### Clock times, dates, dots and e-mail addresses

One canonical form per clock time in every language: `H:MM`, the hour without a leading zero and the minutes on two digits. A whole hour keeps its `:00` (`8:00`), as `gladia-3` writes `ten o'clock` → `10:00`; a word written after the time goes (de `12:30 Uhr` → `12:30`, nl `uur`, es `h`), so every written form of one time meets.

- A whole hour after a clock time word or a preposition is one time whatever its form: with an hour word (fr `à 8 heures`, `à 8h`, `à huit heures`; de `um 8 Uhr`, `um acht Uhr`; nl `om 8 uur`; en `at eight o'clock`), with `.00` (`um 8.00`), as `8:00`, or alone after a word that only marks a clock time (es `a las ocho`, `a la una`; it `alle otto`, `all'una`; pt `às oito`; da `klokken otte`; sv `klockan åtta`; no `klokka åtte`; fi `klo 8`; ro `la ora opt`) → `8:00`. A bare hour after a preposition is not read: fr `à huit`, en `at eight`, ro `la opt` stay numbers, as `la` also comes before counts, scores and house numbers (`am ajuns la 3`, `locuiesc la 8`). In Romanian the quantities said like a time stay numbers (`la opt zece oameni`, `la 8.30 lei`, `a crescut la trei și jumătate`). Without a preposition an hour word stays as typed (`pendant 8 heures`, `8 Stunden`, `8 Uhr morgens`). `en at eight`, with no hour word, is not read.
- A range of hours reads both ends: after a word that opens it (fr `de`, `entre`; de `von`, `zwischen`; nl `van`; es `de`, `de las`; it `dalle`; pt `das`; en `from`, `between`; da, no `fra`; sv `från`; ro `de la`, `între`) and before a word that closes it (`à`, `bis`, `tot`, `a`, `alle`, `às`, `to`, `til`, `till`; ro `la`, `și`), `de 9h à 17h` → `de 9:00 a 17:00`, `von 9 bis 17 Uhr` → `von 9:00 bis 17:00`, ro `de la 8 la 16` → `de la 8:00 la 16:00`. With no hour word, minutes or word after it, only at the end of a sentence and when it wraps round the clock or ends on an afternoon hour (`from 9 to 5`, `fra 9 til 17`), or said with a word that only marks a clock time (ro `de la ora 9 la ora 12`): `de 3 à 4 ans`, `from 1 to 10`, ro `de la 1 la 10` stay numbers, both ends.
- Named hours after a preposition are whole hours: fr `midi`, `minuit`; en `noon`, `midnight`; de `Mitternacht`; nl `middernacht`; es `mediodía`, `medianoche`; it `mezzogiorno`, `mezzanotte`; pt `meio-dia`, `meia-noite` → `12:00`, `0:00` (`à midi et demi` → `à 12:30`). Elsewhere they stay words (`le Midi`). es, it `una`, pt `uma`, fr `une` are the hour 1 only right after a clock time word (`a la una`), never an article after a time (`às 3 uma pessoa` → `as 3:00 uma pessoa`).

- An hour of 0-23 and two-digit minutes joined by a dot are a time next to a word that marks a clock time (de `Uhr`; nl `uur`; da `kl.`, `klokken`; sv `klockan`; no `klokka`; fi `klo`; it `alle`; es `las`, `h`; pt `às`; ro `ora`, and `la`, as Romanian writes its decimals with a comma: `la 8.30` → `la 8:30`), unless an amount follows (`klokken 5.25 procent`). A preposition that also comes before amounts and years (de `um`, `bis`; nl `om`; fr `à`; en `at`) does not make a dotted number a time (`um 2.50 Meter`). Elsewhere a dot before one or two digits that end the number is a decimal in every language (`3.5 Prozent` → `3 komma 5 prozent`, see #53).
- An hour and minutes around an hour word are a time, digits or words (`14h30`, `14 heures 30`, `quatorze heures trente` → `14:30`; nl `14u30` → `14:30`; de `zwölf Uhr dreißig` → `12:30`).
- Spoken minutes with a fixed meaning are read: after the hour, next to a clock time word or an hour word (fr `et quart`, `et demie`, `moins le quart`; es `y media`, `y cuarto`, `menos cuarto`; it `e mezza`, `e un quarto`, `meno un quarto`; pt `e meia`, `e um quarto`; ro `și jumătate`, `și un sfert`, `fără un sfert`, `fără zece`); before the hour (en `half past`, `quarter past`, `quarter to`; de `viertel nach`, `viertel vor`; nl `kwart over`, `kwart voor`; da, no, sv `kvart over`/`över`, `kvart i`/`på`), and `halb`, `half`, `halv` after a clock time word only (`um halb zehn` → `um 9:30`). An hour and minutes said as words after a clock time word are a time (da `klokken nitten tredive` → `klokken 19:30`); after a preposition, a clock hour of 1-12 only, so a year said in two pairs stays a year (en `at eight thirty` → `at 8:30`, de `ab zwanzig fünfundzwanzig` → `ab 2025`), and en `five o clock` → `5:00`. Minutes of up to three words are read (es `las nueve cuarenta y cinco` → `las 9:45`), and in Romanian with `și` between hour and minutes, digits too (`la opt și treizeci`, `la 7 și 15` → `la 8:30`, `la 7:15`); minutes of 1-9 that way only after `ora` (`la ora opt și trei` → `la ora 8:03`, `la trei și patru` stays a count).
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

#### Dutch short forms, letters and standard words

`gladia-4` also keeps Dutch letters and standard words as they are, and reads the short forms written with an apostrophe or glued to a number:

- A single letter stays a letter (`vitamine K`, `T-shirt`), and `u`, `uw`, `zij`, `den`, `de mijne`, `de zijne` and `checks` are kept: the word replacements no longer rewrite a letter or a standard word into another word. The clitics written with their apostrophe (`'k`, `'t`, `'n`, `'r`, `'m`) are still expanded.
- `'s` glued to a word is a plural or a genitive and is joined to it (`foto's` → `fotos`, `Jan's` → `jans`), except after `dat`, `da`, `wat`, `het`, `dit`, `die`, `hier`, `daar`, `waar`, `hoe`, `wie`, where it is the verb (`dat's` → `dat is`). `'s` before a word in `-s` or before a hyphen is `des` (`'s zomers`, `'s maandags`, `'s-Hertogenbosch`), as `'s ochtends` already was; before any other word it is `is`.
- `zo'n`, `m'n`, `z'n` become `zo een`, `mijn`, `zijn`.
- `14u30` and `8u` read the `u` as the hour: `8u` → `8 uur`, and after a clock time word it is the clock time (`om 14u30` and `om 14 uur 30` → `om 14:30`, `om 8u` → `om 8:00`).
- `pond` after a number stays `pond` (the weight as well as the currency), and `£5` and `5 ponden` give `5 pond` too.

| Input | `gladia-3` | `gladia-4` |
| --- | --- | --- |
| `foto's` | `foto is` | `fotos` |
| `'s zomers` | `is zomers` | `des zomers` |
| `zo'n ding` | `zo n ding` | `zo een ding` |
| `vitamine K en vitamine T` | `vitamine ik en vitamine het` | `vitamine k en vitamine t` |
| `om 14u30` | `om 14 je 30` | `om 14:30` |
| `Kunt u mij helpen?` | `kunt je mij helpen` | `kunt u mij helpen` |
| `Zij aan zij` | `ze aan ze` | `zij aan zij` |
| `5 pond gehakt` | `5 ponden gehakt` | `5 pond gehakt` |
| `check de checks` | `check de cheques` | `check de checks` |

#### Spanish

Abbreviations that are also ordinary words or letters (`da` = gives, `d` = the letter, `tel`, `doc`, `ing`, `av`) are expanded only when written with their dot and followed by another word: `D. Juan` → `don juan`, `Dña. María` and `D.ª María` → `doña maria`, `Tel. 912` → `telefono 912`. Without the dot they stay as they are.

Spelled numbers are read in more cases: a leading `mil`, `millón`/`millones` and `billón`/`billones` (with a spelled or digit multiplier: `2 millones`, `10 mil`), the apocopated and feminine forms inside a number (`veintiún`, `veintiuna`, `treinta y un`, `doscientas`), and a number word followed by punctuation. A bare `un`/`una` stays a word. Two complete numbers in a row stay two numbers.

| Input | `gladia-3` | `gladia-4` |
| --- | --- | --- |
| `me da igual` | `me doña igual` | `me da igual` |
| `vitamina D` | `vitamina don` | `vitamina d` |
| `Dña. María López` | `dna maria lopez` | `doña maria lopez` |
| `mil novecientos noventa y dos` | `mil 992` | `1992` |
| `un millón de habitantes` | `un millon de habitantes` | `1000000 de habitantes` |
| `dos millones quinientos mil` | `2 millones 500000` | `2500000` |
| `veintiún años` | `veintiun anos` | `21 años` |
| `tengo veinte, creo` | `tengo veinte creo` | `tengo 20 creo` |
| `tres mil cuatro mil personas` | `7000 personas` | `3000 4000 personas` |
| `el vigésimo primero` | `el vigesimo primero` | `el 21º` |

#### Danish, Swedish, Norwegian and Finnish words and numbers

`gladia-4` keeps the standard words that the `gladia-3` word tables rewrite into another word, and reads the numbers `gladia-3` leaves as words or splits:

- A word that is also a standard word or a name stays as it is: da `ha` (have), `mia`, `maks`, `bla`, `medium`, `kikker`; sv and no `dom` (verdict) after a determiner, a participle or a genitive, or before `i`, `mot`, `över`/`over` (`tingsrättens dom`), elsewhere it is still read as the pronoun `de` (`dom kommer`); no `kor` (choir); fi `maa` (land), `et` (you do not), `toi`, `ton`, `sit`. The abbreviations are still read where they are one: da `ha` and `mia` after a number (`5 ha` → `5 hektar`), `maks` before a number, `bl.a.` with its dots. The spoken fi `mää`, `mä` and `sä` are still `minä` and `sinä`, written with their letters, and `oon`, `oot` become `olen`, `olet` as `oo` becomes `ole`.
- `en` before a currency word is the amount 1, written as an amount of money is (see Amounts of money): da and no `en krone` and `1 kr` → `1 krone`, sv `en krona` → `1 krona` (`gladia-3`: `en kroner`, `en kronor`).
- Danish two-word phrases are kept apart, and the one-word form is split instead: `for resten af året` stays as it is and `forresten` becomes `for resten`; the same for `stadig væk` and `selv om`.
- A teen before `hundrede`, `hundra` or `hundre` is a year (`nitten hundrede og halvfems` → `1990`). `og`/`och` after a thousand or a hundred joins the smaller number after it (`to tusind og tyve` → `2020`, `hundra och fem` → `105`), not a second multiplied one (`fem tusind og seks tusind` → `5000 og 6000`) nor an article (`to tusind og et par`), and it is kept when no number follows (no `to tusen og så videre`). Danish `én`/`ét` are numbers (`én og tyve` → `21`), and a list of numbers from 10 up is read through its commas (`tyve, tredive` → `20 30`).
- A number written as one word is read when the whole word is made of number parts: sv `tvåhundra`, `trehundrafemtio`, `tiotusen`, no `tohundre`, `totusen`, fi `kaksisataa`, `kaksituhattakaksikymmentä` (but sv `hundratals`, `nittonhundratalet` stay words).
- Finnish: a tens word followed by a unit is one number (`kaksikymmentä viisi` → `25`, `gladia-3`: `205`); the genitive is read (`kahden viikon` → `2 viikon`, `kahdenkymmenen` → `20`, `sadan`, `tuhannen`); 2 to 1000 in the other cases are written as after digits (`viidellä` → `5 llä`, as `5:llä`; `yhdessä`, "together", stays a word).

| Language | Input | `gladia-3` | `gladia-4` |
| --- | --- | --- | --- |
| da | `jeg vil ha det` | `jeg vil hektar det` | `jeg vil ha det` |
| da | `for resten af året` | `forresten af aret` | `for resten af året` |
| da | `nitten hundrede og halvfems` | `nitten 190` | `1990` |
| da | `to tusind og tyve` | `2000 og 20` | `2020` |
| sv | `tingsrättens dom` | `tingsrattens de` | `tingsrättens dom` |
| sv | `en krona` | `en kronor` | `1 krona` |
| sv | `trehundrafemtio` | `trehundrafemtio` | `350` |
| no | `et kor synger` | `et hvor synger` | `et kor synger` |
| no | `nitten hundre` | `nitten 100` | `1900` |
| fi | `maa on kaunis` | `mina on kaunis` | `maa on kaunis` |
| fi | `kaksisataa` | `kaksisataa` | `200` |
| fi | `kaksikymmentä viisi` | `205` | `25` |
| fi | `kahden viikon loma` | `kahden viikon loma` | `2 viikon loma` |

#### Arabic

Arabic ordinals stay words. In a compound ordinal (11th to 19th, and 21st and up) the second word is no longer read as a cardinal: `الساعة الثانية عشرة` (twelve o'clock) gives `الساعه الثانيه عشره`, not `الساعه الثانيه 10`.

Spelled numbers are read in more cases:

- the dual before a noun (`ألفا دولار` = 2000, `مائتا دولار` = 200, `مليونا شخص` = 2000000). `مئتا` is read only before a scale word (`مئتا ألف` = 200000): once its hamza is folded it is spelled like `ميتا` (dead);
- a number word behind a glued preposition, conjunction or article (`بخمسة` → `ب5`, `الخمسة والعشرين` → `ال25`, `القرن العشرين` → `القرن ال20`), except for words that are also ordinary words with that prefix (`لست`, `كمية`, `الاثنين`);
- digits after a scale word (`3 آلاف و500` = 3500);
- a half or a quarter of a scale word (`مليون ونصف` = 1500000, `نصف مليون` = 500000). A half of a smaller number (`ثلاثة ونصف`) is not a whole number and stays as written.

The short forms that are also nouns (`ست` lady, `خمس` a fifth, `عشر` a tenth, `سبع`, `تسع`) stay words after `يا` or before a definite noun: `ست البيت`, `خمس السكان`. `ست سنوات` is still `6 سنوات`.

| Input | `gladia-3` | `gladia-4` |
| --- | --- | --- |
| `القرن التاسع عشر` | `القرن التاسع 10` | `القرن التاسع عشر` |
| `ألفا دولار` | `1000 دولار` | `2000 دولار` |
| `مائتا دولار` | `مايتا دولار` | `200 دولار` |
| `بخمسة دولارات` | `بخمسه دولارات` | `ب5 دولارات` |
| `3 آلاف و500` | `3000 و500` | `3500` |
| `مليون ونصف` | `1000000 ونصف` | `1500000` |
| `خمس السكان` | `5 السكان` | `خمس السكان` |

#### Hesitations

`gladia-4` removes only hesitation sounds, the sounds that are never a word of the language (`um`, `uh`, `euh`, `äh`, `øh`, `ehm`, `hmm`). A word with a meaning is kept, even when it is used as a discourse marker: es `bueno`, `vamos`, `este`; it `allora`, `tipo`; de `halt`, `also`; nl `nou`, `o`; en `yeah`, `yep`, `huh`; no `å`, `bare`, `liksom`; sv `typ`, `va`; da `nå`, `altså`; fi `tuota`, `tavallaan`; fr `ben`, `hein`. Interjections that carry a meaning (`oh`, `ah`, `huh`, `hein`, `bah`) are words too.

- A sound also matches its lengthened forms (`euhhh`, `ummm`, `hmmmm`, `ăăă`), never a shorter one: `mm` matches `mmm`, not the letter `m`.
- Sounds are matched on the speaker's spelling, before diacritics are removed: da `øh` is removed and `ohm` is kept, no `å` is never the sound `a`, es `está` is never `este`, ro `ă` is removed and `a` is kept.
- `mm` after a number is the millimetre and is kept (`a 5 mm screw`).
- A language without a list of its own (one without a module, or tr, pl, cs, hu, vi, ca) removes `hmm`, `mhm`, `mmm`, `eee` and `yyy` and their lengthened forms.

| Language | Input | `gladia-3` | `gladia-4` |
| --- | --- | --- | --- |
| en | `a 5 mm screw` | `a 5 screw` | `a 5 mm screw` |
| en | `did you go? yeah.` | `did you go` | `did you go yeah` |
| en | `ummm, I think so` | `ummm i think so` | `i think so` |
| es | `ella está en casa` | `ella en casa` | `ella esta en casa` |
| es | `es muy bueno` | `es muy` | `es muy bueno` |
| it | `che tipo di pasta` | `che di pasta` | `che tipo di pasta` |
| de | `Das ist halt so.` | `das ist so` | `das ist halt so` |
| de | `Ähhh, ich weiß nicht` | `ahhh ich weiss nicht` | `ich weiss nicht` |
| nl | `bloedgroep O` | `bloedgroep` | `bloedgroep o` |
| no | `for å gå` | `for ga` | `for å gå` |
| sv | `en typ av bil` | `en av bil` | `en typ av bil` |
| da | `øhm, modstanden er 10 ohm` | `ohm modstanden er 10 ohm` | `modstanden er 10 ohm` |
| fi | `sanoin tuota asiaa` | `sanoin asiaa` | `sanoin tuota asiaa` |
| fr | `Ben Affleck` | `affleck` | `ben affleck` |
| ro | `ă deci nu știu` | `a deci nu stiu` | `deci nu știu` |

#### German, French, Italian, Portuguese and Romanian words and numbers

`gladia-4` keeps the standard words that the `gladia-3` tables rewrite into another word, and reads numbers and times from their context:

- German: `eines` (the article), `einmal` and `konnt` stay as they are (`gladia-3`: `eins`, `mal`, `konnen`).
- French: an abbreviated title becomes its full word, and the full word stays as it is: `Mr`, `Mr.` and `M.` before a name, and `Monsieur`, all give `monsieur`; `MM.` gives `messieurs`; `Mme`, `Mlle` and `Dr` give `madame`, `mademoiselle` and `docteur`. `M` without its dot, or with no name after it, is a letter (`la lettre M`). `traitée` and `kilowattheures` keep their agreement. `pour 100` and `pour cent` are `pourcent` only after a number (`20 pour 100`, as `20 %`); elsewhere they are "for a hundred" (`de la place pour 100 personnes`).
- Italian: a number after an elided article or preposition is read (`l'otto marzo` → `l 8 marzo`, as `l'8 marzo`; `nell'ottantadue` → `nell 82`), and so are elided tens and hundreds (`vent'anni` → `20 anni`, `cent'anni` → `100 anni`; not the idiom `a quattr'occhi`). A number of two digits or more before `mila`, `milioni` or `miliardi` is multiplied (`25 mila` → `25000`).
- Portuguese: a verb and its clitic are two words, written with a hyphen or a space (`disse-me` and `disse me` → `disse me`, `dar-te-ei` → `dar te ei`). Only the hyphenated `e-mail` is glued (`pai e mãe e mail` stays apart), and the plural is kept (`emails`). The Brazilian nouns `controle` and `equipe` are written the Portugal way only after a determiner or a preposition (`o controle` → `o controlo`, `as equipes` → `as equipas`, `em equipe` → `em equipa`); their verb forms stay (`que tu controles`).
- Romanian: an ordinal after `de-al`/`de-a` is read (`cel de-al doilea` → `cel de al 2`), and `întâi` after a noun (`Liga întâi` → `liga 1`; not the adverb in `mai întâi`). The `de` between a number and the next word is dropped only before a counted noun (`20 de oameni` → `20 oameni`; `am 20 de făcut`, `în 2024 de Crăciun` keep it). Clock times follow the rule of every language (see "Clock times" above). After `la`, `după` or `e`/`este` (not `ora`), a phrase followed by a counted noun, by `de` and a word that is not a time of day, by another number or a month, or after a verb of change or price, is a quantity, not a time (`la opt zece oameni`, `după trei și jumătate de ani`, `costă la trei și douăzeci`, `la 1 decembrie`).

| Language | Input | `gladia-3` | `gladia-4` |
| --- | --- | --- | --- |
| de | `das Haus eines Freundes` | `das haus eins freundes` | `das haus eines freundes` |
| de | `auf einmal war er weg` | `auf mal war er weg` | `auf einmal war er weg` |
| fr | `Monsieur Dupont` | `m dupont` | `monsieur dupont` |
| fr | `M. Dupont` | `m dupont` | `monsieur dupont` |
| fr | `MM. Dupont et Durand` | `m m dupont et durand` | `messieurs dupont et durand` |
| fr | `de la place pour 100 personnes` | `de la place pourcent personnes` | `de la place pour 100 personnes` |
| it | `l'otto marzo` | `l otto marzo` | `l 8 marzo` |
| it | `vent'anni fa` | `vent anni fa` | `20 anni fa` |
| it | `25 mila euro` | `25 mila euro` | `25000 euro` |
| pt | `disse-me que sim` | `disseme que sim` | `disse me que sim` |
| pt | `pai e mãe e mail` | `pai e mae email` | `pai e mae e mail` |
| pt | `que tu controles isso` | `que tu controlos isso` | `que tu controles isso` |
| ro | `cel de-al doilea` | `cel de al doilea` | `cel de al 2` |
| ro | `am 20 de făcut` | `am 20 facut` | `am 20 de făcut` |
| ro | `după trei și jumătate de ani` | `dupa 3:30 de ani` | `după 3 și jumătate de ani` |
| ro | `la opt și treizeci` | `la 8 si 30` | `la 8:30` |
| ro | `la 8:00` | `la 8:00` | `la 8:00` |
| ro | `la ora opt` | `la ora 8` | `la ora 8:00` |

#### Language codes

`gladia-4` sets `resolve_language_code: true`: a regional or alternative language code loads its language module instead of the language-neutral default pipeline (see [Languages](languages.md)). `gladia-3` and a custom preset without the key look the code up as given.

| Code | `gladia-3` | `gladia-4` |
| --- | --- | --- |
| `en-US`, `en_GB`, `EN` | default pipeline | `en` |
| `pt-BR`, `es-MX`, `fr-CA`, `de-CH` | default pipeline | `pt`, `es`, `fr`, `de` |
| `da-DK`, `sv-SE`, `no-NO` | default pipeline | `da`, `sv`, `no` |
| `nb`, `nn` | default pipeline | `no` |

Either preset logs a warning when it falls back to the default pipeline.

#### Replacement tables

The word and phrase tables of each language are written in natural spelling, with capitals, accents, hyphens and symbols. `gladia-4` matches them in the spelling the text has when they are read, so every entry can match and no replacement brings back an accent the text lost. That spelling keeps the letters of the language (da `å`, es `ñ`, de `ä ö ü`, see above), and a word no entry matches as spelled is looked up in its fully folded form, as the tables were written for `gladia-3`. A key with a superscript meets its plain and spaced forms (da `80 m²`, `80 m2` and `80 m 2` → `80 kvadratmeter`):

| Language | Input | `gladia-3` | `gladia-4` |
| --- | --- | --- | --- |
| es | `manzanas, peras, etc.` | `manzanas peras etcétera` | `manzanas peras etcetera` |
| es | `el núm. 5` | `el num 5` | `el numero 5` |
| da | `æbler, pærer osv.` | `aebler paerer og så videre` | `æbler pærer og så videre` |
| da | `jeg køber grøntsager` | `jeg kober grontsager` | `jeg køber grønsager` |
| da | `han kørte 50 km/t` | `han korte 50 kilometer t` | `han kørte 50 kilometer i timen` |
| fr | `ce week-end` | `ce week end` | `ce weekend` |
| fr | `un super prédateur` | `un super predateur` | `un superpredateur` |
| fr | `version deux point zéro` | `version 2 point zero` | `version 2 point 0` |

A key written with a dot (de `u.`, `st.`) is an abbreviation read with its dot, which the word tables never see, so it is left out; so is a key that folds onto another word of the language (sv `sånt` folds to `sant`, "true").

### `gladia-5`

`gladia-5` is `gladia-4` with the changes below. `gladia-4` is published and keeps its output. Every other output is the same as `gladia-4`.

| Language | Input | `gladia-4` | `gladia-5` |
| --- | --- | --- | --- |
| es | `unos 40 000 habitantes` | `unos 40 000 habitantes` | `unos 40000 habitantes` |
| de | `40 000 Einwohner` | `40 000 einwohner` | `40000 einwohner` |
| en | `a 1 000 000 dollar prize` | `a 10000 dollars prize` | `a 1000000 dollars prize` |
| en | `in 2020 50 people` | `in 2020 50 people` | `in 2020 50 people` |
| en | `29¾ inches` | `293 4 inches` | `29 3/4 inches` |
| en | `29 ¾ inches` | `2934 inches` | `29 3/4 inches` |
| en | `29 3/4 inches` | `29 3 4 inches` | `29 3/4 inches` |
| en | `twenty-nine and three quarters inches` | `29 and 3 quarters inches` | `29 3/4 inches` |
| fr | `trois quarts des votes` | `3 quarts des votes` | `3/4 des votes` |
| de | `drei Viertel der Stimmen` | `3 viertel der stimmen` | `3/4 der stimmen` |
| en | `7/8 of an inch` | `7 8 of an inch` | `7/8 of an inch` |
| fr | `le 02/05` | `le 02 05` | `le 02 05` |
| en | `03/05/2024` | `03 05 2024` | `03 05 2024` |
| es | `el 802.11n estándar` | `el 802 coma 11n estandar` | `el 802 11 n estandar` |
| es | `el 802-11n estándar` | `el 802 11 n estandar` | `el 802 11 n estandar` |
| es | `en 2.4Ghz` | `en 2 coma 4ghz` | `en 2 coma 4ghz` |
| da | `Han kom i 1976. Det var godt.` | `han kom i 1976. det var godt` | `han kom i 1976 det var godt` |
| de | `Er wurde 25. Dann zog er weg.` | `er wurde 25. dann zog er weg` | `er wurde 25 dann zog er weg` |
| de | `die 2. Frau` | `die 2. frau` | `die 2. frau` |
| da | `70 km/h` | `70 km/h` | `70 kilometer i timen` |
| no | `70 km/t` | `70 km t` | `70 km/h` |
| nl | `om 11.35` | `om 11 komma 35` | `om 11:35` |
| nl | `rond 12 uur` | `rond 12 uur` | `rond 12:00` |
| nl | `het duurde 12 uur` | `het duurde 12 uur` | `het duurde 12 uur` |
| de | `um 2.50 Meter` | `um 2 komma 50 meter` | `um 2 komma 50 meter` |
| es | `hacia las 8` | `hacia las 8` | `hacia las 8:00` |
| pt | `a equipe` | `a equipa` | `a equipe` |
| pt | `era equipe` | `era equipe` | `era equipe` |
| pl | `wynik 6,5 punktu` | `wynik 6 5 punktu` | `wynik 6.5 punktu` |
| pl | `wynik 6.5 punktu` | `wynik 6 5 punktu` | `wynik 6.5 punktu` |
| pl | `9.8 m/s` | `9 8 m/s` | `9.8 m/s` |

- **A thousands space, in every language.** Digit groups typed with spaces between them are one number when the first group has 1 to 3 digits (not starting with 0) and every other group has exactly 3 (`40 000`, `1 234 567`), as `40.000` and `40,000` are. Only digits typed in the text are read this way, before the number words are expanded, and a run of groups is joined whole or not at all. Two numbers stay apart when the groups do not make one number with thousands: a year and a number (`in 2020 50`, `en 1976 300 personas`: the first group has four digits; `en 2019 40 000` → `en 2019 40000`), numbers said one after the other (`zwanzig dreihundert` → `20 300`), and a phone number left to the digit collapse (`620 911 3040`). `gladia-4` read a thousands space only in the languages whose thousands separator is a space. Two typed numbers that happen to have the thousands shape are joined (`chapter 2 300` → `chapter 2300`).
- **Fractions.** Every spelling of a fraction is written with its slash, apart from the whole number before it: `29¾`, `29 ¾`, `29 3/4` and `29 3 / 4` give `29 3/4`; `¾`, `3/4` and `3 / 4` give `3/4`; `½` → `1/2`, `⅞` → `7/8`. A typed fraction is two groups of 1 to 3 digits around one slash that no letter, other slash, hyphen or decimal group touches, with no leading zero and a numerator smaller than the denominator: `1/2 kg`, `7/8`, `18/20` keep their slash, while a day and month or a ratio (`le 02/05`, `12/03`, `24/7`), a date of three groups (`03/05/2024`, `5/5-2020`), a unit (`km/h`, `l/100`) and a longer number (`2020/2021`) keep #168's rule (their parts apart). A score or a range with a hyphen (`2-1`) is not a fraction. Spoken fractions meet the same form where the language module reads the numerator as digits and the word after it means only a fraction after a number: en `quarters`, `fourths`, `thirds`, `half` (`three quarters`, `twenty-nine and three quarters` → `3/4`, `29 3/4`); fr `quarts`, `tiers` (`vingt-neuf trois quarts` → `29 3/4`); de `Viertel`, `Drittel`, `Achtel`; es `tercios`; nl `kwart`; da, no, sv `fjerdedel(e/er/ar)`, `tredjedel(e/er/ar)`. The numerator must be smaller than the denominator. A fraction word with no number before it stays a word (fr `un quart d'heure`, en `a quarter past`). Not read: es `cuartos` (also "rooms": `tres cuartos`), it `quarti` and pt `quartos` (the number expansion reads them as ordinals first), fr `deux tiers` (fr keeps a lone `deux` a word). Limits: en `three quarters` said of coins is read `3/4`, and `between 2 and 3 quarters` gives `between 2 3/4`.
- **Dotted codes.** A number of three digits or more, a dot, two digits or more and one or two small letters ending the token is a code (`802.11n`, `802.11ac`): it meets `802-11n`, `802 11n` and `802 11 n`. A decimal with a unit (`2.4GHz`, `3.5m`, `12.5kg`), a dot between thousands glued to a unit (`100.000km`: a second group of exactly three digits) and a dotted number with no letter (`802.11`) keep their reading.
- **A number and a full stop in Danish, Norwegian and German.** `N.` is an ordinal only when the number has at most three digits and the next word is a month or a listed noun whatever its case (`am 1. Mai`, `den 2. Platz`, `den 2. Verdenskrig`), or the word before it is a German article, determiner or contracted preposition (`die 2. Frau`, `eine 2. Chance`, `sein 3. Buch`, `im 20. Jahrhundert`) or Danish and Norwegian `den` (`den 5.`), or the next word starts with a small letter or a digit (`på 11. pladsen`, `am 1. 2. Mai`). Otherwise the full stop ends a sentence, as a comma there would: `Han kom i 1976. Det var godt.` → `han kom i 1976 det var godt`. A year is never an ordinal, so a text written in small letters reads the same (`han kom i 1976. det var godt`). A sentence written in small letters after a number of 1 to 3 digits (`hun blev 25. det var`) still reads as an ordinal: the case is the only sign there. A German ordinal after a genitive name or a bare preposition and before a capitalised noun of no list (`Peters 3. Buch`) is read as a sentence end. A sentence written with capitals and the same sentence written in small letters can therefore differ after a number of 1 to 3 digits (`Er wurde 25. Dann` → `25 dann`, `er wurde 25. dann` → `25. dann`), as the case is the only sign.
- **Clock times.** After a preposition that marks a time (nl `om`, `rond`, `tegen`, `vanaf`; de `um`, `gegen`; fr `à`, `vers`, `dès`), an hour of 0-23, a dot and minutes of 00-59 is a clock time (`om 11.35` → `om 11:35`, like `om 11:35 uur`), unless an amount or a measure follows: a currency, a percent, a unit symbol or a unit word (`um 2.50 Meter`, `om 3.50 euro` stay numbers). Prepositions that also open an amount range (nl `tot`, de `bis`, `ab`) and the languages that write decimals with a dot are left out. Dutch `rond` is a time preposition too, so a whole hour with `uur` after `om`, `rond`, `tegen` or `vanaf` is a clock time (`rond 12 uur` and `rond 12.00 uur` → `rond 12:00`); without one it stays as written (`het duurde 12 uur`). `hacia las` (es), `verso le` (it) and `por volta das` (pt) read a bare hour like `a las`, `alle` and `às` (`hacia las 8` → `hacia las 8:00`). Danish, Swedish and Norwegian `omkring`, `runt`, `rundt` also come before quantities and are not cues; `kl.` already is one.
- **Units.** Danish `km/h` is read as `km/t` (`kilometer i timen`); Norwegian and Swedish `km/t` as `km/h`.
- **Portuguese spellings.** `equipe` and `controle` keep the spelling they are written with wherever they stand. `gladia-4` wrote them `equipa` and `controlo` after a determiner or a preposition only, so one noun came out in two spellings (`a equipa`, `era equipe`); they cannot be folded everywhere, as the same spellings are verb forms (`que ele equipe`, `que tu controles`).

- **A decimal in a language with no decimal word.** A decimal that `gladia-4` reads (with the language's separator, or the other one before one or two digits) is written with the language's own separator, where `gladia-4` writes a space and the decimal reads as two numbers: pl `6,5` and `6.5` → `6.5`, `9.8 m/s` → `9.8 m/s`, and an IP address or a version keeps its dots (`192.168.1.1`, `2.0.1`). The languages with a decimal word are unchanged (en `3,5` → `3 point 5`). A day and a month written with dots stay a date when a word in small letters, a digit or a year follows (pl `dne 3.5. przyjdzie` and `dne 3. 5. przyjdzie` → `dne 3 5 przyjdzie`, `3.5. 2020` → `3 5 2020`); before a sentence end the number is a decimal (`6.5. Pak` → `6.5 pak`). A comma between two single digits is read as a decimal, so a list written `3，4` in a language with no module gives `3.4`.

- **Format characters.** Every invisible format character (Unicode category Cf: direction marks, zero-width space and joiners, byte order mark, soft hyphen) is removed in every language, so a word that carries one meets the same word without it (ar `\u200fمرحبا` → `مرحبا`, `مرحبا\u200bبك` → `مرحبابك`, de `Silben\u00adtrennung` → `silbentrennung`).
- **Arabic hamza before `و`.** A hamza before `و` inside a word is written on its waw seat, then folded like every `ؤ`: `مسئول` and `مسؤول`, `شئون` and `شؤون`, `رءوس` and `رؤوس`, `يقرءون` and `يقرؤون` meet. A `ئ` before another letter (`بيئة`), a word-final `ء` (`سماء`) and a hamza before the `و` of an adjective in `-وي` (`مئوية`, `رئوي`) are unchanged.
- **Language modules added after `gladia-4`.** `gladia-5` lists them in `opt_in_language_modules` and loads them; `gladia-3` and `gladia-4` keep reading these languages with the default pipeline. Russian (`ru`): spoken numbers (`двадцать пять` → `25`, `пять миллионов рублей` and `5 млн рублей` → `5000000 рублей`), units, percent (`5%` and `пять процентов` → `5 процентов`), year and era abbreviations (`в 79 г. н. э.` → `в 79 г нашей эры`), hesitation sounds (`э`, `эм`, `хм`), and a decimal written with its comma (`6.5 балла` → `6,5 балла`). Hebrew (`he`): spoken numbers (`עשרים וחמישה ילדים` → `25 ילדים`, `בשנת אלף תשע מאות ארבעים ושמונה` → `בשנת 1948`), and an abbreviation or a loan sound kept whole with its geresh or gershayim, straight or curly (`צה"ל`, `צה״ל`, `צה”ל` → `צהל`). Hindi (`hi`) and Bengali (`bn`): spoken numbers and native digits (`पच्चीस`, `२५` → `25`; `তিনশো পঞ্চাশ টাকা` → `350 টাকা`), a digit count before a scale word (`5 लाख` and `पांच लाख` → `500000`, `3 লাখ 25 হাজার` → `325000`), the percent word (`50%` and `पचास प्रतिशत` → `50 प्रतिशत`), and the spellings of one word written one way: hi a nukta letter of an Urdu loan (`ज़मीन` → `जमीन`), a nasal consonant before a consonant of its class (`केन्द्रीय` → `केंद्रीय`), chandrabindu (`चाँद` → `चांद`, except `हँस`), `ये`/`ए` endings (`किराये` → `किराए`); bn `ঙ্` before a velar (`অহঙ্কারী` → `অহংকারী`). Japanese (`ja`): kanji numerals read as digits (`二十五メートル` → `25メートル`, `三十万円` and `30万円` → `300000円`, `二〇二五年` → `2025年`, `一つ` → `1つ`), and a numeral inside a word left as written (`一緒`, `統一`, `十分`, `一番`, `三日坊主`); the script variants of one word written one way: katakana as hiragana (`コロコロ` and `ころころ` → `ころころ`, `25メートル` → `25めーとる`), `々` repeated (`人々` → `人人`), a word-final `ー` dropped (`コンピューター` and `コンピュータ` → `こんぴゅーた`), and the counter `ヶ`, `ヵ` written `か` (`3ヶ月` → `3か月`).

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
