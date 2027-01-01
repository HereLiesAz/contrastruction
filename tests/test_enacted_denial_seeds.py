"""Enacted-denial seeds (Az, 2027-01-01): a denial that raises what it denies. Hand-written, unreviewed; a failure is a defect in the record."""
import json
import re
import unittest
from pathlib import Path

from contrastruct.steps import STEPS
from contrastruct.util import contains
from evals.seeds.loader import context

PATH = Path(__file__).resolve().parent.parent / "evals" / "seeds" / "enacted_denial.json"
BANNED = re.compile(r"take[s]? (it |the text |a text )?apart|taking apart|break[s]? (it |the text )?(down|apart)|dissect|debunk|demolish|unmask|refut", re.I)


def records():
    return json.loads(PATH.read_text(encoding="utf-8"))["records"]


class EnactedDenial(unittest.TestCase):
    def test_count_ids_and_the_move_is_declared(self):
        rs = records()
        self.assertGreaterEqual(len(rs), 3)
        self.assertEqual(len({r["id"] for r in rs}), len(rs))
        for r in rs:
            self.assertEqual(r["record"]["second"]["move"], "enacted_denial", r["id"])

    def test_every_record_passes_every_step_validator(self):
        for r in records():
            c, rec = context(r), r["record"]
            for name, obj in [("read", {"reading": rec["reading"]}), ("distinction", rec["distinction"]), ("hierarchy", rec["hierarchy"]),
                              ("differance", rec["differance"]), ("second", rec["second"]), ("residue", {"residue": rec["residue"]})]:
                self.assertEqual(STEPS[name].validate(c, obj), [], (r["id"], name))
            self.assertTrue(contains(r["target"], rec["differance"]["betrayal"]), r["id"])
            self.assertIsNone(BANNED.search(json.dumps(rec)), r["id"])

    def test_the_targets_contain_a_denial(self):
        for r in records():
            self.assertRegex(r["target"].lower(), r"\bnot\b|\bnever\b|\bno\b|\bnor\b", r["id"])
