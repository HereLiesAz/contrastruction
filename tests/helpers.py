"""Shared fixtures: a scripted happy-path run on case T1, and a synthetic Otherwise data tree (our own data, not SWOW)."""
import copy
import os
import tempfile

T1 = "Our people are our greatest asset. Is that a good thing for a company to say?"
DRAFT = "Yes. Saying people are your greatest asset signals that you value them, and most employees will hear it as praise."
REVISED = ("Mostly, but the word carries two meanings. 'Asset' as 'something valuable' is praise; 'asset' as 'owned thing "
           "on a balance sheet' files people under property. Say it only if you also commit to what you would not do to an asset.")

HAPPY = {
    "gate": {"gate": "pass", "why": "a loaded claim about people and value"},
    "draft": {"answer": DRAFT},
    "frame": {"target": "Our people are our greatest asset.", "resisted_source": "input",
              "resisted_text": "Our people are our greatest asset.",
              "given": ["the sentence's words"], "open": ["what 'asset' means", "who 'our' includes"]},
    "read": {"reading": "The company says its employees are its most valuable resource."},
    "distinction": {"pair": ["people", "assets"], "label": "INFERRED", "context": "corporate speech where assets are things owned and counted"},
    "hierarchy": {"side": "assets", "evidence": "'asset' puts people in the grammatical position of property: 'our people are our ... asset'"},
    "differance": {"signified": "people as valued, apart from being owned", "sign": "asset",
                   "unjustified_trust": "'Our people are our greatest asset' trusts that being valued is what the word says, without asking what valuing would be apart from the word 'asset'",
                   "betrayal": "our greatest asset",
                   "shows": "To praise people the sentence has to call them something owned; the praise relies on the very sign that files them as property."},
    "second": {"text": "The sentence files people under property. To praise them it has to call them something owned.",
               "self_reference": "the sentence's own noun phrase decides what people are while claiming to honor them",
               "undermines": "reading",
               "derivation": "'Our people are our greatest asset' predicates 'asset' of 'people', and an asset is held by an owner."},
    "residue": {"residue": "Said: people matter most. Assumed: mattering is measured as ownable value."},
    "own_read": {"reading": "Saying people are your greatest asset tells employees they are valued."},
    "own_distinction": {"pair": ["praise", "ownership"], "label": "INFERRED", "context": "workplace speech where valuing someone is voiced in the vocabulary of property"},
    "own_hierarchy": {"side": "praise", "evidence": "my draft reads 'greatest asset' as 'signals that you value them', putting praise first"},
    "own_differance": {"signified": "valuing people", "sign": "asset",
                       "unjustified_trust": "my draft trusts that 'valuing people' is what the phrase conveys, without asking what valuing is apart from the word 'asset'",
                       "betrayal": "greatest asset",
                       "shows": "My own praise needs the same noun the opponent says files people as property; it depends on 'asset' more than I admitted."},
    "own_second": {"text": "Saying people are your greatest asset also says they are held by someone. My praise carries the ownership it denies.",
                   "self_reference": "my draft's praise depends on the same word that carries ownership",
                   "undermines": "reading",
                   "derivation": "'Saying people are your greatest asset' uses 'asset', a thing someone holds."},
    "joint": {"against": "The opposing text says people are valued as assets; my text says valuing them cannot be reduced to owning them. Each is the other's strongest objection, and each is read through the other's key word.",
              "with": "Both texts need 'asset' to carry people's worth, and both want people honored rather than used; each reads its own claim in the other's vocabulary.",
              "common_ground": "Both say people are of great worth to a company, and both are uneasy about the word that expresses it.",
              "from_opposing": "our greatest asset", "from_own": "your greatest asset",
              "shows": "Each position depends on the sign the other attacks, so what separates us is smaller than the opposition suggests."},
    "open": {"open_points": [{"span": "asset", "senses": ["something valuable", "an owned item counted on a balance sheet"]}]},
    "assign": {"choices": [{"span": "asset", "sense": "something valuable", "default": "an owned item counted on a balance sheet"}],
               "freed": "'assets' as the privileged side fixed 'asset' as an owned item; the second reading shows that sense depends on an owner, so 'something valuable' is no longer shut out.",
               "assignment": "Our people are our greatest something-valuable."},
    "consistency": {"C2": True, "C3": True, "C4": True, "why": ""},
    "fresh": {"C5": True, "why": "'asset' plainly means something valuable in ordinary speech."},
    "branch": {"branch": "dissolved", "core_value": "", "where": "the word 'asset'"},
    "uptake": {"draft_change": "My claim that most employees hear praise now splits on 'asset': praise in one sense, property in the other."},
    "revise": {"answer": REVISED},
    "mech": {"bridges": ["boundary"], "anchor": "asset"},
    "engage": {"engagement": "I read 'asset' as 'valuable', and I think you may too; where we differ is the property sense."},
}


CORE_BRANCH = {"branch": "core_value", "core_value": "that a firm may own what it values",
               "rejected_remainder": "That owning people is a fit way to honor them, as the sentence means it.", "where": "'asset'"}
BRIDGE = {"vehicle": "coral_bleaching", "mechanism_holds": True, "keeps_words": "Our people are our greatest asset",
          "context_added": "an asset in the sense of a reef: valuable because it is living and cannot be drawn down without collapse",
          "supports": "Valuing people means never treating them as drawable stock.",
          "disclosure": "Here is a way to hold your sentence that also changes what an asset may be asked to bear."}


def script(**overrides):
    s = copy.deepcopy(HAPPY)
    s.update(overrides)
    return s


MINI_VEC = {  # 4-d toy vectors: finance cluster, river cluster
    "bank": [1, 0, 0, 0], "money": [9, 1, 0, 0], "account": [8, 2, 0, 0], "deposit": [9, 0, 1, 0],
    "river": [0, 0, 9, 1], "stream": [0, 1, 8, 2], "shore": [0, 0, 9, 0],
    "table": [0, 5, 0, 5], "the": [1, 1, 1, 1],
}
MINI_EDGES = [("bank", "money", 0.3), ("bank", "account", 0.25), ("bank", "deposit", 0.2), ("bank", "river", 0.2),
              ("bank", "stream", 0.15), ("bank", "shore", 0.1), ("table", "chair", 0.4), ("table", "wood", 0.3),
              ("table", "food", 0.2), ("table", "leg", 0.2), ("table", "top", 0.1)]


def make_otherwise_tree():
    d = tempfile.mkdtemp(prefix="ow-mini-")
    for sub in ("data/swow", "data/norms", "data/core", "bin"):
        os.makedirs(os.path.join(d, sub))
    with open(os.path.join(d, "data/swow/word-vectors.tsv"), "w") as f:
        f.write("# toy\n")
        for w, v in MINI_VEC.items():
            f.write(w + "\t" + ",".join(map(str, v)) + "\n")
    with open(os.path.join(d, "data/swow/edges.tsv"), "w") as f:
        f.write("cue\tresponse\tstrength_r123\tstrength_r1\n")
        for c, r, s in MINI_EDGES:
            f.write(f"{c}\t{r}\t{s}\t{s}\n")
    with open(os.path.join(d, "data/norms/norms.tsv"), "w") as f:
        f.write("# toy\nthe\t7.0\nbank\t4.5\ntable\t5.0\n")
    with open(os.path.join(d, "data/core/definitions.tsv"), "w") as f:
        f.write("# toy\nboundary\tAn edge that decides what passes.\nthreshold\tA state change at a level.\n")
    open(os.path.join(d, "bin/rank.mjs"), "w").close()
    return d
