"""Second-reading handoff: the model names sense_a (the original reading) of a
word; the Otherwise engine (npm `@hereliesaz/otherwise`, used as shipped)
returns candidate sense_b cues with remoteness evidence; an optional BERT check
says whether a chosen sense_b forms a second cloud of contexts.

    python second_reading_handoff.py defer postpone
    python second_reading_handoff.py defer postpone --sense-b yield --sentences s.json

`--sentences` is {"A": [...], "B": [...]} with the target word marked [[like
this]]. Output is JSON on stdout. Needs Node 18+ and network for the first npm
install (cached in ~/.cache/two_vectors). The BERT check also needs
torch/transformers/numpy. Otherwise data is CC BY-NC-ND derived and is read
from the installed package, never copied.
"""
from __future__ import annotations
import argparse, json, os, re, shutil, subprocess, sys
from pathlib import Path

CACHE = Path(os.environ.get("TWO_VECTORS_CACHE", Path.home() / ".cache" / "two_vectors"))
PKG = "@hereliesaz/otherwise"
COS_CUT = 0.45       # associates this close to sense_a belong to sense_a
NEAR_N = 40          # associates to pull
TOP_K = 5            # candidates to rank


# ---- pure helpers (unit-tested) -------------------------------------------
def cosine(a, b):
    num = sum(x * y for x, y in zip(a, b))
    den = (sum(x * x for x in a) ** .5) * (sum(y * y for y in b) ** .5)
    return num / den if den else 0.0


def residual(assoc, vecs, sense_a, word, cut=COS_CUT):
    """Associates of `word` that are not near `sense_a`: [(term, weight, cos_to_a)]."""
    a = vecs.get(sense_a.lower())
    if a is None:
        raise KeyError(f"sense_a cue {sense_a!r} is not in the SWOW word vectors")
    out = []
    for term, w in assoc:
        t = term.lower()
        if t in (word.lower(), sense_a.lower()) or t not in vecs:
            continue
        c = cosine(vecs[t], a)
        if c < cut:
            out.append((term, w, c))
    return out


def parse_rank(text):
    """Rows before '#evidence' -> dicts."""
    rows = []
    for line in text.split("#evidence")[0].strip().splitlines():
        f = line.split("\t")
        if len(f) < 8:
            continue
        rows.append(dict(remote=f[1], novelty=float(f[2]), word_vec_distance=float(f[5]),
                         swow_hops=int(f[6]), swow_cost=float(f[7])))
    return rows


# ---- engine plumbing --------------------------------------------------------
def engine():
    bin_ = CACHE / "node_modules" / ".bin" / "otherwise"
    if not bin_.exists():
        if not shutil.which("npm"):
            sys.exit("node/npm not found")
        CACHE.mkdir(parents=True, exist_ok=True)
        (CACHE / "package.json").write_text("{}")
        subprocess.run(["npm", "install", "--silent", PKG], cwd=CACHE, check=True)
    return str(bin_)


def load_vectors():
    vecs = {}
    path = CACHE / "node_modules/@hereliesaz/otherwise-data/swow/word-vectors.tsv"
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("#") or "\t" not in line:
            continue
        w, v = line.split("\t")
        vecs[w] = [float(x) for x in v.split(",")]
    return vecs


def run(args, stdin=None):
    return subprocess.run(args, input=stdin, text=True, capture_output=True, cwd=CACHE, check=True).stdout


def handoff(word, sense_a, k=TOP_K):
    otw = engine(); vecs = load_vectors()
    near = [l.rsplit("\t", 1) for l in run([otw, "swow", "near", "bundled", word, str(NEAR_N)]).strip().splitlines()]
    assoc = [(t, float(w)) for t, w in near]
    cands = residual(assoc, vecs, sense_a, word)[:k]
    rows = [f"A\tPROBLEM_TENSION\t{word}:{sense_a}\tform", "form\tMECHANISM_BRIDGE\t\t"]
    words = {"A": sense_a}
    for i, (t, _, _) in enumerate(cands):
        rows.append(f"C{i}\tDOMAIN_VEHICLE\t{word}:{t}\tform"); words[f"C{i}"] = t
    ranked = parse_rank(run([otw, "rank", "--anchors", "A", "--swow", "--no-secondary"], json.dumps({"rows": rows, "words": words}))) if cands else []
    by_cue = {r["remote"]: r for r in ranked}
    out = []
    for i, (t, w, c) in enumerate(cands):
        r = by_cue.get(f"C{i}", {})
        path = run([otw, "swow", "path", "bundled", sense_a, t]).strip()
        out.append(dict(cue=t, assoc_weight=w, cos_to_sense_a=round(c, 3), novelty=r.get("novelty"),
                        word_vec_distance=r.get("word_vec_distance"), swow_hops=r.get("swow_hops"),
                        swow_cost=r.get("swow_cost"), path=path))
    out.sort(key=lambda d: -(d["novelty"] or 0))
    return dict(word=word, sense_a=sense_a, bridge="shared surface form (not a mechanism)", candidates=out)


# ---- BERT check -------------------------------------------------------------
def second_cloud(sentences, model_name="bert-base-uncased", layers=4):
    import numpy as np, torch
    from transformers import AutoTokenizer, AutoModel
    tok = AutoTokenizer.from_pretrained(model_name); mod = AutoModel.from_pretrained(model_name).eval()

    def emb(marked):
        m = re.search(r"\[\[(.+?)\]\]", marked); text = marked.replace("[[", "").replace("]]", "")
        s, e = m.start(), m.end() - 4
        enc = tok(text, return_offsets_mapping=True, return_tensors="pt"); offs = enc.pop("offset_mapping")[0].tolist()
        with torch.no_grad():
            h = torch.stack(mod(**enc, output_hidden_states=True).hidden_states[-layers:]).mean(0)[0]
        idx = [i for i, (a, b) in enumerate(offs) if b > a and a >= s and b <= e]
        return h[idx].mean(0).numpy()

    V = np.array([emb(x) for k in "AB" for x in sentences[k]]); lab = np.array([k for k in "AB" for _ in sentences[k]])
    cs = lambda a, b: float(a @ b / (np.linalg.norm(a) * np.linalg.norm(b)))
    d = lambda X, Y, same: np.mean([1 - cs(x, y) for i, x in enumerate(X) for j, y in enumerate(Y) if not same or i < j])
    A, B = V[lab == "A"], V[lab == "B"]
    within = (d(A, A, True) + d(B, B, True)) / 2; cross = d(A, B, False)
    hit = 0
    for i in range(len(V)):
        m = np.arange(len(V)) != i
        ca, cb = V[m & (lab == "A")].mean(0), V[m & (lab == "B")].mean(0)
        hit += ("A" if cs(V[i], ca) > cs(V[i], cb) else "B") == lab[i]
    ratio = cross / within
    return dict(cross_over_within=round(float(ratio), 2), held_out=round(hit / len(V), 2),
                centroid_distance=round(1 - cs(A.mean(0), B.mean(0)), 3), second_cloud=bool(ratio > 1.1 and hit / len(V) >= 0.8))


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("word"); p.add_argument("sense_a", help="cue word for the original sense, chosen by the model")
    p.add_argument("--sense-b", help="the sense_b cue the model chose from the candidates")
    p.add_argument("--sentences", help="JSON {A:[...],B:[...]} for the BERT check")
    a = p.parse_args(argv)
    res = handoff(a.word, a.sense_a)
    if a.sentences:
        res["sense_b"] = a.sense_b
        res["bert_check"] = second_cloud(json.loads(Path(a.sentences).read_text()))
    json.dump(res, sys.stdout, indent=1); print()


if __name__ == "__main__":
    main()
