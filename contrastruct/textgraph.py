"""Text graph: deterministic, stdlib-only evidence about where to look in a long text. Design: docs/programmatic-lessons.md section 0.2.

It finds where to look, not what anything means. Every edge is a question for a model, never a verdict. Unknown counts as nothing.

  passages     paragraphs and sentences, with character offsets
  occurrences  one per content-word token of a term that occurs at least twice, with a context window
  clusters     one term's occurrences grouped by context similarity (seeded agglomerative, average link, one threshold)
               edges: SAME_USE inside a cluster, SHIFT between clusters of the same term
  near         sentence-to-sentence TF-IDF cosine (top k per sentence)
  cues         CONTRASTS / SUPPORTS: a discourse cue word in a sentence, pointing at the previous sentence. Lexical fact only.
  conflicts    CANDIDATE_CONFLICT: two sentences that are near each other and differ in negation or in a universal word
               (never/always/all/no). Ranked by the printed formula. A high rank is a question for the judge.

Everything is a pure function of the text and the parameters; ties break by offset, so a run is byte-reproducible.
"""
import json
import math
import re

WINDOW = 8                # tokens each side of an occurrence
SENSE_T = 0.30            # context cosine above which two occurrences share a cluster (average link)
NEAR_K = 5
STOP = set("""a about above after again all also am an and any are as at be because been before being below between both but by can could did do does
doing down during each few for from further had has have having he her here hers him his how i if in into is it its itself just me more most my no nor not of off on once only or other our
out over own same she should so some such than that the their them then there these they this those through to too under until up very was we were what when where which while who whom why will
with would you your yours""".split())
NEG = {"not", "never", "no", "none", "nobody", "nothing", "without", "cannot", "neither", "nor"}
UNIVERSAL = {"never", "always", "all", "every", "any", "none", "nobody", "everyone", "anyone"}
CONTRAST_CUES = ("but", "however", "yet", "although", "though", "nevertheless", "whereas", "instead", "still")
SUPPORT_CUES = ("because", "therefore", "so", "since", "thus", "hence", "consequently")
TOKEN = re.compile(r"[A-Za-z][A-Za-z'’]*")


def lemma(w):
    w = w.lower().replace("’", "'")
    if w.endswith("n't"):
        return w
    for suf, rep in (("ies", "y"), ("es", "e"), ("s", "")):
        if w.endswith(suf) and len(w) - len(suf) >= 3 and not w.endswith("ss"):
            base = w[: -len(suf)] + rep
            return base if suf != "es" else (w[:-1] if w[:-1] else base)
    return w


def tokens(text):
    return [(m.group(), m.start(), m.end()) for m in TOKEN.finditer(text)]


def sentences(text):
    """[(start, end)] of sentences; boundaries at . ! ? followed by space, and at blank lines."""
    out, start = [], 0
    for m in re.finditer(r"(?<=[.!?])[\"')\]]*\s+|\n\s*\n", text):
        end = m.start() if text[m.start():m.start() + 1] == "\n" else m.start() + len(m.group().rstrip())
        if text[start:end].strip():
            out.append((start, end))
        start = m.end()
    if text[start:].strip():
        out.append((start, len(text.rstrip())))
    return [(a, b) for a, b in out if not text[a:b].lstrip().startswith("#")]


def _cos(a, b):
    if not a or not b:
        return None
    if len(a) > len(b):
        a, b = b, a
    dot = sum(v * b.get(k, 0.0) for k, v in a.items())
    na, nb = math.sqrt(sum(v * v for v in a.values())), math.sqrt(sum(v * v for v in b.values()))
    return round(dot / (na * nb), 6) if na and nb else None


def _tfidf(bags):
    n = len(bags)
    df = {}
    for b in bags:
        for k in b:
            df[k] = df.get(k, 0) + 1
    idf = {k: math.log((1 + n) / (1 + d)) + 1.0 for k, d in df.items()}
    return [{k: c * idf[k] for k, c in b.items()} for b in bags]


def _content(words):
    return [lemma(w) for w in words if lemma(w) not in STOP and w.lower() not in STOP and len(w) >= 3]


def _bag(words):
    b = {}
    for w in _content(words):
        b[w] = b.get(w, 0) + 1
    return b


def build(text, sense_t=SENSE_T, window=WINDOW, experimental=False):
    toks = tokens(text)
    sents = sentences(text)
    # ---- occurrences of repeated terms
    lem = [lemma(w) for w, _, _ in toks]
    counts = {}
    for l, (w, _, _) in zip(lem, toks):
        if l not in STOP and w.lower() not in STOP and len(w) >= 3:
            counts[l] = counts.get(l, 0) + 1
    terms = sorted(t for t, n in counts.items() if n >= 2)
    occ_idx = [(i, l) for i, l in enumerate(lem) if l in counts and counts[l] >= 2]
    bags = []
    for i, l in occ_idx:
        ctx = [toks[j][0] for j in range(max(0, i - window), min(len(toks), i + window + 1)) if j != i]
        bags.append(_bag(ctx))
    # IDF over every window in the text, so a word common to all windows (the topic) counts for little
    all_windows = []
    for i in range(len(toks)):
        all_windows.append(_bag([toks[j][0] for j in range(max(0, i - window), min(len(toks), i + window + 1)) if j != i]))
    df = {}
    for b in all_windows:
        for k in b:
            df[k] = df.get(k, 0) + 1
    n = len(all_windows) or 1
    idf = {k: math.log((1 + n) / (1 + d)) + 1.0 for k, d in df.items()}
    vecs = [{k: c * idf.get(k, 1.0) for k, c in b.items()} for b in bags]
    occurrences = []
    for (i, l), v in zip(occ_idx, vecs):
        occurrences.append({"id": f"{l}@{toks[i][1]}", "term": l, "start": toks[i][1], "end": toks[i][2], "vec": v})
    # ---- sense clusters per term (experimental: did not beat its baseline, see evals/long/graph_eval.py)
    clusters, edges = {}, []
    for t in (terms if experimental else []):
        occs = [o for o in occurrences if o["term"] == t]
        groups = [[o] for o in occs]
        while len(groups) > 1:
            best, bi, bj = None, -1, -1
            for a in range(len(groups)):
                for b in range(a + 1, len(groups)):
                    sims = [_cos(x["vec"], y["vec"]) or 0.0 for x in groups[a] for y in groups[b]]
                    s = sum(sims) / len(sims)
                    if best is None or s > best + 1e-12:
                        best, bi, bj = s, a, b
            if best is None or best < sense_t:
                break
            groups[bi] = groups[bi] + groups[bj]
            del groups[bj]
        groups.sort(key=lambda g: g[0]["start"])
        clusters[t] = [[o["id"] for o in g] for g in groups]
        ids = {o["id"]: k for k, g in enumerate(clusters[t]) for o in [{"id": x} for x in g]}
        for a in range(len(occs)):
            for b in range(a + 1, len(occs)):
                same = ids[occs[a]["id"]] == ids[occs[b]["id"]]
                edges.append({"kind": "SAME_USE" if same else "SHIFT", "a": occs[a]["id"], "b": occs[b]["id"],
                              "cosine": _cos(occs[a]["vec"], occs[b]["vec"])})
    # ---- sentences: near, cues, conflicts
    sbags = [_bag([w for w, _, _ in tokens(text[a:b])]) for a, b in sents]
    svec = _tfidf(sbags)
    near = []
    for x in range(len(sents)):
        row = []
        for y in range(len(sents)):
            if x != y:
                c = _cos(svec[x], svec[y])
                if c is not None:
                    row.append((c, y))
        row.sort(key=lambda t: (-t[0], t[1]))
        near += [{"kind": "NEAR", "a": x, "b": y, "cosine": c} for c, y in row[:NEAR_K] if x < y or (c, x) not in [(r[0], r[1]) for r in row]]
    near = _dedupe(near)
    cues = []
    for k, (a, b) in enumerate(sents):
        words = [w.lower() for w, _, _ in tokens(text[a:b])]
        if k and any(c in words[:4] for c in CONTRAST_CUES):
            cues.append({"kind": "CONTRASTS", "a": k - 1, "b": k})
        if k and any(c in words[:4] for c in SUPPORT_CUES):
            cues.append({"kind": "SUPPORTS", "a": k - 1, "b": k})
    conflicts = []
    flags = []
    for a, b in (sents if experimental else []):
        w = [lemma(x) if x.lower() not in NEG | UNIVERSAL else x.lower() for x, _, _ in tokens(text[a:b])]
        flags.append((sum(1 for t in w if t in NEG) + sum(1 for t in text[a:b].lower().split() if t.endswith("n't"))) % 2)
    uni = [bool(set(x.lower() for x, _, _ in tokens(text[a:b])) & UNIVERSAL) for a, b in (sents if experimental else [])]
    for x in range(len(sents) if experimental else 0):
        for y in range(x + 1, len(sents)):
            c = _cos(svec[x], svec[y])
            if not c:
                continue
            pol = 1.0 if flags[x] != flags[y] else 0.0
            u = 0.5 if (uni[x] or uni[y]) and flags[x] != flags[y] else 0.0
            if pol or u:
                conflicts.append({"kind": "CANDIDATE_CONFLICT", "a": x, "b": y, "cosine": c, "polarity_differs": bool(pol),
                                  "universal_involved": bool(u), "score": round(c * (1 + pol + u), 6)})
    conflicts.sort(key=lambda e: (-e["score"], e["a"], e["b"]))
    for r, e in enumerate(conflicts, 1):
        e["rank"] = r
    return {"sentences": sents, "terms": terms, "occurrences": [{k: v for k, v in o.items() if k != "vec"} for o in occurrences],
            "clusters": clusters, "edges": edges, "near": near, "cues": cues, "conflicts": conflicts,
            "params": {"sense_t": sense_t, "window": window, "near_k": NEAR_K, "experimental": experimental},
            "formula": {"near": "cosine of sentence tf-idf vectors, top k per sentence, ties by index",
                        "conflict (experimental, dropped by default)": "cosine x (1 + [negation parity differs] + 0.5 [universal word and parity differs])"},
            "unevaluated": ["CONTRASTS", "SUPPORTS"]}


def nearest(text, query, k=5, exclude_self=True):
    """Where to look. The k sentences most similar to the character span query=(start, end): [(start, end, cosine)].
    Too few word matches are topped up with the sentences adjacent to the query (cosine 0.0). Deterministic."""
    sents = sentences(text)
    vecs = _tfidf([_bag([w for w, _, _ in tokens(text[a:b])]) for a, b in sents])
    qv = _tfidf([_bag([w for w, _, _ in tokens(text[a:b])]) for a, b in sents] + [_bag([w for w, _, _ in tokens(text[query[0]:query[1]])])])[-1]
    rows = []
    for (a, b), v in zip(sents, vecs):
        if exclude_self and a <= (query[0] + query[1]) // 2 < b:
            continue
        c = _cos(qv, v)
        if c:
            rows.append((a, b, c))
    rows.sort(key=lambda r: (-r[2], r[0]))
    rows = rows[:k]
    if len(rows) < k:
        rows += _adjacent(sents, query, {(a, b) for a, b, _ in rows}, k - len(rows))
    return rows


def _adjacent(sents, query, taken, room):
    """Fallback when words alone find too little (a quote in a one-sentence passage shares no word with its
    neighbours): the sentences touching the quote's sentence(s), before then after, at cosine 0.0. Reading is
    holistic, so what sits next to a claim is a place to look even when it shares no vocabulary with it."""
    hit = [i for i, (a, b) in enumerate(sents) if a < query[1] and query[0] < b]
    if not hit:
        return []
    out = []
    for i in (hit[0] - 1, hit[-1] + 1):
        if 0 <= i < len(sents) and sents[i] not in taken and len(out) < room:
            out.append((sents[i][0], sents[i][1], 0.0))
    return out


def _dedupe(edges):
    seen, out = set(), []
    for e in edges:
        k = (min(e["a"], e["b"]), max(e["a"], e["b"]))
        if k not in seen:
            seen.add(k)
            out.append({**e, "a": k[0], "b": k[1]})
    return sorted(out, key=lambda e: (-e["cosine"], e["a"], e["b"]))


def dumps(g):
    return json.dumps(g, sort_keys=True, ensure_ascii=False, indent=1)
