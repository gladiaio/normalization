import pytest

from normalization.steps.text.placeholders import (
    ProtectEmailSymbolsKeepingSentenceEndStep,
)

from .conftest import assert_text_step_registered


def test_step_is_registered():
    assert_text_step_registered(ProtectEmailSymbolsKeepingSentenceEndStep)


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("john@example.com. Thanks", "johnXATXexampleXDOTXcom. Thanks"),
        ("JOHN.DOE@EXAMPLE.COM", "johnXDOTXdoeXATXexampleXDOTXcom"),
        ("john123@example.com", "john123XATXexampleXDOTXcom"),
        ("no address here.", "no address here."),
    ],
)
def test_address_is_one_token_without_the_full_stop(
    operators, text: str, expected: str
):
    assert ProtectEmailSymbolsKeepingSentenceEndStep()(text, operators) == expected
