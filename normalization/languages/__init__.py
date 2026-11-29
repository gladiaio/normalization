from . import (
    arabic,
    catalan,
    czech,
    danish,
    dutch,
    english,
    finnish,
    french,
    german,
    hungarian,
    italian,
    norwegian,
    polish,
    portuguese,
    romanian,
    spanish,
    swedish,
    turkish,
    vietnamese,
)
from .base import LanguageOperators
from .registry import get_language_registry, register_language

register_language(LanguageOperators)

__all__ = [
    "arabic",
    "catalan",
    "czech",
    "danish",
    "dutch",
    "english",
    "finnish",
    "french",
    "german",
    "hungarian",
    "italian",
    "norwegian",
    "polish",
    "portuguese",
    "romanian",
    "spanish",
    "swedish",
    "turkish",
    "vietnamese",
    "get_language_registry",
]
