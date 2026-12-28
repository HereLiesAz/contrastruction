"""Contrastruction depends on a completed deconstruction (Az, 2026-12-28): the agreeable reading is available only because the
deconstruction lifted the privilege that kept it out of reach. These tests pin the dependency in the checker, the step validators,
the pipeline, the gold records and the wording of the skill."""
import copy
import os
import re
import tempfile
import unittest
from pathlib import Path

from contrastruct.backends import ReplayBackend
from contrastruct.pipeline import Pipeline
from contrastruct.steps import STEPS, SYSTEM, assign_validate, differance_validate
from contrastruct.util import load_checker
from evals.real.loader import by_id, gold

from .helpers import T1, script

ROOT = Path(__file__).resolve().parents[1]
CHECK = load_checker()


def happy():
    res = Pipeline(ReplayBackend(script()), failure_log=os.path.join(tempfile.mkdtemp(), "f.jsonl")).run(T1)
    assert res.status == "ok", res.checker_fails
    return res.record


def fails(rec):
    return CHECK.run(rec, T1, "Our people are our greatest asset.")


def mutated(f):
    rec = copy.deepcopy(happy())
    f(rec)
    return fails(rec)


class Checker(unittest.TestCase):
    def test_complete_record_passes(self):
        self.assertEqual(fails(happy()), [])

    def test_agreeable_reading_without_freed_link_is_rejected(self):
        self.assertTrue(any("freed" in m for m in mutated(lambda r: r.pop("freed"))))

    def test_freed_must_name_the_privileged_side(self):
        f = mutated(lambda r: r["freed"].update(bias="the other side"))
        self.assertTrue(any("privileged side" in m for m in f))

    def test_freed_must_rest_on_the_second_reading(self):
        other = lambda r: r["freed"].update(undermined="hierarchy" if r["second_reading"]["undermines"] == "reading" else "reading")
        self.assertTrue(any("second_reading" in m for m in mutated(other)))

    def test_freed_needs_the_reason_the_reading_is_open_now(self):
        self.assertTrue(any("why_open" in m for m in mutated(lambda r: r["freed"].update(why_open=" "))))

    def test_a_choice_that_stays_on_the_default_is_rejected(self):
        f = mutated(lambda r: r["choices"][0].update(default=r["choices"][0]["sense"]))
        self.assertTrue(any("did not need the deconstruction" in m for m in f))

    def test_default_must_be_a_listed_sense(self):
        self.assertTrue(any("default" in m for m in mutated(lambda r: r["choices"][0].update(default="made up"))))

    def test_differance_needs_a_quoted_betrayal_from_the_source(self):
        self.assertTrue(any("differance.betrayal" in m for m in mutated(lambda r: r["differance"].update(betrayal=""))))
        self.assertTrue(any("not found in the opposing text" in m for m in mutated(lambda r: r["differance"].update(betrayal="words not in the text"))))
        for k in ("signified", "sign", "unjustified_trust", "shows"):
            self.assertTrue(any(f"differance.{k}" in m for m in mutated(lambda r: r["differance"].update({k: ""}))), k)
        self.assertTrue(any("must differ" in m for m in mutated(lambda r: r["differance"].update(sign=r["differance"]["signified"]))))
        self.assertTrue(any("differance" in m for m in mutated(lambda r: r.pop("differance"))))

    def test_failed_deconstruction_may_not_carry_a_contrastruction(self):
        for code in ("FAIL_NO_BINARY", "FAIL_DIFFERANCE", "FAIL_SECOND"):
            f = mutated(lambda r: r.update(failure=code))
            self.assertTrue(any("without a completed deconstruction" in m for m in f), code)

    def test_failed_deconstruction_with_no_contrastruction_is_only_a_logged_failure(self):
        rec = {"gate": "pass", "failure": "FAIL_DIFFERANCE", "target": "Our people are our greatest asset."}
        self.assertFalse(any("without a completed deconstruction" in m for m in fails(rec)))


class ThreeDeconstructions(unittest.TestCase):
    """Az (2026-12-28): contrastruction deconstructs the opposing text, separately deconstructs your own, then reads the two against and
    with each other in a third deconstruction. Common ground is the required output."""

    def test_record_carries_both_deconstructions_and_the_joint_reading(self):
        r = happy()
        self.assertEqual(r["own"]["source"], "draft")
        for k in ("reading", "distinction", "privileged", "differance", "second_reading"):
            self.assertTrue(r["own"][k], k)
        self.assertTrue(r["joint"]["common_ground"].strip())
        self.assertEqual(r["joint"]["a_side"], r["privileged"]["side"])
        self.assertEqual(r["joint"]["b_side"], r["own"]["privileged"]["side"])

    def test_own_block_and_joint_block_are_required(self):
        self.assertTrue(any("missing 'own'" in m for m in mutated(lambda r: r.pop("own"))))
        self.assertTrue(any("missing 'joint'" in m for m in mutated(lambda r: r.pop("joint"))))

    def test_common_ground_is_required(self):
        self.assertTrue(any("joint.common_ground" in m for m in mutated(lambda r: r["joint"].update(common_ground=" "))))

    def test_joint_must_quote_both_texts_and_read_against_and_with(self):
        self.assertTrue(any("from_opposing" in m for m in mutated(lambda r: r["joint"].update(from_opposing="words nobody wrote"))))
        self.assertTrue(any("from_own" in m for m in mutated(lambda r: r["joint"].update(from_own="words nobody wrote"))))
        self.assertTrue(any("must differ" in m for m in mutated(lambda r: r["joint"].update(**{"with": r["joint"]["against"]}))))

    def test_joint_sides_must_be_the_privileged_sides_of_the_two_deconstructions(self):
        self.assertTrue(any("a_side" in m for m in mutated(lambda r: r["joint"].update(a_side="other"))))
        self.assertTrue(any("b_side" in m for m in mutated(lambda r: r["joint"].update(b_side="other"))))

    def test_own_deconstruction_is_independent_of_the_opposing_one(self):
        self.assertTrue(any("repeats the opposing" in m for m in mutated(lambda r: r["own"].update(differance=dict(r["differance"])))))
        self.assertTrue(any("two texts" in m for m in mutated(lambda r: r["own"].update(text=r["resisted_text"] if "resisted_text" in r else "Our people are our greatest asset."))))

    def test_own_differance_betrayal_must_quote_the_own_text(self):
        self.assertTrue(any("own.differance.betrayal not found" in m for m in mutated(lambda r: r["own"]["differance"].update(betrayal="words nobody wrote"))))

    def test_own_failure_stops_before_the_joint_reading_and_still_answers(self):
        bad = {"signified": "x", "sign": "y", "unjustified_trust": "z", "betrayal": "not in my text", "shows": "w"}
        be = ReplayBackend(script(own_differance=bad))
        res = Pipeline(be, failure_log=os.path.join(tempfile.mkdtemp(), "f.jsonl")).run(T1)
        self.assertEqual(res.failure, "FAIL_OWN_DIFFERANCE")
        steps = [c["step"] for c in be.calls]
        for st in ("joint", "open", "assign", "branch"):
            self.assertNotIn(st, steps)
        self.assertTrue(res.answer.strip())
        self.assertNotIn("joint", res.record)

    def test_no_common_ground_is_a_logged_skill_failure_and_stops_contrastruction(self):
        be = ReplayBackend(script(joint={**script()["joint"], "common_ground": ""}))
        res = Pipeline(be, failure_log=os.path.join(tempfile.mkdtemp(), "f.jsonl")).run(T1)
        self.assertEqual((res.status, res.failure), ("skill_failure", "FAIL_NO_COMMON_GROUND"))
        for st in ("open", "assign", "branch"):
            self.assertNotIn(st, [c["step"] for c in be.calls])
        self.assertTrue(res.answer.strip())

    def test_the_failure_code_is_a_deconstruction_failure_to_the_checker(self):
        rec = {**copy.deepcopy(happy()), "status": "skill_failure", "failure": "FAIL_NO_COMMON_GROUND"}
        self.assertTrue(any("contrastruction" in m for m in fails(rec)))

    def test_own_prompts_point_at_the_own_text_and_say_to_keep_it_separate(self):
        be = ReplayBackend(script())
        Pipeline(be, failure_log=os.path.join(tempfile.mkdtemp(), "f.jsonl")).run(T1)
        u = next(c for c in be.calls if c["step"] == "own_hierarchy")["user"]
        self.assertIn("YOUR OWN POSITION", u)
        self.assertIn("Saying people are your greatest asset", u)
        j = next(c for c in be.calls if c["step"] == "joint")["user"]
        self.assertIn("AGAINST", j.upper())
        self.assertIn("common ground", j.lower())

    def test_own_text_from_the_input_is_used_when_the_frame_names_it(self):
        fr = {**script()["frame"], "own_text": T1}
        be = ReplayBackend(script(frame=fr, joint={**script()["joint"], "from_own": "our greatest asset"},
                                  own_second={**script()["own_second"], "derivation": "'Our people are our greatest asset' uses 'asset', a thing someone holds."}))
        res = Pipeline(be, failure_log=os.path.join(tempfile.mkdtemp(), "f.jsonl")).run(T1)
        self.assertEqual((res.record["own"]["source"], res.record["own"]["text"]), ("input", T1))


class Steps(unittest.TestCase):
    CTX = {"target_text": "Our people are our greatest asset.", "open_points": [{"span": "asset", "senses": ["something valuable", "an owned item"]}],
           "resisted_text": "Our people are our greatest asset."}

    def test_differance_betrayal_must_quote_the_target(self):
        ok = {"signified": "value", "sign": "asset", "unjustified_trust": "trusted", "betrayal": "greatest asset", "shows": "it leans on the word"}
        self.assertEqual(differance_validate(self.CTX, ok), [])
        self.assertTrue(differance_validate(self.CTX, {**ok, "betrayal": "not there"}))
        self.assertTrue(differance_validate(self.CTX, {**ok, "sign": "value"}))
        self.assertTrue(differance_validate(self.CTX, {k: v for k, v in ok.items() if k != "shows"}))

    def test_assignment_that_never_leaves_the_default_is_rejected(self):
        o = {"choices": [{"span": "asset", "sense": "something valuable", "default": "something valuable"}], "freed": "x", "assignment": "y"}
        self.assertTrue(any("moves off" in e for e in assign_validate(self.CTX, o)))
        o["choices"][0]["default"] = "an owned item"
        self.assertEqual(assign_validate(self.CTX, o), [])

    def test_assignment_needs_the_freed_sentence_and_a_default(self):
        o = {"choices": [{"span": "asset", "sense": "something valuable"}], "assignment": "y"}
        e = assign_validate(self.CTX, o)
        self.assertTrue(any("freed" in x for x in e) and any("default" in x for x in e))

    def test_differance_sits_between_hierarchy_and_second_reading(self):
        order = list(STEPS)
        self.assertEqual(STEPS["differance"].ref, "5b")
        self.assertEqual(order.index("differance"), order.index("hierarchy") + 1)
        self.assertEqual(order.index("second"), order.index("differance") + 1)


class Pipelines(unittest.TestCase):
    def test_assign_prompt_carries_the_deconstruction_it_rests_on(self):
        be = ReplayBackend(script())
        Pipeline(be, failure_log=os.path.join(tempfile.mkdtemp(), "f.jsonl")).run(T1)
        u = next(c for c in be.calls if c["step"] == "assign")["user"]
        for want in ("DECONSTRUCTION ALREADY DONE", "PRIVILEGED: assets", "DIFFERANCE:", "SECOND READING:", "not a rebuttal"):
            self.assertIn(want, u)
        s = next(c for c in be.calls if c["step"] == "second")["user"]
        self.assertIn("DIFFERANCE:", s)

    def test_failed_differance_stops_before_contrastruction_and_still_answers(self):
        bad = {"signified": "x", "sign": "y", "unjustified_trust": "z", "betrayal": "not in the text", "shows": "w"}
        be = ReplayBackend(script(differance=bad))
        res = Pipeline(be, failure_log=os.path.join(tempfile.mkdtemp(), "f.jsonl")).run(T1)
        self.assertEqual(res.failure, "FAIL_DIFFERANCE")
        steps = [c["step"] for c in be.calls]
        for s in ("second", "open", "assign", "branch"):
            self.assertNotIn(s, steps)
        self.assertTrue(res.answer.strip())
        self.assertNotIn("freed", res.record)


class GoldDependency(unittest.TestCase):
    def test_every_gold_has_a_differance_betrayal_quoted_from_its_excerpt_and_a_choice_that_leaves_the_default(self):
        norm = lambda s: re.sub(r"\s+", " ", s).strip().lower()
        for id, g in gold().items():
            t = norm(by_id(id)["excerpt"])
            d = g["differance"]
            self.assertIn(norm(d["betrayal"]), t, id)                                  # the quoted passage is in the excerpt
            self.assertNotEqual(norm(d["signified"]), norm(d["sign"]), id)
            for k in ("signified", "sign", "unjustified_trust", "shows"):
                self.assertTrue(d[k].strip(), (id, k))
            self.assertTrue(g["open"]["freed"].strip(), id)
            for c in g["open"]["choices"]:
                senses = next(p["senses"] for p in g["open"]["points"] if p["span"] == c["span"])
                self.assertIn(c["default"], senses, id)
                self.assertNotEqual(c["default"], c["sense"], id)

    def test_differance_excerpts_ground_the_step(self):
        for id in ("R07_ance_undecided", "R08_presence_as_effect"):
            self.assertIn("5b", by_id(id)["steps"])
            self.assertIn("Différance", by_id(id)["work"])


class Wording(unittest.TestCase):
    """Deconstruction is Derrida's, not dissection, reduction, destruction or debunking (Az, 2026-12-28)."""
    BANNED = re.compile(r"take[s]? (it |the text |a text )?apart|taking apart|break[s]? (it |the text )?(down|apart)|dissect|debunk|demolish|unmask", re.I)

    def test_system_prompt_says_what_deconstruction_is_not(self):
        for w in ("dissection", "reduction", "destruction", "debunking"):
            self.assertIn(w, SYSTEM)

    def test_skill_states_the_distinction_and_the_dependency(self):
        skill = (ROOT / "skills/contrastruct/SKILL.md").read_text(encoding="utf-8")
        for w in ("not dissection", "differance", "only after", "freed"):
            self.assertIn(w, skill.lower() if w != "freed" else skill)

    def test_no_prompt_or_skill_frames_deconstruction_as_taking_apart(self):
        texts = [SYSTEM] + [s.user({}) if False else "" for s in STEPS.values()]
        for f in ("skills/contrastruct/SKILL.md", "contrastruct/steps.py", "docs/method.md", "docs/skill-design.md", "README.md"):
            body = (ROOT / f).read_text(encoding="utf-8")
            # allowed only where the text says deconstruction is NOT this
            for m in self.BANNED.finditer(body):
                ctx = body[max(0, m.start() - 120):m.end() + 60].lower()
                self.assertTrue(re.search(r"\bnot\b|\bnever\b|no longer|isn't|is not", ctx), f"{f}: {m.group(0)!r} in: {ctx!r}")
