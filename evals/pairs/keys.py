"""Pair keys and the held-out split. A pair is held out everywhere or nowhere (docs/training-data-plan.md S1.6).

key(pair) merges synonyms through ALIASES so one opposition has one key however a text words it. HELD_OUT is chosen by hand, one
pair from each kind where possible, so the split is not luck on a catalog this small.
"""
ALIASES = {
    "within the structure": "inside", "outside the structure": "outside",
    "male": "man", "female": "woman", "text": "writing", "truth": "true", "falsity": "false",
    "metaphorical": "figurative", "sign": "signifier", "origin (arché)": "origin", "end (telos)": "end", "center / organizing principle": "center", "supplement": "supplement", "consistency": "coherence",
}


def _term(t):
    t = t.lower().strip()
    t = t[4:] if t.startswith("the ") else t
    return ALIASES.get(t, t)


def key(pair):
    return "/".join(sorted(_term(t) for t in pair))


# Pairs of the 13 real seeds (evals/real) are held out even where the quotes differ; three more were chosen by hand:
# the Morningstar regression pair (method.md T1), the books' man/woman (three sources), and objectivity/subjectivity.
SEED_KEYS = {"inside/outside", "culture/nature", "bricoleur/engineer", "absence/presence", "active/passive", "presence/trace",
             "figurative/literal", "grammar/rhetoric", "coherence/contradiction"}
HELD_OUT = SEED_KEYS | {"heterosexual/homosexual", "man/woman", "objectivity/subjectivity"}


def split_of(pair_key):
    return "heldout" if pair_key in HELD_OUT else "train"
