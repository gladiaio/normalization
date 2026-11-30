"""Clock time data read by convert_clock_times_with_added_cues (gladia-5)."""

# gladia-5 (convert_clock_times_with_added_cues): a dotted "H.MM" before "-kor" is a
# clock time ("8.15-kor" -> "8:15 kor").
CLOCK_DOTTED_TIME_SUFFIXES: list[str] = ["kor"]
