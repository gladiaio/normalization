import pytest

from normalization.languages.arabic.context_number_normalizer import (
    ArabicContextNumberNormalizer,
)
from normalization.languages.arabic.number_normalizer import ArabicNumberNormalizer
from normalization.languages.arabic.operators import ARABIC_CONFIG, ArabicOperators


@pytest.fixture(scope="module")
def normalizer() -> ArabicContextNumberNormalizer:
    return ArabicContextNumberNormalizer(ARABIC_CONFIG.character_replacements)


def _fold(text: str) -> str:
    """The text as the number expansion sees it: after apply_character_replacements."""
    return text.translate(str.maketrans(ARABIC_CONFIG.character_replacements or {}))


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("الساعة الثانية عشرة", "الساعه الثانيه عشره"),
        ("القرن التاسع عشر", "القرن التاسع عشر"),
        ("الحادي عشر من سبتمبر", "الحادي عشر من سبتمبر"),
        ("القرن الحادي والعشرين", "القرن الحادي والعشرين"),
        ("ثلاثة عشر", "13"),
        ("خمس عشرة دقيقة", "15 دقيقه"),
    ],
)
def test_compound_ordinal_stays_words(
    normalizer: ArabicContextNumberNormalizer, text: str, expected: str
) -> None:
    assert normalizer(_fold(text)) == expected


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("ألفا دولار", "2000 دولار"),
        ("مائتا دولار", "200 دولار"),
        ("مئتا ألف", "200000"),
        ("مليون ومئتا ألف", "1200000"),
        ("مليونا شخص", "2000000 شخص"),
        ("مليارا دولار", "2000000000 دولار"),
        # The singular accusative: after a count, before another number word,
        # or with no noun after it.
        ("عشرون ألفا", "20000"),
        ("ألفا وخمسمئة", "1500"),
        ("ربح ألفا", "ربح 1000"),
        # مئتا folds to ميتا, also "dead": read only before a scale word.
        ("عثر عليه ميتا في منزله", "عثر عليه ميتا في منزله"),
        ("مئتا دولار", "ميتا دولار"),
    ],
)
def test_dual_in_construct(
    normalizer: ArabicContextNumberNormalizer, text: str, expected: str
) -> None:
    assert normalizer(_fold(text)) == expected


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("بخمسة دولارات", "ب5 دولارات"),
        ("لثلاثة أيام", "ل3 ايام"),
        ("الخمسة الأوائل", "ال5 الاوايل"),
        ("للخمسة", "لل5"),
        ("وبخمسة", "وب5"),
        ("بخمسة وعشرين", "ب25"),
        ("بثلاثة آلاف", "ب3000"),
        ("الخمسة والعشرين جنيه", "ال25 جنيه"),
        ("الأحد عشر كوكبا", "ال11 كوكبا"),
        ("و«ستة»", "و«6»"),
        # A prefixed word never continues the number before it.
        ("خمسة بخمسة", "5 ب5"),
    ],
)
def test_number_word_behind_a_glued_prefix(
    normalizer: ArabicContextNumberNormalizer, text: str, expected: str
) -> None:
    assert normalizer(_fold(text)) == expected


@pytest.mark.parametrize(
    "text",
    [
        "لست متأكدا",
        "كمية كبيرة",
        "بمية",
        "يوم الاثنين",
        "يوم الأحد",
        "يوم الاتنين",
        "يوم الثنين",
        "يوم التلات",
        "يوم الأربع",
        "لأحد الطلاب",
        "الألف",
        "بالمئة",
        "العشر الأواخر",
    ],
)
def test_prefixed_ordinary_word_is_kept(
    normalizer: ArabicContextNumberNormalizer, text: str
) -> None:
    assert normalizer(_fold(text)) == _fold(text)


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("3 آلاف و500", "3500"),
        ("ألف و500", "1500"),
        ("عشرة آلاف و300", "10300"),
        ("3 ملايين و500 ألف", "3500000"),
        ("مليون و200 ألف", "1200000"),
        # Not below the scale: two numbers.
        ("ألف و1500", "1000 و1500"),
    ],
)
def test_digits_after_a_scale_group(
    normalizer: ArabicContextNumberNormalizer, text: str, expected: str
) -> None:
    assert normalizer(_fold(text)) == expected


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("مليون ونصف", "1500000"),
        ("ألف ونصف", "1500"),
        ("ثلاثة ملايين ونصف", "3500000"),
        ("مليون ونصف المليون", "1500000"),
        ("مليون ونصف مليون دولار", "1500000 دولار"),
        ("ألف ونصف الألف", "1500"),
        ("نصف مليون", "500000"),
        ("ربع مليون", "250000"),
        ("ونصف مليون", "و500000"),
        # Not a whole number, or no scale word: kept.
        ("ثلاثة ونصف", "3 ونصف"),
        ("خمسمئة ونصف", "500 ونصف"),
        ("نصف ساعة", "نصف ساعه"),
        ("ربع", "ربع"),
    ],
)
def test_half_and_quarter_of_a_scale_word(
    normalizer: ArabicContextNumberNormalizer, text: str, expected: str
) -> None:
    assert normalizer(_fold(text)) == expected


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("يا ست الكل", "يا ست الكل"),
        ("ست البيت وست الكل", "ست البيت وست الكل"),
        ("خمس السكان وعشر الدخل", "خمس السكان وعشر الدخل"),
        ("سبع الليل", "سبع الليل"),
        ("ست سنوات", "6 سنوات"),
        ("خمس دقائق", "5 دقايق"),
        ("ست آلاف", "6000"),
        ("ست عشرة سنة", "16 سنه"),
        # A plural of the pattern أفعال starts like a definite noun once folded.
        ("سبع ألوان", "7 الوان"),
        ("مئة وخمس", "105"),
    ],
)
def test_noun_homograph(
    normalizer: ArabicContextNumberNormalizer, text: str, expected: str
) -> None:
    assert normalizer(_fold(text)) == expected


@pytest.mark.parametrize(
    "text",
    [
        "الساعة الثانية عشرة",
        "ألفا دولار",
        "مائتا دولار",
        "بخمسة دولارات",
        "3 آلاف و500",
        "مليون ونصف",
        "نصف مليون",
        "ست البيت",
    ],
)
def test_gladia_3_expansion_is_unchanged(text: str) -> None:
    """expand_written_numbers (gladia-3) still reads these as before gladia-4."""
    operators = ArabicOperators()
    base = ArabicNumberNormalizer(ARABIC_CONFIG.character_replacements)
    assert operators.expand_written_numbers(_fold(text)) == base(_fold(text))
    assert operators.expand_written_numbers_protecting_ordinals(_fold(text)) != base(
        _fold(text)
    )
