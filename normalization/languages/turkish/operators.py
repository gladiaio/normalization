from normalization.languages.base import LanguageConfig, LanguageOperators
from normalization.languages.registry import register_language

# Only the data that gladia-4's steps read. The fields that gladia-3's steps read keep
# the values of the language-neutral fallback, which gladia-3 used for Turkish before
# this module existed, so gladia-3's Turkish output does not change.
TURKISH_CONFIG = LanguageConfig(
    code="tr",
    # Turkish pairs dotless I with ı and dotted İ with i.
    lowercase_letters={"I": "ı", "İ": "i"},
)


@register_language
class TurkishOperators(LanguageOperators):
    def __init__(self) -> None:
        super().__init__(TURKISH_CONFIG)

    def get_word_replacements(self) -> dict[str, str]:
        from normalization.languages.turkish.replacements import TURKISH_REPLACEMENTS

        return TURKISH_REPLACEMENTS
