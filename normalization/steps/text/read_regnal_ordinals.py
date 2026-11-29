import re

from normalization.constants.protectors import (
    ORDINAL_DIGIT_LETTERS,
    ORDINAL_PLACEHOLDER_END,
    ORDINAL_PLACEHOLDER_PREFIX,
    ordinal_placeholder,
)
from normalization.languages.base import LanguageOperators
from normalization.steps.base import TextStep
from normalization.steps.registry import register_step
from normalization.steps.text.convert_roman_numerals_to_digits import (
    numbering_words_alternatives,
)

_ORDINAL_PLACEHOLDER = (
    rf"{ORDINAL_PLACEHOLDER_PREFIX}[{ORDINAL_DIGIT_LETTERS}]+{ORDINAL_PLACEHOLDER_END}"
)


def _alternatives(words: list[str]) -> str:
    return "|".join(
        re.escape(word)
        for word in sorted(words, key=lambda word: len(word), reverse=True)
    )


@register_step
class ReadRegnalOrdinalsStep(TextStep):
    """Write the ordinal said after a regnal name the way its Roman numeral is written.

    A regnal number is said as an ordinal in most languages ('Henry the Fifth', de
    'Ludwig der Vierzehnte', sv 'Karl den tolfte'), and
    convert_uppercase_roman_numerals_to_digits writes the numeral as that ordinal
    ('Henry V' -> 'Henry 5th'). After a name of ``operators.config.regnal_names``:

    - the article between the name and its ordinal is dropped
      (``operators.config.regnal_articles``: 'Henry the 5th' -> 'Henry 5th');
    - a spelled ordinal that the number expansion leaves as a word, as it also means
      something else, is read (``operators.config.regnal_spelled_ordinals``: es
      'Felipe segundo' -> 'Felipe 2º'; fi 'Kaarle kahdestoista' -> 'Kaarle 12'), as an
      ordinal up to ``operators.config.regnal_ordinal_max`` and as a cardinal above.

    Runs after the number expansion and fold_spelled_ordinals, which write the other
    spelled ordinals as ordinals ('Fifth' -> '5th', 'Vierzehnte' -> '14.').
    """

    name = "read_regnal_ordinals"

    def __call__(self, text: str, operators: LanguageOperators) -> str:
        config = operators.config
        if not config.regnal_names:
            return text
        name_alternatives = numbering_words_alternatives(config.regnal_names)
        spelled = {
            word.lower(): digits
            for word, digits in (config.regnal_spelled_ordinals or {}).items()
        }
        tokens = [_ORDINAL_PLACEHOLDER]
        # A digit ordinal the expansion wrote (en "5th", nl "3e"), not yet held.
        suffixes = (config.ordinal_suffixes or []) + [
            s for s in config.digit_ordinal_suffixes or [] if s.isalpha()
        ]
        if suffixes:
            tokens.append(rf"\d+(?:{_alternatives(suffixes)})")
        if spelled:
            tokens.append(_alternatives(list(spelled)))
        article = ""
        if config.regnal_articles:
            article = rf"(?:(?P<article>{_alternatives(config.regnal_articles)})\s+)?"
        pattern = re.compile(
            rf"(?<!\w)(?P<name>{name_alternatives})\s+{article}"
            rf"(?P<token>{'|'.join(tokens)})(?!\w)",
            re.IGNORECASE,
        )
        highest = config.regnal_ordinal_max

        def _read(match: re.Match) -> str:
            token = match.group("token")
            digits = spelled.get(token.lower())
            if digits is not None:
                token = (
                    ordinal_placeholder(digits)
                    if highest is not None and int(digits) <= highest
                    else digits
                )
            return f"{match.group('name')} {token}"

        return pattern.sub(_read, text)
