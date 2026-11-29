import pytest

from normalization.languages.arabic import ArabicOperators
from normalization.languages.base import LanguageOperators
from normalization.languages.danish import DanishOperators
from normalization.languages.dutch import DutchOperators
from normalization.languages.english import EnglishOperators
from normalization.languages.finnish import FinnishOperators
from normalization.languages.french import FrenchOperators
from normalization.languages.italian import ItalianOperators
from normalization.languages.portuguese import PortugueseOperators
from normalization.languages.romanian import RomanianOperators
from normalization.languages.spanish import SpanishOperators
from normalization.steps import get_step_registry


@pytest.fixture
def operators():
    return LanguageOperators()


@pytest.fixture
def english_operators():
    return EnglishOperators()


@pytest.fixture
def french_operators():
    return FrenchOperators()


@pytest.fixture
def dutch_operators():
    return DutchOperators()


@pytest.fixture
def arabic_operators():
    return ArabicOperators()


@pytest.fixture
def danish_operators():
    return DanishOperators()


@pytest.fixture
def finnish_operators():
    return FinnishOperators()


@pytest.fixture
def italian_operators():
    return ItalianOperators()


@pytest.fixture
def portuguese_operators():
    return PortugueseOperators()


@pytest.fixture
def romanian_operators():
    return RomanianOperators()


@pytest.fixture
def spanish_operators():
    return SpanishOperators()


def assert_text_step_registered(step_cls):
    """Verify a text step is properly registered under its name."""
    registry = get_step_registry()
    assert step_cls.name in registry["text"]
    assert registry["text"][step_cls.name] is step_cls
