"""Balance warnings (contrastruct/balance.py, docs/balance-quotas.md): warnings only, driven by declared moves."""
import io
import json
import unittest
from pathlib import Path

from contrastruct import balance
from contrastruct.balance import MOVES, distribution, main, move_of, warnings

ROOT = Path(__file__).resolve().parent.parent


def rec(move=None, und="hierarchy", label="STATED", i=0):
    second = {"text": "x", "self_reference": "x", "undermines": und, "derivation": "x"}
    if move:
        second["move"] = move
    return {"id": f"r{i}", "record": {"differance": {"shows": "x"}, "second": second, "distinction": {"label": label}}}


def mixed(n, moves, und=("hierarchy", "reading"), label=("STATED", "INFERRED")):
    return [rec(moves[i % len(moves)], und[i % 2], label[i % 2], i) for i in range(n)]


class Balance(unittest.TestCase):
    def test_vocabulary_marks_its_source(self):
        self.assertTrue(all(src in {"docs", "proposed"} for src, _ in MOVES.values()))
        self.assertIn("supplement", MOVES)

    def test_balanced_set_has_no_warnings(self):
        moves = [m for m, (s, _) in MOVES.items()]
        self.assertEqual(warnings(mixed(90, moves)), [])

    def test_one_move_over_the_cap_warns_and_names_it(self):
        rs = mixed(40, ["supplement"] * 3 + ["self_reference"])
        w = warnings(rs)
        self.assertTrue(any("'supplement'" in x and "cap" in x for x in w), w)
        self.assertFalse(any("'self_reference'" in x and "cap" in x for x in w), w)

    def test_cap_is_adjustable(self):
        rs = mixed(40, list(MOVES))
        self.assertFalse(any("cap" in x for x in warnings(rs, cap=0.30)))
        self.assertTrue(any("cap" in x for x in warnings(rs, cap=0.05)))

    def test_skewed_undermines_and_label_warn(self):
        rs = [rec("supplement", "hierarchy", "STATED", i) for i in range(25)]
        w = " ".join(warnings(rs))
        self.assertIn("undermines 'reading'", w)
        self.assertIn("label 'INFERRED'", w)

    def test_too_few_records_gives_no_warning(self):
        self.assertEqual(warnings([rec("supplement")] * (balance.MIN_N - 1)), [])

    def test_sidecar_and_declared_moves(self):
        r = rec(None, i=7)
        self.assertEqual(move_of(r), (None, False))
        self.assertEqual(move_of(r, {"r7": "aporia"}), ("aporia", True))
        self.assertEqual(move_of(rec("undecidable")), ("undecidable", True))

    def test_untagged_records_are_counted_not_guessed(self):
        d = distribution([rec(None, i=i) for i in range(30)])
        self.assertEqual(d["move"]["untagged"], 30)
        self.assertTrue(any("have no move" in x for x in warnings([rec(None, i=i) for i in range(30)])))

    def test_draft_tags_cover_every_seed_and_smoke_record_and_use_known_moves(self):
        tags = json.loads((ROOT / "evals/seeds/moves_draft.json").read_text(encoding="utf-8"))["tags"]
        seeds = json.loads((ROOT / "evals/seeds/stage1_seeds.json").read_text(encoding="utf-8"))["records"]
        smoke = json.loads((ROOT / "evals/smoke/smoke_001.json").read_text(encoding="utf-8"))["records"]
        self.assertEqual({r["id"] for r in seeds + smoke}, set(tags))
        self.assertTrue(set(tags.values()) <= set(MOVES))

    def test_cli_prints_distribution_and_warnings(self):
        out = io.StringIO()
        code = main([str(ROOT / "evals/smoke/smoke_001.json"), "--moves", str(ROOT / "evals/seeds/moves_draft.json")], out)
        self.assertEqual(code, 0)
        self.assertIn("n=24 tagged=24", out.getvalue())
        self.assertIn("WARN:", out.getvalue())
