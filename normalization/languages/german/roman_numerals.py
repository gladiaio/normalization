"""Words that tell a Roman numeral from a letter in German (gladia-4)."""

# Nomen, denen ein Zahlzeichen folgt ("Kapitel V", "Teil II"), mit ihren Pluralformen.
NUMERAL_NOUNS: list[str] = [
    "akt",
    "akte",
    "anhang",
    "artikel",
    "band",
    "bände",
    "buch",
    "bücher",
    "episode",
    "folge",
    "kapitel",
    "level",
    "phase",
    "psalm",
    "runde",
    "staffel",
    "szene",
    "teil",
    "teile",
    "titel",
    "weltkrieg",
]

# Vornamen von Herrschern und Päpsten ("Karl V.", "Friedrich II.").
REGNAL_NAMES: list[str] = [
    "Alexander",
    "Benedikt",
    "Christian",
    "Eduard",
    "Elisabeth",
    "Ferdinand",
    "Franz",
    "Friedrich",
    "Georg",
    "Gregor",
    "Gustav",
    "Heinrich",
    "Johannes",
    "Johannes Paul",
    "Juan Carlos",
    "Karl",
    "Leo",
    "Leopold",
    "Ludwig",
    "Maximilian",
    "Napoleon",
    "Otto",
    "Paul",
    "Peter",
    "Philipp",
    "Pius",
    "Richard",
    "Rudolf",
    "Wilhelm",
]

# Wörter, die nur aus Buchstaben römischer Zahlzeichen bestehen.
ROMAN_SHAPED_WORDS: list[str] = ["mix", "cd", "cv", "dc", "xl", "mm", "cm", "mi"]
