from normalization.constants.protectors import ProtectPlaceholder
from normalization.languages.base import LanguageOperators
from normalization.steps.base import TextStep
from normalization.steps.registry import register_step


@register_step
class FixOneWordInNumericContextsStep(TextStep):
    """Convert the word for 'one' to its digit when adjacent to other digits.

    Example (English): '10 one one' -> '10 1 1', 'one 5' -> '1 5'
    """

    name = "fix_one_word_in_numeric_contexts"

    def __call__(self, text: str, operators: LanguageOperators) -> str:
        return operators.fix_one_word_in_numeric_contexts(text)


@register_step
class FixOneWordInNumericContextsAcrossNumberSeparatorsStep(TextStep):
    """Convert the word for 'one' to its digit when adjacent to other digits,
    seeing through the list marker glued to a number.

    protect_number_separators_keeping_numbers_apart writes "2:1" as "2 ¶1"; a number
    expansion that spells a lone 1 (en "one") makes it "2 ¶one", which
    fix_one_word_in_numeric_contexts does not see as next to a digit. This step
    runs the language's fix with the glued markers taken out, then puts them back
    on the same words ("2 ¶1"). A marker with a space on both sides (a comma or a
    sentence end, "2023, uma pessoa") stays a boundary. When the fix changes the
    number of words, the markers cannot be put back and the text is fixed as is.
    """

    name = "fix_one_word_in_numeric_contexts_across_number_separators"

    def __call__(self, text: str, operators: LanguageOperators) -> str:
        marker = ProtectPlaceholder.NUMBER_LIST_COMMA.value
        words = text.split(" ")
        marked = {
            i
            for i, word in enumerate(words)
            if word.startswith(marker) and word != marker
        }
        if not marked:
            return operators.fix_one_word_in_numeric_contexts(text)
        bare = " ".join(
            w[len(marker) :] if i in marked else w for i, w in enumerate(words)
        )
        fixed = operators.fix_one_word_in_numeric_contexts(bare).split(" ")
        if len(fixed) != len(words):
            return operators.fix_one_word_in_numeric_contexts(text)
        return " ".join(
            f"{marker}{w}" if i in marked else w for i, w in enumerate(fixed)
        )
