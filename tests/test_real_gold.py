"""The real excerpts as evaluation input. Gold step records (evals/real/gold.json) are run through the step validators, the scripted
pipeline and the record checker; the whole-text machinery (passages, text graph, retrieval digest) is run on a text made of real excerpts.

A failure here is a skill failure to report, not a case to drop: there is no 'decline' outcome. Known limits are asserted as limits, so a change shows up."""
import os
import tempfile
import unittest

from contrastruct import textgraph, twopass
from contrastruct.backends import ReplayBackend
from contrastruct.pipeline import Pipeline
from contrastruct.steps import STEPS
from evals.real import render
from evals.real.loader import as_fixture, by_id, examples, gold, norm, own
from tests.helpers import script

GOLD = gold()
PRIMARY = [e for e in examples() if e["tier"] == "primary"]
LECTURE = [e["id"] for e in examples() if "Structure, Sign" in e["work"]]
STEP_KEY = {4: "distinction", 5: "hierarchy", "5b": "differance", 6: "second", 9: "open", 10: "open"}


OWN = own()


def own_script():
    o = OWN
    return dict(own_read={"reading": o["reading"]}, own_distinction=o["distinction"], own_hierarchy=o["hierarchy"], own_differance=o["differance"], own_second=o["second"])


def ctx_for(e, g):
    t = e["excerpt"]
    c = {"target": t, "target_text": t, "resisted_text": t, "reading": g["reading"], "draft": "x"}
    c["distinction"] = g["distinction"]
    c["privileged"] = g["hierarchy"]
    c["differance"] = g["differance"]
    c["second"] = g["second"]
    if "open" in g:
        c["open_points"] = g["open"]["points"]
    return c


def run(e, g):
    t = e["excerpt"]
    s = script(draft={"answer": OWN["text"]}, joint=g["joint"], **own_script(),
               frame={"target": t, "resisted_source": "input", "resisted_text": t, "given": ["the words"], "open": ["its terms"]},
               read={"reading": g["reading"]}, distinction=g["distinction"], hierarchy=g["hierarchy"], differance=g["differance"], second=g["second"],
               open={"open_points": g["open"]["points"]}, assign={"choices": g["open"]["choices"], "freed": g["open"]["freed"], "assignment": g["open"]["assignment"]})
    return Pipeline(ReplayBackend(s), failure_log=os.path.join(tempfile.mkdtemp(), "f.jsonl")).run(t)


class Gold(unittest.TestCase):
    def test_every_primary_excerpt_but_the_critic_quotation_has_gold(self):
        for e in PRIMARY:
            self.assertIn(e["id"], GOLD, e["id"])
        self.assertLessEqual(set(GOLD), {e["id"] for e in examples()})

    def test_gold_covers_the_steps_each_excerpt_claims(self):
        for e in examples():
            for s in e["steps"]:
                if e["id"] in GOLD and s in STEP_KEY:
                    self.assertIn(STEP_KEY[s], GOLD[e["id"]], (e["id"], s))

    def test_step_validators_accept_the_gold(self):
        for id, g in GOLD.items():
            c = ctx_for(by_id(id), g)
            for sid, key in (("read", {"reading": g["reading"]}), ("distinction", g["distinction"]), ("hierarchy", g["hierarchy"]), ("differance", g["differance"]),
                             ("second", g["second"]), ("open", {"open_points": g["open"]["points"]}),
                             ("assign", {"choices": g["open"]["choices"], "freed": g["open"]["freed"], "assignment": g["open"]["assignment"]})):
                self.assertEqual(STEPS[sid].validate(c, key), [], (id, sid))

    def test_own_position_validators_accept_the_shared_own_deconstruction(self):
        c = {"own_text": OWN["text"], "own_reading": OWN["reading"], "own_distinction": OWN["distinction"], "own_privileged": OWN["hierarchy"],
             "own_differance": OWN["differance"], "own_second": OWN["second"]}
        for sid, o in (("own_read", {"reading": OWN["reading"]}), ("own_distinction", OWN["distinction"]), ("own_hierarchy", OWN["hierarchy"]),
                       ("own_differance", OWN["differance"]), ("own_second", OWN["second"])):
            self.assertEqual(STEPS[sid].validate(c, o), [], sid)

    def test_every_gold_joint_reading_has_common_ground_and_quotes_both_texts(self):
        for id, g in GOLD.items():
            c = {"target_text": by_id(id)["excerpt"], "own_text": OWN["text"]}
            self.assertEqual(STEPS["joint"].validate(c, g["joint"]), [], id)
            self.assertTrue(g["joint"]["common_ground"].strip(), id)

    def test_gold_quotes_are_in_the_excerpt(self):
        for id, g in GOLD.items():
            t = by_id(id)["excerpt"]
            for p in g["open"]["points"]:
                self.assertIn(norm(p["span"]).lower(), norm(t).lower(), id)

    def test_agreeable_assignment_changes_only_the_open_span(self):
        for id, g in GOLD.items():
            t, a = norm(by_id(id)["excerpt"]), norm(g["open"]["assignment"])
            for ch in g["open"]["choices"]:
                self.assertIn(ch["sense"], [s for p in g["open"]["points"] for s in p["senses"]], id)
                i = t.lower().index(norm(ch["span"]).lower())
                self.assertTrue(a.startswith(t[:i]), id)                          # words before the span unchanged
                self.assertTrue(a.endswith(t[i + len(norm(ch["span"])):]), id)    # words after the span unchanged
            self.assertNotEqual(t, a, id)

    def test_pipeline_runs_clean_on_every_gold_excerpt(self):
        for id, g in GOLD.items():
            res = run(by_id(id), g)
            self.assertEqual((res.status, res.failure, res.checker_fails), ("ok", None, []), id)
            self.assertEqual(res.record["distinction"]["pair"], g["distinction"]["pair"], id)

    def test_validators_reject_seeded_bad_records_on_real_text(self):
        e = by_id("R03_incest_prohibition_two_senses")
        g = GOLD[e["id"]]
        c = ctx_for(e, g)
        # the validators caught this as a gold-authoring error: 'nature' is not a word of the excerpt, so the pair cannot be STATED
        self.assertTrue(STEPS["distinction"].validate(c, {"pair": ["nature", "culture"], "label": "STATED", "context": ""}))
        self.assertTrue(STEPS["hierarchy"].validate(c, {"side": "politics", "evidence": "x"}))
        self.assertTrue(STEPS["second"].validate(c, {**g["second"], "text": g["reading"]}))
        self.assertTrue(STEPS["open"].validate(c, {"open_points": [{"span": "not in the text", "senses": ["a", "b"]}]}))
        self.assertTrue(STEPS["assign"].validate(c, {"choices": [{"span": g["open"]["points"][0]["span"], "sense": "a sense nobody listed"}], "assignment": "x"}))


class WholeText(unittest.TestCase):
    TEXT = "\n\n".join(by_id(i)["excerpt"] for i in LECTURE)

    def test_every_single_excerpt_is_one_passage(self):
        for e in examples():
            self.assertEqual(twopass.passages(e["excerpt"]), [], e["id"])
            self.assertEqual(as_fixture(e)["text"].strip(), e["excerpt"].strip() if "fixture_text" not in e else as_fixture(e)["text"].strip())

    def test_lecture_excerpts_together_split_into_one_passage_each_with_true_offsets(self):
        ps = twopass.passages(self.TEXT)
        self.assertEqual(len(ps), len(LECTURE))
        for p, i in zip(ps, LECTURE):
            self.assertEqual(self.TEXT[p["start"]:p["end"]], p["text"])
            self.assertEqual(norm(p["text"]), norm(by_id(i)["excerpt"]))

    def test_graph_finds_the_terms_the_gold_binaries_turn_on(self):
        g = textgraph.build(self.TEXT)
        for t in ("center", "coherence", "totality", "system"):
            self.assertIn(t, g["terms"])
        self.assertEqual(len([o for o in g["occurrences"] if o["term"] == "center"]), self.TEXT.lower().count("center") - self.TEXT.lower().count("centered"))

    def test_retrieval_puts_the_contradicting_sentence_beside_its_pair(self):
        d = twopass.digest(self.TEXT, ["The center is not the center."])
        self.assertEqual(len(d), 1)
        self.assertIn("the totality has its center elsewhere", " ".join(d[0]["near"]))

    def test_a_quote_in_a_one_sentence_passage_still_reaches_the_supplement_sentence(self):
        d = twopass.digest(self.TEXT, ["the engineer is a myth produced by the bricoleur"])
        self.assertIn("this sign adds itself", " ".join(d[0]["near"]))     # R05 to R06: no shared word, adjacent

    def test_adjacency_tops_up_but_never_displaces_word_matches(self):
        d = twopass.digest(self.TEXT, ["The center is not the center."], k=2)
        self.assertIn("the totality has its center elsewhere", " ".join(d[0]["near"]))
        self.assertEqual(len(d[0]["near"]), 2)


class Docs(unittest.TestCase):
    def test_reference_docs_are_in_sync_with_the_data(self):
        self.assertEqual(render.render(check=True), [], "run: python3 -m evals.real.render")

    def test_every_excerpt_appears_verbatim_in_examples_md(self):
        text = norm((render.REFS / "examples.md").read_text(encoding="utf-8"))
        for e in examples():
            self.assertIn(norm(e["excerpt"]), text, e["id"])

    def test_skill_md_points_at_the_real_section(self):
        self.assertIn("section 6", (render.ROOT / "skills/contrastruct/SKILL.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
