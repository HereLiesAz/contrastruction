"""Target fetching (contrastruct/targets.py), tested offline with fixtures: parsing, filters, de-duplication, determinism."""
import contextlib
import io
import json
import os
import random
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from contrastruct import targets as t

BOOK = """Title: X

*** START OF THE PROJECT GUTENBERG EBOOK X ***

CHAPTER I.

It is a truth that requires some patience to state, and the patient reader will find that the statement is repaid in time. The whole matter turns on what is meant by a word, and on who is entitled to say so. A word is used by many, and owned by none, and yet the dispute over it is carried on as if somebody held the title.

SHORT.

THE LAW OF THE LAND IS WRITTEN IN CAPITALS BY THOSE WHO WISH TO BE HEARD FROM A GREAT DISTANCE, AND IT IS LONG ENOUGH TO PASS THE LENGTH FILTER. THE LAW OF THE LAND IS WRITTEN IN CAPITALS BY THOSE WHO WISH TO BE HEARD.

Another paragraph, long enough and with several sentences in it, about how a custom grows into a rule. Nobody chooses the moment; the rule arrives already old, and is then defended as though it had always been there. Those who defend it most loudly are commonly those who never saw it made, and who would be surprised to learn it was ever otherwise.

*** END OF THE PROJECT GUTENBERG EBOOK X ***
license text that must not appear as a paragraph, even though it is long enough to pass the filter on length alone, and has two sentences. Yes it does.
"""


class Parse(unittest.TestCase):
    def test_gutenberg_paragraphs_keep_prose_only_between_the_markers(self):
        ps = t.paragraphs(BOOK)
        self.assertEqual(len(ps), 2)
        self.assertTrue(ps[0].startswith("It is a truth"))
        self.assertFalse(any("license text" in p for p in ps))

    def test_hn_cleaning_and_filters(self):
        self.assertEqual(t.clean_hn("a<p>b &amp; <i>c</i>"), "a b & c")
        ok = "This is a sentence that says something. " * 6
        self.assertTrue(t.hn_ok(ok))
        self.assertFalse(t.hn_ok(ok + "see http://x.com"))
        self.assertFalse(t.hn_ok("> " + ok))
        self.assertFalse(t.hn_ok("Too short."))

    def test_hn_targets_drop_known_and_duplicates_and_record_the_topic(self):
        body = "This is a sentence about words and what they mean. Here is a second sentence that continues the claim. " * 2
        hits = {"hits": [{"objectID": "1", "author": "a", "comment_text": body}, {"objectID": "2", "author": "b", "comment_text": body},
                         {"objectID": "3", "author": "c", "comment_text": body + " And a third one, different at the end."}]}
        calls = []

        def get(url, timeout=30):
            calls.append(url)
            return json.dumps(hits)
        rows = t.hn_targets(2, {t.norm(body)[:80]}, random.Random(1), get=get)
        self.assertEqual(rows, [])                                   # every hit starts like a known text
        rows = t.hn_targets(1, set(), random.Random(1), get=get)
        self.assertEqual(len(rows), 1)
        self.assertIn(rows[0]["topic"], t.HN_QUERIES)
        self.assertEqual(rows[0]["source"]["via"], "HN Algolia API")
        self.assertTrue(rows[0]["id"].startswith("HN"))

    def test_gutenberg_targets_are_deterministic_and_skip_known(self):
        get = lambda url, timeout=30: BOOK
        a = t.gutenberg_targets(2, set(), random.Random(3), get=get, works=t.WORKS[:1])
        b = t.gutenberg_targets(2, set(), random.Random(3), get=get, works=t.WORKS[:1])
        self.assertEqual(a, b)
        self.assertEqual(len(a), 2)
        c = t.gutenberg_targets(2, {t.norm(x["text"])[:80] for x in a}, random.Random(3), get=get, works=t.WORKS[:1])
        self.assertEqual(c, [])

    def test_known_texts_cover_the_seeds_and_both_smoke_runs(self):
        k = t.known_texts()
        self.assertGreaterEqual(len(k), 130)

    def test_thin_topics_have_the_most_queries(self):
        self.assertGreaterEqual(len(t.HN_QUERIES["language_meaning"]), len(t.HN_QUERIES["money_markets"]))
        self.assertGreaterEqual(len(t.HN_QUERIES["health_environment"]), len(t.HN_QUERIES["government_power"]))


class Main(unittest.TestCase):
    """Regression: the notebook passes a relative --out whose folder may not exist in the cwd (Colab crash, exit 1)."""

    def rows(self):
        return [{"id": "G1-0", "text": "x" * 300}]

    def test_out_parent_is_created(self):
        with tempfile.TemporaryDirectory() as d, mock.patch.object(t, "gutenberg_targets", return_value=self.rows()), \
                mock.patch.object(t, "hn_targets", return_value=[]), mock.patch.object(t, "known_texts", return_value=set()):
            old = os.getcwd()
            os.chdir(d)
            try:
                self.assertEqual(t.main(["--out", "out/sub/targets.jsonl"]), 0)
                self.assertEqual(len(Path("out/sub/targets.jsonl").read_text().splitlines()), 1)
            finally:
                os.chdir(old)

    def test_zero_rows_fails_loudly_and_writes_nothing(self):
        with tempfile.TemporaryDirectory() as d, mock.patch.object(t, "gutenberg_targets", return_value=[]), \
                mock.patch.object(t, "hn_targets", return_value=[]), mock.patch.object(t, "known_texts", return_value=set()):
            err = io.StringIO()
            with contextlib.redirect_stderr(err):
                self.assertEqual(t.main(["--out", str(Path(d) / "t.jsonl")]), 1)
            self.assertIn("internet", err.getvalue())
            self.assertFalse((Path(d) / "t.jsonl").exists())

    def test_http_client_errors_are_skipped_not_fatal(self):
        import http.client

        def boom(url, timeout=30):
            raise http.client.IncompleteRead(b"")
        self.assertEqual(t.hn_targets(3, set(), random.Random(1), get=boom), [])
        self.assertEqual(t.gutenberg_targets(3, set(), random.Random(1), get=boom), [])


if __name__ == "__main__":
    unittest.main()
