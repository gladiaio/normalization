import pytest

from normalization.languages.base import LanguageOperators
from normalization.steps.text.remove_spaces_between_cjk_characters import (
    RemoveSpacesBetweenCjkCharactersStep,
)

from .conftest import assert_text_step_registered


def test_step_is_registered():
    assert_text_step_registered(RemoveSpacesBetweenCjkCharactersStep)


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("東京 大阪 京都", "東京大阪京都"),
        ("こんにちは と言った", "こんにちはと言った"),
        ("你好 世界", "你好世界"),
        ("14:30 に 3 キロ", "14:30 に 3 キロ"),
        ("東京 Tokyo 大阪", "東京 Tokyo 大阪"),
        ("안녕하세요 반갑습니다", "안녕하세요 반갑습니다"),
    ],
)
def test_removes_spaces_between_cjk_characters_only(
    text: str, expected: str, operators: LanguageOperators
):
    assert RemoveSpacesBetweenCjkCharactersStep()(text, operators) == expected
