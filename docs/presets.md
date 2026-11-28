# Presets

A preset declares which steps run in each stage and in what order.

## Built-in

| Name | Package path | What it adds |
| --- | --- | --- |
| `gladia-3` | `normalization/presets/gladia-3.yaml` | The preset behind Gladia's published WER figures |
| `gladia-4` | `normalization/presets/gladia-4.yaml` | `gladia-3`, plus digit and spelled ordinals normalized to the same form (`premier` and `1re` → `1er`), and only hesitation sounds removed as fillers (`euhhh`, `øh`), never a word (`bueno`, `halt`, `yeah`) |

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

#### Hesitations

`gladia-4` removes only hesitation sounds, the sounds that are never a word of the language (`um`, `uh`, `euh`, `äh`, `øh`, `ehm`, `hmm`). A word with a meaning is kept, even when it is used as a discourse marker: es `bueno`, `vamos`, `este`; it `allora`, `tipo`; de `halt`, `also`; nl `nou`, `o`; en `yeah`, `yep`, `huh`; no `å`, `bare`, `liksom`; sv `typ`, `va`; da `nå`, `altså`; fi `tuota`, `tavallaan`; fr `ben`, `hein`. Interjections that carry a meaning (`oh`, `ah`, `huh`, `hein`, `bah`) are words too.

- A sound also matches its lengthened forms (`euhhh`, `ummm`, `hmmmm`, `ăăă`), never a shorter one: `mm` matches `mmm`, not the letter `m`.
- Sounds are matched on the speaker's spelling, before diacritics are removed: da `øh` is removed and `ohm` is kept, no `å` is never the sound `a`, es `está` is never `este`, ro `ă` is removed and `a` is kept.
- `mm` after a number is the millimetre and is kept (`a 5 mm screw`).
- A language without a module removes `hmm`, `mhm`, `mmm`, `eee` and `yyy` and their lengthened forms.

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
| no | `for å gå` | `for ga` | `for a ga` |
| sv | `en typ av bil` | `en av bil` | `en typ av bil` |
| da | `øhm, modstanden er 10 ohm` | `ohm modstanden er 10 ohm` | `modstanden er 10 ohm` |
| fi | `sanoin tuota asiaa` | `sanoin asiaa` | `sanoin tuota asiaa` |
| fr | `Ben Affleck` | `affleck` | `ben affleck` |
| ro | `ă deci nu știu` | `a deci nu stiu` | `deci nu stiu` |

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
