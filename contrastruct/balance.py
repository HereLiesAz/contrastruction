"""Balance warnings for a set of Stage 1 records (docs/balance-quotas.md). Warnings only: nothing is rejected here.

What it warns about is skew, not overlap. Every second reading in this method is self-referential or adjacent to it
(docs/method.md M5 (a)), so the moves below are a family and resemble each other by design. Their counts are reported
for steering the generator; they are not capped, and a move with few examples is not a fault.

It warns on:
  undermines   `second.undermines`: hierarchy or reading, each within a band
  label        `distinction.label`: STATED or INFERRED, each within a band
  kind         `kind` of the target (forum claim, statute, slogan ...): one kind above a share
  topic        `topic` of the target (TOPICS): one topic above a share
  pool         `source.via` (Project Gutenberg, Hacker News, Cornell LII ...): one pool above a share
  author       `source.author` (named authors only): one author above a share, from 50 records up
  monoculture  one move above a high share (a sanity check, not a quota)

The move is read from the optional `second.move`, or from a sidecar {id: move} file. Records with neither count as untagged.
The topic is read from an optional row-level `topic`, or from a sidecar {id: topic} file. Untagged records are not counted.

Standard library only. Usage: python3 -m contrastruct.balance records.json [--moves moves.json] [--topics topics.json]
"""
import json
import sys
from collections import Counter

# The move family. Each is a way the second reading turns the text back on its own saying or ranking; Az (2027-01-01):
# "they're all supposed to be self-referentially based, or at the very least adjacent". source "docs" = named in
# docs/real-examples.md or docs/method.md; "proposed" = seen in the seeds, not in the docs; "Az" = decided by Az.
MOVES = {
    "supplement": ("docs", "the privileged side needs the suppressed one to be what it is"),
    "undecidable": ("docs", "a key term carries two senses and the text needs both"),
    "binary_inversion": ("docs", "the ranking runs the other way once its own terms are followed"),
    "hierarchy_exposure": ("docs", "the ranking is shown to come from wording or context, not from the content"),
    "aporia": ("docs", "the text's premises lead to a point it cannot pass"),
    "self_reference": ("docs", "the text is caught by its own claim or standard"),
    "enacted_denial": ("Az", "a denial raises what it denies (the lady doth protest too much; the JFK case)"),
    "definition_by_lack": ("proposed", "a category exists only through what it is set against or subtracts"),
    "ungrounded_premise": ("proposed", "the claim rests on a ground the speaker has not checked or named"),
}
# Topic of the target, the domain axis. Ten coarse values so that a share is meaningful; Az to confirm the list.
TOPICS = ("government_power", "law_rules", "work", "money_markets", "housing_city", "technology_media",
          "character_morals", "society_culture", "health_environment", "language_meaning")
TOPIC_CAP = 0.30         # one topic above this share
MONOCULTURE = 0.60       # one move above this share: a sanity check only
UNDERMINES_BAND = (0.30, 0.70)   # share of each value
LABEL_BAND = (0.30, 0.70)        # share of each value
KIND_CAP = 0.40          # one kind of target above this share
POOL_CAP = 0.40          # one source pool above this share
AUTHOR_CAP = 0.05        # one named author above this share, when there are at least AUTHOR_MIN records
AUTHOR_MIN = 50
MIN_N = 20               # below this the shares are too noisy to warn on
_POOLS = (("hacker news", "Hacker News"), ("hn algolia", "Hacker News"), ("gutenberg", "Project Gutenberg"), ("cornell", "Cornell LII"),
          ("lii", "Cornell LII"), ("wikisource", "Wikisource"), ("wikipedia", "Wikipedia"), ("blog", "blog pages"), ("synthetic", "synthetic"))
_GENERIC_AUTHORS = ("commenter", "congress", "synthetic", "anonymous", "unknown")


def pool_of(via):
    """A source pool name from the free-text `source.via` (so 'Project Gutenberg plain text (url)' and 'Project Gutenberg' agree)."""
    v = (via or "").lower()
    for key, name in _POOLS:
        if key in v:
            return name
    return (via or "unknown").strip() or "unknown"


def _rec(r):
    """A record from a container ({'record': {...}}) or the record itself."""
    return r["record"] if "record" in r else r


def move_of(r, moves=None):
    """(move, declared). The move is `second.move` on the record, else `moves[id]` from a sidecar mapping, else None.
    There is no keyword guess: one was tried on 15 records and was right about a third of the time (docs/balance-quotas.md)."""
    rec = _rec(r)
    declared = rec["second"].get("move") or (moves or {}).get(r.get("id") if isinstance(r, dict) else None)
    return declared, bool(declared)


def topic_of(r, topics=None):
    """The target's topic: row-level `topic`, else `topics[id]` from a sidecar, else None."""
    if not isinstance(r, dict):
        return None
    return r.get("topic") or (topics or {}).get(r.get("id"))


def distribution(records, moves=None, topics=None):
    mv, under, label, kind, pool, author, topic = (Counter() for _ in range(7))
    tagged = 0
    for r in records:
        m, t = move_of(r, moves)
        mv[m or "untagged"] += 1
        tagged += t
        under[_rec(r)["second"]["undermines"]] += 1
        label[_rec(r)["distinction"]["label"]] += 1
        t = topic_of(r, topics)
        if t:
            topic[t] += 1
        if isinstance(r, dict) and "record" in r:
            kind[r.get("kind") or "unknown"] += 1
            src = r.get("source") or {}
            pool[pool_of(src.get("via"))] += 1
            a = (src.get("author") or "").strip()
            if a and not any(g in a.lower() for g in _GENERIC_AUTHORS):
                author[a] += 1
    return {"n": len(records), "tagged": tagged, "move": mv, "undermines": under, "label": label,
            "kind": kind, "pool": pool, "author": author, "topic": topic}


def warnings(records, moves=None, topics=None):
    """Warnings (strings) for a set of records. Empty list when balanced or when there are too few records to judge."""
    d = distribution(records, moves, topics)
    n = d["n"]
    if n < MIN_N:
        return []
    out = []
    p7 = all(_rec(r).get("schema") == "p7" for r in records)     # p7: the deferral undermines the hierarchy always, so there is no mix to balance
    for name, band, values in (("undermines", UNDERMINES_BAND, ("hierarchy", "reading")), ("label", LABEL_BAND, ("STATED", "INFERRED"))):
        if name == "undermines" and p7:
            continue
        for v in values:
            share = d[name].get(v, 0) / n
            if not band[0] <= share <= band[1]:
                out.append(f"{name} '{v}' is {d[name].get(v, 0)}/{n} = {share:.0%}, outside {band[0]:.0%}-{band[1]:.0%}")
    for name, cap in (("kind", KIND_CAP), ("pool", POOL_CAP)):
        for v, c in d[name].most_common(1):
            if sum(d[name].values()) and c / n > cap:
                out.append(f"{name} '{v}' is {c}/{n} = {c / n:.0%}, above the {cap:.0%} cap")
    tagged_topics = sum(d["topic"].values())
    if tagged_topics >= MIN_N:
        for v, c in d["topic"].most_common(1):
            if c / tagged_topics > TOPIC_CAP:
                out.append(f"topic '{v}' is {c}/{tagged_topics} = {c / tagged_topics:.0%}, above the {TOPIC_CAP:.0%} cap")
        for v in d["topic"]:
            if v not in TOPICS:
                out.append(f"topic '{v}' is not in the topic list")
    if n >= AUTHOR_MIN:
        for v, c in d["author"].most_common():
            if c / n > AUTHOR_CAP:
                out.append(f"author '{v}' is {c}/{n} = {c / n:.0%}, above the {AUTHOR_CAP:.0%} cap")
    for m, c in d["move"].most_common():
        if m != "untagged" and c / n > MONOCULTURE:
            out.append(f"move '{m}' is {c}/{n} = {c / n:.0%}: one move dominates")
    return out


def main(argv=None, out=None):
    out = out or sys.stdout
    argv = list(sys.argv[1:] if argv is None else argv)
    topics = None
    if "--topics" in argv:
        i = argv.index("--topics")
        topics = json.load(open(argv[i + 1], encoding="utf-8"))
        topics = topics.get("tags", topics)
        del argv[i:i + 2]
    moves = None
    if "--moves" in argv:
        i = argv.index("--moves")
        moves = json.load(open(argv[i + 1], encoding="utf-8"))
        moves = moves.get("tags", moves)
        del argv[i:i + 2]
    if not argv:
        print("usage: python3 -m contrastruct.balance records.json [--moves moves.json] [--topics topics.json]", file=out)
        return 4
    data = json.load(open(argv[0], encoding="utf-8"))
    records = data["records"] if isinstance(data, dict) else data
    d = distribution(records, moves, topics)
    print(f"n={d['n']} tagged={d['tagged']}", file=out)
    for k in ("move", "undermines", "label", "kind", "pool", "topic"):
        print(f"{k}: " + ", ".join(f"{a}={b}" for a, b in d[k].most_common()), file=out)
    for w in warnings(records, moves, topics):
        print("WARN:", w, file=out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
