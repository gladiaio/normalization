from normalization.languages.base import LanguageConfig, LanguageOperators
from normalization.languages.registry import register_language

# The Czech letters with a mark are letters of their own: 'řeka' is not 'reka'.
CZECH_LETTERS = "áčďéěíňóřšťúůýž"

# Only the data that gladia-4's steps read. The fields that gladia-3's steps read keep
# the values of the language-neutral fallback, which gladia-3 used for Czech before
# this module existed, so gladia-3's Czech output does not change.
CZECH_CONFIG = LanguageConfig(
    code="cs",
    kept_letters=CZECH_LETTERS,
)


@register_language
class CzechOperators(LanguageOperators):
    def __init__(self) -> None:
        super().__init__(CZECH_CONFIG)

    def get_word_replacements(self) -> dict[str, str]:
        from normalization.languages.czech.replacements import CZECH_REPLACEMENTS

        return CZECH_REPLACEMENTS
