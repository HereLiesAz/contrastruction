"""The free-teacher notebook stays runnable code: valid JSON, every code cell parses, and what it calls exists."""
import ast
import json
import unittest
from pathlib import Path

from contrastruct import generate, targets

NB = Path(__file__).resolve().parent.parent / "notebooks" / "contrastruct_free_teacher.ipynb"


class Notebook(unittest.TestCase):
    def cells(self):
        return json.loads(NB.read_text(encoding="utf-8"))["cells"]

    def test_code_cells_parse_and_have_no_magics(self):
        for c in self.cells():
            if c["cell_type"] == "code":
                src = "".join(c["source"])
                ast.parse(src)
                self.assertFalse(any(l.lstrip().startswith(("!", "%")) for l in src.splitlines()))

    def test_what_the_notebook_calls_exists(self):
        src = "".join("".join(c["source"]) for c in self.cells() if c["cell_type"] == "code")
        for name in ("generate.main", "contrastruct.targets", "generate.write_outputs"):
            self.assertIn(name, src)
        self.assertTrue(callable(generate.main) and callable(generate.write_outputs) and callable(targets.main))
        for flag in ("--targets", "--out", "--backend", "--workers", "--fewshot", "--limit", "--budget-hours", "--heldout"):
            self.assertIn(flag, src + "".join(open(generate.__file__).read()))

    def test_out_dir_is_absolute_and_subprocess_failures_show_stderr(self):
        src = "".join("".join(c["source"]) for c in self.cells() if c["cell_type"] == "code")
        self.assertIn(".resolve()", src)                       # OUT must survive os.chdir(REPO)
        self.assertIn("def run(", src)
        self.assertNotIn("check=True", src)                    # check=True raises a bare CalledProcessError without stderr

    def test_repo_path_is_absolute_and_a_missing_package_is_reported(self):
        src = "".join("".join(c["source"]) for c in self.cells() if c["cell_type"] == "code")
        self.assertIn('/content/contrastruction', src)        # a re-run starts inside the clone, so a relative REPO nests or misses it
        self.assertIn("def has_package(", src)
        self.assertIn("has no contrastruct/ package", src)   # both the stale-clone and wrong-REF paths say so

    def test_results_are_pushed_to_a_new_branch_never_main(self):
        src = "".join("".join(c["source"]) for c in self.cells() if c["cell_type"] == "code")
        self.assertIn("publish.publish(", src)
        self.assertIn("GITHUB_TOKEN", src)
        self.assertNotIn("--force", src)
        self.assertNotIn("git push", src)                      # only publish.py pushes, and only one new branch
        self.assertNotIn("checkout", src)

    def test_the_default_model_is_apache_licensed_and_named_in_the_doc(self):
        src = "".join("".join(c["source"]) for c in self.cells() if c["cell_type"] == "code")
        self.assertIn("Qwen/Qwen3-14B-AWQ", src)
        doc = (NB.parent.parent / "docs" / "free-teacher.md").read_text(encoding="utf-8")
        self.assertIn("Qwen/Qwen3-14B-AWQ", doc)
        self.assertIn("Apache-2.0", doc)


if __name__ == "__main__":
    unittest.main()
