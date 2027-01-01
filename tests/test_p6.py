"""Prompt p6 (docs/prompt-p6.md): the checks and steering added after the 700-target free-teacher run."""
import json
import random
import re
import unittest
from collections import Counter

from contrastruct import generate as g
from contrastruct import targets as t
from contrastruct.steps import STEPS
from contrastruct.util import closest_span, span_in, term_in

TEXT = "I learned from my two years\u2019 experience that it would cost \u201cincredibly little\u201d trouble \u2014 to obtain food, even here. The market decides."


def ctx(text=TEXT, **kw):
    return {"text": text, "target": text, "target_text": text, "resisted_text": text, "reading": "r",
            "distinction": {"pair": ["food", "trouble"], "label": "STATED", "context": ""},
            "privileged": {"side": "food", "evidence": "e"}, **kw}


class Quotes(unittest.TestCase):
    def test_span_in_forgives_only_what_does_not_change_a_word(self):
        self.assertEqual(span_in(TEXT, "my two years' experience that it would cost"), "my two years\u2019 experience that it would cost")
        self.assertEqual(span_in(TEXT, '"trouble - to obtain food."'), "trouble \u2014 to obtain food")
        self.assertEqual(span_in(TEXT, "THE  market   decides"), "The market decides")
        self.assertIsNone(span_in(TEXT, "it would cost little trouble"))       # a word dropped
        self.assertIsNone(span_in(TEXT, "trouble ... food"))                   # two places joined
        self.assertIsNone(span_in(TEXT, "  ...  "))

    def test_closest_span_points_at_the_right_words(self):
        self.assertIn("incredibly little", closest_span(TEXT, "cost incredibly small trouble"))
        self.assertIsNone(closest_span(TEXT, "zzz qqq"))

    def test_term_in_takes_inflection_but_not_a_missing_word(self):
        self.assertTrue(term_in("greatest asset", "assets"))
        self.assertTrue(term_in("the markets decide", "market"))
        self.assertFalse(term_in("the market decides", "public"))


class Steps(unittest.TestCase):
    def test_betrayal_is_snapped_to_the_texts_own_characters(self):
        o = {"signified": "s", "sign": "g", "unjustified_trust": "u", "betrayal": '"incredibly little" trouble - to obtain food.', "shows": "x"}
        self.assertEqual(STEPS["differance"].validate(ctx(), o), [])
        self.assertEqual(o["betrayal"], "incredibly little\u201d trouble \u2014 to obtain food")

    def test_a_wrong_betrayal_gets_the_closest_words_back(self):
        o = {"signified": "s", "sign": "g", "unjustified_trust": "u", "betrayal": "it would cost very little trouble", "shows": "x"}
        e = STEPS["differance"].validate(ctx(), o)
        self.assertTrue(e and "closest words in the target" in e[0])

    def test_stated_with_a_missing_term_is_told_which(self):
        o = {"pair": ["food", "public"], "label": "STATED", "context": ""}
        e = STEPS["distinction"].validate(ctx(), o)
        self.assertTrue(e and "'public'" in e[0] and "INFERRED" in e[0])

    def test_stated_with_a_context_is_read_as_inferred(self):
        o = {"pair": ["food", "public"], "label": "STATED", "context": "a policy debate"}
        self.assertEqual(STEPS["distinction"].validate(ctx(), o), [])
        self.assertEqual(o["label"], "INFERRED")

    def test_label_follows_the_text_when_both_terms_are_in_it(self):
        o = {"pair": ["food", "trouble"], "label": "INFERRED", "context": "c"}
        self.assertEqual(STEPS["distinction"].validate(ctx(), o), [])
        self.assertEqual(o["label"], "STATED")

    def test_hierarchy_error_names_the_two_terms(self):
        e = STEPS["hierarchy"].validate(ctx(), {"side": "both", "evidence": "x"})
        self.assertIn("'food' or 'trouble'", e[0])

    def test_aim_is_in_the_prompt_and_enforced(self):
        c = ctx(differance=None, second={"text": "a"}, aim="reading")
        c["reading"] = "plain"
        self.assertIn("\nAIM: reading\n", STEPS["second"].user(c))
        self.assertIn("FIRST READING, not the ranking", STEPS["second"].user(c))
        o = {"text": "A reading. Two.", "self_reference": "s", "undermines": "hierarchy", "derivation": "\"two years\u2019 experience that\" shows it"}
        e = STEPS["second"].validate(c, o)
        self.assertTrue(any('must be "reading"' in x for x in e))
        self.assertEqual(STEPS["second"].validate(c, dict(o, undermines="reading")), [])
        self.assertNotIn("AIM:", STEPS["second"].user(ctx(differance=None, second={"text": "a"})))


class Steering(unittest.TestCase):
    def test_aim_is_stable_and_near_the_target_share(self):
        ids = ["T%04d" % i for i in range(2000)]
        a = [g.aim_for(i) for i in ids]
        self.assertEqual(a, [g.aim_for(i) for i in ids])
        share = Counter(a)["reading"] / len(a)
        self.assertAlmostEqual(share, g.READING_SHARE, delta=0.04)

    def test_distinction_always_shows_one_stated_and_one_inferred_seed(self):
        fb = g.FewShotBackend(None, g.fewshot_seeds(), k=2)
        for i in range(20):
            shots = fb.shots("distinction", "TARGET:\nsome text %d\nREADING: r" % i)
            self.assertEqual(sorted(s["record"]["distinction"]["label"] for s in shots), ["INFERRED", "STATED"])

    def test_second_shows_seeds_with_the_aimed_undermines(self):
        fb = g.FewShotBackend(None, g.fewshot_seeds(), k=2)
        for aim in ("reading", "hierarchy"):
            shots = fb.shots("second", "TARGET:\nsome text\nAIM: %s\nmore" % aim)
            self.assertEqual({s["record"]["second"]["undermines"] for s in shots}, {aim})
        self.assertEqual(len(fb.shots("second", "TARGET:\nsome text\nnothing")), 2)

    def test_step_calls_keep_the_validator_errors(self):
        from contrastruct.pipeline import Result
        res = Result()
        res.trace = [{"step": "second", "attempt": 0, "errors": ["a" * 300]}, {"step": "second", "attempt": 1, "errors": []}]
        res.status, res.record = "skill_failure", {"failure_detail": [{"why": "x"}]}
        res.failure = "FAIL_X"

        class P:
            def deconstruct(self, text, aim=None):
                return res
        row = g.attempt({"id": "Z", "text": "t", "kind": "k"}, P(), [], None)
        self.assertEqual(len(row["step_calls"][0]["errors"][0]), 160)
        self.assertNotIn("errors", row["step_calls"][1])
        self.assertIn(row["aim"], ("hierarchy", "reading"))


class Sampling(unittest.TestCase):
    BOOK = "*** START OF THE PROJECT GUTENBERG EBOOK X ***\n\n" + "\n\n".join(
        "Paragraph number %d says that the claim is plain and we should weigh it carefully. It then adds a second sentence to make the point, and a third clause so the paragraph is long enough to keep, more than two hundred and fifty characters in all, which is the lower bound the filter uses to decide." % i for i in range(60)) + "\n\n*** END OF THE PROJECT GUTENBERG EBOOK X ***"

    def test_no_author_passes_the_allowance_even_with_two_works(self):  # the first work of a shared author may use it all
        works = [(1, "A", "one", "work"), (2, "A", "two", "work"), (3, "B", "three", "work")]
        rows = t.gutenberg_targets(90, set(), random.Random(1), get=lambda u, timeout=30: self.BOOK, works=works, max_per_author=10)
        by = Counter(r["source"]["author"] for r in rows)
        self.assertLessEqual(max(by.values()), 10)
        self.assertEqual(by["B"], 10)

    def test_works_cover_enough_authors_for_the_5_percent_cap(self):
        authors = {a for _, a, _, _ in t.WORKS}
        self.assertGreaterEqual(len(authors) * t.MAX_PER_AUTHOR, 340)
        self.assertEqual(len({w[0] for w in t.WORKS}), len(t.WORKS))


class Heldout(unittest.TestCase):
    def test_baseline_and_conditional_side_are_reported(self):
        import tempfile
        from pathlib import Path
        ref = {"HELD-" + r["id"]: r for r in json.loads(g.SEEDS.read_text(encoding="utf-8"))["records"] if r["split"] == "heldout"}
        ids = list(ref)[:10]
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "attempts.jsonl").write_text("".join(json.dumps({"id": i, "status": "accepted", "record": ref[i]["record"], "kind": "x", "source": {}, "target": "t"}) + "\n" for i in ids))
            a = g.heldout_agreement(d)
        self.assertEqual(a["same_side_given_shared_term"]["rate"], 1.0)
        self.assertEqual(a["same_side_given_shared_term"]["of"], 10)
        self.assertGreaterEqual(a["always_majority_baseline"]["same_undermines"], 0.5)


if __name__ == "__main__":
    unittest.main()
