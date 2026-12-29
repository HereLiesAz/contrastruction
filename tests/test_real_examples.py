import os
import unittest
from pathlib import Path

from evals.real.loader import MAX_WORDS, as_fixture, by_id, examples, moves, norm

TIERS = {"primary", "translator_note", "secondary_quote"}
USES = {"deconstruct", "contrastruct_open_points"}
DERRIDA = Path(os.environ.get("DERRIDA_TXT", "/mnt/project-files/sources/Derrida - Structure, Sign, and Play.txt"))


class Schema(unittest.TestCase):
    def test_ids_unique_and_fields_present(self):
        ids = [e["id"] for e in examples()]
        self.assertEqual(len(ids), len(set(ids)))
        for e in examples():
            for k in ("tier", "author", "work", "locator", "access", "excerpt", "move", "binary", "privileged", "move_note", "steps", "uses"):
                self.assertTrue(e.get(k), (e["id"], k))
            self.assertIn(e["tier"], TIERS, e["id"])
            self.assertIn(e["move"], moves(), e["id"])
            self.assertTrue(set(e["uses"]) <= USES, e["id"])

    def test_excerpts_stay_short(self):
        for e in examples():
            self.assertLessEqual(len(e["excerpt"].split()), MAX_WORDS, e["id"])

    def test_steps_exist_in_the_skill(self):
        for e in examples():
            for s in e["steps"]:
                self.assertTrue(s == "5b" or 1 <= s <= 15, e["id"])
            if "contrastruct_open_points" in e["uses"]:
                self.assertTrue({9} & set(e["steps"]), e["id"])

    def test_web_sources_carry_a_url_and_say_where_the_text_lives(self):
        for e in examples():
            if not e["access"].startswith("project file"):
                self.assertTrue(e.get("url", "").startswith("https://"), e["id"])
                self.assertIn("not stored in the repo", e["access"], e["id"])

    def test_secondary_quotes_are_not_used_as_worked_examples(self):
        for e in examples():
            if e["tier"] != "primary":
                self.assertNotIn("worked", e["uses"], e["id"])
                self.assertLessEqual(len(e["excerpt"].split()), 12 if e["tier"] == "secondary_quote" else MAX_WORDS, e["id"])

    def test_covers_the_named_moves(self):
        got = {e["move"] for e in examples() if e["tier"] == "primary"}
        self.assertTrue({"binary_inversion", "supplement", "aporia", "undecidable", "hierarchy_exposure", "self_reference"} <= got)

    def test_fixture_shape(self):
        for e in examples():
            fx = as_fixture(e)
            self.assertEqual(set(fx), {"name", "text", "occurrences", "claims", "conflicts"})
            self.assertTrue(fx["text"])


class Verbatim(unittest.TestCase):
    def test_derrida_excerpts_are_verbatim_when_the_source_is_present(self):
        if not DERRIDA.is_file():
            self.skipTest("Derrida text not available here (not stored in the repo)")
        src = norm(DERRIDA.read_text(encoding="utf-8"))
        checked = 0
        for e in examples():
            if "Structure, Sign, and Play" in e["work"]:
                self.assertIn(norm(e["excerpt"]), src, e["id"])
                checked += 1
        self.assertGreaterEqual(checked, 6)

    def test_britannica_excerpts_are_verbatim_in_the_repo_copy(self):
        src = norm((Path(__file__).resolve().parents[1] / "sources" / "Britannica - Deconstruction.txt").read_text(encoding="utf-8"))
        got = [e for e in examples() if e["author"].startswith("Britannica")]
        self.assertGreaterEqual(len(got), 3)
        for e in got:
            self.assertIn(norm(e["excerpt"]), src, e["id"])

    def test_r01_matches_the_existing_long_fixture(self):
        from evals.long.fixtures import load
        self.assertIn(norm(by_id("R01_center_not_center")["excerpt"]), norm(load("f7_real_derrida_center")["text"]))


if __name__ == "__main__":
    unittest.main()
