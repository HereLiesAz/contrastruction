"""Pair catalog: every verified quote occurs in its source; unverified entries carry no quote; ids unique."""
import unittest

from evals.pairs import verify


class Catalog(unittest.TestCase):
    def test_quotes_match_sources(self):
        problems, _skipped = verify.check()
        self.assertEqual(problems, [])

    def test_shape(self):
        cat = verify.catalog()
        ids = [e["id"] for e in cat]
        self.assertEqual(len(ids), len(set(ids)))
        for e in cat:
            self.assertEqual(len(e["pair"]), 2, e["id"])
            self.assertIn(e["status"], ("verified", "secondary_unverified"), e["id"])
            if e["status"] == "verified":
                self.assertTrue(e["quote"], e["id"])


class Books(unittest.TestCase):
    def test_author_entries_marked_and_judged(self):
        for e in verify.catalog():
            if e.get("author_own"):
                self.assertIn(e["fit"], ("derrida", "partial", "not_deconstruction"), e["id"])

    def test_flags_are_dissection_wording(self):
        fl = verify.flags()
        self.assertTrue(fl)
        for f in fl:
            self.assertIn(f["fit"], ("dissection_or_destruction", "debunking"), f["id"])


class Split(unittest.TestCase):
    def test_a_pair_has_one_split(self):
        from evals.pairs.keys import HELD_OUT, key, split_of
        seen = {}
        for e in verify.catalog():
            k = key(e["pair"])
            self.assertEqual(split_of(k), "heldout" if k in HELD_OUT else "train")
            seen.setdefault(k, split_of(k))
            self.assertEqual(seen[k], split_of(k))

    def test_synonyms_share_a_key(self):
        from evals.pairs.keys import key
        self.assertEqual(key(["male", "female"]), key(["man", "woman"]))
        self.assertEqual(key(["speech", "text"]), key(["speech", "writing"]))
        self.assertEqual(key(["within the structure", "outside the structure"]), key(["inside", "outside"]))


if __name__ == "__main__":
    unittest.main()
