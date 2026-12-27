import unittest

from evals.long import baseline
from evals.long.fixtures import NAMES, load, load_all, senses_by_term


class Gold(unittest.TestCase):
    def test_gold_offsets_match_text(self):
        for fx in load_all():
            for o in fx["occurrences"]:
                self.assertEqual(fx["text"][o["start"]:o["end"]].lower().rstrip("s"), o["term"], fx["name"])
            for c in fx["claims"]:
                self.assertTrue(fx["text"][c["start"]:c["end"]].endswith((".", "!", "?")), fx["name"])

    def test_no_markup_left_in_plain_text(self):
        for fx in load_all():
            self.assertNotRegex(fx["text"], r"\{\{|\}\}|<<|>>")

    def test_rising_length(self):
        n = [len(f["text"].split()) for f in load_all()]
        self.assertEqual(n, sorted(n))
        self.assertGreater(n[-1], 600)

    def test_planted_content(self):
        fx = {f["name"]: f for f in load_all()}
        self.assertEqual(set(senses_by_term(fx["f3_shift"])["bank"]), {"river", "money", "safekeeping"})
        self.assertEqual(set(senses_by_term(fx["f2_paragraph"])["asset"]), {"valuable"})
        for n in ("f4_contradiction", "f5_chapter"):
            self.assertEqual(fx[n]["conflicts"], [["c1", "c2"]])
            self.assertEqual({c["id"] for c in fx[n]["claims"]}, {"c1", "c2", "d1", "d2"})
        self.assertEqual(set(senses_by_term(fx["f5_chapter"])["charge"]), {"fee", "duty", "accusation"})


class Baseline(unittest.TestCase):
    def test_structural_probes_record_the_known_limits(self):
        res = baseline.structural(load_all())
        fx = res["fixtures"]
        self.assertTrue(fx["f3_shift"]["occurrence_identity"]["two_senses_for_one_span_accepted"])
        self.assertFalse(fx["f3_shift"]["occurrence_identity"]["can_say_which_occurrence"])
        self.assertTrue(fx["f5_chapter"]["revise_similarity"]["one_word_edit_rejected_as_identical"])
        sizes = [fx[n]["prompt_size"]["chars_per_pass"] for n in NAMES]
        self.assertEqual(sizes, sorted(sizes))
        self.assertEqual(res["single_slots"]["binaries_per_record"], 1)

    def test_live_is_reported_not_run_without_a_model(self):
        import io, json, contextlib, os
        old = os.environ.pop("ANTHROPIC_API_KEY", None)
        try:
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                baseline.main(["--live"])
        finally:
            if old:
                os.environ["ANTHROPIC_API_KEY"] = old
        self.assertTrue(json.loads(buf.getvalue())["live"].startswith("NOT RUN"))

    def test_score_with_a_synthetic_result(self):
        fx = load("f3_shift")

        class R:
            status, failure, checker_fails = "ok", None, []
            answer = "x"
            record = {"open_points": [{"span": "bank", "senses": ["river", "money", "safekeeping"]}]}
        s = baseline.score(fx, R())
        self.assertEqual((s["multi_sense_terms_gold"], s["multi_sense_terms_with_enough_senses"]), (1, 1))


if __name__ == "__main__":
    unittest.main()
