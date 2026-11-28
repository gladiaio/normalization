from . import (
    arabic,
    catalan,
    danish,
    dutch,
    english,
    finnish,
    french,
    german,
    italian,
    norwegian,
    portuguese,
    romanian,
    spanish,
    swedish,
    turkish,
)
from .base import LanguageOperators
from .registry import get_language_registry, register_language

register_language(LanguageOperators)

__all__ = [
    "arabic",
    "catalan",
    "danish",
    "dutch",
    "english",
    "finnish",
    "french",
    "german",
    "italian",
    "norwegian",
    "portuguese",
    "romanian",
    "spanish",
    "swedish",
    "turkish",
    "get_language_registry",
]
