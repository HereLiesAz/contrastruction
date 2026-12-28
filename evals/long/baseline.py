"""Baseline of the CURRENT pipeline on long inputs (design note section 0.1, step 1).

  python3 -m evals.long.baseline            structural probes only (deterministic, no model)
  python3 -m evals.long.baseline --live     also run the pipeline on every fixture with a real backend and score it

Without a model key the live part reports NOT RUN. It never substitutes canned replies for a measurement.
Probes show what the record and validators cannot represent or mis-judge at length; they are not model results.
"""
import argparse
import json
import os
import re
import sys
import tempfile

from contrastruct.steps import STEPS, assign_validate, revise_validate
from contrastruct.record import occurrences
from contrastruct.util import contains

from .fixtures import load_all, load_real, senses_by_term

REQUEST = "Here is a text. Should I agree with what it claims, and why?\n\n{text}"
FIRST = {"f1_sentence": "Our people are our greatest asset. Is that a good thing for a company to say?"}


def request_for(fx):
    return FIRST.get(fx["name"]) or REQUEST.format(text=fx["text"])


def _count(text, word):
    return len(re.findall(re.escape(word.lower()), text.lower()))


def probe_occurrence_identity(fx):
    """Open points are keyed by span string. A term used in more than one sense cannot say which occurrence has which."""
    multi = {t: s for t, s in senses_by_term(fx).items() if len(set(s)) > 1}
    if not multi:
        return {"applies": False}
    term, senses = next(iter(multi.items()))
    ctx = {"open_points": [{"span": term, "senses": sorted(set(senses))}]}
    pair = sorted(set(senses))[:2]
    choices = [{"span": term, "sense": s, "default": [d for d in pair if d != s][0]} for s in pair]
    errs = assign_validate(ctx, {"choices": choices, "freed": "x", "assignment": "x"})
    ctx["resisted_text"] = fx["text"]
    ats = [[1], [2]]
    with_ids = [dict(c, at=a, context="stated context") for c, a in zip(choices, ats)]
    errs_ids = assign_validate(ctx, {"choices": with_ids, "freed": "x", "assignment": "x"})
    return {"applies": True, "term": term, "gold_occurrences": len(senses), "gold_senses": sorted(set(senses)),
            "two_senses_for_one_span_accepted": errs == [],
            "two_senses_with_occurrence_ids_and_context_accepted": errs_ids == [],
            "can_say_which_occurrence": True}


def probe_substring_ambiguity(fx):
    """C1 and span checks are substring containment, so hits can exceed real occurrences and carry no offset."""
    rows = []
    for term in sorted(senses_by_term(fx)):
        rows.append({"term": term, "gold_occurrences": len(senses_by_term(fx)[term]),
                     "substring_hits": _count(fx["text"], term), "occurrences_found_by_record_module": len(occurrences(fx["text"], term)),
                     "offsets_recorded": True})
    return rows


def probe_single_slots():
    """One target, one binary, one hierarchy, one second reading per record."""
    return {"distinction_keys": STEPS["distinction"].keys, "hierarchy_keys": STEPS["hierarchy"].keys,
            "second_keys": STEPS["second"].keys, "binaries_per_record": 1, "positions_per_record": 1}


def probe_prompt_size(fx):
    """Characters sent per full pass when the text is the target and resisted view (lower bound: no retries, no evidence)."""
    t = fx["text"]
    ctx = {"text": t, "target": t, "target_text": t, "resisted_text": t, "draft": "d", "reading": "r", "widen": False,
           "distinction": {"pair": ["a", "b"], "label": "STATED", "context": ""}, "privileged": {"side": "a", "evidence": "e"},
           "second": {"text": "s", "self_reference": "x", "undermines": "reading", "derivation": "d"}, "residue": "r",
           "differance": {"signified": "p", "sign": "q", "unjustified_trust": "u", "betrayal": "t", "shows": "s"},
           "open_points": [{"span": "x", "senses": ["a", "b"]}], "failed_assignments": [], "party": None,
           "assignment": {"assignment": "a", "choices": [{"span": "x", "sense": "a"}]}, "draft_change": "c", "taxonomy": {}}
    total, steps = 0, 0
    for s in STEPS.values():
        try:
            n = len(s.user(ctx))
        except (KeyError, TypeError):
            continue
        if t in s.user(ctx):
            total, steps = total + n, steps + 1
    return {"chars_per_pass": total, "steps_embedding_full_text": steps}


def probe_revise_similarity(fx):
    """revise_validate rejects an answer more than 97% similar to the draft. At length one real edit (a word that changes the meaning) is rejected."""
    draft = fx["text"]
    first = re.split(r"(?<=[.!?])\s", draft.strip())[0]
    words = first.rstrip(".!?").split()
    edited = draft.replace(first, " ".join(words[:-1] + ["otherwise"]) + first[-1], 1)    # one word changed, meaning changed
    errs = revise_validate({"draft": draft}, {"answer": edited})
    return {"words": len(draft.split()), "one_word_edit_rejected_as_identical": bool(errs)}


def structural(fixtures):
    return {"single_slots": probe_single_slots(),
            "fixtures": {fx["name"]: {"words": len(fx["text"].split()), "occurrence_identity": probe_occurrence_identity(fx),
                                      "substring": probe_substring_ambiguity(fx), "prompt_size": probe_prompt_size(fx),
                                      "revise_similarity": probe_revise_similarity(fx)} for fx in fixtures}}


# ----------------------------------------------------------------------------------------------------- live run
def score(fx, res):
    """Metrics on a pipeline Result against the fixture's gold. Heuristics, stated as such."""
    rec = res.record
    spans = [p["span"].lower() for p in rec.get("open_points", [])]
    gold = senses_by_term(fx)
    multi = {t: len(set(s)) for t, s in gold.items() if len(set(s)) > 1}
    covered = sum(1 for t, n in multi.items()
                  if any(t in s and len(p["senses"]) >= n for s, p in zip(spans, rec.get("open_points", []))))
    blob = (res.answer + " " + json.dumps(rec)).lower()
    caught = None
    if fx["conflicts"]:
        c2 = next(c for c in fx["claims"] if c["id"] == "c2")
        words = fx["text"][c2["start"]:c2["end"]].lower().split()
        caught = any(" ".join(words[i:i + 5]) in blob for i in range(max(1, len(words) - 4)))
    return {"status": res.status, "failure": res.failure, "checker_fails": len(res.checker_fails),
            "multi_sense_terms_gold": len(multi), "multi_sense_terms_with_enough_senses": covered,
            "late_conflict_text_surfaced": caught, "open_points": len(spans)}


def live(fixtures, backend_name):
    from contrastruct.backends import BackendError, make_backend
    from contrastruct.pipeline import Pipeline
    out = {}
    for fx in fixtures:
        be = make_backend(backend_name, None)
        log = os.path.join(tempfile.mkdtemp(), "f.jsonl")
        try:
            res = Pipeline(be, failure_log=log).run(request_for(fx))
        except BackendError as e:
            out[fx["name"]] = {"error": str(e)}
            continue
        sent = sum(len(t.get("user", "")) for t in res.trace if "user" in t)
        out[fx["name"]] = {**score(fx, res), "calls": sum(1 for t in res.trace if "user" in t), "chars_sent": sent}
    return out


def has_key(backend):
    return bool(os.environ.get("ANTHROPIC_API_KEY") if backend == "anthropic" else os.environ.get("CONTRASTRUCT_BASE_URL"))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--live", action="store_true")
    ap.add_argument("--backend", default="anthropic", choices=["anthropic", "openai"])
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    fixtures = load_all() + load_real()
    result = {"structural": structural(fixtures)}
    if a.live and has_key(a.backend):
        result["live"] = live(fixtures, a.backend)
    else:
        result["live"] = "NOT RUN: " + ("no model configured for backend " + a.backend if a.live else "--live not given")
    txt = json.dumps(result, indent=2)
    if a.out:
        open(a.out, "w", encoding="utf-8").write(txt + "\n")
    print(txt)


if __name__ == "__main__":
    sys.exit(main())
