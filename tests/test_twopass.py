import os
import tempfile
import unittest

from contrastruct import twopass
from contrastruct.backends import ReplayBackend
from contrastruct.pipeline import Pipeline
from contrastruct.steps import STEPS, global_validate, local_validate, revise_validate, whole_validate
from evals.long.fixtures import load

from .helpers import DRAFT, HAPPY, REVISED, script, upgrade

F4, F5, F3 = load("f4_contradiction"), load("f5_chapter"), load("f3_shift")
C1 = F4["text"][F4["claims"][0]["start"]:F4["claims"][0]["end"]]
C2 = F4["text"][F4["claims"][3]["start"]:F4["claims"][3]["end"]]
TERMS = [{"span": "rule", "senses": ["a standing commitment", "a ruler for measuring"]}]
STATE = {"thesis": "A board breaks its own rule.", "terms": TERMS, "claims": [{"quote": C1, "role": "rule"}, {"quote": C2, "role": "exception"}]}


def long_script(whole=None, local=None, **kw):
    s = script(**kw)
    s["frame"] = {"target": C1, "resisted_source": "input", "resisted_text": C1, "given": ["the rule"], "open": ["what counts as a service"]}
    s["open"] = {"open_points": [{"span": "service", "senses": ["a program the library offers", "a favour"]}]}
    s["assign"] = {"choices": [{"span": "service", "sense": "a program the library offers", "default": "a favour"}],
                "freed": "the board's ranking made 'service' a favour; its own exception shows that ranking is not the only reading", "assignment": "We never cut a program without asking."}
    s["differance"] = {"signified": "the board's promise", "sign": "service", "unjustified_trust": "'never cut' trusts what counts as a service without asking",
                       "betrayal": "We never cut a service", "shows": "The promise holds only as far as the board's own use of the word 'service'."}
    s["second"] = {**HAPPY["second"], "derivation": "'We never cut a service' predicates a promise of itself while the board is the one deciding what counts as a service."}
    s["joint"] = {**HAPPY["joint"], "from_opposing": "We never cut a service"}
    s["global"] = {"thesis": STATE["thesis"], "claims": STATE["claims"], "terms": TERMS}
    s["local"] = local or {"uses": [{"span": "rule", "sense": "a standing commitment", "context_change": ""}]}
    s["whole"] = whole or {"contradictions": []}
    s["revise"] = {"answer": REVISED, "changed": [{"axis": "term_split", "evidence": "'Asset' as 'something valuable' is praise"}]}
    return s


def run(s, text=None):
    be = ReplayBackend(upgrade(s))
    res = Pipeline(be, failure_log=os.path.join(tempfile.mkdtemp(), "f.jsonl"), two_pass=True).run(text or F4["text"])
    return res, be


class Passages(unittest.TestCase):
    def test_short_text_is_not_split(self):
        self.assertEqual(twopass.passages(F3["text"]), [])
        self.assertEqual(twopass.passages("one sentence only."), [])

    def test_paragraph_passages_with_true_offsets(self):
        ps = twopass.passages(F4["text"])
        self.assertEqual(len(ps), 8)
        for p in ps:
            self.assertEqual(F4["text"][p["start"]:p["end"]], p["text"])
        self.assertEqual(ps, twopass.passages(F4["text"]))

    def test_headings_join_the_passage_they_head(self):
        ps = twopass.passages(F5["text"])
        self.assertEqual(len(ps), 8)
        self.assertTrue(ps[0]["text"].startswith("# The Ferry"))
        self.assertTrue(all(len(p["text"].split()) >= 70 for p in ps))

    def test_one_long_paragraph_is_cut_by_sentences(self):
        one = " ".join(f"Sentence number {i} says something about the ferry and its crew." for i in range(30))
        ps = twopass.passages(one)
        self.assertEqual(len(ps), 5)
        self.assertEqual(" ".join(p["text"] for p in ps), one)


class Digest(unittest.TestCase):
    def test_the_paired_claim_is_in_the_digest_beside_the_first(self):
        d = twopass.digest(F4["text"], [C1])
        self.assertTrue(any(C2 in n for n in d[0]["near"]), d)

    def test_unlocatable_quote_is_skipped_and_size_is_bounded(self):
        self.assertEqual(twopass.digest(F4["text"], ["not in the text at all"]), [])
        self.assertTrue(len(twopass.digest(F5["text"], [F5["text"][:60]] * 50, total_chars=1500)) < 50)

    def test_locate_tolerates_whitespace_and_case(self):
        self.assertIsNotNone(twopass.locate("a  b\nc", "A B C"))


class TermTable(unittest.TestCase):
    def test_shift_without_context_is_an_issue_and_with_context_is_not(self):
        a = {"p1": [{"span": "rule", "sense": "x"}], "p2": [{"span": "rule", "sense": "y"}]}
        _, issues = twopass.term_table(TERMS, a)
        self.assertEqual(len(issues), 1)
        b = {"p1": [{"span": "rule", "sense": "x"}], "p2": [{"span": "rule", "sense": "y", "context_change": "now the speaker is a carpenter"}]}
        self.assertEqual(twopass.term_table(TERMS, b)[1], [])

    def test_steady_term_has_no_issue(self):
        t, issues = twopass.term_table(TERMS, {"p1": [{"span": "rule", "sense": "x"}], "p2": [{"span": "rule", "sense": "x"}]})
        self.assertEqual((issues, t["rule"]), ([], {"p1": "x", "p2": "x"}))


class Validators(unittest.TestCase):
    def test_global(self):
        ok = {"thesis": "t", "claims": STATE["claims"], "terms": TERMS}
        self.assertEqual(global_validate({"text": F4["text"]}, ok), [])
        bad = {"thesis": "t", "claims": [{"quote": "invented", "role": "rule"}], "terms": [{"span": "rule", "senses": ["a", "a"]}]}
        self.assertEqual(len(global_validate({"text": F4["text"]}, bad)), 2)
        self.assertTrue(global_validate({"text": F4["text"]}, {"thesis": "t", "claims": [{"quote": C1, "role": "bogus"}], "terms": []}))

    def test_local_requires_listed_sense_or_other_with_context_and_every_present_term(self):
        c = {"state": STATE, "passage": {"id": "p1", "text": "The rule held."}}
        self.assertEqual(local_validate(c, {"uses": [{"span": "rule", "sense": "a standing commitment"}]}), [])
        self.assertTrue(local_validate(c, {"uses": [{"span": "rule", "sense": "an invented sense"}]}))
        self.assertTrue(local_validate(c, {"uses": [{"span": "rule", "sense": "other"}]}))
        self.assertEqual(local_validate(c, {"uses": [{"span": "rule", "sense": "other", "context_change": "carpentry"}]}), [])
        self.assertTrue(any("not reported" in e for e in local_validate(c, {"uses": []})))
        self.assertEqual(local_validate({**c, "passage": {"id": "p2", "text": "Nothing here."}}, {"uses": []}), [])

    def test_whole_needs_exact_quotes_and_a_reason(self):
        c = {"text": F4["text"]}
        self.assertEqual(whole_validate(c, {"contradictions": []}), [])
        self.assertEqual(whole_validate(c, {"contradictions": [{"a": C1, "b": C2, "why": "cut without asking"}]}), [])
        self.assertTrue(whole_validate(c, {"contradictions": [{"a": C1, "b": "made up", "why": "x"}]}))
        self.assertTrue(whole_validate(c, {"contradictions": [{"a": C1, "b": C1, "why": "x"}]}))
        self.assertTrue(whole_validate(c, {"contradictions": [{"a": C1, "b": C2, "why": ""}]}))


class ReviseAxes(unittest.TestCase):
    D = "The ferry is safe and the crew is well trained for it."

    def test_one_word_meaning_change_passes_with_a_declared_axis_and_fails_the_ratio(self):
        a = "The ferry is unsafe and the crew is well trained for it."
        self.assertTrue(revise_validate({"draft": self.D}, {"answer": a}))        # 0.97 ratio: still rejected without two_pass
        ok = {"answer": a, "changed": [{"axis": "position_changed", "evidence": "The ferry is unsafe"}]}
        self.assertEqual(revise_validate({"draft": self.D, "two_pass": True}, ok), [])

    def test_declared_change_must_be_quoted_from_the_new_answer_and_absent_from_the_draft(self):
        c = {"draft": self.D, "two_pass": True}
        a = "The ferry is unsafe."
        self.assertTrue(revise_validate(c, {"answer": a, "changed": [{"axis": "position_changed", "evidence": "made up"}]}))
        self.assertTrue(revise_validate(c, {"answer": self.D + " Also.", "changed": [{"axis": "position_changed", "evidence": "the crew is well trained"}]}))
        self.assertTrue(revise_validate(c, {"answer": a, "changed": [{"axis": "nonsense", "evidence": "The ferry is unsafe"}]}))
        self.assertTrue(revise_validate(c, {"answer": a}))
        self.assertTrue(revise_validate(c, {"answer": self.D, "changed": []}))


class Pipelines(unittest.TestCase):
    def test_default_pipeline_is_unchanged_by_the_new_steps(self):
        be = ReplayBackend(script())
        Pipeline(be, failure_log=os.path.join(tempfile.mkdtemp(), "f.jsonl")).run(HAPPY["frame"]["resisted_text"])
        self.assertFalse({"global", "local", "whole"} & {c["step"] for c in be.calls})

    def test_short_text_skips_the_passes_even_when_asked(self):
        res, be = run(long_script(), text=HAPPY["frame"]["resisted_text"])
        self.assertNotIn("global", {c["step"] for c in be.calls})
        self.assertNotIn("reading_state", res.record)

    def test_whole_text_run_stores_state_and_table_and_passes_the_checker(self):
        res, be = run(long_script())
        self.assertEqual(res.status, "ok", res.checker_fails)
        steps = [c["step"] for c in be.calls]
        self.assertEqual(steps.count("global"), 1)
        self.assertEqual(steps.count("local"), 8)
        self.assertEqual(steps.count("whole"), 1)
        self.assertEqual(res.record["reading_state"]["thesis"], STATE["thesis"])
        self.assertEqual(len(res.record["reading_state"]["passages"]), 8)
        self.assertEqual(res.record["term_issues"], [])
        self.assertEqual(res.record["contradictions"], [])
        assign = next(c for c in be.calls if c["step"] == "assign")["user"]
        self.assertIn("TERM TABLE", assign)
        whole = next(c for c in be.calls if c["step"] == "whole")["user"]
        self.assertIn(C2, whole)
        rev = next(c for c in be.calls if c["step"] == "revise")["user"]
        self.assertIn('"changed"', rev)

    def test_contradiction_found_over_the_whole_text_fails_c4_and_is_logged_as_no_reading(self):
        s = long_script(whole={"contradictions": [{"a": C1, "b": C2, "why": "the committee cut a line without asking"}]})
        res, be = run(s)
        self.assertEqual(res.failure, "FAIL_NO_READING")
        self.assertEqual(res.record["contradictions"][0]["b"], C2)
        self.assertFalse(res.record["consistency"]["C4"])
        later = [c["user"] for c in be.calls if c["step"] == "assign"][1]
        self.assertIn("Whole text contradicts the reading", later)

    def test_unstated_sense_shift_is_recorded_and_shown_to_the_open_step(self):
        loc = [{"uses": [{"span": "rule", "sense": "a standing commitment"}]}] * 4 + [{"uses": [{"span": "rule", "sense": "a ruler for measuring"}]}]
        res, be = run(long_script(local=loc))
        self.assertEqual(len(res.record["term_issues"]), 1)
        self.assertIn("p5", res.record["term_issues"][0])
        self.assertIn("p5=a ruler for measuring", next(c for c in be.calls if c["step"] == "open")["user"])

    def test_failed_global_pass_is_logged_and_the_single_pass_procedure_continues(self):
        s = long_script()
        s["global"] = {"thesis": "t", "claims": [{"quote": "nothing like it", "role": "rule"}], "terms": []}
        res, be = run(s)
        self.assertEqual(res.record["failure"], "FAIL_WHOLE_READ")
        self.assertNotIn("local", {c["step"] for c in be.calls})
        self.assertNotIn("whole", {c["step"] for c in be.calls})
        self.assertIn("answer", res.__dict__)

    def test_steps_are_registered(self):
        for k in ("global", "local", "whole"):
            self.assertIn(k, STEPS)


if __name__ == "__main__":
    unittest.main()
