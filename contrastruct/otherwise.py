"""Optional adapter for HereLiesAz/otherwise (also shipped as the `otherwise` skill).

Reading of "this is where Otherwise might be needed" (flagged in docs/pipeline.md for correction): Otherwise
supplies the non-model evidence for the pipeline's open-point and widening steps, so the model judges and
writes instead of inventing senses from nothing.

  sense_candidates(text)  deterministic. For each content word of the text that is a SWOW cue, take its
                          strongest word associations and cluster them by their SWOW word vectors. Each
                          cluster is a candidate sense, shown by its associates (bank: money / river / vault).
                          Reads data/swow/edges.tsv and data/swow/word-vectors.tsv (documented formats).
  taxonomy()              the mechanism bridge ids and definitions, so a model can name the dispute's mechanism.
  vehicles / reframe_instruction  step 14: ranked remote vehicles and the engine's RHETORICAL_REFRAME instruction (same CLI).
  frames(bridges, anchor) runs the documented CLI `node bin/rank.mjs --library --anchors ...` and returns the
                          ranked remote domains that share those mechanisms: candidate contexts for step 11 widening.

Nothing here is vendored. The data is CC BY-NC-ND / CC BY-SA (see otherwise NOTICE.md); point OTHERWISE_DIR (or
--otherwise-dir) at a checkout or the unpacked skill. If the directory or data is missing the pipeline runs
without it and records that fact.
"""
import collections
import math
import os
import re
import subprocess
from pathlib import Path

STOP_ZIPF = 5.9      # words more frequent than this are function words for our purpose
MIN_ASSOC = 5        # a cue needs this many usable associates to be judged
CLUSTER_SIM = 0.25   # average-link cosine above which an associate joins an existing cluster
TOP_ASSOC = 20


def find_dir(explicit=None):
    cand = explicit or os.environ.get("OTHERWISE_DIR")
    if not cand:
        return None
    p = Path(cand).expanduser()
    return p if (p / "data" / "swow" / "edges.tsv").is_file() else None


class Otherwise:
    def __init__(self, root):
        self.root = Path(root)
        self._vec = None
        self._edges = None
        self._zipf = None

    # ---- data loading (lazy; one pass each) -------------------------------------------------------
    def _load(self):
        if self._vec is not None:
            return
        vec = {}
        with open(self.root / "data/swow/word-vectors.tsv", encoding="utf-8") as f:
            for line in f:
                if line.startswith("#") or "\t" not in line:
                    continue
                w, v = line.rstrip("\n").split("\t", 1)
                x = [int(t) for t in v.split(",")]
                n = math.sqrt(sum(a * a for a in x)) or 1.0
                vec[w] = [a / n for a in x]
        edges = collections.defaultdict(list)
        with open(self.root / "data/swow/edges.tsv", encoding="utf-8") as f:
            for line in f:
                p = line.rstrip("\n").split("\t")
                if len(p) < 3 or p[0] == "cue":
                    continue
                try:
                    edges[p[0]].append((p[1], float(p[2])))
                except ValueError:
                    continue
        zipf = {}
        npath = self.root / "data/norms/norms.tsv"
        if npath.is_file():
            with open(npath, encoding="utf-8") as f:
                for line in f:
                    p = line.rstrip("\n").split("\t")
                    if len(p) == 2 and not line.startswith("#"):
                        try:
                            zipf[p[0]] = float(p[1])
                        except ValueError:
                            pass
        self._vec, self._edges, self._zipf = vec, edges, zipf

    # ---- deterministic sense evidence -------------------------------------------------------------
    def _cue_for(self, w):
        w = w.lower()
        if w in self._edges:
            return w
        for suf, rep in (("ies", "y"), ("es", ""), ("s", ""), ("ing", ""), ("ed", "")):
            if w.endswith(suf) and len(w) - len(suf) >= 3:
                base = w[: -len(suf)] + rep
                if base in self._edges:
                    return base
        return None

    def senses(self, word):
        """Clusters of the word's strongest associates: [{'members': [...], 'mass': float}], heaviest first."""
        self._load()
        cue = self._cue_for(word)
        if cue is None:
            return []
        assoc = sorted(self._edges[cue], key=lambda t: -t[1])[:TOP_ASSOC]
        assoc = [(r, s) for r, s in assoc if r in self._vec]
        if len(assoc) < MIN_ASSOC:
            return []
        clusters = []
        for r, s in assoc:
            best, best_sim = None, -2.0
            for c in clusters:
                sim = sum(sum(a * b for a, b in zip(self._vec[r], self._vec[m])) for m, _ in c) / len(c)
                if sim > best_sim:
                    best, best_sim = c, sim
            if best is not None and best_sim > CLUSTER_SIM:
                best.append((r, s))
            else:
                clusters.append([(r, s)])
        out = [{"members": [m for m, _ in c], "mass": sum(s for _, s in c)} for c in clusters]
        return sorted(out, key=lambda c: -c["mass"])

    def sense_candidates(self, text, max_words=6, min_share=0.12):
        """Words of `text` whose associates split into >=2 clusters each holding at least min_share of the mass.
        Returns [{'word', 'ambiguity', 'senses': [[associates...], ...]}], most ambiguous first."""
        self._load()
        seen, found = set(), []
        for w in re.findall(r"[A-Za-z][A-Za-z'-]*", text):
            lw = w.lower()
            if lw in seen:
                continue
            seen.add(lw)
            if self._zipf.get(lw, 0.0) > STOP_ZIPF or len(lw) < 3:
                continue
            cl = self.senses(lw)
            total = sum(c["mass"] for c in cl)
            if total <= 0:
                continue
            real = [c for c in cl if c["mass"] / total >= min_share]
            if len(real) < 2:
                continue
            found.append({"word": w, "ambiguity": round(1.0 - real[0]["mass"] / total, 3),
                          "senses": [c["members"][:8] for c in real[:4]]})
        found.sort(key=lambda d: -d["ambiguity"])
        return found[:max_words]

    # ---- mechanism taxonomy and frames (the Otherwise engine's own CLI) ----------------------------
    def taxonomy(self):
        p = self.root / "data/core/definitions.tsv"
        if not p.is_file():
            return {}
        out = {}
        for line in p.read_text(encoding="utf-8").splitlines():
            if line.startswith("#") or "\t" not in line:
                continue
            k, v = line.split("\t", 1)
            out[k] = v
        return out

    def reframe_instruction(self, anchor, remote, bridges, runner=subprocess.run):
        """First line of `rank.mjs --prompt RHETORICAL_REFRAME`: the engine's own instruction for the form. '' if unavailable."""
        if not (self.root / "bin/rank.mjs").is_file():
            return ""
        anchor_id = re.sub(r"\W+", "_", anchor.lower()).strip("_") or "anchor"
        try:
            r = runner(["node", "bin/rank.mjs", "--prompt", "RHETORICAL_REFRAME", anchor_id, remote, "|".join(bridges)],
                       cwd=self.root, capture_output=True, text=True, timeout=60)
        except (OSError, subprocess.SubprocessError):
            return ""
        return r.stdout.splitlines()[0].strip() if r.returncode == 0 and r.stdout.strip() else ""

    def vehicles(self, bridges, anchor, top=5, runner=subprocess.run):
        """Ranked vehicles for step 14 (same ranking as frames, wider). Each: {domain, novelty, bridges}."""
        return self.frames(bridges, anchor, top=top, runner=runner)

    def frames(self, bridges, anchor, top=3, runner=subprocess.run):
        """Ranked remote domains sharing the given mechanism bridges. [] if node or the engine is unavailable."""
        tax = self.taxonomy()
        bridges = [b for b in bridges if b in tax]
        if not bridges or not (self.root / "bin/rank.mjs").is_file():
            return []
        anchor_id = re.sub(r"\W+", "_", anchor.lower()).strip("_") or "anchor"
        row = f"{anchor_id}\tPROBLEM_TENSION\t{anchor_id}\t{'|'.join(bridges)}"
        try:
            r = runner(["node", "bin/rank.mjs", "--library", "--anchors", anchor_id], cwd=self.root,
                       input='{"rows":[%s]}' % _jstr(row), capture_output=True, text=True, timeout=60)
        except (OSError, subprocess.SubprocessError):
            return []
        if r.returncode != 0:
            return []
        frames = []
        for line in r.stdout.splitlines():
            p = line.split("\t")
            if len(p) >= 5 and p[0] == anchor_id:
                frames.append({"domain": p[1], "novelty": p[2], "bridges": p[4].split("|")})
            if len(frames) >= top:
                break
        return frames


def _jstr(s):
    import json
    return json.dumps(s)
