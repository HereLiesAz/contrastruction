"""Balance warnings for a set of Stage 1 records (docs/balance-quotas.md). Warnings only: nothing is rejected here.

A corpus that is mostly one move teaches one move. This module counts three things over a set of records and warns
when one value exceeds its cap or a needed value is missing:

  move        what the second reading does (MOVES). Read from the optional `second.move`, or from a sidecar
              {id: move} file. Records with neither are counted as untagged.
  undermines  `second.undermines`: hierarchy or reading
  label       `distinction.label`: STATED or INFERRED

Standard library only. Usage: python3 -m contrastruct.balance records.json [--cap 0.30] [--moves moves.json]
"""
import json
import sys
from collections import Counter

# move -> (source, gloss). "docs" = named in docs/real-examples.md or docs/method.md; "proposed" = seen in the seeds, not in the docs.
# Whether these count as distinct moves is Az's call (docs/balance-quotas.md).
MOVES = {
    "supplement": ("docs", "the privileged side needs the suppressed one to be what it is"),
    "undecidable": ("docs", "a key term carries two senses and the text needs both"),
    "binary_inversion": ("docs", "the ranking runs the other way once its own terms are followed"),
    "hierarchy_exposure": ("docs", "the ranking is shown to come from wording or context, not from the content"),
    "aporia": ("docs", "the text's premises lead to a point it cannot pass"),
    "self_reference": ("docs", "the text does, in saying it, what it says or forbids"),
    "enacted_denial": ("docs", "a denial raises the question it denies (the JFK regression case)"),
    "definition_by_lack": ("proposed", "a category exists only through what it is set against or subtracts"),
    "ungrounded_premise": ("proposed", "the claim rests on a ground the speaker has not checked or named"),
}
MOVE_CAP = 0.30          # no move above this share
MOVE_FLOOR = 0.04        # each docs move below this share is reported as thin
UNDERMINES_BAND = (0.30, 0.70)   # share of each value
LABEL_BAND = (0.30, 0.70)        # share of each value
MIN_N = 20               # below this the shares are too noisy to warn on

def _rec(r):
    """A record from a container ({'record': {...}}) or the record itself."""
    return r["record"] if "record" in r else r


def move_of(r, moves=None):
    """(move, declared). The move is `second.move` on the record, else `moves[id]` from a sidecar mapping, else None.
    There is no keyword guess: one was tried on 15 records and was right about a third of the time (docs/balance-quotas.md)."""
    rec = _rec(r)
    declared = rec["second"].get("move") or (moves or {}).get(r.get("id") if isinstance(r, dict) else None)
    return declared, bool(declared)


def distribution(records, moves=None):
    mv, under, label = Counter(), Counter(), Counter()
    tagged = 0
    for r in records:
        m, t = move_of(r, moves)
        mv[m or "untagged"] += 1
        tagged += t
        under[_rec(r)["second"]["undermines"]] += 1
        label[_rec(r)["distinction"]["label"]] += 1
    return {"n": len(records), "tagged": tagged, "move": mv, "undermines": under, "label": label}


def warnings(records, cap=MOVE_CAP, moves=None):
    """Warnings (strings) for a set of records. Empty list when balanced or when there are too few records to judge."""
    d = distribution(records, moves)
    n = d["n"]
    if n < MIN_N:
        return []
    out = []
    note = ""
    for m, c in d["move"].most_common():
        if m != "untagged" and c / n > cap:
            out.append(f"move '{m}' is {c}/{n} = {c / n:.0%}, above the {cap:.0%} cap{note}")
    for m, (src, _) in MOVES.items():
        if src == "docs" and d["move"].get(m, 0) / n < MOVE_FLOOR:
            out.append(f"move '{m}' is thin: {d['move'].get(m, 0)}/{n}{note}")
    if d["move"].get("untagged", 0) / n > 0.25:
        out.append(f"{d['move']['untagged']}/{n} records have no move; the move shares above are from the {d['tagged']} that do")
    for name, band, values in (("undermines", UNDERMINES_BAND, ("hierarchy", "reading")), ("label", LABEL_BAND, ("STATED", "INFERRED"))):
        for v in values:
            share = d[name].get(v, 0) / n
            if not band[0] <= share <= band[1]:
                out.append(f"{name} '{v}' is {d[name].get(v, 0)}/{n} = {share:.0%}, outside {band[0]:.0%}-{band[1]:.0%}")
    return out


def main(argv=None, out=None):
    out = out or sys.stdout
    argv = list(sys.argv[1:] if argv is None else argv)
    cap = MOVE_CAP
    if "--cap" in argv:
        i = argv.index("--cap")
        cap = float(argv[i + 1])
        del argv[i:i + 2]
    moves = None
    if "--moves" in argv:
        i = argv.index("--moves")
        moves = json.load(open(argv[i + 1], encoding="utf-8"))
        moves = moves.get("tags", moves)
        del argv[i:i + 2]
    if not argv:
        print("usage: python3 -m contrastruct.balance records.json [--cap 0.30] [--moves moves.json]", file=out)
        return 4
    data = json.load(open(argv[0], encoding="utf-8"))
    records = data["records"] if isinstance(data, dict) else data
    d = distribution(records, moves)
    print(f"n={d['n']} tagged={d['tagged']}", file=out)
    for k in ("move", "undermines", "label"):
        print(f"{k}: " + ", ".join(f"{a}={b}" for a, b in d[k].most_common()), file=out)
    for w in warnings(records, cap, moves):
        print("WARN:", w, file=out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
