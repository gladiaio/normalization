import re

from normalization.languages.base import LanguageOperators
from normalization.steps.base import TextStep
from normalization.steps.registry import register_step

# The hyphen, and the Unicode hyphen and non-breaking hyphen.
_HYPHENS = "-‐‑"
# The signs of a gender-inclusive form: "Kund*innen", "Kund:innen", "Kund_innen".
_GENDER_SIGNS = "*:_"
_LETTER = r"[^\W\d_]"


def _alternatives(words: list[str]) -> str:
    return "|".join(
        re.escape(w) for w in sorted(words, key=lambda w: len(w), reverse=True)
    )


@register_step
class JoinHyphenatedCompoundsStep(TextStep):
    """Write a compound that is spelled both with a hyphen and closed in its closed form.

    - a prefix of ``operators.config.joined_hyphen_prefixes`` joins the next word across
      a hyphen ('e-mail' -> 'email', fr 'micro-ondes' -> 'microondes');
    - a compound of ``joined_hyphen_compounds`` written with its hyphen is written closed
      ('week-end' -> 'weekend', 'good-bye' -> 'goodbye', 'T-shirt' -> 'Tshirt');
    - a suffix of ``joined_gender_suffixes`` joins the word across '*', ':' or '_'
      (de 'Kund*innen' -> 'Kundinnen').

    Any other hyphen between two letters is left to remove_symbols, which writes a
    space: 'well-known' meets 'well known', 'Jean-Pierre' meets 'Jean Pierre', and the
    clitics written with a hyphen (pt 'diga-me', ro 's-a') stay apart. Matched in any
    case, as whole words.
    """

    name = "join_hyphenated_compounds"

    def __call__(self, text: str, operators: LanguageOperators) -> str:
        config = operators.config
        if config.joined_hyphen_compounds:
            pattern = (
                rf"(?<!\w)(?:{_alternatives(config.joined_hyphen_compounds)})(?!\w)"
            )
            text = re.sub(
                pattern,
                lambda m: re.sub(f"[{_HYPHENS}]", "", m.group(0)),
                text,
                flags=re.IGNORECASE,
            )
        if config.joined_hyphen_prefixes:
            prefixes = _alternatives(config.joined_hyphen_prefixes)
            text = re.sub(
                rf"(?<!\w)({prefixes})[{_HYPHENS}](?={_LETTER})",
                r"\1",
                text,
                flags=re.IGNORECASE,
            )
        if config.joined_gender_suffixes:
            suffixes = _alternatives(config.joined_gender_suffixes)
            text = re.sub(
                rf"(?<={_LETTER})[{re.escape(_GENDER_SIGNS)}](?=(?:{suffixes})(?!\w))",
                "",
                text,
                flags=re.IGNORECASE,
            )
        return text
