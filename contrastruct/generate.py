"""Stage 1 generation run for a free-tier teacher (Kaggle or Colab). Standard library only.

    python -m contrastruct.generate --targets targets.jsonl --out out --backend openai --budget-hours 10

Reads targets (one JSON object per line: id, text, kind, source, optional topic), runs Pipeline.deconstruct on each
with the seeds as few-shot examples, and appends one outcome row per target to OUT/attempts.jsonl as soon as it is
done. A restart skips every target already decided, so a killed session loses at most the targets in flight. A
transport failure is an `error` row, not a rejection: it is retried on resume and never counted in accept rates.
Outputs: accepted.jsonl (seed-shaped, status "unreviewed"), rejected.jsonl, report.json and report.md
(accept rate per kind, source pool, topic, failure code and step; balance warnings). See docs/free-teacher.md.

An accepted row passed every step validator (steps.py), the betrayal exact-quote check, the wording guard, and a
copy check against the few-shot seeds. That shows form, not fairness: the human sample and the held-out set are the
gates that catch a weak teacher's fluent nonsense (docs/free-teacher.md, section 4).
"""
import argparse
import hashlib
import json
import re
import threading
import time
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from . import PROMPT_VERSION, __version__, balance
from .backends import make_backend
from .pipeline import Pipeline
from .util import contains, norm

REPO = Path(__file__).resolve().parent.parent
SEEDS = REPO / "evals" / "seeds" / "stage1_seeds.json"
P7_SEEDS = REPO / "evals" / "seeds" / "p7_seeds.json"       # eight few-shot records with the entendre and the forced-deferral fields (docs/differance-p7.md)
P7_STEPS = ("entendre_words", "entendre", "differance", "second")   # steps whose examples must be p7 records
BANNED = re.compile(r"take[s]? (it |the text |a text )?apart|taking apart|break[s]? (it |the text )?(down|apart)|dissect|debunk|demolish|unmask|refut", re.I)
DONE = ("accepted", "rejected")          # statuses a resume skips; "error" is retried
STEP_KEYS = {"read": ("reading",), "entendre_words": ("words", "sense_a"), "entendre": ("sense_b", "bridge"), "distinction": ("pair", "label", "context"), "hierarchy": ("side", "evidence"),
             "differance": ("signified", "sign", "unjustified_trust", "betrayal", "shows", "failing_reading", "favored_fails", "unfavored_succeeds",
                            "betrayal_of_bias", "difference_seen", "defers_to", "loop", "enactment", "basis"),
             "second": ("text", "self_reference", "derivation"), "residue": ("residue",)}
MAX_CONSECUTIVE_ERRORS = 5
COPY_RUN = 8                              # words; a run this long shared with a shown example is a copy
READING_SHARE = 0.0                       # p7: the deferral undermines the hierarchy, always; there is no `reading` aim (docs/differance-p7.md). Was 0.4 in p6.


def aim_for(target_id, reading_share=READING_SHARE):
    """Which `undermines` the teacher is asked for on this target. Fixed by a hash of the id, so a resumed run gives the same
    answer, and the mix is the target share whatever the teacher would choose on its own (it chose hierarchy 94% of the time)."""
    h = int(hashlib.sha256(("aim:" + str(target_id)).encode("utf-8")).hexdigest(), 16) % 1000
    return "reading" if h < reading_share * 1000 else "hierarchy"


# ---------------------------------------------------------------------------------------------- targets
def load_targets(path):
    """Targets from a JSONL file. Each needs id, text and kind; ids must be unique."""
    rows, seen = [], set()
    for n, line in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        r = json.loads(line)
        for k in ("id", "text", "kind"):
            if not str(r.get(k, "")).strip():
                raise ValueError(f"{path}:{n}: target has no '{k}'")
        if r["id"] in seen:
            raise ValueError(f"{path}:{n}: duplicate id {r['id']}")
        seen.add(r["id"])
        r["text"] = " ".join(r["text"].split())
        r.setdefault("source", {})
        rows.append(r)
    return rows


# ---------------------------------------------------------------------------------------------- few-shot
def fewshot_seeds(path=SEEDS, p7_path=P7_SEEDS):
    """The seeds a teacher may be shown: split 'fewshot' only. The held-out split is never shown. The p7 seeds (same targets as eight
    of the p6 seeds, upgraded with the entendre and deferral fields) are added when their file exists, and replace the p6 originals
    of the same ids, so no target appears twice. FewShotBackend shows only p7 seeds for the p7 steps."""
    rs = [r for r in json.loads(Path(path).read_text(encoding="utf-8"))["records"] if r.get("split") == "fewshot"]
    if p7_path and Path(p7_path).exists():
        p7 = [r for r in json.loads(Path(p7_path).read_text(encoding="utf-8"))["records"] if r.get("split") == "fewshot"]
        ids = {r["id"] for r in p7}
        rs = [r for r in rs if r["id"] not in ids] + p7
    return rs


def _example_block(step, seed):
    rec = seed["record"]
    keys = STEP_KEYS[step]
    src = {"read": {"reading": rec["reading"]}, "entendre_words": rec.get("entendre", {}), "entendre": rec.get("entendre", {}), "distinction": rec["distinction"], "hierarchy": rec["hierarchy"],
           "differance": rec["differance"], "second": rec["second"], "residue": {"residue": rec["residue"]}}[step]
    return "EXAMPLE TARGET:\n" + seed["target"] + "\nEXAMPLE REPLY:\n" + json.dumps({k: src[k] for k in keys if k in src}, ensure_ascii=False)


class FewShotBackend:
    """Wraps a backend: adds k seed examples for the current step to the system prompt. The examples are picked by a
    hash of the user prompt, so one target sees the same examples at every step and different targets see different ones.
    Seeds whose target equals the current target are skipped."""

    def __init__(self, inner, seeds, k=2):
        self.inner, self.seeds, self.k = inner, list(seeds), k
        self.name = getattr(inner, "name", "?")

    def pick(self, key, target_hint="", step=""):
        pool = [s for s in self.seeds if not target_hint or s["target"] not in target_hint]
        if step in P7_STEPS:        # the p6 seeds have no entendre and no deferral fields: an example without them teaches the wrong reply
            pool = [s for s in pool if s["record"].get("entendre")]
        if not pool or not self.k:
            return []
        h = int(hashlib.sha256(key.encode("utf-8")).hexdigest(), 16)
        return [pool[(h + i * 7919) % len(pool)] for i in range(min(self.k, len(pool)))]

    def _pick_by(self, key, user, want):
        """One seed for each (field, value) in `want`, so a step shows both sides of a balance the teacher tends to collapse."""
        out = []
        for i, (get, value) in enumerate(want):
            pool = [s for s in self.seeds if get(s["record"]) == value and s["target"] not in user]
            if pool:
                h = int(hashlib.sha256((key + str(i)).encode("utf-8")).hexdigest(), 16)
                out.append(pool[h % len(pool)])
        return out

    def shots(self, step, user):
        key = _target_of(user)
        if step == "distinction":       # the seeds are 82% STATED; always show one of each
            return self._pick_by(key, user, [(lambda r: r["distinction"]["label"], "STATED"), (lambda r: r["distinction"]["label"], "INFERRED")])[:max(self.k, 0)] if self.k else []
        m = re.search(r"^AIM: (hierarchy|reading)$", user, re.M)
        if step == "second" and m:      # the second reading is shown with the `undermines` it is asked for
            shots = self._pick_by(key, user, [(lambda r: r["second"]["undermines"], m.group(1))] * self.k)
            if shots:
                return shots
        return self.pick(key, user, step)

    def complete(self, step, system, user):
        shots = self.shots(step, user) if step in STEP_KEYS else []
        if shots:
            system = system + "\n\nWorked examples of this step on other texts. Follow their form, not their content:\n\n" + "\n\n".join(_example_block(step, s) for s in shots)
        return self.inner.complete(step, system, user)


def _target_of(user):
    """A stable key for the target inside a step prompt (steps.py puts it after 'TARGET:'): its first 300 characters, else the prompt head."""
    i = user.find("TARGET:\n")
    return user[i + 8:i + 308] if i >= 0 else user[:300]


# ---------------------------------------------------------------------------------------------- checks beyond the validators
def _runs(text, n):
    w = norm(text).split()
    return {" ".join(w[i:i + n]) for i in range(max(0, len(w) - n + 1))}


def flags(target, rec, example_texts=()):
    """(rejects, warnings). Rejects: wording the method forbids; a copy of a shown example. Warnings go to the human
    sample: the plan's stricter betrayal rules (docs/scale-up-plan.md), applied as warnings, not rejections."""
    rejects, warns = [], []
    blob = json.dumps(rec, ensure_ascii=False)
    if BANNED.search(blob):
        rejects.append("WORDING")
    mine = _runs(" ".join([rec["reading"], rec["second"]["text"], rec["residue"], rec["differance"]["shows"]]), COPY_RUN)
    if any(mine & _runs(t, COPY_RUN) for t in example_texts):
        rejects.append("COPIED_EXAMPLE")
    b = rec["differance"]["betrayal"]
    if len(norm(b).split()) < 4:
        warns.append("short_betrayal")
    if len(norm(b).split()) > 0.6 * max(1, len(norm(target).split())):
        warns.append("long_betrayal")
    ev = rec["hierarchy"]["evidence"]
    if contains(ev, b) or contains(b, ev):
        warns.append("betrayal_is_evidence")
    return rejects, warns


def example_texts(seeds):
    out = []
    for s in seeds:
        r = s["record"]
        out.append(" ".join([r["reading"], r["second"]["text"], r["residue"], r["differance"]["shows"]]))
    return out


def to_seed_shape(t, res):
    """The accepted record in the seeds' shape (hierarchy and second, not privileged and second_reading)."""
    r = res.record
    out = {"reading": r["reading"], "distinction": r["distinction"], "hierarchy": r["privileged"], "differance": r["differance"],
           "second": r["second_reading"], "residue": r["residue"]}
    if r.get("entendre"):           # p7: the double entendre and the schema tag (legacy p6 records have neither)
        out["entendre"], out["schema"] = r["entendre"], r.get("schema", "p7")
    return out


# ---------------------------------------------------------------------------------------------- one target
def attempt(t, pipeline, examples, teacher):
    """One outcome row for one target. Never raises for a model or transport problem."""
    t0 = time.time()
    row = {"id": t["id"], "kind": t["kind"], "source": t.get("source", {}), "topic": t.get("topic"), "target": t["text"], "teacher": teacher}
    try:
        res = pipeline.deconstruct(t["text"])
    except Exception as e:      # a transport or server problem, or a bug: an error row, retried on resume, never a rejection
        return {**row, "status": "error", "failure": type(e).__name__, "errors": [str(e)[:300]], "seconds": round(time.time() - t0, 1)}
    steps = [e for e in res.trace if "attempt" in e]
    row["step_calls"] = [{"step": e["step"], "attempt": e["attempt"], "ok": not e["errors"], **({"errors": [x[:160] for x in e["errors"]]} if e["errors"] else {})} for e in steps]
    row["seconds"] = round(time.time() - t0, 1)
    if res.status != "ok":
        detail = res.record.get("failure_detail") or [{"why": "?"}]
        return {**row, "status": "rejected", "failure": res.failure or "UNKNOWN", "errors": [d.get("why", "")[:300] for d in detail]}
    rec = to_seed_shape(t, res)
    rejects, warns = flags(t["text"], rec, examples)
    if rejects:
        return {**row, "status": "rejected", "failure": rejects[0], "errors": rejects}
    return {**row, "status": "accepted", "flags": warns, "record": rec}


# ---------------------------------------------------------------------------------------------- the run
def read_attempts(out):
    p = Path(out) / "attempts.jsonl"
    if not p.exists():
        return []
    rows = []
    for line in p.read_text(encoding="utf-8").splitlines():
        try:
            rows.append(json.loads(line))
        except ValueError:
            continue        # a torn last line from a killed session
    return rows


def _stale(r):
    """A decided row that did not come from the current prompt: its teacher metadata names another prompt_version, or it is an
    accepted record with no entendre (every record since p7 has one)."""
    v = (r.get("teacher") or {}).get("prompt_version")
    if v is not None and v != PROMPT_VERSION:
        return True
    return r.get("status") == "accepted" and "entendre" not in (r.get("record") or {})


def quarantine_stale(out, log=print):
    """Move decided rows from an earlier prompt out of OUT/attempts.jsonl into OUT/attempts.stale-<version>.jsonl, so the
    targets they covered are decided again with the current prompt and the report never mixes prompts. Nothing is deleted.
    Returns the number moved."""
    out = Path(out)
    p = out / "attempts.jsonl"
    rows = read_attempts(out)
    stale = [r for r in rows if r.get("status") in DONE and _stale(r)]
    if not stale:
        return 0
    for r in stale:
        v = (r.get("teacher") or {}).get("prompt_version") or "unknown"
        with (out / f"attempts.stale-{v}.jsonl").open("a", encoding="utf-8") as f:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    keep = [r for r in rows if not (r.get("status") in DONE and _stale(r))]
    p.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in keep), encoding="utf-8")
    log(f"{len(stale)} decided rows came from an earlier prompt; moved to {out}/attempts.stale-*.jsonl and decided again with {PROMPT_VERSION}")
    return len(stale)


def run(targets, make_pipeline, out, examples=(), teacher=None, budget_s=None, workers=4, clock=time.time, log=print, snapshot_every=100):
    """Decide every target not already decided in OUT/attempts.jsonl, stopping cleanly when the time budget is spent.
    make_pipeline() returns a Pipeline (one per worker thread). Returns a summary dict."""
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    done = {r["id"] for r in read_attempts(out) if r.get("status") in DONE}
    todo = [t for t in targets if t["id"] not in done]
    start, lock = clock(), threading.Lock()
    local = threading.local()
    state = {"n": 0, "errors": 0, "consec": 0, "stop": None}
    f = (out / "attempts.jsonl").open("a", encoding="utf-8")

    def work(t):
        if not hasattr(local, "p"):
            local.p = make_pipeline()
        row = attempt(t, local.p, examples, teacher)
        with lock:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
            f.flush()
            state["n"] += 1
            if row["status"] == "error":
                state["errors"] += 1
                state["consec"] += 1
                if state["consec"] >= MAX_CONSECUTIVE_ERRORS and not state["stop"]:
                    state["stop"] = "the model server stopped answering (5 errors in a row): " + row["errors"][0]
            else:
                state["consec"] = 0
            if state["n"] % 10 == 0:
                log(f"[{state['n']}/{len(todo)}] {int(clock() - start)}s")
            if snapshot_every and state["n"] % snapshot_every == 0:
                write_outputs(out)      # a download taken mid-run is never older than this
        return row

    try:
        with ThreadPoolExecutor(max_workers=max(1, workers)) as ex:
            it, live = iter(todo), set()
            while True:
                while len(live) < workers * 2 and not state["stop"]:
                    if budget_s is not None and clock() - start >= budget_s:
                        state["stop"] = "time budget spent"
                        break
                    t = next(it, None)
                    if t is None:
                        break
                    live.add(ex.submit(work, t))
                if not live:
                    break
                finished = next(as_completed(live))
                live.discard(finished)
                finished.result()
    finally:
        f.close()
    left = len([t for t in targets if t["id"] not in {r["id"] for r in read_attempts(out) if r.get("status") in DONE}])
    return {"decided_now": state["n"] - state["errors"], "errors": state["errors"], "remaining": left, "stopped": state["stop"],
            "seconds": round(clock() - start, 1)}


# ---------------------------------------------------------------------------------------------- outputs and report
def _rate(rows):
    n = len(rows)
    a = sum(1 for r in rows if r["status"] == "accepted")
    return {"n": n, "accepted": a, "rate": round(a / n, 3) if n else None}


def _by(rows, key):
    g = defaultdict(list)
    for r in rows:
        g[key(r) or "(none)"].append(r)
    return {k: _rate(v) for k, v in sorted(g.items())}


def summarize(out):
    rows = [r for r in read_attempts(out) if r.get("status") in DONE]
    last = {}
    for r in rows:
        last[r["id"]] = r            # the latest decision per id wins
    rows = list(last.values())
    acc = [r for r in rows if r["status"] == "accepted"]
    steps = defaultdict(lambda: [0, 0])
    why = Counter()
    for r in rows:
        for c in r.get("step_calls", []):
            if c["attempt"] == 0:
                steps[c["step"]][0] += 1
                steps[c["step"]][1] += c["ok"]
                for e in c.get("errors") or []:
                    why[f"{c['step']}: {re.split(r'[:;.,]', e, maxsplit=1)[0][:70]}"] += 1
    recs = [{"id": r["id"], "kind": r["kind"], "source": r["source"], "topic": r.get("topic"), "target": r["target"], "record": r["record"]} for r in acc]
    dist = balance.distribution(recs) if recs else {}
    return {
        "version": __version__, "prompt_version": PROMPT_VERSION,
        "overall": _rate(rows),
        "by_kind": _by(rows, lambda r: r["kind"]),
        "by_source_pool": _by(rows, lambda r: balance.pool_of((r.get("source") or {}).get("via", ""))),
        "by_topic": _by(rows, lambda r: r.get("topic")),
        "by_label": dict(Counter(r["record"]["distinction"]["label"] for r in acc)),
        "failures": dict(Counter(r["failure"] for r in rows if r["status"] == "rejected")),
        "first_try_valid_by_step": {k: {"calls": v[0], "valid": v[1], "rate": round(v[1] / v[0], 3)} for k, v in steps.items()},
        "first_try_failures_by_check": dict(why.most_common()),
        "flags": dict(Counter(f for r in acc for f in r.get("flags", []))),
        "undermines": dict(Counter(r["record"]["second"]["undermines"] for r in acc)),
        "balance_warnings": balance.warnings(recs) if recs else [],
        "seconds_per_target": round(sum(r.get("seconds", 0) for r in rows) / len(rows), 1) if rows else None,
        "teacher": next((r.get("teacher") for r in reversed(rows) if r.get("teacher")), None),
        "row_prompt_versions": dict(Counter((r.get("teacher") or {}).get("prompt_version") or "unknown" for r in rows)),
    }


def write_outputs(out, teacher=None):
    out = Path(out)
    rows = {}
    for r in read_attempts(out):
        if r.get("status") in DONE:
            rows[r["id"]] = r
    acc, rej = [], []
    for r in rows.values():
        if r["status"] == "accepted":
            acc.append({"id": r["id"], "kind": r["kind"], "source": r["source"], "target": r["target"], "topic": r.get("topic"),
                        "record": r["record"], "teacher": r.get("teacher"), "flags": r.get("flags", []), "status": "unreviewed"})
        else:
            rej.append({k: r.get(k) for k in ("id", "kind", "source", "target", "topic", "failure", "errors", "teacher")})
    (out / "accepted.jsonl").write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in acc), encoding="utf-8")
    (out / "rejected.jsonl").write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in rej), encoding="utf-8")
    rep = summarize(out)
    (out / "report.json").write_text(json.dumps(rep, indent=1, ensure_ascii=False), encoding="utf-8")
    (out / "report.md").write_text(render_report(rep), encoding="utf-8")
    return rep


def _pct(r):
    return "" if r is None else format(r, ".0%")


def _table(d):
    return "\n".join("%-28s%4d/%-5d%s" % (k, v["accepted"], v["n"], _pct(v["rate"])) for k, v in d.items()) or "(none)"


def render_report(rep):
    o = rep["overall"]
    s = [f"# Free-teacher run: {o['accepted']} accepted of {o['n']} decided ({_pct(o['rate']) or 'n/a'})", "",
         f"teacher: {json.dumps(rep['teacher'])}  prompt_version: {rep['prompt_version']}  seconds per target: {rep['seconds_per_target']}", "",
         "Accepted means the step validators, the exact-quote check, the wording guard and the copy check passed. It says nothing about whether the reading is fair. Read the human sample first.", "",
         "~~~", "accept rate by kind", _table(rep["by_kind"]), "", "by source pool", _table(rep["by_source_pool"]), "", "by topic", _table(rep["by_topic"]), "~~~", "",
         "~~~", "rejections by failure code", *[f"{k:<28}{v}" for k, v in sorted(rep["failures"].items())], "",
         "first-try validity by step (calls that passed without a retry)", *[f"{k:<28}{v['valid']}/{v['calls']}  {v['rate']:.0%}" for k, v in rep["first_try_valid_by_step"].items()], "~~~", "",
         *(["first-try failures by check (a call can fail more than one)", "~~~", *[f"{v:>3}  {k}" for k, v in rep.get("first_try_failures_by_check", {}).items()], "~~~", ""]
           if rep.get("first_try_failures_by_check") else []),
         f"labels: {rep['by_label']}  undermines: {rep['undermines']}  flags for the human sample: {rep['flags']}", ""]
    vs = rep.get("row_prompt_versions") or {}
    if set(vs) - {rep["prompt_version"]}:
        s += [f"WARNING: rows come from more than one prompt ({vs}); the numbers above mix them.", ""]
    if rep["balance_warnings"]:
        s += ["balance warnings (accepted rows only):", "", "~~~", *rep["balance_warnings"], "~~~", ""]
    return "\n".join(s)


# ---------------------------------------------------------------------------------------------- calibration on the held-out seeds
def heldout_targets(path=SEEDS):
    """The 45 held-out seed targets as generation targets. They are never shown as examples, so the teacher meets them cold."""
    rs = json.loads(Path(path).read_text(encoding="utf-8"))["records"]
    return [{"id": "HELD-" + r["id"], "text": " ".join(r["target"].split()), "kind": r["kind"], "source": r["source"]} for r in rs if r.get("split") == "heldout"]


def _overlap(a, b, n=3):
    return bool(_runs(a, n) & _runs(b, n)) if min(len(norm(a).split()), len(norm(b).split())) >= n else norm(a) in norm(b) or norm(b) in norm(a)


def heldout_agreement(out, path=SEEDS):
    """How the teacher's accepted records on the held-out targets compare with the reference seeds. The reference is
    Claude's unreviewed reading, not truth, so this is a drift alarm (a teacher that rarely finds the same betrayal or
    the same ranked side is reading differently), not a score."""
    ref = {"HELD-" + r["id"]: r["record"] for r in json.loads(Path(path).read_text(encoding="utf-8"))["records"] if r.get("split") == "heldout"}
    rows = {}
    for r in read_attempts(out):
        if r.get("status") in DONE:
            rows[r["id"]] = r
    acc = {i: r for i, r in rows.items() if r["status"] == "accepted" and i in ref}
    m = {"same_label": 0, "same_side": 0, "same_undermines": 0, "betrayal_overlaps": 0, "pair_shares_a_term": 0}
    shared = side_given_shared = 0
    for i, r in acc.items():
        a, b = r["record"], ref[i]
        m["same_label"] += a["distinction"]["label"] == b["distinction"]["label"]
        side = _overlap(a["hierarchy"]["side"], b["hierarchy"]["side"], 1)
        m["same_side"] += side
        m["same_undermines"] += a["second"]["undermines"] == b["second"]["undermines"]
        m["betrayal_overlaps"] += _overlap(a["differance"]["betrayal"], b["differance"]["betrayal"])
        share = any(_overlap(x, y, 1) for x in a["distinction"]["pair"] for y in b["distinction"]["pair"])
        m["pair_shares_a_term"] += share
        shared += share
        side_given_shared += share and side
    n = len(acc)
    # What a teacher would score by always answering the reference's most common value. Agreement at or below this says nothing about reading.
    def majority(f):
        vals = [f(b) for b in ref.values()]
        top = max(set(vals), key=vals.count)
        return round(sum(1 for i in acc if f(ref[i]) == top) / n, 3) if n else None
    return {"decided": len([i for i in rows if i in ref]), "accepted": n, "of": len(ref),
            # "n" is the number of matches (kept for older readers); the rate is matches over `accepted`.
            **{k: {"n": v, "rate": round(v / n, 3) if n else None} for k, v in m.items()},
            "same_side_given_shared_term": {"n": side_given_shared, "of": shared, "rate": round(side_given_shared / shared, 3) if shared else None},
            "always_majority_baseline": {"same_label": majority(lambda b: b["distinction"]["label"]),
                                         "same_undermines": majority(lambda b: b["second"]["undermines"])}}


# ---------------------------------------------------------------------------------------------- command line
def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--targets")
    ap.add_argument("--out", required=True)
    ap.add_argument("--backend", default="openai", choices=["openai", "anthropic", "replay"])
    ap.add_argument("--script", help="replay backend: JSON file of canned replies")
    ap.add_argument("--budget-hours", type=float, default=None, help="stop starting new targets after this many hours")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--fewshot", type=int, default=2, help="seed examples shown per step (0 = none)")
    ap.add_argument("--heldout", action="store_true", help="run the 45 held-out seed targets (never shown as examples) and report agreement with them")
    ap.add_argument("--limit", type=int, default=None, help="only the first N undecided targets (for a trial)")
    a = ap.parse_args(argv)
    import os
    backend = make_backend(a.backend, a.script)
    seeds = fewshot_seeds()
    wrapped = FewShotBackend(backend, seeds, a.fewshot) if a.fewshot else backend
    teacher = {"backend": a.backend, "model": getattr(backend, "model", None), "fewshot": a.fewshot,
               "temperature": os.environ.get("CONTRASTRUCT_TEMPERATURE"), "prompt_version": PROMPT_VERSION}
    if a.heldout:
        targets, a.out = heldout_targets(), str(Path(a.out) / "heldout")
    elif a.targets:
        targets = load_targets(a.targets)
    else:
        ap.error("--targets is required unless --heldout")
    quarantine_stale(a.out)
    if a.limit:
        done = {r["id"] for r in read_attempts(a.out) if r.get("status") in DONE}
        targets = [t for t in targets if t["id"] not in done][:a.limit]
    summary = run(targets, lambda: Pipeline(wrapped), a.out, example_texts(seeds), teacher,
                  None if a.budget_hours is None else a.budget_hours * 3600, a.workers)
    rep = write_outputs(a.out)
    print(json.dumps(summary))
    print(render_report(rep))
    if a.heldout:
        agree = heldout_agreement(a.out)
        (Path(a.out) / "heldout_agreement.json").write_text(json.dumps(agree, indent=1), encoding="utf-8")
        print("held-out agreement with the reference seeds (a drift alarm, not a score):", json.dumps(agree))
    return 0 if not summary["stopped"] or summary["stopped"] == "time budget spent" else 3


if __name__ == "__main__":
    raise SystemExit(main())
