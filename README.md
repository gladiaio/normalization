<p align="center">
  <h1 align="center">Normalization</h1>
  <p align="center">
    A lightweight library for normalizing speech transcripts before computing WER.
    <br />
    <a href="#quick-start">Quick Start</a> &middot; <a href="https://gladiaio.github.io/normalization/">Documentation</a> &middot; <a href="CONTRIBUTING.md">Contributing</a>
  </p>
</p>

<p align="center">
  <img src="https://img.shields.io/pypi/v/gladia_normalization?style=flat-square" alt="PyPI version" />
  <img src="https://img.shields.io/pypi/pyversions/gladia_normalization?style=flat-square" alt="Python versions" />
  <img src="https://img.shields.io/pypi/l/gladia_normalization?style=flat-square" alt="License" />
</p>

---

## Why normalization matters

Word Error Rate (WER) is the standard metric for evaluating speech-to-text systems. But WER operates on raw strings — it has no notion of meaning. Two transcriptions that say the same thing in different surface forms get penalized as errors:

| Ground truth | STT output          | Match without normalization |
| ------------ | ------------------- | --------------------------- |
| It's $50     | it is fifty dollars | 0/3 words match             |
| 3:00 PM      | 3 pm                | 0/2 words match             |
| Mr. Smith    | mister smith        | 0/2 words match             |

These aren't transcription errors — they're formatting differences. Without normalization, WER scores become unreliable and comparisons across engines are meaningless.

`gladia-normalization` solves this by reducing both the ground truth and the STT output to a shared canonical form _before_ WER is computed, so that only genuine recognition errors affect the score.

## Used in Gladia's benchmarks

This library is the normalization step behind the WER figures Gladia publishes. Every reference and every provider's output goes through the `gladia-3` preset before WER is computed, so engines are compared on recognition errors, not formatting.

- [Speech-to-text benchmarks](https://www.gladia.io/competitors/benchmarks): WER per dataset and provider.
- [Speech-to-text API comparison](https://www.gladia.io/speech-to-text-api-comparison): blind test and ELO leaderboard.

## What it does

The library runs your text through a configurable pipeline of normalization steps — expanding contractions, converting symbols to words, removing fillers, casefolding, and more — to produce a clean, canonical output.

```
Input:  "It's $50.9 at 3:00PM — y'know, roughly."
Output: "it is 50 point 9 dollars at 3 pm you know roughly"
```

The pipeline is deterministic, language-aware, and fully defined in YAML — run the same preset and get the same output every time.

## Quick start

### Installation

```bash
pip install gladia-normalization
```

<details>
<summary>Install from source</summary>

```bash
git clone https://github.com/gladiaio/normalization.git
cd normalization
uv sync
```

</details>

### Usage

```python
from normalization import load_pipeline

# Load a built-in preset by name
pipeline = load_pipeline("gladia-3", language="en")

pipeline.normalize("It's $50 at 3:00PM")
# => "it is 50 dollars at 3 pm"
```

### CLI

```bash
# Normalize a single text
gladia-normalization "A tea cost £2 at 3:30PM" --language en

# Normalize a text file
gladia-normalization --file transcript.txt --language en

# Pipe from stdin
echo "A tea cost £2 at 3:30PM" | gladia-normalization --language fr

# Use a custom preset
gladia-normalization "A tea cost £2 at 3:30PM" --preset path/to/my-preset.yaml --language en

# Inspect the pipeline
gladia-normalization --describe --language en
```

If you don't want a permanent installation, run it directly with `uvx`:

```bash
uvx gladia-normalization "A tea cost £2 at 3:30PM" --language en
```

### Compute WER

Normalize both the reference and the hypothesis with the same pipeline, then score them. This example uses [jiwer](https://github.com/jitsi/jiwer):

```bash
pip install gladia-normalization jiwer
```

```python
import jiwer
from normalization import load_pipeline

pipeline = load_pipeline("gladia-3", language="en")

reference = "It's $50 at 3:00PM, Mr. Smith."
hypothesis = "it is fifty dollars at 3 pm mister smith"

jiwer.wer(reference, hypothesis)
# => 1.33 (formatting differences counted as errors)

jiwer.wer(pipeline.normalize(reference), pipeline.normalize(hypothesis))
# => 0.0
```

## How it works

Every pipeline runs exactly **three stages**, always in this order:

- **Stage 1 — Text pre-processing**: Full-text transforms: protect symbols, expand contractions, convert numbers, casefold, remove symbols
- **Stage 2 — Word processing**: Per-token transforms: word replacements, filler removal
- **Stage 3 — Text post-processing**: Full-text cleanup: restore placeholders, collapse digits, format time patterns, normalize whitespace

This ordering is a hard constraint. Some steps depend on earlier steps having run (e.g. a placeholder protecting a decimal point in Stage 1 must be restored in Stage 3, so that `remove_symbols` doesn't destroy it in between).

Pipelines are defined declaratively in **YAML presets**. Each preset lists the steps that run in each stage and the order they run in. See the full [step reference](https://gladiaio.github.io/normalization/reference/steps/) for every available step.

## Supported languages

| Code | Language |
| ---- | -------- |
| `ar` | Arabic   |
| `bn` | Bengali (`gladia-5` only: spoken numbers, nasal spellings folded) |
| `ca` | Catalan (`gladia-4` only: keeps elided words apart; no number words yet) |
| `da` | Danish   |
| `de` | German   |
| `en` | English  |
| `es` | Spanish  |
| `fi` | Finnish  |
| `fr` | French   |
| `he` | Hebrew (`gladia-5` only: spoken numbers) |
| `hi` | Hindi (`gladia-5` only: spoken numbers, nukta, nasal and chandrabindu spellings folded) |
| `it` | Italian  |
| `ja` | Japanese (`gladia-5` only: kanji numerals) |
| `nl` | Dutch    |
| `no` | Norwegian |
| `pt` | Portuguese |
| `ro` | Romanian |
| `ru` | Russian (`gladia-5` only: spoken numbers, units, era and year abbreviations) |
| `sv` | Swedish  |
| `tr` | Turkish (`gladia-4` only: lowers `I` to `ı` and keeps its letters; no number words yet) |
| `vi` | Vietnamese (`gladia-4` only: keeps tones and letters; no number words yet) |
| `pl` | Polish (`gladia-4` only: keeps its letters; no number words yet) |
| `cs` | Czech (`gladia-4` only: keeps its letters; no number words yet) |
| `hu` | Hungarian (`gladia-4` only: keeps its letters; no number words yet) |

Unsupported language codes fall back to a safe default that applies language-independent normalization only.

Adding a new language is self-contained — create a folder, register it with a decorator, done. See [Contributing](CONTRIBUTING.md#add-support-for-a-new-language).

## Custom presets

A preset is a YAML file that declares which steps run in each stage and in what order.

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

_Load from your custom configuration:_

```python
from normalization import load_pipeline

pipeline = load_pipeline("path/to/my-custom-configuration.yaml", language="en")
result = pipeline.normalize("some transcription text")
```

Inspect a loaded pipeline:

```python
pipeline.describe()
# {'name': 'my-preset-v1', 'language': 'en', 'text_pre_steps': [...], ...}
```

To opt into Vietnamese compound cardinals, copy `gladia-5.yaml` to a custom
preset, give the copy its own `name`, and add
`expand_compound_cardinals_keeping_emails` to `stages.text_pre` directly after
`expand_written_numbers_to_digits_protecting_ordinals_keeping_emails`.
Use `language="vi"`, for example:

```python
pipeline = load_pipeline("path/to/vi-compounds.yaml", language="vi")
pipeline.normalize("hai mươi lăm và 25")  # "25 và 25"
```

The step handles unambiguous compound cardinals. It does not interpret bare
number words, decimals, ordinals, or approximate numbers, and it preserves
quoted spans. It is not enabled in a built-in preset.

**Built-in presets:**

| Name | What it adds |
| --- | --- |
| `gladia-3` | The preset behind Gladia's published WER figures |
| `gladia-4` | `gladia-3`, plus digit and spelled ordinals normalized to the same form, digits plus one suffix per language (fr `premier` and `1re` → `1er`; da, de, es, fr, it, nl, no, pt, sv), and separate numbers kept apart (`July 4, 1976` → `july 4 1976`, `2-3 days` → `2 3 days`) |
| `gladia-5` | `gladia-4`, plus a thousands space read as one number in every language (`40 000` → `40000`), fractions written with their slash in every spelling (`29¾`, `29 3/4`, `twenty-nine and three quarters` → `29 3/4`), dotted codes read as codes (`802.11n` → `802 11 n`), dotted clock times read after a time preposition (nl `om 11.35` → `om 11:35`), a full stop after a number read as a sentence end before a new sentence (da `i 1976. Det` → `i 1976 det`), and Portuguese nouns kept as written (`a equipe`) |

See [Presets](https://gladiaio.github.io/normalization/presets/) for details.

**Preset rules:**

- Step names must match the `name` attribute of a registered step class.
- Every `protect_*` step in `text_pre` requires a matching `restore_*` in `text_post`. The pipeline validates this at load time.
- List order is execution order.
- Published presets are immutable — new behavior means a new file.

## Contributing

Bug reports, new steps, and new language support are all welcome. See [CONTRIBUTING.md](CONTRIBUTING.md) for the full guide — including how to add steps, add languages, write tests, and the commit style we follow.

### Development

```bash
uv run pre-commit install --install-hooks   # install hooks once after cloning
uv run pytest              # run tests
uv run ruff check .        # lint
uv run ruff format .       # format
uv run ty check            # type-check
```

## About

`gladia-normalization` grew out of internal tooling at [Gladia](https://www.gladia.io), where we are building an audio intelligence platform powered by speech recognition. When benchmarking ASR systems, we kept hitting the same problem: computing WER from raw transcript penalizes formatting differences that have nothing to do with the quality itself. We built this library to solve it for ourselves, then open-sourced it so the broader speech community doesn't have to solve it again.

Sharing it felt like the right next step: the problem is universal, and community contributions are the best way to make reliable normalization available for every language, not just the ones we support today.

## License

[MIT](LICENSE)
