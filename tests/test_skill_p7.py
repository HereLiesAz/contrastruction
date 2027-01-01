"""The deconstruct and contrastruct skills (prompt p7): the worked examples pass the checker, the skills keep the method in one place, and
the checker's deconstruction mode rejects what p7 forbids."""
import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CHECK = ROOT / "skills" / "contrastruct" / "scripts" / "check_record.py"
DEC = ROOT / "skills" / "deconstruct"
EXAMPLES = DEC / "references" / "examples"
CON = ROOT / "skills" / "contrastruct"


def check(args):
    r = subprocess.run([sys.executable, str(CHECK), *map(str, args)], capture_output=True, text=True)
    return r.returncode, r.stdout


class DeconstructExamples(unittest.TestCase):
    names = ("speech-writing", "jfk", "narcissus-echo")

    def test_each_example_passes_the_deconstruction_checker(self):
        for n in self.names:
            code, out = check(["--deconstruct", EXAMPLES / (n + ".json"), EXAMPLES / (n + ".txt")])
            self.assertEqual((code, out.strip()), (0, "OK"), n + out)

    def test_the_target_is_the_source_text(self):
        for n in self.names:
            rec = json.loads((EXAMPLES / (n + ".json")).read_text(encoding="utf-8"))
            self.assertEqual(rec["target"], (EXAMPLES / (n + ".txt")).read_text(encoding="utf-8").strip())
            self.assertEqual((rec["schema"], rec["second_reading"]["undermines"]), ("p7", "hierarchy"))

    def breaks(self, mutate, expect):
        rec = json.loads((EXAMPLES / "jfk.json").read_text(encoding="utf-8"))
        mutate(rec)
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "r.json"
            p.write_text(json.dumps(rec))
            code, out = check(["--deconstruct", p, EXAMPLES / "jfk.txt"])
        self.assertEqual(code, 1, out)
        self.assertIn(expect, out)

    def test_no_entendre_is_rejected(self):
        self.breaks(lambda r: r.pop("entendre"), "entendre missing")

    def test_a_flat_enactment_is_rejected(self):
        self.breaks(lambda r: r["differance"].update(enactment="You are hiding something."), "enactment must be a test")

    def test_defers_to_must_be_the_demoted_term(self):
        self.breaks(lambda r: r["differance"].update(defers_to="country"), "defers_to must be the demoted term")

    def test_the_loop_must_name_both_terms(self):
        self.breaks(lambda r: r["differance"].update(loop="The line needs the speaker."), "loop must name both terms")

    def test_favored_and_unfavored_must_differ(self):
        self.breaks(lambda r: r["differance"].update(unfavored_succeeds=r["differance"]["favored_fails"]), "must differ")

    def test_a_betrayal_outside_the_text_is_rejected(self):
        self.breaks(lambda r: r["differance"].update(betrayal="give everything"), "betrayal not found")


class ContrastructExample(unittest.TestCase):
    def test_the_full_record_passes_the_checker(self):
        d = CON / "references" / "examples-p7"
        code, out = check([d / "speech-writing.record.json", d / "speech-writing.request.txt"])
        self.assertEqual((code, out.strip()), (0, "OK"), out)

    def test_the_replay_script_reproduces_a_passing_record(self):
        from contrastruct.cli import main
        import io
        d = CON / "references" / "examples-p7"
        with tempfile.TemporaryDirectory() as t:
            rec = Path(t) / "r.json"
            code = main(["--backend", "replay", "--script", str(d / "speech-writing.script.json"), "--record", str(rec),
                         (d / "speech-writing.request.txt").read_text(encoding="utf-8").strip()], out=io.StringIO(), err=io.StringIO(), stdin=io.StringIO(""))
            self.assertEqual(code, 0)
            self.assertEqual(check([rec, d / "speech-writing.request.txt"])[0], 0)


class SkillText(unittest.TestCase):
    def test_deconstruct_skill_carries_the_rules(self):
        s = (DEC / "SKILL.md").read_text(encoding="utf-8")
        self.assertTrue(s.startswith("---\nname: deconstruct\n"))
        for w in ("none found", "sense_a", "Otherwise", "stated, not resolved", "if, when, unless", "dissection, reduction, destruction or debunking",
                  "favored side fail", "defer", "Every text has a double entendre"):
            self.assertIn(w.lower(), s.lower(), w)
        self.assertLess(len(s.splitlines()), 80)

    def test_contrastruct_calls_on_deconstruct_instead_of_repeating_it(self):
        s = (CON / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("skills/deconstruct/SKILL.md", s)
        for k in ("favored_fails", "unfavored_succeeds", "betrayal_of_bias", "difference_seen"):
            self.assertNotIn(k, s, k)
        for w in ("only after", "differance", "freed", "not dissection", "common ground", "section 6"):
            self.assertIn(w, s.lower(), w)

    def test_the_two_skills_are_the_only_skills(self):
        self.assertEqual(sorted(p.name for p in (ROOT / "skills").iterdir() if p.is_dir()), ["contrastruct", "deconstruct"])
