# Presets

A preset declares which steps run in each stage and in what order.

## Built-in

| Name | Package path | What it adds |
| --- | --- | --- |
| `gladia-3` | `normalization/presets/gladia-3.yaml` | The preset behind Gladia's published WER figures |
| `gladia-4` | `normalization/presets/gladia-4.yaml` | `gladia-3`, plus digit and spelled ordinals normalized to the same form (`premier` and `1re` → `1er`), and Danish, Swedish, Norwegian and Finnish standard words kept and compound numbers read (`jeg vil ha det`, `nitten hundrede og halvfems` → `1990`) |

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

#### Danish, Swedish, Norwegian and Finnish words and numbers

`gladia-4` keeps the standard words that the `gladia-3` word tables rewrite into another word, and reads the numbers `gladia-3` leaves as words or splits:

- A word that is also a standard word or a name stays as it is: da `ha` (have), `mia`, `maks`, `bla`, `medium`, `kikker`; sv and no `dom` (verdict) after a determiner, a participle or a genitive, or before `i`, `mot`, `över`/`over` (`tingsrättens dom`), elsewhere it is still read as the pronoun `de` (`dom kommer`); no `kor` (choir); fi `maa` (land), `et` (you do not), `toi`, `ton`, `sit`. The abbreviations are still read where they are one: da `ha` and `mia` after a number (`5 ha` → `5 hektar`), `maks` before a number, `bl.a.` with its dots. The spoken fi `mää` and `sä` are still `minä` and `sinä`, and `oon`, `oot` become `olen`, `olet` as `oo` becomes `ole`.
- The singular currency stays singular: da and no `en krone`, sv `en krona` (`gladia-3`: `en kroner`, `en kronor`). After a number written in digits it is still the plural.
- Danish two-word phrases are kept apart, and the one-word form is split instead: `for resten af året` stays as it is and `forresten` becomes `for resten`; the same for `stadig væk` and `selv om`.
- A teen before `hundrede`, `hundra` or `hundre` is a year (`nitten hundrede og halvfems` → `1990`). `og`/`och` after a thousand or a hundred joins the smaller number after it (`to tusind og tyve` → `2020`, `hundra och fem` → `105`), not a second multiplied one (`fem tusind og seks tusind` → `5000 og 6000`) nor an article (`to tusind og et par`), and it is kept when no number follows (no `to tusen og så videre`). Danish `én`/`ét` are numbers (`én og tyve` → `21`), and a list of numbers from 10 up is read through its commas (`tyve, tredive` → `20 30`).
- A number written as one word is read when the whole word is made of number parts: sv `tvåhundra`, `trehundrafemtio`, `tiotusen`, no `tohundre`, `totusen`, fi `kaksisataa`, `kaksituhattakaksikymmentä` (but sv `hundratals`, `nittonhundratalet` stay words).
- Finnish: a tens word followed by a unit is one number (`kaksikymmentä viisi` → `25`, `gladia-3`: `205`); the genitive is read (`kahden viikon` → `2 viikon`, `kahdenkymmenen` → `20`, `sadan`, `tuhannen`); 2 to 1000 in the other cases are written as after digits (`viidellä` → `5 lla`, as `5:llä`; `yhdessä`, "together", stays a word).

| Language | Input | `gladia-3` | `gladia-4` |
| --- | --- | --- | --- |
| da | `jeg vil ha det` | `jeg vil hektar det` | `jeg vil ha det` |
| da | `for resten af året` | `forresten af aret` | `for resten af aret` |
| da | `nitten hundrede og halvfems` | `nitten 190` | `1990` |
| da | `to tusind og tyve` | `2000 og 20` | `2020` |
| sv | `tingsrättens dom` | `tingsrattens de` | `tingsrattens dom` |
| sv | `en krona` | `en kronor` | `en krona` |
| sv | `trehundrafemtio` | `trehundrafemtio` | `350` |
| no | `et kor synger` | `et hvor synger` | `et kor synger` |
| no | `nitten hundre` | `nitten 100` | `1900` |
| fi | `maa on kaunis` | `mina on kaunis` | `maa on kaunis` |
| fi | `kaksisataa` | `kaksisataa` | `200` |
| fi | `kaksikymmentä viisi` | `205` | `25` |
| fi | `kahden viikon loma` | `kahden viikon loma` | `2 viikon loma` |

Every other output is the same as `gladia-3`.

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
