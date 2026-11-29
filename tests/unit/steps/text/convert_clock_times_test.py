import pytest

from normalization.languages.base import LanguageOperators
from normalization.languages.registry import get_language_registry
from normalization.steps.text.convert_clock_times import ConvertClockTimesStep

from .conftest import assert_text_step_registered


def _convert(language: str, text: str) -> str:
    operators = get_language_registry()[language]()
    return ConvertClockTimesStep()(text, operators).replace("§", ":")


def test_step_is_registered():
    assert_text_step_registered(ConvertClockTimesStep)


@pytest.mark.parametrize(
    ("language", "text", "expected"),
    [
        ("de", "12.30 Uhr", "12:30"),
        ("de", "bis 17.45 Uhr", "bis 17:45"),
        ("da", "kl. 19.30", "kl. 19:30"),
        ("it", "alle 15.45", "alle 15:45"),
        ("fr", "il est 14h30", "il est 14:30"),
        ("fr", "quatorze heures trente", "14:30"),
        ("de", "zwölf Uhr dreißig", "12:30"),
        ("nl", "om 14u30", "om 14:30"),
        ("en", "five o clock", "5:00"),
        ("fr", "à huit heures et quart", "à 8:15"),
        ("fr", "huit heures moins le quart", "7:45"),
        ("es", "a las tres y media", "a las 3:30"),
        ("en", "half past three", "3:30"),
        ("en", "quarter to 1", "12:45"),
        ("de", "um halb zehn", "um 9:30"),
        ("da", "klokken nitten tredive", "klokken 19:30"),
        ("en", "at eight thirty tomorrow", "at 8:30 tomorrow"),
        # A digit word the number expansion keeps as a word.
        ("en", "half past one", "1:30"),
        ("de", "um halb eins", "um 12:30"),
        ("fr", "à deux heures et demie", "à 2:30"),
        # A whole hour after a preposition or a cue, with an hour word or alone
        # after a full-hour cue; named hours after a preposition.
        ("fr", "à 8 heures", "à 8:00"),
        ("fr", "à 8h", "à 8:00"),
        ("de", "um acht Uhr", "um 8:00"),
        ("de", "um 8.00", "um 8:00"),
        ("es", "a las ocho", "a las 8:00"),
        ("es", "a la una y media", "a la 1:30"),
        ("it", "alle otto", "alle 8:00"),
        ("da", "klokken otte", "klokken 8:00"),
        ("en", "at eight o'clock", "at 8:00"),
        ("fr", "à midi", "à 12:00"),
        ("fr", "à midi et demi", "à 12:30"),
        ("en", "by midnight", "by 0:00"),
        # Both ends of a range of hours.
        ("fr", "de 9h à 17h", "de 9:00 à 17:00"),
        ("de", "von 9 bis 17 Uhr", "von 9:00 bis 17:00"),
        ("es", "de 9 a 17 h", "de 9:00 a 17:00"),
        ("en", "from 9 to 5", "from 9:00 to 5:00"),
        # Romanian: a whole hour after "ora" or written ".00", minutes joined with "și",
        # digits around the joiner, ranges, minutes of 1-9 after "ora" only.
        ("ro", "la ora 8", "la ora 8:00"),
        ("ro", "la 8.00", "la 8:00"),
        ("ro", "la 8.30", "la 8:30"),
        ("ro", "la opt și treizeci", "la 8:30"),
        ("ro", "la șapte patruzeci și cinci", "la 7:45"),
        ("ro", "la 7 și 15", "la 7:15"),
        ("ro", "la ora opt și trei", "la ora 8:03"),
        ("ro", "la opt fără un sfert", "la 7:45"),
        ("ro", "de la 8 la 16", "de la 8:00 la 16:00"),
        ("ro", "între 8 și 16", "între 8:00 și 16:00"),
        # A range said with a word that only marks a clock time is one of hours.
        ("ro", "de la ora 9 la ora 12", "de la ora 9:00 la ora 12:00"),
        # A word ending like a plural that is no noun.
        ("ro", "la ora opt și plecăm", "la ora 8:00 și plecăm"),
        ("ro", "la ora 8 vii", "la ora 8:00 vii"),
        # Minutes of up to three words.
        ("es", "las nueve cuarenta y cinco", "las 9:45"),
    ],
)
def test_clock_times_are_read(language: str, text: str, expected: str):
    assert _convert(language, text) == expected


@pytest.mark.parametrize(
    ("language", "text"),
    [
        # Not next to a clock time word: a decimal.
        ("de", "3.5 Prozent"),
        ("de", "12.30"),
        # An amount follows.
        ("de", "um 3.50 Euro"),
        ("de", "um 3.50 €"),
        # Out of range.
        ("de", "um 25.30"),
        ("de", "um 9.75"),
        # After a preposition, no dotted time: it also comes before amounts.
        ("de", "um 9.30"),
        ("de", "um 2.50 Meter höher"),
        ("de", "der Zins sinkt um 0.25 Prozentpunkte"),
        ("en", "rates are at 5.25 percent"),
        ("de", "gültig bis 15.03."),
        # After a preposition, a year said in two pairs is not a time.
        ("de", "ab zwanzig fünfundzwanzig"),
        ("nl", "vanaf twintig vijfentwintig"),
        # Words read together as one number are that number (80, not 4:20).
        ("fr", "à quatre vingt pour cent"),
        # A percent word after a time is an amount.
        ("da", "klokken 5.25 procent"),
        # Without a preposition, an hour word may be a duration; a named hour is
        # a word.
        ("fr", "pendant 8 heures"),
        ("de", "8 Uhr morgens"),
        ("fr", "le Midi"),
        ("fr", "à une amie"),
        # A clock-only hour word is the hour right after a cue only.
        ("pt", "3 uma pessoa"),
        # A range of numbers, not of hours.
        ("fr", "de 3 à 4 ans"),
        ("en", "from 3 to 4 years"),
        ("en", "from 1 to 10"),
        # A lone hour word may be a duration.
        ("fr", "pendant 8 heures"),
        # A one-word phrase needs a clock time word.
        ("de", "halb zehn"),
        ("nl", "het is half tien"),
        # Spoken minutes after the hour need a clock time word or a clock hour word.
        ("es", "tiene tres y media"),
        # A lone digit word after the hour is a count, not minutes.
        ("en", "at eight five people"),
        ("en", "we met at one point"),
        # Romanian quantities said like a time (clock_time_is_quantity).
        ("ro", "la opt zece oameni"),
        ("ro", "la cinci douăzeci de mașini"),
        ("ro", "am venit la 8 oameni"),
        ("ro", "la 8 la sută"),
        ("ro", "crește la 8"),
        ("ro", "costă la trei și douăzeci"),
        ("ro", "după trei și jumătate de ani"),
        ("ro", "plătim la 1 decembrie"),
        ("ro", "scorul e unu la cinci"),
        ("ro", "la doi, trei oameni"),
        # A bare hour after "la", a preposition, is no time (fr "à huit").
        ("ro", "la opt"),
        ("ro", "am ajuns la 3"),
        ("ro", "locuiesc la 8"),
        ("ro", "s-a terminat la 3-0"),
        ("ro", "la 1/2 din preț"),
        # A range of numbers: neither end is read on its own.
        ("ro", "de la 1 la 10"),
        ("ro", "de la 3 la 4 ani"),
        # Minutes of 1-9 after "la", a preposition, are a count.
        ("ro", "la trei și patru"),
    ],
)
def test_other_numbers_are_left_alone(language: str, text: str):
    assert _convert(language, text) == text


def test_language_without_clock_data_is_unchanged(operators):
    assert ConvertClockTimesStep()("o 14.30", operators) == "o 14.30"


class _Quantities(LanguageOperators):
    """Spanish clock data with a language that reads every time before "personas"
    as a quantity."""

    def __init__(self) -> None:
        super().__init__(get_language_registry()["es"]().config)
        self.calls: list[tuple[str, str, str]] = []

    def clock_time_is_quantity(self, before: str, cue: str, after: str) -> bool:
        self.calls.append((before, cue, after))
        return after.lstrip().startswith("personas")


def test_language_tells_quantities_from_times():
    operators = _Quantities()
    step = ConvertClockTimesStep()
    assert step("vienen a las ocho personas", operators) == "vienen a las ocho personas"
    assert ("vienen ", "a las", " personas") in operators.calls
    assert step("vienen a las ocho", operators).replace("§", ":") == "vienen a las 8:00"
