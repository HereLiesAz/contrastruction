"""Smoke run 1 (docs/smoke-run-1.md): 24 unreviewed in-session records pass the step validators. A failure is a defect in the record."""
import json
import re
import unittest
from pathlib import Path

from contrastruct.steps import STEPS
from contrastruct.util import contains
from evals.seeds.loader import context

PATH = Path(__file__).resolve().parent.parent / "evals" / "smoke" / "smoke_001.json"
BANNED = re.compile(r"take[s]? (it |the text |a text )?apart|taking apart|break[s]? (it |the text )?(down|apart)|dissect|debunk|demolish|unmask|refut", re.I)


def records():
    return json.loads(PATH.read_text(encoding="utf-8"))["records"]


class Smoke(unittest.TestCase):
    def test_count_and_ids(self):
        rs = records()
        self.assertEqual(len(rs), 24)
        self.assertEqual(len({r["id"] for r in rs}), 24)

    def test_every_record_passes_every_step_validator(self):
        for r in records():
            c, rec = context(r), r["record"]
            for name, obj in [("read", {"reading": rec["reading"]}), ("distinction", rec["distinction"]), ("hierarchy", rec["hierarchy"]),
                              ("differance", rec["differance"]), ("second", rec["second"]), ("residue", {"residue": rec["residue"]})]:
                self.assertEqual(STEPS[name].validate(c, obj), [], (r["id"], name))
            self.assertTrue(contains(r["target"], rec["differance"]["betrayal"]), r["id"])
            self.assertIsNone(BANNED.search(json.dumps(rec)), r["id"])
