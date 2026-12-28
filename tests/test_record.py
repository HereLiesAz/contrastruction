import os
import tempfile
import unittest

from contrastruct import record
from contrastruct.backends import ReplayBackend
from contrastruct.pipeline import Pipeline
from contrastruct.steps import assign_validate, open_validate
from evals.long.fixtures import load

from .helpers import HAPPY, script

F3 = load("f3_shift")
SENSES = ["river bank", "financial bank", "to put somewhere safe"]
OPEN = [{"span": "bank", "kind": "lexical", "senses": SENSES}]
CTX = {"open_points": OPEN, "resisted_text": F3["text"]}


def choices(*items):
    """Each item gets the other sense as its default (the one the privileged side imposed), so a choice always moves off it."""
    return {"choices": [{"default": [s for s in SENSES if s != i["sense"]][0], **i} for i in items], "freed": "the privilege is lifted", "assignment": "x"}


class Occurrences(unittest.TestCase):
    def test_finds_every_gold_occurrence_including_plural(self):
        found = record.occurrences(F3["text"], "bank")
        self.assertEqual(len(found), 7)
        self.assertEqual([F3["text"][a:b] for a, b in found].count("banks"), 1)
        self.assertEqual([a for a, _ in found], [o["start"] for o in F3["occurrences"]])

    def test_not_inside_other_words_and_substring_fallback(self):
        self.assertEqual(record.occurrences("a bankrupt bank", "bank"), [(11, 15)])
        self.assertEqual(len(record.occurrences("embankment", "bank")), 1)    # no whole-word hit: falls back to substring
        self.assertEqual(record.occurrences("x", ""), [])


class AssignRules(unittest.TestCase):
    def test_one_sense_for_all_is_the_default(self):
        self.assertEqual(assign_validate(CTX, choices({"span": "bank", "sense": SENSES[0]})), [])

    def test_two_senses_without_occurrence_ids_is_rejected(self):
        e = assign_validate(CTX, choices({"span": "bank", "sense": SENSES[0]}, {"span": "bank", "sense": SENSES[1]}))
        self.assertTrue(any("needs 'at'" in x for x in e))

    def test_two_senses_with_ids_and_contexts_pass(self):
        ok = choices({"span": "bank", "sense": SENSES[0], "at": [1, 2, 7], "context": "the town's river"},
                     {"span": "bank", "sense": SENSES[1], "at": [3, 4, 5], "context": "the bank on Court Street"})
        self.assertEqual(assign_validate(CTX, ok), [])

    def test_missing_context_overlap_and_range_are_rejected(self):
        e = assign_validate(CTX, choices({"span": "bank", "sense": SENSES[0], "at": [1]}, {"span": "bank", "sense": SENSES[1], "at": [1], "context": "c"}))
        self.assertTrue(any("stated 'context'" in x for x in e))
        self.assertTrue(any("overlap" in x for x in e))
        e = assign_validate(CTX, choices({"span": "bank", "sense": SENSES[0], "at": [99]}))
        self.assertTrue(any("occurrence numbers" in x for x in e))

    def test_still_rejects_outside_the_list(self):
        e = assign_validate(CTX, choices({"span": "bank", "sense": "a new sense"}))
        self.assertTrue(any("adds a premise" in x for x in e))

    def test_open_kind_is_a_closed_list(self):
        self.assertTrue(any("kind" in x for x in open_validate({"resisted_text": F3["text"]},
                        {"open_points": [{"span": "bank", "kind": "vibes", "senses": ["a", "b"]}]})))


def _rec(choice_rows):
    return {"target": F3["text"][:20], "resisted": F3["text"], "resisted_source": "input", "open_points": OPEN, "choices": choice_rows}


class Rows(unittest.TestCase):
    CH = [{"span": "bank", "sense": SENSES[0], "at": [1, 2, 7], "context": "river", "default": SENSES[0]},
          {"span": "bank", "sense": SENSES[1], "at": [3, 4, 5], "context": "Court Street", "default": SENSES[0]},
          {"span": "bank", "sense": SENSES[2], "at": [6], "context": "Marrow's usage", "default": SENSES[0]}]

    def test_build_validates_and_round_trips(self):
        rows = record.build(F3["text"], dict(_rec(self.CH), target=F3["text"][:10]))
        self.assertEqual(record.validate(rows, F3["text"]), [])
        again = record.loads(record.dumps(rows), F3["text"])
        self.assertEqual(record.dumps(again), record.dumps(rows))
        self.assertEqual(sum(r.kind == "OCCURRENCE" for r in rows), 7)
        self.assertEqual(sum(r.kind == "CHOICE" for r in rows), 7)

    def test_loader_rejects_each_broken_rule(self):
        rows = record.build(F3["text"], _rec(self.CH))
        def broken(f):
            rs = record.build(F3["text"], _rec(self.CH))
            f(rs)
            return record.validate(rs, F3["text"])
        self.assertTrue(broken(lambda rs: rs.append(rs[0])))                                            # duplicate id
        self.assertTrue(broken(lambda rs: next(r for r in rs if r.kind == "OCCURRENCE").__setattr__("start", 0)))   # offsets
        self.assertTrue(broken(lambda rs: next(r for r in rs if r.kind == "CHOICE").__setattr__("text", "t1")))     # not a sense
        self.assertTrue(broken(lambda rs: next(r for r in rs if r.kind == "CHOICE").__setattr__("context", "")))    # shift without context
        self.assertTrue(broken(lambda rs: next(r for r in rs if r.kind == "OPEN_POINT").__setattr__("context", "vibes")))
        self.assertTrue(broken(lambda rs: next(r for r in rs if r.kind == "SENSE").__setattr__("parent", "v1")))
        with self.assertRaises(ValueError):
            record.loads("only\ttwo\n")


class PipelineRun(unittest.TestCase):
    def test_a_shifting_term_is_recorded_per_occurrence(self):
        text = F3["text"]
        first = text.split(". ")[0] + "."
        s = script(
            frame={"target": first, "resisted_source": "input", "resisted_text": text, "given": ["the words"], "open": ["what 'bank' means"]},
            distinction={"pair": ["river", "money"], "label": "INFERRED", "context": "a town where both are called bank"},
            hierarchy={"side": "river", "evidence": "the town 'grew up on the bank of the Ash' before any money"},
            differance={"signified": "the town's place", "sign": "bank", "unjustified_trust": "the town is trusted as a plain place before asking what 'bank' names",
                        "betrayal": "bank of the Ash", "shows": "The town's ground is named by the same word the sentence later uses for money."},
            second={"text": "The town grew up on the bank of the Ash, and the sentence says what the town keeps at the bank.",
                    "self_reference": "the word bank names the place and the practice", "undermines": "reading",
                    "derivation": "The town of Marrow grew up on the bank of the Ash, where the ground is soft."},
            owndraft={"draft_quote": "signals that you value them", "own_draft_check": "my draft privileges one sense"},
            open={"open_points": OPEN},
            assign={"choices": Rows.CH, "freed": "the river sense no longer rules out the others", "assignment": "the town on the river, with a vault bank on Court Street"})
        be = ReplayBackend(s)
        p = Pipeline(be, failure_log=os.path.join(tempfile.mkdtemp(), "f.jsonl"))
        res = p.run(text)
        self.assertEqual(res.status, "ok", res.checker_fails)
        rows = [record.Row.loads(r) for r in res.record["rows"]]
        self.assertEqual(sum(r.kind == "CHOICE" for r in rows), 7)
        self.assertEqual(record.validate(rows, text), [])
        chk = [t for t in res.trace if t.get("step") == "record.validate"][0]
        self.assertEqual(chk["errors"], [])
        user = next(c for c in be.calls if c["step"] == "assign")["user"]
        self.assertIn("appears 7 times", user)

    def test_happy_record_carries_valid_rows(self):
        be = ReplayBackend(script())
        res = Pipeline(be, failure_log=os.path.join(tempfile.mkdtemp(), "f.jsonl")).run(
            "Our people are our greatest asset. Is that a good thing for a company to say?")
        chk = [t for t in res.trace if t.get("step") == "record.validate"][0]
        self.assertEqual(chk["errors"], [])
        self.assertTrue(any(r.split("\t")[1] == "CHOICE" for r in res.record["rows"]))


if __name__ == "__main__":
    unittest.main()
