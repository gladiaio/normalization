# Languages

Pass a language code to `load_pipeline` or `--language`. Unknown codes fall back to a language-agnostic default (independent transforms only), and the fallback is logged as a warning.

With `gladia-4`, a regional or alternative code loads its language: the code is read case-insensitively, a region after `-` or `_` is dropped, and `nb` and `nn` (Bokmål, Nynorsk) are read as `no` (`en-US`, `en_GB`, `pt-BR`, `FR`, `nb` → `en`, `en`, `pt`, `fr`, `no`). `gladia-3` looks the code up as given, so such a code loads the default pipeline there; the warning names the code to pass.

<div class="gladia-hero-center" markdown="1">
| Code | Language |
| --- | --- |
| `ca` | Catalan (`gladia-4` keeps elided words apart; no number words yet) |
| `da` | Danish |
| `de` | German |
| `en` | English |
| `es` | Spanish |
| `fi` | Finnish |
| `fr` | French |
| `it` | Italian |
| `nl` | Dutch |
| `no` | Norwegian |
| `ru` | Russian |
| `sv` | Swedish |
| `tr` | Turkish (`gladia-4` lowers `I` to `ı` and `İ` to `i`, and keeps its letters; no number words yet) |
| `vi` | Vietnamese (`gladia-4` keeps tones and letters; no number words yet) |
| `pl` | Polish (`gladia-4` keeps its letters; no number words yet) |
| `cs` | Czech (`gladia-4` keeps its letters; no number words yet) |
| `hu` | Hungarian (`gladia-4` keeps its letters; no number words yet) |
</div>

## What "language-aware" means

Each language folder under `normalization/languages/` provides:

- **Config data** — currency words, fillers, digit words, time maps, etc. (`LanguageConfig`)
- **Behavior overrides** — only when the algorithm itself differs (e.g. number expansion)
- **Word replacements** — a plain dict in `replacements.py`

Steps stay language-agnostic: they read `operators.config.*` or call operator methods.

## Adding a language

See the [contributor guide](contributing/guide.md#adding-a-new-language).
