"""Swedish gladia-3 surface-form rules from the FLEURS sv issue list."""

import pytest

from normalization.pipeline.loader import load_pipeline


@pytest.fixture(scope="module")
def pipeline():
    return load_pipeline("gladia-3", "sv")


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("23.35", "23:35"),
        ("23:35", "23:35"),
        ("kl. 14.30", "klockan 14:30"),
        ("Återkomst-chocken", "aterkomstchocken"),
        ("återkomstchocken", "aterkomstchocken"),
        ("Dr. Moll", "doktor moll"),
        ("Barcelona's", "barcelonas"),
        ("11-4", "11 4"),
        ("fem, sex, sju", "5 6 7"),
        ("10–12 år", "10 12 ar"),
        ("1990-1995", "1990 1995"),
        ("1 500 kronor", "1500 kronor"),
        ("typ 1-diabetes", "typ 1 diabetes"),
        ("diabetes typ 2", "diabetes typ 2"),
        ("kr", "kronor"),
        ("öh jag vet", "jag vet"),
        ("äh nej", "nej"),
        ("ehm ja", "ja"),
        ("han sa liksom inte", "han sa liksom inte"),
        ("t.ex.", "till exempel"),
        ("bl.a.", "bland annat"),
        ("osv.", "och sa vidare"),
        ("1:a", "forsta"),
        ("3:e", "tredje"),
        ("4:or", "fyror"),
        ("USA:s", "usas"),
        ("75.6", "75 komma 6"),
        ("75,6", "75 komma 6"),
        ("nittonhundranittio", "1990"),
        ("Karl XII", "karl 12"),
        ("5 km", "5 kilometer"),
        ("20 °C", "20 grader celsius"),
        ("§ 5", "paragraf 5"),
        ("3/4", "3/4"),
        ("½", "1/2"),
        ("192.168.1.1", "192 punkt 168 punkt 1 punkt 1"),
        ("1.234,56", "1234 komma 56"),
    ],
)
def test_swedish_gladia_3_issue_cases(pipeline, text: str, expected: str) -> None:
    assert pipeline.normalize(text) == expected


def test_later_presets_keep_locked_swedish_outputs() -> None:
    gladia_4 = load_pipeline("gladia-4", "sv")
    gladia_5 = load_pipeline("gladia-5", "sv")
    assert gladia_4.normalize("t.ex.") == "t ex"
    assert gladia_4.normalize("5km") == "5 km"
    assert gladia_4.normalize("Karl XII") == "karl 12:e"
    assert gladia_4.normalize("23.35") == "23 komma 35"
    assert gladia_4.normalize("3/4") == "3 4"
    assert gladia_4.normalize("§ 5") == "5"
    assert gladia_5.normalize("5km") == "5 km"
    assert gladia_5.normalize("3/4") == "3/4"
    assert gladia_5.normalize("23.35") == "23 komma 35"
