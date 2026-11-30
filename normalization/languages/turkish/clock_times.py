"""Clock time data read by convert_clock_times_with_added_cues (gladia-5)."""

# gladia-5 (convert_clock_times_with_added_cues): a dotted "H.MM" after "saat" is a
# clock time unless a measure follows ("saat 2.50 metre").
CLOCK_DOTTED_TIME_PREPOSITIONS: list[str] = ["saat"]
MEASURE_WORDS: list[str] = [
    "metre",
    "kilometre",
    "santimetre",
    "milimetre",
    "kilo",
    "kilogram",
    "gram",
    "litre",
    "yüzde",
    "derece",
    "saniye",
    "dakika",
    "puan",
    "lira",
    "kuruş",
    "euro",
    "dolar",
]
