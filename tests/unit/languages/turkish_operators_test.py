from normalization.languages.base import LanguageOperators
from normalization.languages.registry import get_language_registry
from normalization.languages.turkish import TurkishOperators
from normalization.pipeline.loader import load_pipeline


def test_turkish_is_registered():
    assert get_language_registry()["tr"] is TurkishOperators


def test_turkish_pairs_dotless_and_dotted_i():
    assert TurkishOperators().config.lowercase_letters == {"I": "ı", "İ": "i"}


def test_gladia_3_reads_turkish_like_the_language_neutral_fallback():
    # The module only adds data that gladia-4's steps read.
    texts = ["Irak ve ırak", "İstanbul'da 5 kişi", "a@b.com 3.5 + 2", "Işık 20°C"]
    turkish = load_pipeline("gladia-3", "tr")
    default = load_pipeline("gladia-3", "default")
    for text in texts:
        assert turkish.normalize(text) == default.normalize(text)


def test_gladia_4_lowers_capital_i_to_dotless_i():
    pipeline = load_pipeline("gladia-4", "tr")
    assert pipeline.normalize("Irak ve ırak") == "ırak ve ırak"
    assert pipeline.normalize("İstanbul ve istanbul") == "istanbul ve istanbul"


def test_word_replacements_are_empty():
    assert TurkishOperators().get_word_replacements() == {}
    assert isinstance(TurkishOperators(), LanguageOperators)
