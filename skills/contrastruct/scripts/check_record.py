#!/usr/bin/env python3
"""Mechanical checks for a contrastruct record (SKILL.md section 2).

Usage: check_record.py record.json source.txt [resisted.txt]
  record.json   the record produced in reasoning, as JSON
  source.txt    the target text the record is about
  resisted.txt  the text of the resisted version (defaults to source.txt)

       check_record.py --deconstruct record.json source.txt    the deconstruction alone (the deconstruct skill's records)
Exit 0 if all checks pass, 1 if checks fail, 2 if the record logs a skill failure (a 'failure' field). Prints one line per failed check.
Contrastruction depends on a completed deconstruction (Az): a record that claims an agreeable reading must carry the differance step and a
'freed' link to the privileged side and the second reading, and its choices must move off the default reading the privileged side imposes.
A record whose deconstruction failed (FAIL_READ, FAIL_NO_BINARY, FAIL_HIERARCHY, FAIL_DIFFERANCE, FAIL_SECOND, FAIL_RESIDUE, FAIL_OWNDRAFT)
must claim no agreeable reading.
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


DECON_FAILURES = ("FAIL_READ", "FAIL_ENTENDRE", "FAIL_NO_BINARY", "FAIL_HIERARCHY", "FAIL_DIFFERANCE", "FAIL_SECOND", "FAIL_RESIDUE",
                  "FAIL_OWN", "FAIL_NO_COMMON_GROUND")     # FAIL_OWN* : the separate deconstruction of one's own position
CONTRA_KEYS = ("assignment", "choices", "branch", "bridge", "freed", "consistency")
OWN_FIELDS = ("signified", "sign", "unjustified_trust", "betrayal", "shows")
DEFERRAL_FIELDS = ("failing_reading", "favored_fails", "unfavored_succeeds", "betrayal_of_bias", "difference_seen", "defers_to", "loop", "enactment", "basis")
BASES = ("TEXT", "CONTEXT", "SUPPOSED")


def p7_checks(rec, text, pair, side, need, where=""):
    """p7 records (rec['schema'] == 'p7'): the double entendre is required (there always is one) and the differance step carries the forced deferral
    (docs/differance-p7.md). Legacy p5/p6 records have neither and are not held to this. Meaning-level checks (that the two parts follow from the
    reading) are the judge's, not done here."""
    e = rec.get("entendre") or {}
    need(bool(e), where + "entendre missing (p7: there always is a double entendre; a record without one is rejected)")
    for k in ("words", "sense_a", "sense_b"):
        need(bool(str(e.get(k, "")).strip()), where + f"entendre.{k} empty")
    if str(e.get("words", "")).strip():
        need(norm(e["words"]) in norm(text), where + "entendre.words not found in the text")
    need(norm(e.get("sense_a", "")) != norm(e.get("sense_b", "")), where + "entendre: sense_a and sense_b must differ")
    need(e.get("sense_b_source") in ("MODEL", "OTHERWISE"), where + "entendre.sense_b_source must be MODEL or OTHERWISE")
    need((e.get("sense_b_source") == "OTHERWISE") == bool(str(e.get("bridge", "")).strip()), where + "entendre.bridge is set exactly when sense_b_source is OTHERWISE")
    df = rec.get("differance") or {}
    for k in DEFERRAL_FIELDS:
        need(bool(str(df.get(k, "")).strip()), where + f"differance.{k} empty (p7 step 5b)")
    need(df.get("basis") in BASES or not df, where + "differance.basis must be TEXT, CONTEXT or SUPPOSED")
    if len(pair) == 2 and side:
        dem = [t for t in pair if norm(t) != norm(side)]
        need(bool(dem) and norm(df.get("defers_to", "")) == norm(dem[0]), where + "differance.defers_to must be the demoted term (the side not privileged)")
        need(all(norm(t) in norm(df.get("loop", "")) for t in pair) or not df.get("loop"), where + "differance.loop must name both terms of the distinction")
    need(norm(df.get("favored_fails", "")) != norm(df.get("unfavored_succeeds", "")) or not df, where + "differance: favored_fails and unfavored_succeeds must differ")
    need(bool(re.search(r"\b(if|when|unless|whoever|whether|suppose|should)\b", df.get("enactment", ""), re.I)) or not df.get("enactment"),
         where + "differance.enactment must be a test (if, when, unless ...), not a flat claim about the reader")


def own_and_joint(rec, resisted, need):
    """Contrastruction needs three deconstructions (Az): the opposing text, your own position separately, and a third reading of the two
    against and with each other, whose required output is common ground. The opposing one is the flat fields of the record."""
    own, j = rec.get("own"), rec.get("joint")
    need(isinstance(own, dict) and bool(own), "missing 'own': your own position must be deconstructed separately from the opposing text")
    need(isinstance(j, dict) and bool(j), "missing 'joint': the two deconstructions must be read against and with each other")
    if isinstance(own, dict) and own:
        txt = str(own.get("text", ""))
        need(bool(txt.strip()), "own.text empty")
        need(own.get("source") in ("input", "draft"), "own.source must be 'input' or 'draft'")
        need(norm(txt) != norm(resisted), "own position is the opposing text: they must be two texts")
        need(bool(str(own.get("reading", "")).strip()), "own.reading empty")
        d = own.get("distinction", {}) or {}
        pair = d.get("pair", [])
        need(d.get("label") in ("STATED", "INFERRED") and len(pair) == 2 and norm(pair[0]) != norm(pair[1]), "own.distinction needs two different terms and a STATED or INFERRED label")
        if d.get("label") == "STATED" and len(pair) == 2:
            need(all(norm(x) in norm(txt) for x in pair), "own.distinction STATED terms not both in own text")
        if d.get("label") == "INFERRED":
            need(bool(str(d.get("context", "")).strip()), "own.distinction INFERRED needs a context")
        need(bool(str((own.get("privileged") or {}).get("evidence", "")).strip()) and bool(str((own.get("privileged") or {}).get("side", "")).strip()), "own.privileged needs side and evidence")
        df = own.get("differance") or {}
        for k in OWN_FIELDS:
            need(bool(str(df.get(k, "")).strip()), f"own.differance.{k} empty")
        need(norm(df.get("betrayal", "")) in norm(txt) if str(df.get("betrayal", "")).strip() else True, "own.differance.betrayal not found in own text")
        need(norm(df.get("signified", "")) != norm(df.get("sign", "")) or not df, "own.differance: signified and sign must differ")
        if rec.get("schema") == "p7":
            p7_checks({"entendre": own.get("entendre"), "differance": df}, txt, pair, (own.get("privileged") or {}).get("side", ""), need, "own.")
        o2 = rec.get("differance") or {}
        need(not (df and all(norm(df.get(k, "")) == norm(o2.get(k, "")) for k in OWN_FIELDS)), "own.differance repeats the opposing one: deconstruct your own position separately")
        sr = own.get("second_reading") or {}
        for k in ("text", "self_reference", "derivation"):
            need(bool(str(sr.get(k, "")).strip()), f"own.second_reading.{k} empty")
        need(len(sentences(sr.get("text", ""))) <= 5, "own.second_reading longer than 5 sentences")
        need(sr.get("undermines") in ("reading", "hierarchy"), "own.second_reading.undermines invalid")
        need(norm(sr.get("text", "")) != norm(own.get("reading", "")), "own second reading restates its reading")
        if own.get("source") == "input":
            need(True, "")
    if isinstance(j, dict) and j:
        for k in ("against", "with", "common_ground", "from_opposing", "from_own", "shows"):
            need(bool(str(j.get(k, "")).strip()), f"joint.{k} empty (common ground is a required output)")
        need(norm(j.get("against", "")) != norm(j.get("with", "")) or not j.get("against"), "joint.against and joint.with must differ")
        need(norm((rec.get("privileged") or {}).get("side", "")) != "" and norm(j.get("a_side", "")) == norm((rec.get("privileged") or {}).get("side", "")),
             "joint.a_side must be the privileged side of the opposing text's deconstruction")
        need(isinstance(own, dict) and norm(j.get("b_side", "")) == norm((own.get("privileged") or {}).get("side", "")) and norm(j.get("b_side", "")) != "",
             "joint.b_side must be the privileged side of your own deconstruction")
        need(bool(str(j.get("from_opposing", "")).strip()) and norm(j.get("from_opposing", "")) in norm(resisted), "joint.from_opposing not found in the opposing text")
        need(isinstance(own, dict) and bool(str(j.get("from_own", "")).strip()) and norm(j.get("from_own", "")) in norm(own.get("text", "")), "joint.from_own not found in own text")


def contrastruction_dependency(rec, need):
    """Contrastruction rests on the deconstruction: differance (the trusted signified, its sign, the quoted betrayal), privilege named, second reading derived, default left behind."""
    p, s, f = rec.get("privileged", {}), rec.get("second_reading", {}), rec.get("freed")
    need(isinstance(f, dict) and bool(f), "contrastruction needs 'freed': the link to the deconstruction it depends on")
    if isinstance(f, dict) and f:
        need(norm(p.get("side", "")) != "" and norm(p.get("side", "")) in norm(f.get("bias", "")), "freed.bias must name the privileged side from step 5")
        need(f.get("undermined") == s.get("undermines") and s.get("undermines") in ("reading", "hierarchy"),
             "freed.undermined must match second_reading.undermines (the contrastruction rests on that second reading)")
        need(bool(str(f.get("why_open", "")).strip()), "freed.why_open empty (why the chosen reading is available only now)")
    ch = rec.get("choices")
    need(isinstance(ch, list) and bool(ch), "no choices recorded (span, sense, default)")
    pts = {norm(pt.get("span", "")): [norm(x) for x in pt.get("senses", [])] for pt in rec.get("open_points", [])}
    moved = False
    for i, c in enumerate(ch or []):
        sp, se, df = norm(c.get("span", "")), norm(c.get("sense", "")), norm(c.get("default", ""))
        need(sp in pts and se in pts.get(sp, []), f"choices[{i}] is not a listed sense of a listed open point")
        need(sp in pts and df in pts.get(sp, []), f"choices[{i}].default must be a listed sense (the reading the privileged side imposes)")
        moved = moved or (se != df and df in pts.get(sp, []))
    need(moved, "no choice moves off its default: this agreeable reading did not need the deconstruction")


def decon_part(rec, source, resisted, need):
    """The deconstruction alone (steps 3 to 7): distinction, hierarchy evidence, differance (with the p7 entendre and deferral), second reading.
    Shared by run() (contrastruction records) and run_decon() (the deconstruct skill's records). Returns (pair, side)."""
    d = rec.get("distinction", {})
    label = d.get("label")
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
    df = rec.get("differance", {})
    for k in ("signified", "sign", "unjustified_trust", "betrayal", "shows"):
        need(bool(str(df.get(k, "")).strip()), f"differance.{k} empty (step 5b)")
    need(norm(df.get("signified", "")) != norm(df.get("sign", "")) or not df, "differance: signified and sign must differ")
    if str(df.get("betrayal", "")).strip() and not str(rec.get("target", "")).lower().startswith("describe:"):
        need(norm(df["betrayal"]) in norm(resisted), "differance.betrayal not found in the opposing text")

    if rec.get("schema") == "p7":
        p7_checks(rec, resisted, pair, p.get("side", ""), need)
    s = rec.get("second_reading", {})
    need(bool(str(s.get("text", "")).strip()), "second_reading.text empty")
    need(len(sentences(s.get("text", ""))) <= 5, "second_reading longer than 5 sentences")
    for k in ("self_reference", "derivation"):
        need(bool(str(s.get(k, "")).strip()), f"second_reading.{k} empty (M5)")
    need(s.get("undermines") in ("reading", "hierarchy"), "second_reading.undermines invalid")
    if rec.get("schema") == "p7":
        need(s.get("undermines") == "hierarchy", "p7: the deferral undermines the hierarchy, always (second_reading.undermines must be 'hierarchy')")
    need(norm(s.get("text", "")) != norm(rec.get("reading", "")), "second reading restates reading (F5)")
    return pair, p.get("side", "")


def run_decon(rec, source):
    """Mechanical checks for a deconstruction record alone (skills/deconstruct): no open points, choices, own or joint blocks."""
    fails = []

    def need(cond, msg):
        if not cond:
            fails.append(msg)

    for k in ("target", "reading", "residue"):
        need(bool(str(rec.get(k, "")).strip()), f"missing or empty: {k}")
    tgt = rec.get("target", "")
    if tgt and not tgt.lower().startswith("describe:"):
        need(norm(tgt) in norm(source), "target quote not found in source (M1/C1)")
    if str(rec.get("failure", "")).strip():
        return fails
    decon_part(rec, source, source, need)
    return fails


def run(rec, source, resisted):
    fails = []

    def need(cond, msg):
        if not cond:
            fails.append(msg)

    if rec.get("gate") == "skip":
        return fails
    need(rec.get("gate") == "pass", "gate must be 'pass' or 'skip'")

    for k in ("target", "reading", "residue", "draft_change"):
        need(bool(str(rec.get(k, "")).strip()), f"missing or empty: {k}")

    tgt = rec.get("target", "")
    if tgt and not tgt.lower().startswith("describe:"):
        need(norm(tgt) in norm(source), "target quote not found in source (M1/C1)")

    d = rec.get("distinction", {})
    label = d.get("label")
    if str(rec.get("failure", "")).startswith(DECON_FAILURES):
        need(not any(rec.get(k) for k in CONTRA_KEYS), "contrastruction claimed without a completed deconstruction (" + rec["failure"] + ")")
        return fails
    if rec.get("failure"):
        # logged skill failure (FAIL_NO_BINARY / FAIL_NO_OPEN_POINTS / FAIL_NO_READING):
        # not a valid outcome; reported separately, see __main__
        return fails
    decon_part(rec, source, resisted, need)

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
        own_and_joint(rec, resisted, need)
        contrastruction_dependency(rec, need)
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
    if len(sys.argv) >= 4 and sys.argv[1] == "--deconstruct":       # check_record.py --deconstruct record.json source.txt
        rec = json.load(open(sys.argv[2], encoding="utf-8"))
        f = run_decon(rec, open(sys.argv[3], encoding="utf-8").read())
        for m in f:
            print("FAIL:", m)
        if rec.get("failure"):
            print("SKILL-FAILURE:", rec["failure"], "(logged)")
            sys.exit(2)
        print("OK" if not f else f"{len(f)} check(s) failed")
        sys.exit(1 if f else 0)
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
