import io
import json
import os
import tempfile
import unittest
from pathlib import Path

from contrastruct.cli import main
from contrastruct.util import REPO_ROOT, load_checker

from .helpers import HAPPY, REVISED, T1, script


def cli(argv, stdin=""):
    out, err = io.StringIO(), io.StringIO()
    code = main(argv, out=out, err=err, stdin=io.StringIO(stdin))
    return code, out.getvalue(), err.getvalue()


class Cli(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()
        self.script = os.path.join(self.d, "s.json")
        self.flog = os.path.join(self.d, "f.jsonl")

    def write(self, s):
        Path(self.script).write_text(json.dumps(s))

    def test_happy_prints_the_answer_and_exits_0(self):
        self.write(script())
        code, out, err = cli(["--backend", "replay", "--script", self.script, "--failure-log", self.flog, T1])
        self.assertEqual((code, out.strip(), err), (0, REVISED, ""))
        self.assertFalse(os.path.exists(self.flog))

    def test_stdin_record_and_trace_files(self):
        self.write(script())
        rec, tr = os.path.join(self.d, "r.json"), os.path.join(self.d, "t.json")
        code, out, _ = cli(["--backend", "replay", "--script", self.script, "--record", rec, "--trace", tr, "-"], stdin=T1)
        self.assertEqual(code, 0)
        record = json.load(open(rec))
        self.assertEqual(record["distinction"]["pair"], ["people", "assets"])
        trace = json.load(open(tr))
        self.assertEqual(trace[0]["step"], "_meta")
        self.assertTrue(any(t.get("step") == "second" and t["raw"] for t in trace))

    def test_record_passes_the_unmodified_checker_cli(self):
        import subprocess
        import sys
        self.write(script())
        rec = os.path.join(self.d, "r.json")
        src = os.path.join(self.d, "src.txt")
        Path(src).write_text(T1)
        cli(["--backend", "replay", "--script", self.script, "--record", rec, T1])
        r = subprocess.run([sys.executable, str(REPO_ROOT / "skills/contrastruct/scripts/check_record.py"), rec, src], capture_output=True, text=True)
        self.assertEqual((r.returncode, r.stdout.strip()), (0, "OK"), r.stdout)

    def test_json_and_visible_modes(self):
        self.write(script())
        code, out, _ = cli(["--backend", "replay", "--script", self.script, "--json", T1])
        j = json.loads(out)
        self.assertEqual((j["status"], j["answer"], j["failure"]), ("ok", REVISED, None))
        code, out, _ = cli(["--backend", "replay", "--script", self.script, "--visible", T1])
        self.assertIn("SECOND READING:", out)
        self.assertIn('OPEN: "asset" = something valuable / an owned item', out)
        self.assertTrue(out.strip().endswith(REVISED))

    def test_skill_failure_exits_2_and_still_answers(self):
        self.write(script(consistency={"C2": True, "C3": False, "C4": True, "why": "adds a premise"}))
        code, out, err = cli(["--backend", "replay", "--script", self.script, "--failure-log", self.flog, T1])
        self.assertEqual(code, 2)
        self.assertTrue(out.strip())
        self.assertIn("SKILL-FAILURE: FAIL_NO_READING", err)
        self.assertTrue(os.path.exists(self.flog))

    def test_backend_config_error_exits_3(self):
        old = os.environ.pop("ANTHROPIC_API_KEY", None)
        try:
            code, out, err = cli([T1])
        finally:
            if old:
                os.environ["ANTHROPIC_API_KEY"] = old
        self.assertEqual((code, out), (3, ""))
        self.assertIn("ANTHROPIC_API_KEY", err)

    def test_usage_errors_exit_4(self):
        self.assertEqual(cli(["--backend", "replay"], stdin="  ")[0], 4)
        self.assertEqual(cli(["--bogus"])[0], 4)

    def test_missing_otherwise_dir_continues_with_a_note(self):
        self.write(script())
        code, _, err = cli(["--backend", "replay", "--script", self.script, "--otherwise-dir", "/nope", T1])
        self.assertEqual(code, 0)
        self.assertIn("continuing without", err)


class Checker(unittest.TestCase):
    def test_loaded_checker_is_the_repos_check_record(self):
        mod = load_checker()
        self.assertTrue(str(mod.__file__).endswith("skills/contrastruct/scripts/check_record.py"))

    def test_checker_flags_a_fabricated_quote(self):
        rec = {"gate": "pass", "target": "Our people are our best asset."}
        self.assertTrue(any("target quote" in m for m in load_checker().run(rec, T1, T1)))


if __name__ == "__main__":
    unittest.main()
