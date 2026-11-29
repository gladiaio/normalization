"""The French data and short forms only gladia-4 reads; gladia-3's stay as they are."""

import pytest

from normalization.languages.french import FrenchOperators


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("M. Dupont", "monsieur Dupont"),
        ("MM. Dupont et Durand", "messieurs Dupont et Durand"),
        ("Bonjour M. Élie", "Bonjour monsieur Élie"),
        # Not a title: no dot, or no name after it.
        ("la lettre M", "la lettre M"),
        ("M Dupont", "M Dupont"),
        ("la lettre M. puis", "la lettre M. puis"),
    ],
)
def test_title_with_a_dot(text: str, expected: str) -> None:
    assert FrenchOperators().expand_contractions_and_short_forms(text) == expected


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("20 pour 100", "20 pourcent"),
        ("vingt pour cent des gens", "vingt pourcent des gens"),
        ("2,5 pour cent", "2,5 pourcent"),
        ("de la place pour 100 personnes", "de la place pour 100 personnes"),
        ("pour cent personnes", "pour cent personnes"),
    ],
)
def test_percent_only_after_a_number(text: str, expected: str) -> None:
    assert FrenchOperators().expand_contractions_and_short_forms(text) == expected


@pytest.mark.parametrize("word", ["monsieur", "traitee", "kilowattheures"])
def test_word_table_keeps_standard_words(word: str) -> None:
    operators = FrenchOperators()
    assert word not in operators.get_word_replacements_keeping_standard_words()
    assert word in operators.get_word_replacements()


@pytest.mark.parametrize("phrase", ["pour 100", "pour cent"])
def test_sentence_table_leaves_percent_to_its_context(phrase: str) -> None:
    config = FrenchOperators().config
    assert phrase not in (config.sentence_replacements_keeping_standard_words or {})
    assert phrase in (config.sentence_replacements or {})
