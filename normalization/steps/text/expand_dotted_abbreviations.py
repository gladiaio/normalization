import re

from normalization.languages.base import LanguageOperators
from normalization.steps.base import TextStep
from normalization.steps.registry import register_step


@register_step
class ExpandDottedAbbreviationsStep(TextStep):
    """Expand abbreviations written with their dot (es 'D. Juan' -> 'don Juan').

    Reads ``operators.config.dotted_abbreviations``. An abbreviation is matched
    case-sensitively, as a whole token followed by a space and another word, so
    'Tel. 912 345 678' expands and a sentence-final 'tel.' does not. Runs before the
    dot is removed: without it the abbreviation cannot be told from an ordinary word
    or letter ('da' = gives, 'vitamina D'), which
    apply_word_replacements_keeping_standard_words leaves as they are.
    """

    name = "expand_dotted_abbreviations"

    def __call__(self, text: str, operators: LanguageOperators) -> str:
        abbreviations = operators.config.dotted_abbreviations
        if not abbreviations:
            return text
        alternation = "|".join(
            re.escape(a)
            for a in sorted(abbreviations, key=lambda a: len(a), reverse=True)
        )
        pattern = re.compile(rf"(?<![\w.])({alternation})(?=\s+\w)")
        return pattern.sub(lambda m: abbreviations[m.group(1)], text)
