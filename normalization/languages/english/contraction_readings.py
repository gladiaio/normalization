"""Which reading gladia-4 gives a contracted "'s" or "'d" ("it's", "he'd").

"'s" is "is" or "has" and "'d" is "would" or "had". The contractions library always
writes "is" and "would", so "it's been" ("it is been") never meets "it has been". The
next word tells them apart: "has" and "had" are followed by a past participle. Only
the forms that cannot be read the other way are listed.
"""

# After "'s": the participles that never follow "is". A participle that does ("it's
# called", "it's made of wood", "she's married") stays "is".
PARTICIPLES_AFTER_HAS: frozenset[str] = frozenset({"been", "got", "gotten", "had"})

# After "'d": the irregular participles that are not also the verb's base form, plus
# "better" ("you'd better" is "you had better"). A participle that is also the base
# form ("he'd come", "I'd put", "she'd read") stays "would". Regular participles
# (ending in "ed") are matched by their ending, without the "eed" verbs ("I'd need").
PARTICIPLES_AFTER_HAD: frozenset[str] = frozenset(
    {
        "beaten",
        "been",
        "begun",
        "better",
        "bitten",
        "bought",
        "broken",
        "brought",
        "built",
        "caught",
        "chosen",
        "done",
        "driven",
        "drunk",
        "eaten",
        "fallen",
        "felt",
        "flown",
        "forgiven",
        "forgotten",
        "fought",
        "found",
        "given",
        "gone",
        "got",
        "gotten",
        "grown",
        "had",
        "heard",
        "held",
        "hidden",
        "kept",
        "known",
        "left",
        "lost",
        "made",
        "meant",
        "met",
        "paid",
        "ridden",
        "risen",
        "said",
        "sat",
        "seen",
        "sent",
        "shown",
        "slept",
        "sold",
        "spent",
        "spoken",
        "stolen",
        "stood",
        "sung",
        "taken",
        "taught",
        "thought",
        "thrown",
        "told",
        "understood",
        "woken",
        "won",
        "worn",
        "written",
    }
)

# Adverbs that may stand between the contraction and its participle ("it's never been",
# "she'd already finished").
ADVERBS_BEFORE_PARTICIPLE: frozenset[str] = frozenset(
    {
        "already",
        "also",
        "always",
        "just",
        "never",
        "not",
        "only",
        "really",
        "recently",
        "since",
        "still",
    }
)
