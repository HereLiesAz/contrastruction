"""Free-teacher generation run (contrastruct/generate.py): checkpoint and resume, error rows, time budget, accept rates, few-shot hygiene, extra checks."""
import json
import re
import tempfile
import unittest
from pathlib import Path

from contrastruct import generate as g
from contrastruct.backends import BackendError
from contrastruct.pipeline import Pipeline
from contrastruct.steps import STEPS
from evals.seeds.loader import context
from .helpers import p7_deferral, p7_entendre

SMOKE = json.loads((Path(__file__).resolve().parent.parent / "evals" / "smoke" / "smoke_001.json").read_text(encoding="utf-8"))["records"]
REPLY = {"read": lambda r: {"reading": r["reading"]}, "distinction": lambda r: r["distinction"], "hierarchy": lambda r: r["hierarchy"],
         "entendre_words": lambda r: p7_entendre(r)["entendre_words"], "entendre": lambda r: p7_entendre(r)["entendre"],
         "differance": lambda r: {**r["differance"], **p7_deferral(r)}, "second": lambda r: r["second"], "residue": lambda r: {"residue": r["residue"]}}


class Teacher:
    """A stand-in model that answers each step from a smoke record, found by the target in the prompt. Not a judge of anything."""
    name = "stub"
    model = "stub-model"

    def __init__(self, broken=(), down=()):
        self.broken, self.down, self.systems, self.seen_targets = set(broken), set(down), [], set()
        self.by_target = {r["target"]: r["record"] for r in SMOKE}

    def complete(self, step, system, user):
        self.systems.append((step, system))
        self.seen_targets.add(user[user.find("TARGET:\n") + 8:][:60])
        i = user.find("TARGET:\n")
        tgt = next((t for t in self.by_target if user[i + 8:].startswith(t[:60])), None)
        if tgt in self.down:
            raise BackendError("connection refused")
        if tgt is None or (tgt, step) in self.broken:
            return "I cannot do that."
        out = REPLY[step](self.by_target[tgt])
        aim = re.search(r"^AIM: (hierarchy|reading)$", user, re.M)
        if step == "second" and aim:        # a teacher that does what the prompt asks for `undermines`
            out = dict(out, undermines=aim.group(1))
        return json.dumps(out)


def targets(n, **kw):
    return [{"id": "T%02d" % i, "text": SMOKE[i]["target"], "kind": SMOKE[i]["kind"], "source": SMOKE[i]["source"], "topic": "law_rules", **kw} for i in range(n)]


def go(ts, out, teacher=None, **kw):
    t = teacher or Teacher()
    return g.run(ts, lambda: Pipeline(t, max_retries=0), out, workers=kw.pop("workers", 1), **kw), t


class Run(unittest.TestCase):
    def test_accepted_rows_keep_the_seed_shape_and_pass_every_validator(self):
        with tempfile.TemporaryDirectory() as d:
            go(targets(3), d)
            rep = g.write_outputs(d)
            acc = [json.loads(x) for x in (Path(d) / "accepted.jsonl").read_text().splitlines()]
            self.assertEqual(len(acc), 3)
            for r in acc:
                c, rec = context({"target": r["target"], "record": r["record"]}), r["record"]
                self.assertEqual(r["status"], "unreviewed")
                for n, o in [("read", {"reading": rec["reading"]}), ("distinction", rec["distinction"]), ("hierarchy", rec["hierarchy"]),
                             ("differance", rec["differance"]), ("second", rec["second"]), ("residue", {"residue": rec["residue"]})]:
                    self.assertEqual(STEPS[n].validate(c, o), [], (r["id"], n))
            self.assertEqual(rep["overall"], {"n": 3, "accepted": 3, "rate": 1.0})

    def test_a_failed_step_is_rejected_with_its_failure_code_and_counted(self):
        with tempfile.TemporaryDirectory() as d:
            ts = targets(3)
            go(ts, d, Teacher(broken={(ts[1]["text"], "differance")}))
            rep = g.write_outputs(d)
            self.assertEqual(rep["overall"]["accepted"], 2)
            self.assertEqual(rep["failures"], {"FAIL_DIFFERANCE": 1})
            self.assertEqual(rep["first_try_valid_by_step"]["differance"], {"calls": 3, "valid": 2, "rate": 0.667})
            rej = [json.loads(x) for x in (Path(d) / "rejected.jsonl").read_text().splitlines()]
            self.assertEqual([r["id"] for r in rej], ["T01"])

    def test_resume_skips_decided_targets_and_does_not_call_the_model_for_them(self):
        with tempfile.TemporaryDirectory() as d:
            ts = targets(4)
            go(ts[:2], d)
            s, t = go(ts, d)
            self.assertEqual(s["decided_now"], 2)
            self.assertEqual(s["remaining"], 0)
            self.assertEqual(len(g.read_attempts(d)), 4)
            self.assertEqual(t.seen_targets, {x["text"][:60] for x in ts[2:]})

    def test_time_budget_stops_cleanly_and_a_later_run_finishes(self):
        with tempfile.TemporaryDirectory() as d:
            ts, now = targets(4), [0.0]

            def clock():
                now[0] += 10
                return now[0]
            s, _ = go(ts, d, budget_s=25, clock=clock)
            self.assertEqual(s["stopped"], "time budget spent")
            self.assertGreater(s["remaining"], 0)
            self.assertLess(s["remaining"], 4)
            s2, _ = go(ts, d)
            self.assertEqual(s2["remaining"], 0)
            self.assertEqual(len({r["id"] for r in g.read_attempts(d)}), 4)

    def test_a_transport_error_is_an_error_row_not_a_rejection_and_is_retried(self):
        with tempfile.TemporaryDirectory() as d:
            ts = targets(2)
            s, _ = go(ts, d, Teacher(down={ts[0]["text"]}))
            rows = {r["id"]: r for r in g.read_attempts(d)}
            self.assertEqual(rows["T00"]["status"], "error")
            self.assertEqual(rows["T01"]["status"], "accepted")
            self.assertEqual(g.summarize(d)["overall"]["n"], 1)      # the error is not in the accept rate
            s2, _ = go(ts, d)
            self.assertEqual(s2["decided_now"], 1)
            self.assertEqual(g.summarize(d)["overall"], {"n": 2, "accepted": 2, "rate": 1.0})

    def test_the_run_stops_when_the_server_keeps_failing(self):
        with tempfile.TemporaryDirectory() as d:
            ts = targets(8)
            s, _ = go(ts, d, Teacher(down={t["text"] for t in ts}))
            self.assertIn("stopped answering", s["stopped"])
            self.assertLess(len(g.read_attempts(d)), 8)

    def test_a_torn_last_line_from_a_killed_session_is_ignored(self):
        with tempfile.TemporaryDirectory() as d:
            go(targets(1), d)
            with (Path(d) / "attempts.jsonl").open("a") as f:
                f.write('{"id": "T09", "stat')
            self.assertEqual(len(g.read_attempts(d)), 1)

    def test_two_workers_write_every_target_once(self):
        with tempfile.TemporaryDirectory() as d:
            go(targets(6), d, workers=3)
            self.assertEqual(sorted(r["id"] for r in g.read_attempts(d)), ["T0%d" % i for i in range(6)])


class FewShot(unittest.TestCase):
    def test_only_fewshot_seeds_are_ever_shown(self):
        seeds = g.fewshot_seeds()
        self.assertEqual(len(seeds), 55)
        held = {r["target"] for r in json.loads(g.SEEDS.read_text(encoding="utf-8"))["records"] if r["split"] == "heldout"}
        self.assertTrue(held.isdisjoint({s["target"] for s in seeds}))

    def test_examples_go_in_the_system_prompt_and_differ_between_targets_but_not_between_steps(self):
        t = Teacher()
        fb = g.FewShotBackend(t, g.fewshot_seeds(), k=2)
        for r in SMOKE[:2]:
            for step in ("read", "hierarchy"):
                fb.complete(step, "SYS", "TARGET:\n" + r["target"] + "\nx")
        sysmsgs = [s for _, s in t.systems]
        self.assertTrue(all(s.startswith("SYS") and "EXAMPLE TARGET:" in s for s in sysmsgs))
        ex = lambda s: [l for l in s.splitlines() if l in {x["target"] for x in g.fewshot_seeds()}]
        self.assertEqual(ex(sysmsgs[0]), ex(sysmsgs[1]))
        self.assertNotEqual(ex(sysmsgs[0]), ex(sysmsgs[2]))

    def test_a_seed_is_never_shown_on_its_own_target(self):
        seed = g.fewshot_seeds()[0]
        fb = g.FewShotBackend(Teacher(), [seed], k=1)
        self.assertEqual(fb.pick("k", "TARGET:\n" + seed["target"]), [])

    def test_zero_shots_leaves_the_prompt_alone(self):
        t = Teacher()
        g.FewShotBackend(t, g.fewshot_seeds(), k=0).complete("read", "SYS", "TARGET:\nx")
        self.assertEqual(t.systems[0][1], "SYS")


class Checks(unittest.TestCase):
    def rec(self, i=0):
        return json.loads(json.dumps(SMOKE[i]["record"])), SMOKE[i]["target"]

    def test_clean_record_has_no_rejects(self):
        rec, tgt = self.rec()
        self.assertEqual(g.flags(tgt, rec, [])[0], [])

    def test_forbidden_wording_is_rejected(self):
        rec, tgt = self.rec()
        rec["second"]["text"] += " This refutes the text."
        self.assertEqual(g.flags(tgt, rec, [])[0], ["WORDING"])

    def test_a_copy_of_a_shown_example_is_rejected(self):
        rec, tgt = self.rec()
        self.assertEqual(g.flags(tgt, rec, [rec["reading"] + " extra"])[0], ["COPIED_EXAMPLE"])
        self.assertEqual(g.flags(tgt, rec, ["an unrelated sentence about something else entirely, and then some more words here"])[0], [])

    def test_short_betrayals_are_warnings_not_rejections(self):
        rec, tgt = self.rec()
        rec["differance"]["betrayal"] = " ".join(rec["differance"]["betrayal"].split()[:2])
        rejects, warns = g.flags(tgt, rec, [])
        self.assertEqual(rejects, [])
        self.assertIn("short_betrayal", warns)


class Targets(unittest.TestCase):
    def test_load_targets_checks_fields_and_duplicates_and_collapses_whitespace(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "t.jsonl"
            p.write_text(json.dumps({"id": "a", "text": "one\n\n two", "kind": "forum_claim"}) + "\n\n")
            self.assertEqual(g.load_targets(p)[0]["text"], "one two")
            p.write_text(json.dumps({"id": "a", "text": "x", "kind": "k"}) + "\n" + json.dumps({"id": "a", "text": "y", "kind": "k"}))
            with self.assertRaises(ValueError):
                g.load_targets(p)
            p.write_text(json.dumps({"id": "a", "text": "", "kind": "k"}))
            with self.assertRaises(ValueError):
                g.load_targets(p)

    def test_cli_runs_the_replay_backend_end_to_end_and_writes_the_outputs(self):
        with tempfile.TemporaryDirectory() as d:
            r = SMOKE[0]
            (Path(d) / "t.jsonl").write_text(json.dumps({"id": "A", "text": r["target"], "kind": r["kind"], "source": r["source"]}) + "\n")
            script = {k: REPLY[k](r["record"]) for k in REPLY}
            (Path(d) / "s.json").write_text(json.dumps(script))
            code = g.main(["--targets", str(Path(d) / "t.jsonl"), "--out", str(Path(d) / "out"), "--backend", "replay", "--script", str(Path(d) / "s.json"), "--fewshot", "0"])
            self.assertEqual(code, 0)
            for f in ("attempts.jsonl", "accepted.jsonl", "rejected.jsonl", "report.json", "report.md"):
                self.assertTrue((Path(d) / "out" / f).exists(), f)
            self.assertIn("1 accepted of 1", (Path(d) / "out" / "report.md").read_text())


if __name__ == "__main__":
    unittest.main()


class Heldout(unittest.TestCase):
    def test_heldout_targets_are_the_45_heldout_seeds_only(self):
        ts = g.heldout_targets()
        self.assertEqual(len(ts), 45)
        self.assertTrue(all(t["id"].startswith("HELD-") for t in ts))
        shown = {s["target"] for s in g.fewshot_seeds()}
        self.assertTrue(all(t["text"] not in {" ".join(x.split()) for x in shown} for t in ts))

    def test_agreement_with_itself_is_total_and_with_a_different_record_is_low(self):
        ref = {"HELD-" + r["id"]: r for r in json.loads(g.SEEDS.read_text(encoding="utf-8"))["records"] if r["split"] == "heldout"}
        ids = list(ref)
        with tempfile.TemporaryDirectory() as d:
            rows = [{"id": i, "status": "accepted", "record": ref[i]["record"], "kind": "x", "source": {}, "target": "t"} for i in ids[:10]]
            rows.append({"id": ids[10], "status": "accepted", "record": ref[ids[11]]["record"], "kind": "x", "source": {}, "target": "t"})
            (Path(d) / "attempts.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
            a = g.heldout_agreement(d)
            self.assertEqual(a["accepted"], 11)
            self.assertIn(a["betrayal_overlaps"]["n"], (10, 11))        # ten identical records agree; the swapped one almost never does
            self.assertGreaterEqual(a["same_label"]["n"], 10)
            self.assertEqual(a["same_undermines"]["n"] >= 10, True)

    def test_snapshots_are_written_mid_run(self):
        with tempfile.TemporaryDirectory() as d:
            ts = targets(4)
            g.run(ts, lambda: Pipeline(Teacher(), max_retries=0), d, workers=1, snapshot_every=2)
            self.assertTrue((Path(d) / "report.json").exists())


class StaleCheckpoint(unittest.TestCase):
    """A checkpoint from an earlier prompt (Colab, Drive) is moved aside and decided again; it never mixes into the report."""

    def rows(self, d):
        good = {"id": "NEW", "status": "accepted", "teacher": {"prompt_version": g.PROMPT_VERSION}, "record": {"entendre": {}}}
        old_acc = {"id": "OLD1", "status": "accepted", "teacher": {"prompt_version": "p6"}, "record": {}}
        old_rej = {"id": "OLD2", "status": "rejected", "teacher": {"prompt_version": "p7"}, "failure": "FAIL_DIFFERANCE"}
        err = {"id": "ERR", "status": "error", "teacher": {"prompt_version": "p6"}}
        (Path(d) / "attempts.jsonl").write_text("".join(json.dumps(r) + "\n" for r in (old_acc, good, old_rej, err)))

    def test_rows_from_other_prompts_are_moved_aside_not_deleted(self):
        with tempfile.TemporaryDirectory() as d:
            self.rows(d)
            self.assertEqual(g.quarantine_stale(d, log=lambda *_: None), 2)
            self.assertEqual({r["id"] for r in g.read_attempts(d)}, {"NEW", "ERR"})
            self.assertTrue((Path(d) / "attempts.stale-p6.jsonl").exists() and (Path(d) / "attempts.stale-p7.jsonl").exists())
            self.assertEqual(g.quarantine_stale(d, log=lambda *_: None), 0)

    def test_an_accepted_row_without_entendre_and_without_a_teacher_is_stale(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "attempts.jsonl").write_text(json.dumps({"id": "X", "status": "accepted", "record": {}}) + "\n")
            self.assertEqual(g.quarantine_stale(d, log=lambda *_: None), 1)
            self.assertTrue((Path(d) / "attempts.stale-unknown.jsonl").exists())

    def test_main_decides_the_quarantined_targets_again_and_the_report_is_one_prompt(self):
        with tempfile.TemporaryDirectory() as d:
            out, r = Path(d) / "out", SMOKE[0]
            out.mkdir()
            (out / "attempts.jsonl").write_text(json.dumps({"id": "A", "status": "accepted", "teacher": {"prompt_version": "p6"}, "record": {}}) + "\n")
            (Path(d) / "t.jsonl").write_text(json.dumps({"id": "A", "text": r["target"], "kind": r["kind"], "source": r["source"]}) + "\n")
            script = {k: REPLY[k](r["record"]) for k in REPLY}
            (Path(d) / "s.json").write_text(json.dumps(script))
            self.assertEqual(g.main(["--targets", str(Path(d) / "t.jsonl"), "--out", str(out), "--backend", "replay", "--script", str(Path(d) / "s.json"), "--fewshot", "0", "--limit", "5"]), 0)
            rep = json.loads((out / "report.json").read_text())
            self.assertEqual(rep["row_prompt_versions"], {g.PROMPT_VERSION: 1})
            self.assertNotIn("WARNING", (out / "report.md").read_text())
            self.assertIn("prompt_version: " + g.PROMPT_VERSION, (out / "report.md").read_text())

    def test_a_report_over_mixed_prompts_says_so_and_names_the_latest_teacher(self):
        rep = {"overall": {"accepted": 0, "n": 0, "rate": None}, "teacher": {"prompt_version": g.PROMPT_VERSION}, "prompt_version": g.PROMPT_VERSION,
               "seconds_per_target": 0, "by_kind": {}, "by_source_pool": {}, "by_topic": {}, "failures": {}, "first_try_valid_by_step": {},
               "by_label": {}, "undermines": {}, "flags": {}, "balance_warnings": [], "row_prompt_versions": {"p6": 20, g.PROMPT_VERSION: 20}}
        self.assertIn("WARNING: rows come from more than one prompt", g.render_report(rep))


class FirstTryFailures(unittest.TestCase):
    def test_the_report_tallies_first_try_failures_by_check(self):
        with tempfile.TemporaryDirectory() as d:
            row = {"id": "A", "kind": "k", "source": {}, "topic": "t", "target": "x", "status": "rejected", "failure": "FAIL_DIFFERANCE", "errors": [],
                   "step_calls": [{"step": "differance", "attempt": 0, "ok": False, "errors": ["loop must name both terms of the distinction; missing: 'a'", "betrayal is not an exact quote from the target; copy one"]},
                                  {"step": "differance", "attempt": 1, "ok": False, "errors": ["loop must name both terms of the distinction; missing: 'b'"]}]}
            (Path(d) / "attempts.jsonl").write_text(json.dumps(row) + "\n")
            rep = g.summarize(d)
            self.assertEqual(rep["first_try_failures_by_check"], {"differance: loop must name both terms of the distinction": 1, "differance: betrayal is not an exact quote from the target": 1})
