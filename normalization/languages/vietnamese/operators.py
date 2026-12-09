import unicodedata

from normalization.languages.base import LanguageConfig, LanguageOperators
from normalization.languages.registry import register_language
from normalization.languages.vietnamese.number_normalizer import (
    expand_compound_cardinals,
)

# Vietnamese writes every vowel with its tone (grave, acute, hook, tilde, dot below) and
# ă â ê ô ơ ư đ are letters of their own: 'bán', 'bạn', 'bàn' and 'ban' are four words.
_VOWELS = "aăâeêioôơuưy"
_TONES = ("", "\u0300", "\u0301", "\u0303", "\u0309", "\u0323")
VIETNAMESE_LETTERS = "đ" + "".join(
    unicodedata.normalize("NFC", vowel + tone) for vowel in _VOWELS for tone in _TONES
)

# Only the data that gladia-4's steps read. The fields that gladia-3's steps read keep
# the values of the language-neutral fallback, which gladia-3 used for Vietnamese before
# this module existed, so gladia-3's Vietnamese output does not change.
VIETNAMESE_CONFIG = LanguageConfig(
    code="vi",
    kept_letters=VIETNAMESE_LETTERS,
    # gladia-4's currency words: Vietnamese words do not change with the number.
    currency_words={
        "VND": ("đồng", "đồng"),
        "USD": ("đô la", "đô la"),
        "EUR": ("euro", "euro"),
    },
    currency_word_variants={"đô": "USD"},
)


@register_language
class VietnameseOperators(LanguageOperators):
    def __init__(self) -> None:
        super().__init__(VIETNAMESE_CONFIG)

    def expand_compound_cardinals(self, text: str) -> str:
        return expand_compound_cardinals(text)

    def get_word_replacements(self) -> dict[str, str]:
        from normalization.languages.vietnamese.replacements import (
            VIETNAMESE_REPLACEMENTS,
        )

        return VIETNAMESE_REPLACEMENTS
