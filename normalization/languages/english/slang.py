"""Which entries of the contractions library's slang table gladia-4 expands.

The table (``contractions.slang_dict``) holds chat abbreviations and contractions
written without their apostrophe, matched whatever their case. gladia-3 expands all of
them, so words and acronyms are rewritten ('500 BC' -> '500 because', 'SOS' -> 'so
is', 'the garden shed' -> 'the garden she would'). gladia-4 keeps a slang spelling of a
spoken form only where it cannot be a word, an acronym or a single letter.
"""

# Slang spellings of what was said, from the library's chat table. The rest of that
# table is written abbreviations, many of them acronyms or words ('bc', 'rn', 'u',
# 'asap', 'btw', 'msg', 'diff', 'howdy', 'tho', 'kk'), left as written.
KEPT_CHAT_SLANG: frozenset[str] = frozenset(
    {
        "'aight",
        "altho",
        "bday",
        "convo",
        "cya",
        "dunno",
        "g'day",
        "gimme",
        "gonna",
        "gotta",
        "imma",
        "innit",
        "iunno",
        "lemme",
        "prolly",
        "wanna",
        "woulda",
    }
)

# Contractions written without their apostrophe that are also English words or
# acronyms: 'cant', 'cause', 'em', 'lets', 'shed', 'shell', 'wont', 'ol', 'somethings',
# 'IMO' and 'SOS' (from "i'm o'" and "so's"), and 'Ima' (a name). The others ('dont',
# 'im', 'youre') are expanded.
WORDS_NOT_EXPANDED: frozenset[str] = frozenset(
    {
        "cant",
        "cause",
        "em",
        "ima",
        "imo",
        "lets",
        "ol",
        "shed",
        "shell",
        "somethings",
        "sos",
        "wont",
    }
)
