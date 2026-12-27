"""Evaluate the text graph (contrastruct/textgraph.py) against the hand-labelled fixtures.

  python3 -m evals.long.graph_eval [--grid] [--out FILE]

Decision rule (set before the run, from the design note): keep an edge type only if it beats its baseline on its fixtures.
  sense clusters  baseline = one cluster per term (ARI 0 on multi-sense terms, no false split on single-sense terms).
                  Beat it: mean ARI over multi-sense terms > 0 AND no false split on single-sense terms.
  conflicts       baseline = rank by sentence similarity alone (NEAR). Beat it: the true pair ranks higher with the conflict
                  score than with similarity alone, and in the top 5, on every fixture that has one.
  retrieval       baseline = random order. Beat it: from each claim, the paired claim lands in the top fifth of sentences, both directions.
  cues            no gold; reported as lexical facts and NOT fed into any digest (unevaluated).
With 8 fixtures, a threshold tuned here is tuned on the test set. The grid is printed so that is visible; the default is not a result.
"""
import argparse
import json
from itertools import combinations

from contrastruct import textgraph as tg

from .fixtures import NAMES, REAL, load, senses_by_term


def ari(a, b):
    """Adjusted Rand index of two labelings of the same items (stdlib)."""
    n = len(a)
    if n < 2:
        return 1.0
    def c2(x):
        return x * (x - 1) / 2
    ct = {}
    for x, y in zip(a, b):
        ct[(x, y)] = ct.get((x, y), 0) + 1
    ra, rb = {}, {}
    for (x, y), v in ct.items():
        ra[x] = ra.get(x, 0) + v
        rb[y] = rb.get(y, 0) + v
    sum_c = sum(c2(v) for v in ct.values())
    sa, sb = sum(c2(v) for v in ra.values()), sum(c2(v) for v in rb.values())
    exp = sa * sb / c2(n)
    mx = (sa + sb) / 2
    return 1.0 if mx == exp else (sum_c - exp) / (mx - exp)


def sense_eval(fx, g):
    """Per gold term: ARI of clusters vs gold senses, and clusters made. Gold terms are matched to graph terms by lemma."""
    out = {}
    for term, senses in senses_by_term(fx).items():
        lab = {}
        for k, c in enumerate(g["clusters"].get(tg.lemma(term), g["clusters"].get(term, []))):
            for oid in c:
                lab[int(oid.split("@")[1])] = k
        gold = [(o["start"], o["sense"]) for o in fx["occurrences"] if o["term"] == term]
        if not lab or any(s not in lab for s, _ in gold):
            out[term] = {"error": "occurrences not found"}
            continue
        pred = [lab[s] for s, _ in gold]
        out[term] = {"gold_senses": len(set(x for _, x in gold)), "clusters": len(set(pred)), "ari": round(ari([x for _, x in gold], pred), 4)}
    return out


def _claim_sentence(fx, g, cid):
    c = next(x for x in fx["claims"] if x["id"] == cid)
    mid = (c["start"] + c["end"]) // 2
    return next(i for i, (a, b) in enumerate(g["sentences"]) if a <= mid < b)


def conflict_eval(fx, g):
    if not fx["conflicts"]:
        return None
    a, b = (_claim_sentence(fx, g, c) for c in fx["conflicts"][0])
    key = (min(a, b), max(a, b))
    by_score = [(e["a"], e["b"]) for e in g["conflicts"]]
    sims = sorted(((tg._cos(_svec(g, fx)[x], _svec(g, fx)[y]) or 0.0, x, y) for x, y in combinations(range(len(g["sentences"])), 2)),
                  key=lambda t: (-t[0], t[1], t[2]))
    by_sim = [(x, y) for _, x, y in sims]
    d = [_claim_sentence(fx, g, c) for c in ("d1", "d2")]
    return {"pair": key, "rank_by_conflict_score": by_score.index(key) + 1 if key in by_score else None,
            "rank_by_similarity_alone": by_sim.index(key) + 1, "candidates": len(by_score),
            "decoys_outranking_true_pair": sum(1 for dd in d for (x, y) in by_score[: by_score.index(key)] if dd in (x, y)) if key in by_score else None}


def retrieval_eval(fx, g):
    """Where to look: query with one claim's sentence, rank all other sentences by similarity; where does the paired claim land?
    Baseline: a random order puts it at the middle on average."""
    if not fx["conflicts"]:
        return None
    sv = _svec(g, fx)
    n = len(g["sentences"])
    out = {"sentences": n, "random_expected_rank": round((n) / 2, 1)}
    for name, (q, t) in (("c1_to_c2", ("c1", "c2")), ("c2_to_c1", ("c2", "c1"))):
        qi, ti = _claim_sentence(fx, g, q), _claim_sentence(fx, g, t)
        order = sorted((i for i in range(n) if i != qi), key=lambda i: (-(tg._cos(sv[qi], sv[i]) or 0.0), i))
        out[name] = order.index(ti) + 1
    return out


_CACHE = {}


def _svec(g, fx):
    k = fx["name"]
    if k not in _CACHE:
        t = fx["text"]
        _CACHE[k] = tg._tfidf([tg._bag([w for w, _, _ in tg.tokens(t[a:b])]) for a, b in g["sentences"]])
    return _CACHE[k]


def evaluate(sense_t, window, names=None):
    res = {}
    for fx in [load(n) for n in (names or NAMES + REAL)]:
        g = tg.build(fx["text"], sense_t=sense_t, window=window, experimental=True)
        res[fx["name"]] = {"senses": sense_eval(fx, g), "conflict": conflict_eval(fx, g), "retrieval": retrieval_eval(fx, g)}
    return res


def verdict(res):
    multi = [v["ari"] for r in res.values() for t, v in r["senses"].items() if v.get("gold_senses", 0) > 1 and "ari" in v]
    single = [v["clusters"] - 1 for r in res.values() for t, v in r["senses"].items() if v.get("gold_senses") == 1 and "clusters" in v]
    conf = [r["conflict"] for r in res.values() if r["conflict"]]
    ret = [r["retrieval"] for r in res.values() if r["retrieval"]]
    return {"mean_ari_multi_sense": round(sum(multi) / len(multi), 4) if multi else None, "false_splits_single_sense": sum(single),
            "sense_beats_baseline": bool(multi) and sum(multi) / len(multi) > 0 and sum(single) == 0,
            "conflict_beats_similarity_baseline": bool(conf) and all(c["rank_by_conflict_score"] and c["rank_by_conflict_score"] <= 5 and
                                                                     c["rank_by_conflict_score"] < c["rank_by_similarity_alone"] for c in conf),
            "retrieval_top_fifth_both_directions": bool(ret) and all(r["c1_to_c2"] <= max(1, r["sentences"] // 5) and r["c2_to_c1"] <= max(1, r["sentences"] // 5) for r in ret),
            "retrieval_ranks": [(r["c1_to_c2"], r["c2_to_c1"], r["sentences"]) for r in ret],
            "conflict_ranks": [(c["rank_by_conflict_score"], c["rank_by_similarity_alone"], c["candidates"]) for c in conf]}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--grid", action="store_true")
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    out = {"default": {"sense_t": tg.SENSE_T, "window": tg.WINDOW}}
    out["result"] = evaluate(tg.SENSE_T, tg.WINDOW)
    out["verdict"] = verdict(out["result"])
    if a.grid:
        out["grid"] = [{"window": w, "sense_t": t, **verdict(evaluate(t, w))} for w in (8, 15, 30, 60) for t in (0.02, 0.05, 0.1, 0.2, 0.3)]
    txt = json.dumps(out, indent=1, default=list)
    if a.out:
        open(a.out, "w", encoding="utf-8").write(txt + "\n")
    print(txt)


if __name__ == "__main__":
    main()
