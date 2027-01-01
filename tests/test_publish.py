"""contrastruct/publish.py against a local bare repository: a new branch, code history kept, nothing overwritten."""
import subprocess
import tempfile
import unittest
from pathlib import Path

from contrastruct import publish as p


def git(*a, cwd=None):
    return subprocess.run(["git"] + list(a), cwd=cwd, check=True, capture_output=True, text=True).stdout.strip()


class Publish(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.TemporaryDirectory()
        d = Path(self.d.name)
        self.remote = str(d / "remote.git")
        git("init", "-q", "--bare", "-b", "main", self.remote)
        self.repo = d / "clone"
        git("clone", "-q", self.remote, str(self.repo))
        git("config", "user.email", "a@b.c", cwd=self.repo)
        git("config", "user.name", "t", cwd=self.repo)
        (self.repo / "code.py").write_text("x = 1\n")
        git("add", "-A", cwd=self.repo)
        git("commit", "-q", "-m", "code", cwd=self.repo)
        git("push", "-q", "origin", "HEAD:main", cwd=self.repo)
        self.out = d / "out"
        (self.out / "heldout").mkdir(parents=True)
        (self.out / "accepted.jsonl").write_text('{"id":1}\n')
        (self.out / "report.md").write_text("r\n")
        (self.out / "heldout" / "heldout_agreement.json").write_text("{}")
        self.main_sha = git("rev-parse", "main", cwd=self.remote)

    def tearDown(self):
        self.d.cleanup()

    def test_pushes_a_new_branch_keeps_main_and_code_history(self):
        b = p.publish(self.out, self.repo, "tok", remote=self.remote, stamp="t1")
        self.assertEqual(b, "results/t1")
        self.assertEqual(git("rev-parse", "main", cwd=self.remote), self.main_sha)           # main untouched
        self.assertEqual(git("rev-parse", "results/t1~1", cwd=self.remote), self.main_sha)   # code history is the parent
        files = git("ls-tree", "-r", "--name-only", "results/t1", cwd=self.remote).split()
        self.assertIn("code.py", files)
        self.assertIn("runs/t1/accepted.jsonl", files)
        self.assertIn("runs/t1/heldout/heldout_agreement.json", files)

    def test_never_overwrites_an_existing_branch(self):
        p.publish(self.out, self.repo, "tok", remote=self.remote, stamp="t1")
        git("checkout", "-q", "main", cwd=self.repo)
        with self.assertRaisesRegex(RuntimeError, "already exists"):
            p.publish(self.out, self.repo, "tok", remote=self.remote, stamp="t1")

    def test_refuses_protected_and_odd_branch_names_and_missing_token(self):
        for b in ("main", "master", "results/../main", "other/x"):
            with self.assertRaisesRegex(RuntimeError, "refusing branch"):
                p.publish(self.out, self.repo, "tok", remote=self.remote, branch=b)
        with self.assertRaisesRegex(RuntimeError, "no GitHub token"):
            p.publish(self.out, self.repo, "", remote=self.remote)

    def test_nothing_to_publish(self):
        with tempfile.TemporaryDirectory() as e, self.assertRaisesRegex(RuntimeError, "nothing to publish"):
            p.publish(e, self.repo, "tok", remote=self.remote, stamp="t2")


if __name__ == "__main__":
    unittest.main()
