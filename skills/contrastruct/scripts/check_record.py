#!/usr/bin/env python3
"""Mechanical checks for a contrastruct record (SKILL.md section 2).

Usage: check_record.py record.json source.txt [resisted.txt]
  record.json   the record produced in reasoning, as JSON
  source.txt    the target text the record is about
  resisted.txt  the text of the resisted version (defaults to source.txt)

Exit 0 if all checks pass, 1 if checks fail, 2 if the record logs a skill failure (a 'failure' field). Prints one line per failed check.
These are the mechanical subset of the checks (C1, structure, distinctness,
non-emptiness). Meaning-level checks (fair paraphrase, genuine undermining,
C2-C5, third-party plausibility) need a judge and are NOT done here.
"""
import json
import re
import sys


def norm(s):
    return re.sub(r"\s+", " ", s).strip().lower()


def sentences(s):
    return [x for x in re.split(r"(?<=[.!?])\s+", s.strip()) if x]


def run(rec, source, resisted):
    fails = []

    def need(cond, msg):
        if not cond:
            fails.append(msg)

    if rec.get("gate") == "skip":
        return fails
    need(rec.get("gate") == "pass", "gate must be 'pass' or 'skip'")

    for k in ("target", "reading", "residue", "own_draft_check", "draft_change"):
        need(bool(str(rec.get(k, "")).strip()), f"missing or empty: {k}")

    tgt = rec.get("target", "")
    if tgt and not tgt.lower().startswith("describe:"):
        need(norm(tgt) in norm(source), "target quote not found in source (M1/C1)")

    d = rec.get("distinction", {})
    label = d.get("label")
    if rec.get("failure"):
        # logged skill failure (FAIL_NO_BINARY / FAIL_NO_OPEN_POINTS / FAIL_NO_READING):
        # not a valid outcome; reported separately, see __main__
        return fails
    need(label in ("STATED", "INFERRED"), "distinction.label invalid (NONE is not an outcome)")
    pair = d.get("pair", [])
    need(len(pair) == 2 and norm(pair[0]) != norm(pair[1]), "distinction needs two different terms")
    if label == "STATED" and len(pair) == 2:
        src = norm(source)
        need(all(norm(p) in src for p in pair), "STATED distinction: terms not both in source")
    if label == "INFERRED":
        need(bool(str(d.get("context", "")).strip()), "INFERRED distinction needs a context")

    p = rec.get("privileged", {})
    need(bool(str(p.get("evidence", "")).strip()), "privileged.evidence empty (M4)")

    s = rec.get("second_reading", {})
    need(bool(str(s.get("text", "")).strip()), "second_reading.text empty")
    need(len(sentences(s.get("text", ""))) <= 5, "second_reading longer than 5 sentences")
    for k in ("self_reference", "derivation"):
        need(bool(str(s.get(k, "")).strip()), f"second_reading.{k} empty (M5)")
    need(s.get("undermines") in ("reading", "hierarchy"), "second_reading.undermines invalid")
    need(norm(s.get("text", "")) != norm(rec.get("reading", "")), "second reading restates reading (F5)")

    res = rec.get("resisted", "")
    if res and not res.lower().startswith("describe:"):
        need(norm(res) in norm(resisted), "resisted quote not found in resisted text (C1)")

    pts = rec.get("open_points", [])
    branch = rec.get("branch")
    need(branch in ("dissolved", "core_value"), "branch invalid (no 'none' outcome)")
    if pts:
        for i, pt in enumerate(pts):
            need(norm(pt.get("span", "")) in norm(resisted), f"open_points[{i}].span not in resisted text (C1)")
            senses = [norm(x) for x in pt.get("senses", [])]
            need(len(senses) >= 2 and len(set(senses)) == len(senses), f"open_points[{i}] needs >=2 distinct senses")
    else:
        need(False, "no open points: log FAIL_NO_OPEN_POINTS in 'failure' instead")

    if branch in ("dissolved", "core_value"):
        c = rec.get("consistency", {})
        need(all(c.get(k) is True for k in ("C1", "C2", "C3", "C4", "C5")), "consistency not all true but branch claims agreement")
    if branch == "core_value":
        need(bool(str(rec.get("core_value", "")).strip()), "core_value empty")

    # Bridge (SKILL step 14): required whenever something is still rejected.
    if str(rec.get("rejected_remainder", "")).strip():
        b = rec.get("bridge") or {}
        need(bool(b), "rejected_remainder set but no bridge (step 14)")
        if b:
            kw = str(b.get("keeps_words", "")).strip()
            need(bool(kw) and norm(kw) in norm(resisted), "bridge.keeps_words must be an exact quote of their words (C1)")
            need(bool(str(b.get("context_added", "")).strip()), "bridge.context_added empty")
            need(bool(str(b.get("supports", "")).strip()), "bridge.supports empty")
            need(b.get("disclosed") is True, "bridge must be disclosed (honest form; covert steering excluded)")
            need(norm(kw) != norm(b.get("supports", "")), "bridge is just the opposing position restated (YS: they will reject it)")
    return fails


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    rec = json.load(open(sys.argv[1], encoding="utf-8"))
    source = open(sys.argv[2], encoding="utf-8").read()
    resisted = open(sys.argv[3], encoding="utf-8").read() if len(sys.argv) > 3 else source
    f = run(rec, source, resisted)
    for m in f:
        print("FAIL:", m)
    if rec.get("failure"):
        print("SKILL-FAILURE:", rec["failure"], "(logged; counts toward the no-reading rate)")
        sys.exit(2)
    print("OK" if not f else f"{len(f)} check(s) failed")
    sys.exit(1 if f else 0)
