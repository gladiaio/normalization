from typing import Any

_LANGUAGE_REGISTRY: dict[str, Any] = {}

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


def get_language_registry() -> dict[str, Any]:
    return _LANGUAGE_REGISTRY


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
