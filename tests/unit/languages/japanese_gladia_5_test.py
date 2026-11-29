"""gladia-5 reads the script variants of one Japanese word alike (#58)."""

import pytest

from normalization import load_pipeline


@pytest.fixture(scope="module")
def ja():
    return load_pipeline("gladia-5", "ja")


@pytest.mark.parametrize(
    "forms",
    [
        ("コロコロ", "ころころ", "ｺﾛｺﾛ"),
        ("人々", "人人"),
        ("コンピューター", "コンピュータ"),
        ("3ヶ月", "3ヵ月", "3か月", "三ヶ月"),
        ("ヴァイオリン", "ゔぁいおりん"),
    ],
)
def test_variants_are_equal(ja, forms: tuple[str, ...]) -> None:
    assert len({ja.normalize(form) for form in forms}) == 1


@pytest.mark.parametrize(
    ("a", "b"),
    [("鳴った", "なった"), ("箸", "橋"), ("ハード", "ハド"), ("ビザ", "ヒサ")],
)
def test_different_words_stay_different(ja, a: str, b: str) -> None:
    assert ja.normalize(a) != ja.normalize(b)


@pytest.mark.parametrize("preset", ["gladia-3", "gladia-4"])
def test_published_presets_keep_katakana(preset: str) -> None:
    assert load_pipeline(preset, "ja").normalize("コロコロ") == "コロコロ"


def test_other_languages_keep_katakana() -> None:
    assert load_pipeline("gladia-5", "en").normalize("コロコロ") == "コロコロ"
