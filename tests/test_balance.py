"""Balance warnings (contrastruct/balance.py, docs/balance-quotas.md): warnings on true skew only; the move family is not capped."""
import io
import json
import unittest
from pathlib import Path

from contrastruct import balance
from contrastruct.balance import MOVES, TOPICS, distribution, main, move_of, pool_of, topic_of, warnings

ROOT = Path(__file__).resolve().parent.parent


def rec(move=None, und="hierarchy", label="STATED", i=0, kind="forum_claim", via="Hacker News", author="Someone"):
    second = {"text": "x", "self_reference": "x", "undermines": und, "derivation": "x"}
    if move:
        second["move"] = move
    return {"id": f"r{i}", "kind": kind, "source": {"via": via, "author": author},
            "record": {"differance": {"shows": "x"}, "second": second, "distinction": {"label": label}}}


def mixed(n, move=None, kinds=("forum_claim", "rule", "pd_paragraph"), vias=("Hacker News", "Cornell LII", "Project Gutenberg")):
    moves = list(MOVES)
    return [rec(move or moves[i % len(moves)], ("hierarchy", "reading")[i % 2], ("STATED", "INFERRED")[i % 2], i, kinds[i % 3], vias[i % 3], f"Author {i}") for i in range(n)]


class Balance(unittest.TestCase):
    def test_vocabulary_marks_its_source_and_enacted_denial_is_az_s(self):
        self.assertTrue(all(src in {"docs", "proposed", "Az"} for src, _ in MOVES.values()))
        self.assertEqual(MOVES["enacted_denial"][0], "Az")

    def test_balanced_set_has_no_warnings(self):
        self.assertEqual(warnings(mixed(90)), [])

    def test_one_move_is_not_capped_and_a_missing_move_is_not_a_fault(self):
        # all one move at 100% is a monoculture sanity warning only; 50% is fine, and zero of the others is fine
        half = mixed(40, "supplement")
        for i, r in enumerate(half[::2]):
            r["record"]["second"]["move"] = "self_reference"
        self.assertEqual(warnings(half), [])
        self.assertTrue(any("one move dominates" in w for w in warnings(mixed(40, "supplement"))))

    def test_skewed_undermines_and_label_warn(self):
        rs = [rec("supplement", "hierarchy", "STATED", i) for i in range(25)]
        w = " ".join(warnings(rs))
        self.assertIn("undermines 'reading'", w)
        self.assertIn("label 'INFERRED'", w)

    def test_kind_and_pool_concentration_warn(self):
        rs = mixed(30, kinds=("rule", "rule", "rule"), vias=("Hacker News", "Hacker News", "Hacker News"))
        w = " ".join(warnings(rs))
        self.assertIn("kind 'rule'", w)
        self.assertIn("pool 'Hacker News'", w)

    def test_author_concentration_needs_fifty_records_and_skips_generic_authors(self):
        rs = mixed(60)
        for r in rs[:6]:
            r["source"]["author"] = "Ambrose Bierce"
        self.assertTrue(any("author 'Ambrose Bierce'" in w for w in warnings(rs)))
        rs2 = mixed(60)
        for r in rs2[:30]:
            r["source"]["author"] = "Hacker News commenter"
        self.assertFalse(any("author" in w for w in warnings(rs2)))
        small = mixed(30)
        for r in small[:10]:
            r["source"]["author"] = "Ambrose Bierce"
        self.assertFalse(any("author" in w for w in warnings(small)))

    def test_topic_concentration_warns_and_unknown_topics_are_named(self):
        rs = mixed(40)
        for i, r in enumerate(rs):
            r["topic"] = "law_rules" if i < 20 else TOPICS[1 + i % 9]
        self.assertTrue(any("topic 'law_rules'" in w and "cap" in w for w in warnings(rs)))
        for r in rs:
            r["topic"] = TOPICS[int(r["id"][1:]) % 10]
        self.assertFalse(any("topic" in w for w in warnings(rs)))
        rs[0]["topic"] = "weather"
        self.assertTrue(any("'weather' is not in the topic list" in w for w in warnings(rs)))

    def test_topic_sidecar_and_untagged_are_not_counted(self):
        self.assertEqual(topic_of(rec(i=3), {"r3": "work"}), "work")
        self.assertIsNone(topic_of(rec(i=3)))
        self.assertFalse(any("topic" in w for w in warnings(mixed(30))))

    def test_draft_topic_tags_cover_seeds_smoke_and_enacted_denial_and_use_known_topics(self):
        tags = json.loads((ROOT / "evals/seeds/topics_draft.json").read_text(encoding="utf-8"))["tags"]
        ids = set()
        for f in ("evals/seeds/stage1_seeds.json", "evals/smoke/smoke_001.json", "evals/seeds/enacted_denial.json"):
            ids |= {r["id"] for r in json.loads((ROOT / f).read_text(encoding="utf-8"))["records"]}
        self.assertEqual(ids, set(tags))
        self.assertTrue(set(tags.values()) <= set(TOPICS))

    def test_pool_names_are_normalised(self):
        self.assertEqual(pool_of("Project Gutenberg plain text (https://www.gutenberg.org/x)"), "Project Gutenberg")
        self.assertEqual(pool_of("Hacker News, read through the HN Algolia API"), "Hacker News")
        self.assertEqual(pool_of("Cornell Legal Information Institute (LII)"), "Cornell LII")

    def test_too_few_records_gives_no_warning(self):
        self.assertEqual(warnings([rec("supplement")] * (balance.MIN_N - 1)), [])

    def test_sidecar_and_declared_moves(self):
        r = rec(None, i=7)
        self.assertEqual(move_of(r), (None, False))
        self.assertEqual(move_of(r, {"r7": "aporia"}), ("aporia", True))
        self.assertEqual(move_of(rec("undecidable")), ("undecidable", True))

    def test_untagged_records_are_counted_not_guessed(self):
        self.assertEqual(distribution([rec(None, i=i) for i in range(30)])["move"]["untagged"], 30)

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
