"""The German data only gladia-4 reads; gladia-3's stays as it is."""

import pytest

from normalization.languages.german import GermanOperators


@pytest.mark.parametrize("word", ["eines", "einmal", "konnt", "u.", "chr.", "st."])
def test_word_table_keeps_standard_words(word: str) -> None:
    operators = GermanOperators()
    assert word not in operators.get_word_replacements_keeping_standard_words()
    assert word in operators.get_word_replacements()


def test_other_entries_are_kept() -> None:
    table = GermanOperators().get_word_replacements_keeping_standard_words()
    assert table["kilometer"] == "km"
