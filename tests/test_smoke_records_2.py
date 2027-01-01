"""Smoke run 2 (docs/smoke-run-2.md): 11 unreviewed in-session records, steered by the balance check, pass the step validators. A failure is a defect in the record."""
import json
import re
import unittest
from pathlib import Path

from contrastruct import balance
from contrastruct.steps import STEPS
from contrastruct.util import contains
from evals.seeds.loader import context

PATH = Path(__file__).resolve().parent.parent / "evals" / "smoke" / "smoke_002.json"
BANNED = re.compile(r"take[s]? (it |the text |a text )?apart|taking apart|break[s]? (it |the text )?(down|apart)|dissect|debunk|demolish|unmask|refut", re.I)


def records():
    return json.loads(PATH.read_text(encoding="utf-8"))["records"]


class SmokeTwo(unittest.TestCase):
    def test_count_and_ids(self):
        rs = records()
        self.assertEqual(len(rs), 11)
        self.assertEqual(len({r["id"] for r in rs}), 11)

    def test_every_record_passes_every_step_validator(self):
        for r in records():
            c, rec = context(r), r["record"]
            for name, obj in [("read", {"reading": rec["reading"]}), ("distinction", rec["distinction"]), ("hierarchy", rec["hierarchy"]),
                              ("differance", rec["differance"]), ("second", rec["second"]), ("residue", {"residue": rec["residue"]})]:
                self.assertEqual(STEPS[name].validate(c, obj), [], (r["id"], name))
            self.assertTrue(contains(r["target"], rec["differance"]["betrayal"]), r["id"])
            self.assertIsNone(BANNED.search(json.dumps(rec)), r["id"])

    def test_moves_and_topics_are_declared_and_known(self):
        for r in records():
            self.assertIn(r["record"]["second"]["move"], balance.MOVES, r["id"])
            self.assertIn(r["topic"], balance.TOPICS, r["id"])

    def test_the_batch_is_steered_at_the_skew(self):
        d = balance.distribution(records())
        self.assertGreater(d["undermines"]["reading"], d["undermines"]["hierarchy"])
        self.assertGreater(d["label"]["INFERRED"], d["label"]["STATED"])
        self.assertGreaterEqual(d["topic"]["language_meaning"], 3)
        self.assertGreaterEqual(d["topic"]["health_environment"], 3)
        self.assertGreaterEqual(d["move"]["enacted_denial"], 2)
        self.assertGreaterEqual(d["move"]["binary_inversion"], 2)
