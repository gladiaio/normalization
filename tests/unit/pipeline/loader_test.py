import logging
from pathlib import Path

import pytest

from normalization.languages.registry import (
    get_language_registry,
    get_opt_in_languages,
    resolve_language_code,
)
from normalization.pipeline import loader
from normalization.pipeline.loader import load_pipeline


@pytest.fixture(autouse=True)
def _forget_warnings(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(loader, "_WARNED_FALLBACKS", set())


@pytest.mark.parametrize(
    "tag, code",
    [
        ("en", "en"),
        ("EN", "en"),
        ("en-US", "en"),
        ("en_GB", "en"),
        ("pt-BR", "pt"),
        ("es-MX", "es"),
        ("fr-CA", "fr"),
        ("de-CH", "de"),
        ("da-DK", "da"),
        ("sv-SE", "sv"),
        ("nb", "no"),
        ("nn", "no"),
        ("NB_no", "no"),
        ("nn-NO", "no"),
        ("no-NO", "no"),
        ("default", "default"),
    ],
)
def test_resolve_language_code(tag: str, code: str) -> None:
    assert resolve_language_code(tag) == code


@pytest.mark.parametrize("tag", ["xx", "xx-YY", "", "zh-Hant"])
def test_resolve_language_code_unknown(tag: str) -> None:
    assert resolve_language_code(tag) is None


@pytest.mark.parametrize(
    "tag, code",
    [
        ("en-US", "en"),
        ("en_GB", "en"),
        ("pt-BR", "pt"),
        ("es-MX", "es"),
        ("fr-CA", "fr"),
        ("de-CH", "de"),
        ("da-DK", "da"),
        ("sv-SE", "sv"),
        ("nb", "no"),
        ("nn", "no"),
        ("no-NO", "no"),
        ("FR", "fr"),
    ],
)
def test_gladia_4_loads_the_language_module_of_a_regional_code(
    tag: str, code: str, caplog: pytest.LogCaptureFixture
) -> None:
    with caplog.at_level(logging.WARNING, logger=loader.__name__):
        pipeline = load_pipeline("gladia-4", tag)
    assert pipeline.operators.config.code == code
    assert not caplog.records


@pytest.mark.parametrize("tag", ["en-US", "pt-BR", "nb", "FR"])
def test_gladia_3_reads_the_code_as_given_and_warns(
    tag: str, caplog: pytest.LogCaptureFixture
) -> None:
    with caplog.at_level(logging.WARNING, logger=loader.__name__):
        pipeline = load_pipeline("gladia-3", tag)
    assert pipeline.operators.config.code == "default"
    assert len(caplog.records) == 1
    assert repr(tag) in caplog.records[0].getMessage()
    assert loader.RESOLVE_LANGUAGE_CODE_KEY in caplog.records[0].getMessage()


@pytest.mark.parametrize("preset", ["gladia-3", "gladia-4"])
def test_a_registered_code_loads_without_warning(
    preset: str, caplog: pytest.LogCaptureFixture
) -> None:
    with caplog.at_level(logging.WARNING, logger=loader.__name__):
        assert load_pipeline(preset, "en").operators.config.code == "en"
        assert load_pipeline(preset, "default").operators.config.code == "default"
    assert not caplog.records


@pytest.mark.parametrize("preset", ["gladia-3", "gladia-4"])
def test_an_unknown_code_falls_back_with_one_warning(
    preset: str, caplog: pytest.LogCaptureFixture
) -> None:
    with caplog.at_level(logging.WARNING, logger=loader.__name__):
        load_pipeline(preset, "xx")
        pipeline = load_pipeline(preset, "xx")
    assert pipeline.operators.config.code == "default"
    assert len(caplog.records) == 1
    assert "'xx'" in caplog.records[0].getMessage()


def test_a_custom_preset_reads_the_code_as_given(tmp_path: Path) -> None:
    preset = tmp_path / "my-preset.yaml"
    preset.write_text("name: my-preset\nstages:\n  text_pre:\n    - casefold_text\n")
    assert load_pipeline(preset, "en-US").operators.config.code == "default"
    preset.write_text(
        "name: my-preset\nresolve_language_code: true\n"
        "stages:\n  text_pre:\n    - casefold_text\n"
    )
    assert load_pipeline(preset, "en-US").operators.config.code == "en"


# --- Opt-in language modules: only the presets listing them load them ---

# Every module added after gladia-4 was published. gladia-5 lists them all.
_OPT_IN = sorted(get_opt_in_languages())


def test_the_opt_in_modules_are_registered() -> None:
    assert "ru" in _OPT_IN
    assert set(_OPT_IN) <= set(get_language_registry())


@pytest.mark.parametrize("preset", ["gladia-3", "gladia-4"])
@pytest.mark.parametrize("code", _OPT_IN)
def test_published_presets_keep_the_default_pipeline(preset: str, code: str) -> None:
    for tag in (code, f"{code}-XX", code.upper()):
        assert load_pipeline(preset, tag).operators.config.code == "default"


@pytest.mark.parametrize("code", _OPT_IN)
def test_gladia_5_loads_every_opt_in_module(code: str) -> None:
    for tag in (code, f"{code}-XX", code.upper()):
        assert load_pipeline("gladia-5", tag).operators.config.code == code


def test_a_preset_loads_only_the_modules_it_lists(tmp_path: Path) -> None:
    preset = tmp_path / "my-preset.yaml"
    preset.write_text("name: my-preset\nstages:\n  text_pre:\n    - casefold_text\n")
    assert load_pipeline(preset, "ru").operators.config.code == "default"
    preset.write_text(
        "name: my-preset\nopt_in_language_modules: [ru]\n"
        "stages:\n  text_pre:\n    - casefold_text\n"
    )
    assert load_pipeline(preset, "ru").operators.config.code == "ru"


def test_a_preset_listing_an_unknown_opt_in_module_fails(tmp_path: Path) -> None:
    preset = tmp_path / "my-preset.yaml"
    preset.write_text(
        "name: my-preset\nopt_in_language_modules: [en]\n"
        "stages:\n  text_pre:\n    - casefold_text\n"
    )
    with pytest.raises(ValueError, match="opt_in_language_modules"):
        load_pipeline(preset, "en")
