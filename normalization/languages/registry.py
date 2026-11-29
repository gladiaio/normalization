from typing import Any

_LANGUAGE_REGISTRY: dict[str, Any] = {}
# Codes of the modules a preset loads only when it lists them (register_opt_in_language).
_OPT_IN_LANGUAGES: set[str] = set()

# Codes of a language that is registered under another code: Norwegian Bokmål and
# Nynorsk are read by the Norwegian module.
LANGUAGE_CODE_ALIASES: dict[str, str] = {"nb": "no", "nn": "no"}

_REGION_SEPARATOR = "-"
_ALTERNATIVE_REGION_SEPARATOR = "_"


def register_language(cls):
    """Decorator that auto-registers a language operators class by its config code."""
    instance = cls()
    assert instance.config.code not in _LANGUAGE_REGISTRY, (
        f"Language code '{instance.config.code}' is already registered"
    )
    _LANGUAGE_REGISTRY[instance.config.code] = cls
    return cls


def register_opt_in_language(cls):
    """Decorator that registers a language module only the presets listing it load.

    A module added after gladia-4 was published uses this: gladia-3 and gladia-4
    must keep reading its language with the default pipeline, so only a preset
    whose ``opt_in_language_modules`` key lists its code loads it (gladia-5).
    """
    register_language(cls)
    _OPT_IN_LANGUAGES.add(cls().config.code)
    return cls


def get_language_registry() -> dict[str, Any]:
    return _LANGUAGE_REGISTRY


def get_opt_in_languages() -> frozenset[str]:
    """Codes of the modules registered with register_opt_in_language."""
    return frozenset(_OPT_IN_LANGUAGES)


def resolve_language_code(language: str) -> str | None:
    """Return the registered code that a language tag names, or None.

    The tag is lowercased and read with "_" as "-" ("en_GB" -> "en-gb"). Tries the
    full tag, then its base language ("pt-br" -> "pt"), each one also through
    LANGUAGE_CODE_ALIASES ("nb-no" -> "nb" -> "no").
    """
    code = (
        language.strip()
        .lower()
        .replace(_ALTERNATIVE_REGION_SEPARATOR, _REGION_SEPARATOR)
    )
    base = code.split(_REGION_SEPARATOR, 1)[0]
    for candidate in (code, base):
        for resolved in (candidate, LANGUAGE_CODE_ALIASES.get(candidate)):
            if resolved is not None and resolved in _LANGUAGE_REGISTRY:
                return resolved
    return None
