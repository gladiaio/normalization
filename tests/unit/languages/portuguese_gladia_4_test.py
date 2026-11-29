"""The Portuguese data and short forms only gladia-4 reads; gladia-3's stay as they are."""

import pytest

from normalization.languages.portuguese import PortugueseOperators


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("disse-me que sim", "disse-me que sim"),
        ("dar-te-ei", "dar-te-ei"),
        ("o controle remoto", "o controlo remoto"),
        ("Os controles", "Os controlos"),
        ("as equipes técnicas", "as equipas técnicas"),
        ("nossa equipe", "nossa equipa"),
        ("trabalho em equipe", "trabalho em equipa"),
        ("fora de controle", "fora de controlo"),
        # Verb forms, and a noun after a determiner of the other gender.
        ("que tu controles isso", "que tu controles isso"),
        ("que ele controle a situação", "que ele controle a situação"),
        ("a controle", "a controle"),
    ],
)
def test_short_forms(text: str, expected: str) -> None:
    assert PortugueseOperators().expand_contractions_and_short_forms(text) == expected


def test_gladia_3_still_merges_clitics() -> None:
    assert PortugueseOperators().expand_contractions("disse-me") == "disseme"


@pytest.mark.parametrize("word", ["emails", "controles", "equipe"])
def test_word_table_keeps_standard_words(word: str) -> None:
    operators = PortugueseOperators()
    assert word not in operators.get_word_replacements_keeping_standard_words()
    assert word in operators.get_word_replacements()


def test_sentence_table_keeps_only_the_hyphenated_email() -> None:
    config = PortugueseOperators().config
    assert config.sentence_replacements_keeping_standard_words == {
        "e-mails": "emails",
        "e-mail": "email",
    }
