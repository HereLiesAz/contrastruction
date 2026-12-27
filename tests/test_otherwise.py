import os
import subprocess
import unittest

from contrastruct.otherwise import Otherwise, find_dir

from .helpers import make_otherwise_tree


class Adapter(unittest.TestCase):
    def setUp(self):
        self.root = make_otherwise_tree()
        self.ow = Otherwise(self.root)

    def test_find_dir_needs_the_swow_edges(self):
        self.assertEqual(str(find_dir(self.root)), self.root)
        self.assertIsNone(find_dir("/nonexistent"))
        old = os.environ.pop("OTHERWISE_DIR", None)
        try:
            self.assertIsNone(find_dir(None))
        finally:
            if old:
                os.environ["OTHERWISE_DIR"] = old

    def test_senses_cluster_by_vector_similarity(self):
        cl = self.ow.senses("bank")
        groups = [set(c["members"]) for c in cl]
        self.assertIn({"money", "account", "deposit"}, groups)
        self.assertIn({"river", "stream", "shore"}, groups)

    def test_candidates_flag_ambiguous_words_and_skip_function_words(self):
        c = self.ow.sense_candidates("The bank by the table")
        words = [x["word"] for x in c]
        self.assertIn("bank", words)
        self.assertNotIn("the", [w.lower() for w in words])
        bank = next(x for x in c if x["word"] == "bank")
        self.assertEqual(len(bank["senses"]), 2)

    def test_unknown_words_yield_nothing(self):
        self.assertEqual(self.ow.sense_candidates("zzzzz qqqqq"), [])

    def test_taxonomy_reads_definitions(self):
        self.assertIn("boundary", self.ow.taxonomy())

    def test_frames_runs_rank_with_the_documented_flags(self):
        seen = {}

        def fake(cmd, **kw):
            seen["cmd"], seen["cwd"], seen["input"] = cmd, kw["cwd"], kw["input"]
            out = "otherwise rank: note\nasset\tcoral_bleaching\t1.7\t0\tboundary\t\nasset\tbonsai\t1.6\t0\tboundary\t\nother\tx\t1\t0\tb\t\n"
            return subprocess.CompletedProcess(cmd, 0, out, "")

        fr = self.ow.frames(["boundary", "bogus"], "Asset", runner=fake)
        self.assertEqual(seen["cmd"], ["node", "bin/rank.mjs", "--library", "--anchors", "asset"])
        self.assertIn("PROBLEM_TENSION", seen["input"])
        self.assertIn("boundary", seen["input"])
        self.assertNotIn("bogus", seen["input"])
        self.assertEqual([f["domain"] for f in fr], ["coral_bleaching", "bonsai"])

    def test_vehicles_and_reframe_instruction_use_documented_flags(self):
        seen = []

        def fake(cmd, **kw):
            seen.append(cmd)
            out = ("asset\tcoral_bleaching\t1.7\t0\tboundary\t\n" if "--library" in cmd
                   else "Reframe in three sentences.\nAnchor: asset\n")
            return subprocess.CompletedProcess(cmd, 0, out, "")

        self.assertEqual(self.ow.vehicles(["boundary"], "Asset", top=5, runner=fake)[0]["domain"], "coral_bleaching")
        self.assertEqual(self.ow.reframe_instruction("Asset", "coral_bleaching", ["boundary"], runner=fake), "Reframe in three sentences.")
        self.assertEqual(seen[1], ["node", "bin/rank.mjs", "--prompt", "RHETORICAL_REFRAME", "asset", "coral_bleaching", "boundary"])

    def test_frames_degrades_to_empty(self):
        def boom(cmd, **kw):
            raise FileNotFoundError("node")
        self.assertEqual(self.ow.frames(["boundary"], "x", runner=boom), [])
        self.assertEqual(self.ow.frames(["bogus"], "x"), [])


REAL = os.environ.get("OTHERWISE_DIR")


@unittest.skipUnless(REAL and find_dir(REAL), "set OTHERWISE_DIR to run against the real data")
class RealData(unittest.TestCase):
    def test_bank_splits_and_rank_runs(self):
        ow = Otherwise(find_dir(REAL))
        words = {c["word"]: c for c in ow.sense_candidates("the bank is real")}
        self.assertIn("bank", words)
        self.assertTrue(ow.frames(["boundary", "friction"], "freedom"))


if __name__ == "__main__":
    unittest.main()
