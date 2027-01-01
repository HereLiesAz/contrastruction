"""Stage 1 seed records: every record passes the step validators, quotes are in the target, wording stays clear of dissection/reduction/destruction.

These are drafts for Az to review; a failure here is a defect in the seed, not a case to drop."""
import re
import unittest

from contrastruct.steps import STEPS
from contrastruct.util import contains, norm
from evals.seeds.loader import KINDS, context, records

BANNED = re.compile(r"take[s]? (it |the text |a text )?apart|taking apart|break[s]? (it |the text )?(down|apart)|dissect|debunk|demolish|unmask|refut", re.I)
MAX_WORDS = 90


class Seeds(unittest.TestCase):
    def test_count_ids_and_provenance(self):
        rs = records()
        self.assertGreaterEqual(len(rs), 20)
        self.assertEqual(len({r["id"] for r in rs}), len(rs))
        for r in rs:
            self.assertIn(r["kind"], KINDS, r["id"])
            s = r["source"]
            self.assertTrue(s["url"].startswith("https://"), r["id"])
            self.assertIn(s["retrieved"], {"2026-12-29", "2026-12-31", "2027-01-01"}, r["id"])
            for k in ("author", "work", "via", "license"):
                self.assertTrue(s.get(k), (r["id"], k))

    def test_targets_are_short_and_real_kinds_are_spread(self):
        rs = records()
        for r in rs:
            self.assertLessEqual(len(r["target"].split()), MAX_WORDS, r["id"])
        kinds = {k: sum(1 for r in rs if r["kind"] == k) for k in KINDS}
        self.assertTrue(all(v >= 1 for v in kinds.values()), kinds)

    def test_every_record_passes_every_step_validator(self):
        for r in records():
            c, rec = context(r), r["record"]
            checks = [("read", {"reading": rec["reading"]}), ("distinction", rec["distinction"]), ("hierarchy", rec["hierarchy"]),
                      ("differance", rec["differance"]), ("second", rec["second"]), ("residue", {"residue": rec["residue"]})]
            for name, obj in checks:
                self.assertEqual(STEPS[name].validate(c, obj), [], (r["id"], name))

    def test_betrayal_is_a_quote_and_derivation_quotes_the_target(self):
        for r in records():
            self.assertTrue(contains(r["target"], r["record"]["differance"]["betrayal"]), r["id"])

    def test_stated_terms_are_in_the_target_and_inferred_ones_give_a_context(self):
        for r in records():
            d = r["record"]["distinction"]
            if d["label"] == "STATED":
                self.assertTrue(all(contains(r["target"], p) for p in d["pair"]), r["id"])
            else:
                self.assertTrue(d["context"].strip(), r["id"])

    def test_both_labels_and_both_undermines_values_occur(self):
        rs = records()
        self.assertEqual({r["record"]["distinction"]["label"] for r in rs}, {"STATED", "INFERRED"})
        self.assertEqual({r["record"]["second"]["undermines"] for r in rs}, {"reading", "hierarchy"})

    def test_betrayals_and_signified_differ_across_records(self):
        rs = records()
        for key in ("betrayal", "signified", "sign"):
            vals = [norm(r["record"]["differance"][key]) for r in rs]
            self.assertEqual(len(vals), len(set(vals)), key)

    def test_wording_is_not_dissection_reduction_or_destruction(self):
        for r in records():
            blob = " ".join(str(v) for v in _strings(r["record"]))
            self.assertIsNone(BANNED.search(blob), (r["id"], BANNED.search(blob)))

    def test_split_is_proposed_and_spread(self):
        rs = records()
        self.assertEqual({r["split"] for r in rs}, {"fewshot", "heldout"})
        held = {r["kind"] for r in rs if r["split"] == "heldout"}
        self.assertGreaterEqual(len(held), 4, held)

    def test_second_reading_keeps_the_first_available(self):
        for r in records():
            self.assertRegex(r["record"]["second"]["text"], r"first reading", r["id"])


def _strings(o):
    if isinstance(o, str):
        yield o
    elif isinstance(o, dict):
        for v in o.values():
            yield from _strings(v)
    elif isinstance(o, list):
        for v in o:
            yield from _strings(v)


if __name__ == "__main__":
    unittest.main()
