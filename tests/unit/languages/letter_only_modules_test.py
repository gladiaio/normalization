import pytest

from normalization.languages.registry import get_language_registry
from normalization.pipeline.loader import load_pipeline

_LETTER_ONLY = ["cs", "hu", "pl", "tr", "vi"]
_TEXTS = [
    "Zażółć gęślą jaźń, Děkuji, kör kőr",
    "Işık ve ışık, Türkiye'nin 81 ili",
    "bán bạn bàn ban, Việt Nam",
    "a@b.com 3.5 + 2 = 5,5 € 20°C",
]


@pytest.mark.parametrize("code", _LETTER_ONLY)
def test_module_is_registered_with_kept_letters(code: str):
    operators = get_language_registry()[code]()
    assert operators.config.code == code
    assert operators.config.kept_letters
    assert operators.get_word_replacements() == {}


@pytest.mark.parametrize("code", _LETTER_ONLY)
def test_gladia_3_reads_the_language_like_the_fallback(code: str):
    # The modules only add data that gladia-4's steps read.
    language = load_pipeline("gladia-3", code)
    default = load_pipeline("gladia-3", "default")
    for text in _TEXTS:
        assert language.normalize(text) == default.normalize(text)


def test_vietnamese_tones_are_kept():
    pipeline = load_pipeline("gladia-4", "vi")
    assert pipeline.normalize("Bán bạn bàn ban") == "bán bạn bàn ban"
