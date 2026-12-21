import unicodedata
from pathlib import Path
from typing import Literal

import pytest

from normalization import load_pipeline
from normalization.pipeline.base import NormalizationPipeline

_COMPOUNDS = [
    ("hai mươi lăm và 25", "25 và 25"),
    ("hai mươi mốt người", "21 người"),
    ("mười lăm phút", "15 phút"),
    ("ba trăm linh bốn", "304"),
    ("ba trăm lẻ bốn", "304"),
    ("bốn nghìn hai trăm đồng", "4200 đồng"),
    ("bốn ngàn hai trăm đồng", "4200 đồng"),
    ("một triệu không trăm lẻ năm", "1000005"),
    ("một triệu không trăm lẻ hai", "1000002"),
    ("một triệu hai trăm nghìn", "1200000"),
    ("một tỷ hai triệu", "1002000000"),
    ("bảy trăm đồng", "700 đồng"),
]
_UNCHANGED = [
    "năm nay",
    "ba mẹ",
    "vài ba hôm",
    "một số người",
    "một nghìn hai triệu",
    "bốn nghìn năm",
    "một triệu hai cho cả bộ",
    "hai nghìn ba",
    "một tỷ bảy",
    "ba trăm năm",
    "tư vấn",
]


@pytest.fixture
def preview_config(tmp_path: Path) -> Path:
    # Exercise the opt-in step without adding it to an immutable released preset.
    base = Path(__file__).resolve().parents[3] / "normalization/presets/gladia-5.yaml"
    config = tmp_path / "compounds.yaml"
    after = (
        "    - expand_written_numbers_to_digits_protecting_ordinals_keeping_emails\n"
    )
    yaml = base.read_text(encoding="utf-8")
    assert yaml.count(after) == 1
    config.write_text(
        yaml.replace(after, after + "    - expand_compound_cardinals_keeping_emails\n"),
        encoding="utf-8",
    )
    return config


@pytest.fixture
def preview(preview_config: Path) -> NormalizationPipeline:
    return load_pipeline(preview_config, "vi-VN")


@pytest.mark.parametrize(
    ("language", "resolved"), (("en-US", "en"), ("xx-ZZ", "default"))
)
def test_opt_in_step_is_a_no_op_outside_vietnamese(
    preview_config: Path, language: str, resolved: str
) -> None:
    preview = load_pipeline(preview_config, language)
    base = load_pipeline("gladia-5", language)
    description = preview.describe()
    assert description["language"] == resolved
    assert "expand_compound_cardinals_keeping_emails" in description["text_pre_steps"]
    for source in (
        "Hai mươi lăm và 25",
        "There are twenty-five items",
        "john123@example.org gửi mười lăm thư",
    ):
        assert preview.normalize(source) == base.normalize(source)


@pytest.mark.parametrize(("source", "expected"), _COMPOUNDS)
@pytest.mark.parametrize("form", ("NFC", "NFD"))
def test_compound_cardinals(
    preview: NormalizationPipeline,
    source: str,
    expected: str,
    form: Literal["NFC", "NFD"],
) -> None:
    assert preview.normalize(unicodedata.normalize(form, source)) == expected


@pytest.mark.parametrize("source", _UNCHANGED)
def test_ambiguous_spans_stay_words(
    preview: NormalizationPipeline, source: str
) -> None:
    assert preview.normalize(source) == source


def test_protected_email_is_not_rewritten(preview: NormalizationPipeline) -> None:
    base = load_pipeline("gladia-5", "vi")
    assert preview.normalize("john123@example.org gửi mười lăm thư") == base.normalize(
        "john123@example.org gửi 15 thư"
    )


@pytest.mark.parametrize(
    ("preset", "expected"),
    [
        ("gladia-3", "hai muoi lam va 25"),
        ("gladia-4", "hai mươi lăm và 25"),
        ("gladia-5", "hai mươi lăm và 25"),
    ],
)
def test_released_presets_still_have_original_output(
    preset: str, expected: str
) -> None:
    assert load_pipeline(preset, "vi").normalize("hai mươi lăm và 25") == expected


@pytest.mark.parametrize(
    "source",
    (
        "Vài ba trăm người đến dự.",
        "Dăm ba trăm nghìn thì xem lại.",
        "Mười lăm phẩy hai là kết quả.",
        "Ba phẩy hai mươi lăm là kết quả.",
        "Thứ hai mươi lăm trong danh sách.",
        "Âm hai mươi lăm độ.",
        "Hai mươi lăm độ C.",
        "Vài hai mươi lăm nghìn thì không đúng ngữ pháp.",
        "Mật khẩu có cụm mười lăm.",
        "Bức tranh có đề chữ 'hai mươi lăm'.",
        "Trong bài có câu “hai mươi lăm”.",
    ),
)
def test_syntax_outside_compound_scope_stays_unchanged(
    preview: NormalizationPipeline, source: str
) -> None:
    base = load_pipeline("gladia-5", "vi")
    for form in ("NFC", "NFD"):
        text = unicodedata.normalize(form, source)
        assert preview.normalize(text) == base.normalize(text)


def test_currency_is_not_confused_with_degrees(preview: NormalizationPipeline) -> None:
    base = load_pipeline("gladia-5", "vi")
    assert preview.normalize("hai mươi lăm đô") == base.normalize("25 đô")
    assert preview.normalize("hai mươi lăm độ") == base.normalize("hai mươi lăm độ")


def test_quoted_compound_does_not_block_a_later_cardinal(
    preview: NormalizationPipeline,
) -> None:
    base = load_pipeline("gladia-5", "vi")
    assert preview.normalize(
        "gõ 'mười lăm'; rồi gửi hai mươi lăm thư"
    ) == base.normalize("gõ 'mười lăm'; rồi gửi 25 thư")


@pytest.mark.parametrize(
    "prefix",
    (
        "khoảng",
        "chừng",
        "tầm",
        "xấp xỉ",
        "ước chừng",
        "cỡ",
        "độ",
        "gần",
        "ước tính",
        "vào khoảng",
        "khoảng độ",
        "ước khoảng",
        "dăm",
        "vài",
    ),
)
def test_approximate_compound_stays_in_words(
    preview: NormalizationPipeline, prefix: str
) -> None:
    base = load_pipeline("gladia-5", "vi")
    for form in ("NFC", "NFD"):
        text = unicodedata.normalize(form, f"Có {prefix} hai mươi lăm người.")
        assert preview.normalize(text) == base.normalize(text)


@pytest.mark.parametrize(
    ("source", "expected"),
    (
        ("tính hai mươi lăm người", "tính 25 người"),
        ("khoảng: hai mươi lăm người", "khoảng: 25 người"),
        ("xấp, xỉ hai mươi lăm người", "xấp, xỉ 25 người"),
        (
            "khoảng hai mươi lăm người, đúng mười lăm khách",
            "khoảng hai mươi lăm người, đúng 15 khách",
        ),
    ),
)
def test_approximation_guard_is_local(
    preview: NormalizationPipeline, source: str, expected: str
) -> None:
    base = load_pipeline("gladia-5", "vi")
    assert preview.normalize(source) == base.normalize(expected)
