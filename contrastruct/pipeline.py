"""The contrastruct procedure as a pipeline: code for everything that can be code, one model call per judgment step.

Deterministic here: the pre-gate, span/quote verification, structure and distinctness checks, assignment-within-list
check (C1/C3 mechanics), retry with the failures quoted back, widening, failure logging, record assembly, and the
final check_record.py run. Model judgment (cannot be made deterministic): the gate for non-obvious cases, the draft,
every reading, the choice of senses, C2/C3/C4 and the fresh-reader C5, branch, uptake, revision. See docs/pipeline.md.
"""
import datetime
import json
import re
from pathlib import Path

from . import PROMPT_VERSION, __version__
from .backends import BackendError
from . import record as typed
from . import twopass
from .steps import STEPS, SYSTEM
from .util import contains, extract_json, load_checker, norm

RAW_LIMIT = 4000
FALLBACK_SECOND = {"text": "(deconstruction did not complete)", "self_reference": "", "undermines": "hierarchy", "derivation": ""}


class Result:
    def __init__(self):
        self.answer = ""
        self.record = {}
        self.trace = []
        self.status = "ok"          # ok | skipped | checks_failed | skill_failure
        self.failure = None
        self.checker_fails = []
        self.otherwise = "absent"   # absent | used

    @property
    def exit_code(self):
        return {"ok": 0, "skipped": 0, "checks_failed": 1, "skill_failure": 2}[self.status]


def pre_gate(text):
    """Deterministic skip for the obvious cases. Returns a reason or None."""
    t = text.strip()
    if "```" in t or re.match(r"(?im)^\s*(def |class |import |from \w+ import |function |#include|select .+ from )", t):
        return "code"
    if re.fullmatch(r"[\d\s+\-*/^().=?x×÷%]+", t) or re.fullmatch(r"(?i)\s*(what is|calculate|compute)?\s*[\d\s+\-*/^().×÷%]+\s*\??\s*", t):
        return "arithmetic"
    return None


class Pipeline:
    def __init__(self, backend, otherwise=None, max_retries=2, max_assignments=3, use_frames=False,
                 party=None, failure_log=None, checker=None, two_pass=False):
        self.backend, self.ow = backend, otherwise
        self.max_retries, self.max_assignments = max_retries, max_assignments
        self.use_frames = use_frames and otherwise is not None
        self.party, self.failure_log = party, failure_log
        self.two_pass = two_pass
        self.checker = checker or load_checker()

    # ------------------------------------------------------------------ one model call with validation and retry
    def call(self, step_id, ctx, res):
        step = STEPS[step_id]
        feedback, errors = "", []
        for attempt in range(1 + self.max_retries):
            user = step.user(ctx) + feedback
            raw = self.backend.complete(step_id, SYSTEM, user)
            entry = {"step": step_id, "ref": step.ref, "attempt": attempt, "prompt_version": PROMPT_VERSION,
                     "user": user, "raw": raw[:RAW_LIMIT]}
            try:
                obj = extract_json(raw)
                errors = [f"missing key '{k}'" for k in step.keys if k not in obj] or step.validate(ctx, obj)
            except ValueError as e:
                obj, errors = None, [str(e)]
            entry["errors"] = errors
            res.trace.append(entry)
            if not errors:
                return obj, []
            feedback = "\n\nYour previous reply was rejected:\n" + "\n".join(f"- {e}" for e in errors) + "\nReply again with a corrected JSON object."
        return None, errors

    # ------------------------------------------------------------------ failure handling (no decline outcome)
    def fail(self, res, code, why, text):
        res.failure = res.failure or code
        res.record["failure"] = res.record.get("failure") or code
        res.record.setdefault("failure_detail", []).append({"code": code, "why": why})
        if self.failure_log:
            p = Path(self.failure_log)
            p.parent.mkdir(parents=True, exist_ok=True)
            with p.open("a", encoding="utf-8") as f:
                f.write(json.dumps({"ts": datetime.datetime.now(datetime.timezone.utc).isoformat(), "code": code, "why": why,
                                    "text": text, "version": __version__, "prompt_version": PROMPT_VERSION}) + "\n")

    # ------------------------------------------------------------------ the run
    def run(self, text):
        text = text.strip()
        if not text:
            raise ValueError("empty input")
        res = Result()
        rec = res.record
        ctx = {"text": text, "widen": False, "party": self.party}
        res.trace.append({"step": "_meta", "version": __version__, "prompt_version": PROMPT_VERSION,
                          "backend": getattr(self.backend, "name", "?"), "otherwise": bool(self.ow), "frames": self.use_frames})

        # step 0: gate
        reason = pre_gate(text)
        if reason:
            res.trace.append({"step": "gate", "source": "code", "gate": "skip", "why": reason})
            gate = "skip"
        else:
            g, _ = self.call("gate", ctx, res)
            gate = g["gate"] if g else "pass"   # unsure -> run the pass
        draft, _ = self.call("draft", ctx, res)
        if not draft:
            raise BackendError("could not obtain a plain answer from the model")
        ctx["draft"] = draft["answer"]
        if gate == "skip":
            rec["gate"] = "skip"
            res.answer, res.status = ctx["draft"], "skipped"
            return res
        rec["gate"] = "pass"

        # steps 1-2, 8: frame
        f, errs = self.call("frame", ctx, res)
        if not f:
            self.fail(res, "FAIL_FRAME", "; ".join(errs), text)
            return self._finish(res, ctx, text, resisted_src=text)
        ctx.update(target=f["target"], resisted_text=f["resisted_text"])
        # The opposing text is what gets deconstructed; the target (the thing asked about) stays in the record.
        ctx["target_text"] = f["resisted_text"]
        ctx["target"] = f["resisted_text"]
        ctx["own_text"] = f.get("own_text") or ctx["draft"]
        own_source = "input" if f.get("own_text") else "draft"
        resisted_src = text if f["resisted_source"] == "input" else f["resisted_text"]
        rec.update(target=f["target"], given=f["given"], open=f["open"], resisted=f["resisted_text"], resisted_source=f["resisted_source"])
        rec["own"] = {"text": ctx["own_text"], "source": own_source}
        if self.ow:
            ctx["sense_candidates"] = self.ow.sense_candidates(f["resisted_text"])
            res.otherwise = "used"
            res.trace.append({"step": "otherwise.sense_candidates", "words": ctx["sense_candidates"]})

        if self.two_pass:
            self._read_whole(ctx, res, text)
        # steps 3-7: deconstruct. Contrastruction (9-12) is possible only on a completed deconstruction: if it did not
        # complete, the failure is logged, no agreeable reading is claimed, and the answer is still produced.
        # then your own position, separately (7a), then a third reading of the two against and with each other (7b).
        if self._deconstruct(ctx, res, text) and self._deconstruct_own(ctx, res, text) and self._joint(ctx, res, text):
            # steps 9-12: contrastruct
            self._contrastruct(ctx, res, text)
        # steps 13-15: use
        return self._finish(res, ctx, text, resisted_src)

    def deconstruct(self, text, aim=None):
        """Stage 1 (docs/training-data-plan.md S1.4, docs/scale-up-plan.md): steps 3-7 only, on the text as given.
        No gate, draft, own text, joint reading or contrastruction. A failure is logged, never trained on.
        `aim` is accepted and ignored since p7: the deferral undermines the hierarchy, always (docs/differance-p7.md)."""
        text = text.strip()
        if not text:
            raise ValueError("empty input")
        res = Result()
        ctx = {"text": text, "widen": False, "party": None, "target": text, "target_text": text, "resisted_text": text, "aim": aim}
        res.trace.append({"step": "_meta", "version": __version__, "prompt_version": PROMPT_VERSION, "mode": "deconstruct-only",
                          "backend": getattr(self.backend, "name", "?")})
        if self._deconstruct(ctx, res, text):
            res.record["target"] = text
        if res.failure:
            res.status = "skill_failure"
        return res

    # ------------------------------------------------------------------ whole-text reading (docs/programmatic-lessons.md 0.1)
    def _read_whole(self, ctx, res, text):
        """Global pass, then one local pass per passage, then a code-side reconcile of each term's sense. Short text: no-op.
        Failures are logged (FAIL_WHOLE_READ) and the single-pass procedure carries on without the state."""
        rec = res.record
        ps = twopass.passages(text)
        if len(ps) < 2:
            res.trace.append({"step": "twopass", "source": "code", "skipped": "short text or one passage"})
            return
        o, errs = self.call("global", ctx, res)
        if not o:
            return self.fail(res, "FAIL_WHOLE_READ", "global pass: " + "; ".join(errs), text)
        state = {"thesis": o["thesis"], "claims": o["claims"], "terms": o["terms"]}
        locals_ = {}
        for p in ps:
            lo, errs = self.call("local", {**ctx, "state": state, "passage": p}, res)
            if not lo:
                return self.fail(res, "FAIL_WHOLE_READ", f"local pass {p['id']}: " + "; ".join(errs), text)
            locals_[p["id"]] = lo["uses"]
        table, issues = twopass.term_table(state["terms"], locals_)
        ctx.update(state=state, term_table=table, term_issues=issues, two_pass=True)
        rec["reading_state"] = {**state, "passages": [{k: p[k] for k in ("id", "start", "end")} for p in ps]}
        rec["term_table"], rec["term_issues"] = table, issues
        res.trace.append({"step": "twopass.reconcile", "source": "code", "passages": len(ps), "terms": len(table), "issues": issues})

    # ------------------------------------------------------------------ steps 3-7
    def _deconstruct(self, ctx, res, text):
        rec = res.record
        rec["schema"] = "p7"
        ctx.setdefault("second", FALLBACK_SECOND)
        ctx.setdefault("residue", "")
        o, errs = self.call("read", ctx, res)
        if not o:
            self.fail(res, "FAIL_READ", "; ".join(errs), text)
            return False
        ctx["reading"] = rec["reading"] = o["reading"]
        if not self._entendre(ctx, res, text, rec, "", "FAIL_ENTENDRE"):
            return False
        o, errs = self.call("distinction", ctx, res)
        if not o:
            ctx["widen"] = True
            o, errs = self.call("distinction", ctx, res)
            ctx["widen"] = False
        if not o:
            self.fail(res, "FAIL_NO_BINARY", "; ".join(errs), text)
            return False    # no contrastruction without a deconstruction
        ctx["distinction"] = rec["distinction"] = {"pair": o["pair"], "label": o["label"], "context": o.get("context", "")}
        for sid, key in (("hierarchy", "privileged"), ("differance", "differance"), ("second", "second"), ("residue", "residue")):
            o, errs = self.call(sid, ctx, res)
            if not o:
                self.fail(res, f"FAIL_{sid.upper()}", "; ".join(errs), text)
                return False
            if sid == "hierarchy":
                ctx["privileged"] = rec["privileged"] = {"side": o["side"], "evidence": o["evidence"]}
            elif sid == "differance":
                ctx["differance"] = rec["differance"] = {k: o[k] for k in STEPS["differance"].keys}
            elif sid == "second":
                # p7: the deferral undermines the hierarchy, always; the first reading loses its sole claim as a consequence (docs/differance-p7.md)
                ctx["second"] = rec["second_reading"] = {**{k: o[k] for k in ("text", "self_reference", "derivation")}, "undermines": "hierarchy"}
            else:
                ctx["residue"] = rec["residue"] = o["residue"]
        return True

    def _deconstruct_own(self, ctx, res, text):
        """Step 7a: the same deconstruction, run separately on your own position. Independent of the opposing one: it
        sees its own text only, and its prompts say so."""
        own = res.record["own"]
        o, errs = self.call("own_read", ctx, res)
        if not o:
            self.fail(res, "FAIL_OWN_READ", "; ".join(errs), text)
            return False
        ctx["own_reading"] = own["reading"] = o["reading"]
        if not self._entendre(ctx, res, text, own, "own_", "FAIL_OWN_ENTENDRE"):
            return False
        o, errs = self.call("own_distinction", ctx, res)
        if not o:
            ctx["widen"] = True
            o, errs = self.call("own_distinction", ctx, res)
            ctx["widen"] = False
        if not o:
            self.fail(res, "FAIL_OWN_NO_BINARY", "; ".join(errs), text)
            return False
        ctx["own_distinction"] = own["distinction"] = {"pair": o["pair"], "label": o["label"], "context": o.get("context", "")}
        for sid, key, rk in (("own_hierarchy", "own_privileged", "privileged"), ("own_differance", "own_differance", "differance"),
                             ("own_second", "own_second", "second_reading")):
            o, errs = self.call(sid, ctx, res)
            if not o:
                self.fail(res, "FAIL_" + sid.upper(), "; ".join(errs), text)
                return False
            keys = STEPS[sid].keys
            ctx[key] = own[rk] = {k: o[k] for k in keys}
            if sid == "own_second":
                own[rk]["undermines"] = "hierarchy"
        return True

    def _entendre(self, ctx, res, text, rec, pre, code):
        """Step 2a (p7): the double entendre. There always is one; a run without it fails. The model fixes the original sense (sense_a),
        Otherwise (when present, called on every record) returns candidate senses of those words, and the model builds sense_b on them
        or on its own. The record keeps where sense_b came from. Otherwise is optional: without it sense_b_source is MODEL."""
        o, errs = self.call(pre + "entendre_words", ctx, res)
        if not o:
            self.fail(res, code, "; ".join(errs), text)
            return False
        ctx[pre + "entendre_a"] = {"words": o["words"], "sense_a": o["sense_a"]}
        cands = []
        if self.ow:
            cands = self._candidates(o["words"])
            res.otherwise = "used"
            res.trace.append({"step": "otherwise.entendre", "words": o["words"], "candidates": cands})
        ctx[pre + "ow_candidates"] = cands
        b, errs = self.call(pre + "entendre", ctx, res)
        if not b:
            self.fail(res, code, "; ".join(errs), text)
            return False
        bridge = str(b.get("bridge", "")).strip()
        ctx[pre + "sense_b"] = b["sense_b"]
        rec["entendre"] = {"words": o["words"], "sense_a": o["sense_a"], "sense_b": b["sense_b"],
                           "sense_b_source": "OTHERWISE" if bridge else "MODEL", "bridge": bridge}
        return True

    def _candidates(self, words):
        """Clusters of associates for the content words of the entendre words, as [{'word', 'members'}]. Empty when Otherwise has none."""
        out = []
        for w in re.findall(r"[A-Za-z][A-Za-z'-]*", words):
            for cl in self.ow.senses(w)[:4]:
                out.append({"word": w, "members": cl["members"][:8]})
        return out[:6]

    def _joint(self, ctx, res, text):
        """Step 7b: the two deconstructions read against and with each other. Common ground is a required output."""
        o, errs = self.call("joint", ctx, res)
        if not o:
            self.fail(res, "FAIL_NO_COMMON_GROUND", "; ".join(errs), text)
            return False
        ctx["joint"] = res.record["joint"] = {"a_side": ctx["privileged"]["side"], "b_side": ctx["own_privileged"]["side"],
                                              **{k: o[k] for k in STEPS["joint"].keys}}
        return True

    # ------------------------------------------------------------------ steps 9-12
    def _frames(self, ctx, res):
        if not self.use_frames:
            return
        ctx["taxonomy"] = self.ow.taxonomy()
        if not ctx["taxonomy"]:
            return
        m, _ = self.call("mech", ctx, res)
        if m:
            ctx["frames"] = self.ow.frames(m["bridges"], m["anchor"])
            res.trace.append({"step": "otherwise.frames", "bridges": m["bridges"], "frames": ctx["frames"]})

    def _contrastruct(self, ctx, res, text):
        rec = res.record
        o, errs = self.call("open", ctx, res)
        if not o:
            ctx["widen"] = True
            self._frames(ctx, res)
            o, errs = self.call("open", ctx, res)
            ctx["widen"] = False
        if not o:
            return self.fail(res, "FAIL_NO_OPEN_POINTS", "; ".join(errs), text)    # skip 10-12
        ctx["open_points"] = rec["open_points"] = o["open_points"]

        ctx["failed_assignments"] = []
        best = last_tests = None
        for attempt in range(self.max_assignments):
            if attempt:
                self._frames(ctx, res)
            a, errs = self.call("assign", ctx, res)
            if not a:
                break
            ctx["assignment"] = best = {"choices": a["choices"], "assignment": a["assignment"], "freed": a["freed"]}
            c1 = all(contains(ctx["resisted_text"], p["span"]) for p in ctx["open_points"]) and all(
                any(norm(x["span"]) == norm(p["span"]) for p in ctx["open_points"]) for x in a["choices"])
            cons, _ = self.call("consistency", ctx, res)
            fresh, _ = self.call("fresh", ctx, res)
            if not cons or not fresh:
                break
            tests = {"C1": c1, "C2": cons["C2"], "C3": cons["C3"], "C4": cons["C4"], "C5": fresh["C5"]}
            if ctx.get("state"):      # C4 over the whole text, not the resisted span only
                w, _ = self.call("whole", {**ctx, "digest": twopass.digest(text, [x["quote"] for x in ctx["state"]["claims"]])}, res)
                if not w:
                    break
                res.record["contradictions"] = w["contradictions"]
                if w["contradictions"]:
                    tests["C4"] = False
                    cons["why"] = (cons.get("why") or "") + " Whole text contradicts the reading: " + "; ".join(
                        f"\"{k['a']}\" vs \"{k['b']}\" ({k['why']})" for k in w["contradictions"])
            res.trace.append({"step": "consistency_result", "attempt": attempt, "tests": tests,
                              "c2_evidence": self._c2_evidence(ctx, a["choices"])})
            if all(tests.values()):
                rec["consistency"], rec["assignment"], rec["choices"] = tests, a["assignment"], a["choices"]
                rec["freed"] = self._freed(ctx, a)
                break
            ctx["failed_assignments"].append({"assignment": a["assignment"], "failed": [k for k, v in tests.items() if not v],
                                              "why": (cons.get("why") or "") + " " + (fresh.get("why") or "")})
            last_tests = tests
        if "consistency" not in rec:
            if best:    # SKILL step 11: give the best reading and say which test it fails
                rec["assignment"], rec["consistency"], rec["choices"] = best["assignment"], last_tests, best["choices"]
            return self.fail(res, "FAIL_NO_READING", json.dumps(ctx["failed_assignments"]), text)

        b, errs = self.call("branch", ctx, res)
        if not b:
            return self.fail(res, "FAIL_BRANCH", "; ".join(errs), text)
        rec["branch"], rec["core_value"] = b["branch"], b.get("core_value", "")
        if b.get("value_kind"):
            rec["value_kind"] = b["value_kind"]
        if b["branch"] == "core_value":
            ctx["rejected_remainder"] = rec["rejected_remainder"] = b["rejected_remainder"]
            self._bridge(ctx, res, text)

    # ------------------------------------------------------------------ step 14: bridge, with Otherwise vehicles when present
    def _bridge(self, ctx, res, text):
        rec = res.record
        ctx["vehicles"], ctx["reframe_instruction"], anchor = [], "", ""
        if self.ow:
            ctx["taxonomy"] = self.ow.taxonomy()
            m, _ = self.call("bridge_mech", ctx, res) if ctx["taxonomy"] else (None, [])
            if m:
                anchor = m["anchor"]
                ctx["vehicles"] = self.ow.vehicles(m["bridges"], anchor)
                if ctx["vehicles"]:
                    v0 = ctx["vehicles"][0]
                    ctx["reframe_instruction"] = self.ow.reframe_instruction(anchor, v0["domain"], v0["bridges"])
                    res.otherwise = "used"
                res.trace.append({"step": "otherwise.vehicles", "bridges": m["bridges"], "vehicles": ctx["vehicles"]})
        o, errs = self.call("bridge", ctx, res)
        if not o:
            return self.fail(res, "FAIL_BRIDGE", "; ".join(errs), text)
        veh = next((v for v in ctx["vehicles"] if v["domain"] == o["vehicle"]), None)
        ctx["bridge"] = {"keeps_words": o["keeps_words"], "context_added": o["context_added"], "supports": o["supports"],
                         "disclosure": o["disclosure"]}
        f, _ = self.call("bridge_fresh", ctx, res)
        if not f or not f["C5"]:
            ctx.pop("bridge")
            return self.fail(res, "FAIL_BRIDGE", "fresh reader rejected the added context: " + ((f or {}).get("why") or "no reply"), text)
        rec["bridge"] = {**{k: ctx["bridge"][k] for k in ("keeps_words", "context_added", "supports")}, "disclosed": True,
                         "disclosure": o["disclosure"],
                         "vehicle": ({"id": veh["domain"], "mechanisms": veh["bridges"], "novelty": veh["novelty"],
                                      "source": "otherwise", "mechanism_judged_by_model": True} if veh else None)}

    @staticmethod
    def _freed(ctx, a):
        """The link from the agreeable reading back to the deconstruction it depends on (checked by check_record.py)."""
        h, sr = ctx["privileged"], ctx["second"]
        return {"bias": f"{h['side']}: {h['evidence']}", "undermined": sr["undermines"], "why_open": a["freed"]}

    def _c2_evidence(self, ctx, choices):
        """Informational only: does a chosen sense share a word with a word-association cluster for its span?"""
        out = []
        for ch in choices:
            toks = set(re.findall(r"[a-z]+", norm(ch["sense"])))
            hit = False
            for w in ctx.get("sense_candidates") or []:
                if norm(w["word"]) in norm(ch["span"]):
                    hit = any(toks & {m.lower() for m in cl} for cl in w["senses"])
            out.append({"span": ch["span"], "supported_by_associations": hit})
        return out

    # ------------------------------------------------------------------ steps 13-15 and assembly
    def _finish(self, res, ctx, text, resisted_src):
        rec = res.record
        answer = ctx["draft"]
        ctx.setdefault("second", FALLBACK_SECOND)
        ctx.setdefault("residue", "")
        ctx.setdefault("resisted_text", "")
        if ctx.get("assignment") is None:
            ctx["assignment"] = {"assignment": "(no agreeable reading was reached)", "choices": []}
        ctx.setdefault("open_points", [])
        u, errs = self.call("uptake", ctx, res)
        if u:
            ctx["draft_change"] = rec["draft_change"] = u["draft_change"]
            if self.party:
                e, _ = self.call("engage", ctx, res)
                if e:
                    ctx["engagement"] = rec["engagement"] = e["engagement"]
            r, errs = self.call("revise", ctx, res)
            if r:
                answer = r["answer"]
            else:
                self.fail(res, "FAIL_NO_CHANGE", "; ".join(errs), text)
        else:
            self.fail(res, "FAIL_NO_UPTAKE", "; ".join(errs), text)
        res.answer = answer
        self._typed_rows(res, text)
        if res.failure:
            res.status = "skill_failure"
        res.checker_fails = self.checker.run(self._checker_view(rec), text, resisted_src)
        if res.checker_fails and res.status == "ok":
            res.status = "checks_failed"
        return res

    @staticmethod
    def _typed_rows(res, text):
        """Typed rows (contrastruct/record.py) for the trace and record. Built by code, so errors here are code or data bugs: logged, not fatal."""
        try:
            rows = typed.build(text, res.record)
            errs = typed.validate(rows, text)
        except (KeyError, TypeError, ValueError) as e:
            rows, errs = [], [f"could not build rows: {e}"]
        res.record["rows"] = [r.dumps() for r in rows]
        res.trace.append({"step": "record.validate", "rows": len(rows), "errors": errs})

    @staticmethod
    def _checker_view(rec):
        """The record as check_record.py expects it (drop pipeline-only keys it would ignore anyway)."""
        return dict(rec)
