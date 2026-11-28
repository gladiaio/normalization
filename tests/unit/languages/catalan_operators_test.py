from normalization.languages.catalan import CatalanOperators
from normalization.languages.registry import get_language_registry
from normalization.pipeline.loader import load_pipeline


def test_catalan_is_registered():
    assert get_language_registry()["ca"] is CatalanOperators
    assert CatalanOperators().get_word_replacements() == {}


def test_gladia_3_reads_catalan_like_the_language_neutral_fallback():
    # The module only adds data that gladia-4's steps read.
    texts = ["L'home i la dona", "un got d'aigua", "a@b.com 3.5 + 2", "20°C"]
    catalan = load_pipeline("gladia-3", "ca")
    default = load_pipeline("gladia-3", "default")
    for text in texts:
        assert catalan.normalize(text) == default.normalize(text)


def test_gladia_4_keeps_an_elided_article_apart():
    assert load_pipeline("gladia-4", "ca").normalize("L'home") == "l home"
