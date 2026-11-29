import pytest

from normalization.languages.registry import get_language_registry

# Modules that only carry data read by gladia-4's steps (their letters): their
# symbols_to_words stays empty like the language-neutral fallback's, which gladia-3
# used for them before the module existed, so gladia-3's output does not change.
_GLADIA_4_LETTER_ONLY = {"ca", "cs", "hu", "pl", "tr", "vi"}


@pytest.mark.parametrize(
    "language_code,operators_cls", list(get_language_registry().items())
)
def test_symbols_to_words_not_empty(language_code, operators_cls):
    if language_code == "default" or language_code in _GLADIA_4_LETTER_ONLY:
        return
    ops = operators_cls()
    symbols_to_words = ops.config.symbols_to_words
    assert symbols_to_words, f"Symbols to words is empty for language '{language_code}'"


@pytest.mark.parametrize(
    "language_code,operators_cls", list(get_language_registry().items())
)
def test_minimum_symbols_to_words(language_code, operators_cls):
    minimum_symbols_tbd = ["@", ".", "+"]
    ops = operators_cls()
    if language_code == "default" or language_code in _GLADIA_4_LETTER_ONLY:
        return
    symbols_to_words = ops.config.symbols_to_words
    for symbol in minimum_symbols_tbd:
        assert symbol in symbols_to_words, (
            f"Symbol '{symbol}' is not in symbols to words for language '{language_code}'"
        )
