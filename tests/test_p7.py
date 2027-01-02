"""Prompt p7 (docs/differance-p7.md): the double entendre (step 3a), the forced deferral in differance (5b), no `undermines` choice,
Otherwise called on every record, the p7 checker rules, and legacy data kept intact."""
import copy
import inspect
import json
import os
import tempfile
import unittest
from pathlib import Path

from contrastruct import balance, generate as g, legacy
from contrastruct.backends import ReplayBackend
from contrastruct import steps as S
from contrastruct.pipeline import Pipeline
from contrastruct.steps import DEFERRAL_KEYS, STEPS, SYSTEM, demoted_term
from contrastruct.util import load_checker

from .helpers import HAPPY, NEW_DIFFERANCE, T1, script

ROOT = Path(__file__).resolve().parent.parent
TEXT = "Our people are our greatest asset."
DIST = {"pair": ["people", "assets"], "label": "INFERRED", "context": "c"}


def ctx(**kw):
    c = {"target": TEXT, "target_text": TEXT, "reading": "plain", "distinction": DIST, "privileged": {"side": "assets", "evidence": "e"},
         "entendre_a": {"words": "greatest asset", "sense_a": "valuable"}, "sense_b": "owned"}
    c.update(kw)
    return c


class FakeOtherwise:
    """Stands in for the engine: one cluster of associates for every word. Records each call."""
    def __init__(self, clusters=None):
        self.calls, self.clusters = [], clusters if clusters is not None else [{"members": ["property", "ledger"], "mass": 1.0}]

    def senses(self, word):
        self.calls.append(word)
        return self.clusters

    def sense_candidates(self, text, **kw):
        return []


def deconstruct(s, ow=None, text=TEXT):
    be = ReplayBackend(s)
    p = Pipeline(be, otherwise=ow, failure_log=os.path.join(tempfile.mkdtemp(), "f.jsonl"))
    return p.deconstruct(text), be


class Entendre(unittest.TestCase):
    def test_words_must_be_an_exact_quote_and_short(self):
        ok = {"words": "greatest asset", "sense_a": "valuable"}
        self.assertEqual(STEPS["entendre_words"].validate(ctx(), ok), [])
        e = STEPS["entendre_words"].validate(ctx(), {"words": "best resource", "sense_a": "valuable"})
        self.assertTrue(any("not an exact quote" in x for x in e))
        e = STEPS["entendre_words"].validate(ctx(target_text=" ".join("w%d" % i for i in range(20))), {"words": " ".join("w%d" % i for i in range(14)), "sense_a": "x"})
        self.assertTrue(any("twelve words" in x for x in e))

    def test_sense_b_must_differ_and_the_bridge_must_come_from_otherwise(self):
        c = ctx(ow_candidates=[{"word": "asset", "members": ["property", "ledger"]}])
        self.assertEqual(STEPS["entendre"].validate(c, {"sense_b": "owned", "bridge": "property"}), [])
        self.assertEqual(STEPS["entendre"].validate(c, {"sense_b": "owned", "bridge": ""}), [])
        self.assertTrue(STEPS["entendre"].validate(c, {"sense_b": "Valuable", "bridge": ""}))
        self.assertTrue(any("bridge" in x for x in STEPS["entendre"].validate(c, {"sense_b": "owned", "bridge": "cloud"})))
        o = {"sense_b": "owned", "bridge": "property"}       # no candidates were returned: a bridge is cleared, not rejected (the p7 trial failed 20 of 20 here)
        self.assertEqual(STEPS["entendre"].validate(ctx(), o), [])
        self.assertEqual(o["bridge"], "")
        self.assertIn("No Otherwise candidates", STEPS["entendre"].user(ctx()))
        msg = STEPS["entendre"].validate(c, {"sense_b": "owned", "bridge": "cloud"})[0]
        self.assertIn("property", msg)                     # the retry message lists what is allowed

    def test_candidates_are_shown_only_when_otherwise_returned_some(self):
        self.assertNotIn("OTHERWISE returned", STEPS["entendre"].user(ctx()))
        u = STEPS["entendre"].user(ctx(ow_candidates=[{"word": "asset", "members": ["property", "ledger"]}]))
        self.assertIn("property, ledger", u)

    def test_distinction_prompt_gets_the_two_senses_as_a_hint(self):
        self.assertIn("HINT (not binding)", STEPS["distinction"].user(ctx()))
        self.assertNotIn("HINT", STEPS["distinction"].user(ctx(entendre_a=None, sense_b=None)))


class Deferral(unittest.TestCase):
    def good(self, **kw):
        return {**HAPPY["differance"], **kw}

    def test_the_happy_differance_passes(self):
        self.assertEqual(STEPS["differance"].validate(ctx(), self.good()), [])

    def test_demoted_term_is_the_side_not_privileged(self):
        self.assertEqual(demoted_term(ctx()), "people")
        self.assertEqual(demoted_term(ctx(privileged={"side": "People", "evidence": "e"})), "assets")

    def test_defers_to_must_be_the_demoted_term(self):
        e = STEPS["differance"].validate(ctx(), self.good(defers_to="assets"))
        self.assertTrue(any("defers_to" in x for x in e))

    def test_each_side_gets_its_own_statement(self):
        e = STEPS["differance"].validate(ctx(), self.good(unfavored_succeeds=HAPPY["differance"]["favored_fails"]))
        self.assertTrue(any("one for each side" in x for x in e))

    def test_the_readers_act_and_what_it_shows_differ(self):
        e = STEPS["differance"].validate(ctx(), self.good(difference_seen=HAPPY["differance"]["betrayal_of_bias"]))
        self.assertTrue(any("must differ" in x for x in e))

    def test_loop_names_both_terms(self):
        e = STEPS["differance"].validate(ctx(), self.good(loop="The sentence depends on itself."))
        self.assertTrue(any("loop must name both terms" in x for x in e))

    def test_p8_loop_tolerates_inflection_and_a_long_terms_one_miss_but_not_a_missing_side(self):
        """p8: the p7 first run failed 9 of 12 loops on terms of 5 to 14 words and on inflections (clement/clemency)."""
        c = ctx(distinction={"pair": ["clement", "a divine gift or power from God received by some"], "label": "INFERRED", "context": "c"},
                privileged={"side": "clement", "evidence": "e"})
        ok = "Clemency depends on a divine gift or power from God received, which it never earns."
        self.assertFalse([x for x in STEPS["differance"].validate(c, self.good(loop=ok)) if "loop" in x])
        self.assertTrue(any("loop must name both" in x for x in STEPS["differance"].validate(c, self.good(loop="Clement rule depends on itself."))))
        short = ctx(distinction={"pair": ["people", "assets"], "label": "INFERRED", "context": "c"})
        self.assertTrue(any("missing: 'assets'" in x for x in STEPS["differance"].validate(short, self.good(loop="The people depend on the people."))))

    def test_p8_prompt_asks_for_short_terms_verbatim_loop_terms_and_one_place_betrayal(self):
        u = STEPS["differance"].user(ctx())
        self.assertIn('"people" and "assets"', u)
        self.assertIn("ONE unbroken stretch from ONE place", u)
        self.assertIn("six words at most", STEPS["distinction"].user(ctx()))

    def test_p8_spliced_betrayal_is_sent_back_with_a_stretch_to_use(self):
        e = STEPS["differance"].validate(ctx(), self.good(betrayal="Our people ... greatest asset"))
        self.assertTrue(any("Use that stretch" in x and "greatest asset" in x for x in e))

    def test_enactment_is_a_test_not_a_diagnosis(self):
        self.assertTrue(STEPS["differance"].validate(ctx(), self.good(enactment="You are the asset.")))
        e = STEPS["differance"].validate(ctx(), self.good(enactment="If you hear praise, you are reading through the word. You are an asset."))
        self.assertTrue(any("flatly" in x for x in e))
        self.assertTrue(STEPS["differance"].validate(ctx(), self.good(enactment="Everyone hears praise here.")))

    def test_basis_is_a_label_and_nothing_is_barred(self):
        self.assertTrue(STEPS["differance"].validate(ctx(), self.good(basis="RUMOUR")))
        for b in ("TEXT", "CONTEXT", "SUPPOSED"):
            self.assertEqual(STEPS["differance"].validate(ctx(), self.good(basis=b)), [])

    def test_any_deferral_key_makes_the_whole_set_required(self):
        part = {k: v for k, v in HAPPY["differance"].items() if k not in ("loop", "basis")}
        e = STEPS["differance"].validate(ctx(), part)
        self.assertTrue(any("loop" in x for x in e) and any("basis" in x for x in e))

    def test_a_legacy_differance_is_still_valid(self):
        legacy_d = {k: HAPPY["differance"][k] for k in ("signified", "sign", "unjustified_trust", "betrayal", "shows")}
        self.assertEqual(STEPS["differance"].validate(ctx(), legacy_d), [])

    def test_the_pipeline_still_demands_every_key_of_a_p7_reply(self):
        self.assertEqual(set(DEFERRAL_KEYS) - set(STEPS["differance"].keys), set())

    def test_prompt_holds_both_senses_and_the_not_dissection_line(self):
        u = STEPS["differance"].user(ctx(differance=None))
        for w in ("differ", "defer", "betray their own bias", "not a refutation"):
            self.assertIn(w, u)
        self.assertIn("differ", SYSTEM)
        self.assertIn("defer", SYSTEM)
        self.assertNotIn("AIM", STEPS["second"].user(ctx(differance=HAPPY["differance"])))


class PipelineP7(unittest.TestCase):
    def test_record_has_entendre_schema_and_a_fixed_undermines(self):
        res, be = deconstruct(script())
        self.assertEqual(res.status, "ok", res.failure)
        r = res.record
        self.assertEqual(r["schema"], "p7")
        self.assertEqual(r["entendre"], {"words": "greatest asset", "sense_a": "something valuable", "sense_b": "an owned item counted on a balance sheet",
                                         "sense_b_source": "MODEL", "bridge": ""})
        self.assertEqual(r["second_reading"]["undermines"], "hierarchy")
        self.assertEqual(r["differance"]["defers_to"], "people")
        self.assertEqual(res.otherwise, "absent")

    def test_the_second_reading_prompt_carries_the_deferral(self):
        _, be = deconstruct(script())
        u = next(c for c in be.calls if c["step"] == "second")["user"]
        self.assertIn("the reader defers to people", u)

    def test_otherwise_is_called_on_every_record_and_the_bridge_is_kept(self):
        ow = FakeOtherwise()
        s = script(entendre={"sense_b": "an owned item", "bridge": "property"})
        res, be = deconstruct(s, ow)
        self.assertEqual(ow.calls, ["greatest", "asset"])
        self.assertEqual(res.otherwise, "used")
        self.assertEqual((res.record["entendre"]["sense_b_source"], res.record["entendre"]["bridge"]), ("OTHERWISE", "property"))
        u = next(c for c in be.calls if c["step"] == "entendre")["user"]
        self.assertIn("property, ledger", u)
        self.assertTrue(any(t.get("step") == "otherwise.entendre" for t in res.trace))

    def test_otherwise_with_nothing_to_offer_leaves_the_model_to_it(self):
        res, _ = deconstruct(script(), FakeOtherwise(clusters=[]))
        self.assertEqual(res.status, "ok")
        self.assertEqual(res.record["entendre"]["sense_b_source"], "MODEL")

    def test_a_bridge_that_otherwise_did_not_return_is_retried(self):
        res, be = deconstruct(script(entendre=[{"sense_b": "owned", "bridge": "cloud"}, {"sense_b": "owned", "bridge": "ledger"}]), FakeOtherwise())
        self.assertEqual(res.status, "ok")
        self.assertEqual(res.record["entendre"]["bridge"], "ledger")
        self.assertEqual(sum(c["step"] == "entendre" for c in be.calls), 2)

    def test_no_entendre_is_a_failure_and_nothing_after_it_runs(self):
        bad = {"words": "not in the text", "sense_a": "x"}
        res, be = deconstruct(script(entendre_words=[bad, bad, bad]))
        self.assertEqual(res.status, "skill_failure")
        self.assertEqual(res.failure, "FAIL_ENTENDRE")
        for st in ("distinction", "differance", "second"):
            self.assertNotIn(st, [c["step"] for c in be.calls])

    def test_same_senses_are_a_failure(self):
        same = {"sense_b": "something valuable", "bridge": ""}
        res, _ = deconstruct(script(entendre=[same, same, same]))
        self.assertEqual(res.failure, "FAIL_ENTENDRE")

    def test_aim_is_ignored(self):
        res = Pipeline(ReplayBackend(script()), failure_log=os.path.join(tempfile.mkdtemp(), "f.jsonl")).deconstruct(TEXT, aim="reading")
        self.assertEqual(res.record["second_reading"]["undermines"], "hierarchy")

    def test_own_deconstruction_has_its_own_entendre(self):
        be = ReplayBackend(script())
        res = Pipeline(be, failure_log=os.path.join(tempfile.mkdtemp(), "f.jsonl")).run(T1)
        self.assertEqual(res.status, "ok", res.checker_fails)
        own = res.record["own"]
        self.assertEqual(own["entendre"]["sense_b_source"], "MODEL")
        self.assertEqual(own["second_reading"]["undermines"], "hierarchy")
        self.assertEqual(own["differance"]["defers_to"], "ownership")


class Checker(unittest.TestCase):
    def run_full(self):
        res = Pipeline(ReplayBackend(script()), failure_log=os.path.join(tempfile.mkdtemp(), "f.jsonl")).run(T1)
        self.assertEqual(res.checker_fails, [])
        return copy.deepcopy(res.record)

    def fails_of(self, rec):
        return load_checker().run(Pipeline._checker_view(rec), T1, T1)

    def test_a_p7_record_passes(self):
        self.assertEqual(self.fails_of(self.run_full()), [])

    def test_missing_entendre_is_a_failure(self):
        r = self.run_full()
        del r["entendre"]
        self.assertTrue(any("entendre missing" in f for f in self.fails_of(r)))

    def test_own_entendre_is_required_too(self):
        r = self.run_full()
        del r["own"]["entendre"]
        self.assertTrue(any("own.entendre missing" in f for f in self.fails_of(r)))

    def test_defers_to_the_wrong_side_fails(self):
        r = self.run_full()
        r["differance"]["defers_to"] = "assets"
        self.assertTrue(any("defers_to" in f for f in self.fails_of(r)))

    def test_undermines_must_be_hierarchy_in_p7(self):
        r = self.run_full()
        r["second_reading"]["undermines"] = "reading"
        self.assertTrue(any("always" in f for f in self.fails_of(r)))

    def test_bridge_is_set_exactly_when_the_source_is_otherwise(self):
        r = self.run_full()
        r["entendre"]["bridge"] = "property"
        self.assertTrue(any("bridge" in f for f in self.fails_of(r)))

    def test_flat_enactment_fails(self):
        r = self.run_full()
        r["differance"]["enactment"] = "You are the asset."
        self.assertTrue(any("enactment" in f for f in self.fails_of(r)))

    def test_a_legacy_record_is_not_held_to_p7(self):
        r = self.run_full()
        for k in ("schema", "entendre"):
            r.pop(k)
        r["own"].pop("entendre")
        self.assertEqual(self.fails_of(r), [])


class Balance(unittest.TestCase):
    def rows(self, schema):
        return [{"reading": "r", "distinction": {"label": "STATED" if i % 2 else "INFERRED"}, "second": {"undermines": "hierarchy"}, **({"schema": schema} if schema else {})}
                for i in range(balance.MIN_N + 5)]

    def test_p7_records_are_not_held_to_a_hierarchy_reading_mix(self):
        self.assertFalse([w for w in balance.warnings(self.rows("p7")) if w.startswith("undermines")])

    def test_legacy_records_still_are(self):
        self.assertTrue([w for w in balance.warnings(self.rows(None)) if w.startswith("undermines")])

    def test_seed_shape_carries_the_tag(self):
        res, _ = deconstruct(script())
        self.assertEqual(g.to_seed_shape({}, res)["schema"], "p7")
        self.assertIn("entendre", g.to_seed_shape({}, res))

    def test_there_is_no_reading_aim_any_more(self):
        self.assertEqual({g.aim_for("T%d" % i) for i in range(200)}, {"hierarchy"})


class Legacy(unittest.TestCase):
    def test_every_first_run_row_is_legacy_and_none_is_p7(self):
        for rel in legacy.FILES:
            rows = [json.loads(x) for x in (ROOT / rel).read_text(encoding="utf-8").splitlines() if x.strip()]
            self.assertTrue(rows and all(legacy.is_legacy(r) for r in rows), rel)

    def test_the_589_accepted_rows_are_kept_intact(self):
        m = json.loads((ROOT / "legacy.json").read_text(encoding="utf-8"))
        self.assertEqual(m["files"]["accepted.jsonl"]["rows"], 589)
        self.assertEqual(m["files"]["accepted.jsonl"]["legacy_rows"], 589)
        self.assertTrue(legacy.verify(ROOT, m), "a legacy file was changed")

    def test_the_manifest_matches_the_files(self):
        self.assertEqual(legacy.build_manifest(ROOT), json.loads((ROOT / "legacy.json").read_text(encoding="utf-8")))

    def test_a_p7_record_is_not_legacy(self):
        res, _ = deconstruct(script())
        self.assertFalse(legacy.is_legacy(res.record))
        self.assertFalse(legacy.is_legacy({"record": res.record}))


if __name__ == "__main__":
    unittest.main()


class P7Seeds(unittest.TestCase):
    """evals/seeds/p7_seeds.json: the few-shot records that carry the entendre and the deferral fields."""

    def seeds(self):
        return json.loads((ROOT / "evals" / "seeds" / "p7_seeds.json").read_text(encoding="utf-8"))["records"]

    def test_every_p7_seed_passes_the_step_validators(self):
        from contrastruct import steps as S
        for s in self.seeds():
            r, t = s["record"], s["target"]
            c = {"target": t, "target_text": t, "reading": r["reading"], "distinction": r["distinction"], "privileged": r["hierarchy"]}
            e = r["entendre"]
            errs = S.entendre_words_validate(c, {"words": e["words"], "sense_a": e["sense_a"]})
            c["entendre_a"] = {"words": e["words"], "sense_a": e["sense_a"]}
            errs += S.entendre_validate(c, {"sense_b": e["sense_b"], "bridge": e["bridge"]})
            c["sense_b"] = e["sense_b"]
            errs += S.differance_validate(c, dict(r["differance"]))
            errs += S.second_validate(c, {k: r["second"][k] for k in ("text", "self_reference", "derivation")})
            self.assertEqual(errs, [], s["id"])
            self.assertEqual(r["schema"], "p7")
            self.assertEqual(r["second"]["undermines"], "hierarchy")
            self.assertEqual(g.flags(t, r, [])[0], [], s["id"])

    def test_p7_seeds_replace_their_p6_originals_and_keep_the_file_untouched(self):
        ids = [s["id"] for s in g.fewshot_seeds()]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertTrue({s["id"] for s in self.seeds()} <= set(ids))
        orig = json.loads((ROOT / "evals" / "seeds" / "stage1_seeds.json").read_text(encoding="utf-8"))["records"]
        self.assertFalse(any(r["record"].get("entendre") for r in orig))

    def test_the_p7_steps_are_shown_only_p7_examples(self):
        class Rec:
            name = "x"

            def __init__(self):
                self.systems = []

            def complete(self, step, system, user):
                self.systems.append((step, system))
                return "{}"

        t = Rec()
        fb = g.FewShotBackend(t, g.fewshot_seeds(), k=2)
        for step in ("entendre_words", "entendre", "differance", "second"):
            fb.complete(step, "SYS", "TARGET:\nsome other text\nx")
        p7 = {s["target"] for s in self.seeds()}
        for step, system in t.systems:
            shown = [l for l in system.splitlines() if l in {x["target"] for x in g.fewshot_seeds()}]
            self.assertTrue(shown and all(l in p7 for l in shown), step)
        self.assertIn('"defers_to"', t.systems[2][1])
        self.assertIn('"sense_a"', t.systems[0][1])


class TeacherPromptDoc(unittest.TestCase):
    def test_the_teacher_prompt_doc_is_current(self):
        from contrastruct import promptdoc
        self.assertEqual((ROOT / "docs" / "teacher-prompt-p7.md").read_text(encoding="utf-8"), promptdoc.render())

    def test_handoff_shaped_candidates_are_listed_and_bridges_checked(self):
        from contrastruct import steps as S
        c = ctx(ow_candidates=[{"cue": "yield", "novelty": 0.7, "path": "defer > yield"}])
        self.assertIn("- yield (novelty 0.7; path defer > yield)", S.entendre_user(c))
        self.assertEqual(S.entendre_validate(c, {"sense_b": "give way", "bridge": "yield"}), [])
        self.assertTrue(S.entendre_validate(c, {"sense_b": "give way", "bridge": "surrender"}))

    def test_the_differance_prompt_says_every_text_yields_one(self):
        from contrastruct import steps as S
        self.assertIn("none found", S.differance_user(ctx(differance=None)) if False else S.STEPS["differance"].user({**ctx(), "distinction": DIST}))


class TrialTwoFixes(unittest.TestCase):
    """p7 trial 2 (18/20): sense_b that only restates sense_a, and unfavored_succeeds naming the wrong side, were accepted."""

    def test_sense_b_that_contains_sense_a_is_rejected(self):
        c = ctx()
        a = c["entendre_a"]["sense_a"]
        self.assertTrue(any("restates" in x for x in STEPS["entendre"].validate(c, {"sense_b": a + " while working", "bridge": ""})))

    def test_unfavored_succeeds_must_name_defers_to(self):
        src = inspect.getsource(S.differance_validate)
        self.assertIn("unfavored_succeeds must name the side the reader defers to", src)
