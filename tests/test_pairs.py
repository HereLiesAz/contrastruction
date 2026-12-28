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


if __name__ == "__main__":
    unittest.main()
