import hashlib
import os
import subprocess
import sys
import unittest

from contrastruct import textgraph as tg
from evals.long import graph_eval
from evals.long.fixtures import load, load_all, load_real


class Basics(unittest.TestCase):
    def test_sentences_have_offsets_and_skip_headings(self):
        t = "# Title\n\nOne is here. Two is here!\n\nThree?"
        got = [t[a:b] for a, b in tg.sentences(t)]
        self.assertEqual(got, ["One is here.", "Two is here!", "Three?"])

    def test_lemma_plural_only(self):
        self.assertEqual([tg.lemma(w) for w in ("banks", "assets", "ferries", "class", "was")], ["bank", "asset", "ferry", "class", "was"])

    def test_cues_point_at_the_previous_sentence(self):
        g = tg.build("The plan was cheap. However, it failed. Therefore we stopped.")
        self.assertEqual([(c["kind"], c["a"], c["b"]) for c in g["cues"]], [("CONTRASTS", 0, 1), ("SUPPORTS", 1, 2)])
        self.assertIn("CONTRASTS", g["unevaluated"])

    def test_every_fixture_builds_including_one_sentence(self):
        for fx in load_all() + load_real():
            g = tg.build(fx["text"])
            self.assertTrue(g["sentences"], fx["name"])
            for a, b in g["sentences"]:
                self.assertTrue(fx["text"][a:b].strip())

    def test_default_build_omits_dropped_edge_types(self):
        g = tg.build(load("f3_shift")["text"])
        self.assertEqual((g["clusters"], g["edges"], g["conflicts"]), ({}, [], []))
        self.assertTrue(tg.build(load("f3_shift")["text"], experimental=True)["clusters"])

    def test_occurrences_cover_gold(self):
        fx = load("f3_shift")
        found = {o["start"] for o in tg.build(fx["text"])["occurrences"] if o["term"] == "bank"}
        self.assertEqual(found, {o["start"] for o in fx["occurrences"]})


class Determinism(unittest.TestCase):
    def test_same_text_same_bytes_across_hash_seeds(self):
        code = ("import hashlib,sys; from contrastruct import textgraph as tg; from evals.long.fixtures import load;"
                "t=load('f5_chapter')['text']; sys.stdout.write(hashlib.sha256(tg.dumps(tg.build(t, experimental=True)).encode()).hexdigest())")
        out = []
        for seed in ("0", "1", "12345"):
            env = dict(os.environ, PYTHONHASHSEED=seed)
            out.append(subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, env=env, check=True).stdout)
        self.assertEqual(len(set(out)), 1)
        t = load("f5_chapter")["text"]
        self.assertEqual(tg.dumps(tg.build(t)), tg.dumps(tg.build(t)))


class Retrieval(unittest.TestCase):
    def test_nearest_finds_the_paired_claim_on_the_fixtures(self):
        for name, k in (("f4_contradiction", 3), ("f5_chapter", 5)):
            fx = load(name)
            c1 = next(c for c in fx["claims"] if c["id"] == "c1")
            c2 = next(c for c in fx["claims"] if c["id"] == "c2")
            hits = tg.nearest(fx["text"], (c1["start"], c1["end"]), k)
            self.assertTrue(any(a <= c2["start"] < b or a < c2["end"] <= b for a, b, _ in hits), name)

    def test_excludes_the_query_sentence(self):
        fx = load("f4_contradiction")
        c1 = next(c for c in fx["claims"] if c["id"] == "c1")
        self.assertFalse(any(a <= c1["start"] < b for a, b, _ in tg.nearest(fx["text"], (c1["start"], c1["end"]), 5)))


class Evaluation(unittest.TestCase):
    def test_ari(self):
        self.assertEqual(graph_eval.ari([0, 0, 1, 1], [5, 5, 7, 7]), 1.0)
        self.assertLess(graph_eval.ari([0, 0, 1, 1], [0, 1, 0, 1]), 0.01)

    def test_verdicts_are_pinned(self):
        """The decision from the eval: retrieval kept; sense clusters and conflict scoring did not beat their baselines."""
        v = graph_eval.verdict(graph_eval.evaluate(tg.SENSE_T, tg.WINDOW))
        self.assertTrue(v["retrieval_top_fifth_both_directions"])
        self.assertFalse(v["sense_beats_baseline"])
        self.assertFalse(v["conflict_beats_similarity_baseline"])


if __name__ == "__main__":
    unittest.main()


class Adjacency(unittest.TestCase):
    T = "Alpha beta gamma. Delta epsilon zeta. Eta theta iota. Kappa lambda mu."

    def test_no_shared_word_falls_back_to_neighbours_before_then_after(self):
        q = (self.T.index("Delta"), self.T.index("zeta") + 4)
        got = [self.T[a:b] for a, b, c in tg.nearest(self.T, q, k=2)]
        self.assertEqual(got, ["Alpha beta gamma.", "Eta theta iota."])
        self.assertTrue(all(c == 0.0 for _, _, c in tg.nearest(self.T, q, k=2)))

    def test_edges_have_one_neighbour_and_k_caps_the_fallback(self):
        self.assertEqual([self.T[a:b] for a, b, _ in tg.nearest(self.T, (0, 5), k=3)], ["Delta epsilon zeta."])
        self.assertEqual(len(tg.nearest(self.T, (self.T.index("Delta"), self.T.index("Delta") + 5), k=1)), 1)

    def test_word_matches_come_first_and_are_not_duplicated(self):
        t = "One sun. Two moon. Three sun rises."
        got = tg.nearest(t, (0, 8), k=3)
        self.assertEqual([t[a:b] for a, b, _ in got], ["Three sun rises.", "Two moon."])
