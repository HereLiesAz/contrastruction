import json
import os
import tempfile
import unittest

from contrastruct.backends import BackendError, ReplayBackend
from contrastruct.otherwise import Otherwise
from contrastruct.pipeline import Pipeline, pre_gate

from .helpers import BRIDGE, CORE_BRANCH, DRAFT, HAPPY, REVISED, T1, make_otherwise_tree, script


def run(s, text=T1, **kw):
    be = ReplayBackend(s)
    kw.setdefault("failure_log", os.path.join(tempfile.mkdtemp(), "fail.jsonl"))
    p = Pipeline(be, **kw)
    return p.run(text), be, kw["failure_log"]


class Happy(unittest.TestCase):
    def test_full_pass_is_clean_and_changes_the_answer(self):
        res, be, _ = run(script())
        self.assertEqual(res.status, "ok", res.checker_fails)
        self.assertEqual(res.checker_fails, [])
        self.assertEqual(res.answer, REVISED)
        self.assertNotEqual(res.answer, DRAFT)
        self.assertTrue(all(res.record["consistency"].values()))
        self.assertEqual(res.record["branch"], "dissolved")
        self.assertIsNone(res.record.get("failure"))

    def test_one_model_call_per_judgment_step(self):
        _, be, _ = run(script())
        steps = [c["step"] for c in be.calls]
        self.assertEqual(steps, ["gate", "draft", "frame", "read", "entendre_words", "entendre", "distinction", "hierarchy", "differance", "second", "residue",
                                 "own_read", "own_entendre_words", "own_entendre", "own_distinction", "own_hierarchy", "own_differance", "own_second", "joint", "open", "assign", "consistency", "fresh", "branch", "uptake", "revise"])

    def test_engagement_only_with_party(self):
        _, be, _ = run(script())
        self.assertNotIn("engage", [c["step"] for c in be.calls])
        res, be, _ = run(script(), party="the CEO who wrote the slogan")
        self.assertIn("engage", [c["step"] for c in be.calls])
        self.assertIn("engagement", res.record)

    def test_prompts_are_fixed_and_carry_the_context(self):
        _, be, _ = run(script())
        second = next(c for c in be.calls if c["step"] == "second")["user"]
        self.assertIn("Our people are our greatest asset.", second)
        self.assertIn("three to five sentences", second)


class Gate(unittest.TestCase):
    def test_pre_gate_code_and_arithmetic(self):
        self.assertEqual(pre_gate("def f(x):\n    return x"), "code")
        self.assertEqual(pre_gate("what is 2 + 2 ?"), "arithmetic")
        self.assertEqual(pre_gate("2+2="), "arithmetic")
        self.assertIsNone(pre_gate(T1))

    def test_pre_gate_skips_without_a_gate_call(self):
        res, be, _ = run(script(), text="def f(x):\n    return x + 1")
        self.assertEqual(res.status, "skipped")
        self.assertEqual([c["step"] for c in be.calls], ["draft"])
        self.assertEqual(res.answer, DRAFT)

    def test_model_gate_skip(self):
        res, be, _ = run(script(gate={"gate": "skip", "why": "lookup"}), text="What is the capital of Australia?")
        self.assertEqual(res.status, "skipped")
        self.assertEqual([c["step"] for c in be.calls], ["gate", "draft"])
        self.assertEqual(res.record, {"gate": "skip"})
        self.assertEqual(res.exit_code, 0)

    def test_unusable_gate_runs_the_pass(self):
        res, _, _ = run(script(gate={"gate": "maybe"}))
        self.assertEqual(res.record["gate"], "pass")


class Validation(unittest.TestCase):
    def test_rejected_reply_is_retried_with_the_reason(self):
        bad = dict(HAPPY["frame"], target="Our people are our best asset.")   # not a quote
        res, be, _ = run(script(frame=[bad, HAPPY["frame"]]))
        self.assertEqual(res.status, "ok")
        frames = [t for t in res.trace if t.get("step") == "frame"]
        self.assertEqual([len(t["errors"]) > 0 for t in frames], [True, False])
        self.assertIn("rejected", [c for c in be.calls if c["step"] == "frame"][1]["user"])

    def test_invalid_json_is_retried(self):
        res, _, _ = run(script(read=["not json at all", HAPPY["read"]]))
        self.assertEqual(res.status, "ok")

    def test_json_inside_prose_and_fences_is_accepted(self):
        res, _, _ = run(script(read="Here you go:\n```json\n" + json.dumps(HAPPY["read"]) + "\n```"))
        self.assertEqual(res.status, "ok")

    def test_second_reading_must_quote_the_target(self):
        bad = dict(HAPPY["second"], derivation="It feels corporate.", text="It sounds like property talk.")
        res, _, _ = run(script(second=[bad, HAPPY["second"]]))
        errs = [t["errors"] for t in res.trace if t.get("step") == "second"][0]
        self.assertTrue(any("quotes nothing" in e for e in errs))

    def test_quote_glued_to_punctuation_still_counts_as_quoting_the_target(self):
        from contrastruct import steps
        c = {"reading": "x", "target_text": "coherence in contradiction expresses the force"}
        for glued in ("It is 'coherence in contradiction' again.", "Call it \u201ccoherence in contradiction\u201d, then.",
                      "(coherence in contradiction.)"):
            o = dict(HAPPY["second"], text="A different reading entirely.", derivation=glued)
            self.assertFalse(any("quotes nothing" in e for e in steps.second_validate(c, o)), glued)
        o = dict(HAPPY["second"], text="A different reading.", derivation="coherence without contradiction")
        self.assertTrue(any("quotes nothing" in e for e in steps.second_validate(c, o)))

    def test_opposite_opinion_restating_reading_is_rejected(self):
        bad = dict(HAPPY["second"], text=HAPPY["read"]["reading"])
        res, _, _ = run(script(second=[bad, HAPPY["second"]]))
        errs = [t["errors"] for t in res.trace if t.get("step") == "second"][0]
        self.assertTrue(any("restates" in e for e in errs))

    def test_stated_distinction_needs_both_terms_in_target(self):
        bad = dict(HAPPY["distinction"], label="STATED", context="", pair=["people", "property"])
        res, _, _ = run(script(distinction=[bad, HAPPY["distinction"]]))
        errs = [t["errors"] for t in res.trace if t.get("step") == "distinction"][0]
        self.assertTrue(any("STATED" in e for e in errs))

    def test_open_point_span_must_be_verbatim(self):
        bad = {"open_points": [{"span": "greatest assets", "senses": ["a", "b"]}]}
        res, _, _ = run(script(open=[bad, HAPPY["open"]]))
        errs = [t["errors"] for t in res.trace if t.get("step") == "open"][0]
        self.assertTrue(any("exact quote" in e for e in errs))

    def test_assignment_must_pick_from_the_list(self):
        bad = {"choices": [{"span": "asset", "sense": "a thing the company can sell", "default": "something valuable"}], "freed": "x", "assignment": "x"}
        res, _, _ = run(script(assign=[bad, HAPPY["assign"]]))
        errs = [t["errors"] for t in res.trace if t.get("step") == "assign"][0]
        self.assertTrue(any("adds a premise" in e for e in errs))
        self.assertEqual(res.status, "ok")

    def test_uptake_nothing_is_rejected(self):
        res, _, _ = run(script(uptake=[{"draft_change": "nothing"}, HAPPY["uptake"]]))
        self.assertEqual(res.status, "ok")
        errs = [t["errors"] for t in res.trace if t.get("step") == "uptake"][0]
        self.assertTrue(any("did not happen" in e for e in errs))

    def test_missing_key_is_a_rejection(self):
        res, _, _ = run(script(hierarchy=[{"side": "assets"}, HAPPY["hierarchy"]]))
        errs = [t["errors"] for t in res.trace if t.get("step") == "hierarchy"][0]
        self.assertIn("missing key 'evidence'", errs)


class Failures(unittest.TestCase):
    def assertLogged(self, res, path, code):
        self.assertEqual(res.status, "skill_failure")
        self.assertEqual(res.failure, code)
        self.assertEqual(res.exit_code, 2)
        self.assertTrue(res.answer.strip())               # no decline outcome: an answer is always produced
        with open(path) as f:
            lines = [json.loads(l) for l in f]
        self.assertIn(code, [l["code"] for l in lines])

    def test_no_binary_is_logged_and_contrastruction_does_not_run(self):
        none = {"pair": ["x", "x"], "label": "NONE", "context": ""}
        res, be, path = run(script(distinction=none))
        self.assertLogged(res, path, "FAIL_NO_BINARY")
        steps = [c["step"] for c in be.calls]
        self.assertEqual(steps.count("distinction"), 6)    # 3 attempts, then widened, 3 more
        self.assertNotIn("hierarchy", steps)
        for s in ("open", "assign", "consistency", "branch", "bridge"):      # contrastruction needs a completed deconstruction
            self.assertNotIn(s, steps)
        for k in ("assignment", "choices", "branch", "freed"):
            self.assertNotIn(k, res.record)
        self.assertEqual([f for f in res.checker_fails if "contrastruction" in f], [])

    def test_no_open_points_is_logged(self):
        res, be, path = run(script(open={"open_points": []}))
        self.assertLogged(res, path, "FAIL_NO_OPEN_POINTS")
        self.assertNotIn("assign", [c["step"] for c in be.calls])

    def test_no_reading_is_logged_after_the_attempt_budget(self):
        res, be, path = run(script(consistency={"C2": True, "C3": False, "C4": True, "why": "adds a premise"}))
        self.assertLogged(res, path, "FAIL_NO_READING")
        self.assertEqual([c["step"] for c in be.calls].count("assign"), 3)
        self.assertEqual(res.record["consistency"]["C3"], False)      # says which test the best reading fails
        self.assertIn("assignment", res.record)
        self.assertNotIn("branch", [c["step"] for c in be.calls])

    def test_failed_assignments_are_shown_to_the_next_attempt(self):
        res, be, _ = run(script(consistency=[{"C2": True, "C3": False, "C4": True, "why": "adds a premise"}, HAPPY["consistency"]]))
        self.assertEqual(res.status, "ok")
        second = [c for c in be.calls if c["step"] == "assign"][1]["user"]
        self.assertIn("EARLIER ASSIGNMENTS THAT FAILED", second)
        self.assertIn("C3", second)

    def test_fresh_reader_failure_counts(self):
        res, _, path = run(script(fresh={"C5": False, "why": "no one would read it so"}))
        self.assertLogged(res, path, "FAIL_NO_READING")

    def test_unchanged_answer_is_logged(self):
        res, _, path = run(script(revise={"answer": DRAFT}))
        self.assertLogged(res, path, "FAIL_NO_CHANGE")
        self.assertEqual(res.answer, DRAFT)

    def test_nothing_changed_is_logged(self):
        res, _, path = run(script(uptake={"draft_change": "nothing"}))
        self.assertLogged(res, path, "FAIL_NO_UPTAKE")

    def test_backend_error_propagates(self):
        with self.assertRaises(BackendError):
            run({"gate": HAPPY["gate"]})   # no 'draft' reply


class OtherwiseWiring(unittest.TestCase):
    def test_sense_candidates_reach_the_open_step(self):
        ow = Otherwise(make_otherwise_tree())
        res, be, _ = run(script(frame=dict(HAPPY["frame"], target="The bank is our greatest asset.", resisted_text="The bank is our greatest asset.")),
                         otherwise=ow, text="The bank is our greatest asset. Is that fine?")
        self.assertEqual(res.otherwise, "used")
        user = next(c for c in be.calls if c["step"] == "open")["user"]
        self.assertIn("WORD-ASSOCIATION EVIDENCE", user)
        self.assertIn("bank:", user)

    def test_frames_only_when_widening_and_enabled(self):
        ow = Otherwise(make_otherwise_tree())
        calls = []
        ow.frames = lambda bridges, anchor, **k: calls.append((bridges, anchor)) or [{"domain": "coral_bleaching", "bridges": bridges}]
        res, be, _ = run(script(open=[{"open_points": []}] * 3 + [HAPPY["open"]]), otherwise=ow, use_frames=True)
        self.assertEqual(calls, [(["boundary"], "asset")])
        second_open = [c for c in be.calls if c["step"] == "open"][-1]["user"]
        self.assertIn("coral_bleaching", second_open)
        res, be, _ = run(script(), otherwise=ow, use_frames=True)
        self.assertEqual(len(calls), 1)                      # happy path never widens, so no frames

    def test_without_otherwise_nothing_is_claimed(self):
        res, _, _ = run(script())
        self.assertEqual(res.otherwise, "absent")


VEHICLES = [{"domain": "coral_bleaching", "novelty": "1.7", "bridges": ["threshold", "feedback_loop"]},
            {"domain": "bonsai", "novelty": "1.5", "bridges": ["pruning"]}]


class Bridge(unittest.TestCase):
    def ow(self):
        ow = Otherwise(make_otherwise_tree())
        ow.taxonomy = lambda: {"threshold": "x", "feedback_loop": "y", "pruning": "z"}
        ow.vehicles = lambda bridges, anchor, **k: VEHICLES
        ow.reframe_instruction = lambda *a, **k: "Convey the thesis through the vehicle, pivot, close."
        return ow

    def core(self, **kw):
        d = dict(branch=CORE_BRANCH, bridge_mech={"bridges": ["threshold"], "anchor": "asset"}, bridge=BRIDGE,
                 bridge_fresh={"C5": True, "why": "ok"})
        d.update(kw)
        return script(**d)

    def test_bridge_uses_otherwise_vehicles_and_passes_the_checker(self):
        res, be, _ = run(self.core(), otherwise=self.ow())
        self.assertEqual(res.status, "ok", res.checker_fails)
        b = res.record["bridge"]
        self.assertTrue(b["disclosed"])
        self.assertEqual(b["vehicle"]["id"], "coral_bleaching")
        self.assertEqual(b["vehicle"]["source"], "otherwise")
        self.assertEqual(res.otherwise, "used")
        user = next(c for c in be.calls if c["step"] == "bridge")["user"]
        self.assertIn("coral_bleaching", user)
        self.assertIn("ENGINE INSTRUCTION", user)
        self.assertIn("a shared word is not a mechanism", user)
        rev = next(c for c in be.calls if c["step"] == "revise")["user"]
        self.assertIn("INCLUDE THIS BRIDGE", rev)

    def test_vehicle_outside_the_candidates_or_without_mechanism_is_rejected(self):
        bad = [dict(BRIDGE, vehicle="made_up"), dict(BRIDGE, mechanism_holds=False), BRIDGE]
        res, be, _ = run(self.core(bridge=bad), otherwise=self.ow())
        errs = [t["errors"] for t in res.trace if t.get("step") == "bridge"]
        self.assertIn("candidate ids", errs[0][0])
        self.assertIn("mechanism truly holds", errs[1][0])
        self.assertEqual(errs[2], [])

    def test_keeps_words_must_be_their_words(self):
        res, _, _ = run(self.core(bridge=[dict(BRIDGE, keeps_words="People are an asset")] * 2 + [BRIDGE]), otherwise=self.ow())
        self.assertEqual(res.record["bridge"]["keeps_words"], BRIDGE["keeps_words"])

    def test_without_otherwise_bridge_has_no_vehicle_and_is_still_written(self):
        res, be, _ = run(script(branch=CORE_BRANCH, bridge=dict(BRIDGE, vehicle="none"), bridge_fresh={"C5": True, "why": ""}))
        self.assertEqual(res.status, "ok", res.checker_fails)
        self.assertIsNone(res.record["bridge"]["vehicle"])
        self.assertNotIn("bridge_mech", [c["step"] for c in be.calls])
        self.assertEqual(res.otherwise, "absent")

    def test_no_vehicle_survives_judgment_is_allowed(self):
        res, _, _ = run(self.core(bridge=dict(BRIDGE, vehicle="none", mechanism_holds=False)), otherwise=self.ow())
        self.assertEqual(res.status, "ok", res.checker_fails)
        self.assertIsNone(res.record["bridge"]["vehicle"])

    def test_fresh_reader_rejection_is_a_logged_skill_failure(self):
        res, _, log = run(self.core(bridge_fresh={"C5": False, "why": "adds a premise"}), otherwise=self.ow())
        self.assertEqual(res.failure, "FAIL_BRIDGE")
        self.assertEqual(res.status, "skill_failure")
        self.assertIn("FAIL_BRIDGE", open(log).read())

    def test_dissolved_branch_makes_no_bridge(self):
        res, be, _ = run(script(), otherwise=self.ow())
        self.assertNotIn("bridge", [c["step"] for c in be.calls])
        self.assertNotIn("bridge", res.record)


if __name__ == "__main__":
    unittest.main()


class DeconstructOnly(unittest.TestCase):
    """Stage 1 mode: steps 3-7 on the text as given, nothing else."""

    def _run(self, s, text="Our people are our greatest asset."):
        be = ReplayBackend(s)
        p = Pipeline(be, failure_log=os.path.join(tempfile.mkdtemp(), "fail.jsonl"))
        return p.deconstruct(text), be

    def test_only_deconstruction_steps_are_called(self):
        res, be = self._run(script())
        self.assertEqual([c["step"] for c in be.calls], ["read", "entendre_words", "entendre", "distinction", "hierarchy", "differance", "second", "residue"])
        self.assertEqual(res.status, "ok")
        for k in ("reading", "distinction", "privileged", "differance", "second_reading", "residue"):
            self.assertIn(k, res.record)
        self.assertNotIn("own", res.record)
        self.assertNotIn("assignment", res.record)

    def test_failure_is_logged_not_answered(self):
        bad = dict(HAPPY["differance"], betrayal="not in the text")
        res, _ = self._run(script(differance=[bad, bad, bad]))
        self.assertEqual(res.status, "skill_failure")
        self.assertEqual(res.failure, "FAIL_DIFFERANCE")
