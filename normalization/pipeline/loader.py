import logging
from pathlib import Path
from typing import Any, cast

import yaml

import normalization.languages  # noqa: F401 — triggers @register_language decorators
from normalization.languages.registry import (
    get_language_registry,
    resolve_language_code,
)
from normalization.pipeline.base import NormalizationPipeline
from normalization.steps import get_step_registry
from normalization.steps.base import TextStep, WordStep

logger = logging.getLogger(__name__)

_PRESETS_DIR = Path(__file__).parent.parent / "presets"

# Preset key: when true, a regional or alternative language code ("en-US", "pt_BR",
# "nb") loads its language module. Off by default: a preset that does not set it
# looks the code up as given, as gladia-3 always did.
RESOLVE_LANGUAGE_CODE_KEY = "resolve_language_code"

_DEFAULT_LANGUAGE = "default"

# Language codes already warned about, so a fallback is logged once per code.
_WARNED_FALLBACKS: set[str] = set()


def _resolve_preset_path(preset: str | Path) -> Path:
    path = Path(preset)
    if path.exists() and path.is_file():
        return path
    if path.suffix in (".yaml", ".yml"):
        raise FileNotFoundError(f"Preset file not found: {path}")
    yaml_path = _PRESETS_DIR / f"{preset}.yaml"
    if not yaml_path.exists():
        available = [p.stem for p in _PRESETS_DIR.glob("*.yaml")]
        raise FileNotFoundError(
            f"No built-in preset named {preset!r}. Available presets: {available}"
        )
    return yaml_path


def _get_operators_class(language: str, resolve: bool) -> Any:
    """The operators class of ``language``, or the default one, with a warning.

    With ``resolve``, a regional or alternative code loads its language
    module (see resolve_language_code); otherwise the code is looked up as given.
    """
    registry = get_language_registry()
    resolved = resolve_language_code(language)
    code = resolved if resolve else language
    if code in registry:
        return registry[code]
    if language not in _WARNED_FALLBACKS:
        _WARNED_FALLBACKS.add(language)
        if resolved is not None:
            logger.warning(
                "No language module is registered under %r: loading the %r pipeline. "
                "This preset reads language codes as given; pass %r, or use a preset "
                "that sets %s.",
                language,
                _DEFAULT_LANGUAGE,
                resolved,
                RESOLVE_LANGUAGE_CODE_KEY,
            )
        else:
            logger.warning(
                "No language module for %r: loading the %r pipeline.",
                language,
                _DEFAULT_LANGUAGE,
            )
    return registry[_DEFAULT_LANGUAGE]


def load_pipeline(preset: str | Path, language: str) -> NormalizationPipeline:
    """
    Load a pipeline for a given language.

    ``preset`` can be:

    - A preset name (e.g. ``"gladia-3"``): loads the corresponding YAML from
      the package's built-in ``presets/`` directory.
    - A path to a YAML file (e.g. ``"path/to/my-preset.yaml"``): loads that
      file directly.

    Step ORDER within each stage is defined by the YAML list order,
    but the 3-stage structure (pre / word / post) is enforced.

    A ``language`` with no module loads the language-neutral ``default`` pipeline and
    logs a warning. A preset that sets ``resolve_language_code: true`` (``gladia-4``)
    first reads a regional or alternative code as its language: case-insensitive,
    ``_`` or ``-`` region dropped, ``nb`` and ``nn`` read as ``no``.
    """
    config = yaml.safe_load(_resolve_preset_path(preset).read_text())

    operators = _get_operators_class(
        language, bool(config.get(RESOLVE_LANGUAGE_CODE_KEY, False))
    )()

    def resolve_steps(step_names: list[str], registry_key: str):
        registry = get_step_registry()[registry_key]
        return [registry[name]() for name in step_names]

    pipeline = NormalizationPipeline(
        name=config["name"],
        operators=operators,
        text_pre_steps=cast(
            list[TextStep],
            resolve_steps(config.get("stages", {}).get("text_pre", []), "text"),
        ),
        word_steps=cast(
            list[WordStep],
            resolve_steps(config.get("stages", {}).get("word", []), "word"),
        ),
        text_post_steps=cast(
            list[TextStep],
            resolve_steps(config.get("stages", {}).get("text_post", []), "text"),
        ),
    )
    pipeline.validate()
    return pipeline
