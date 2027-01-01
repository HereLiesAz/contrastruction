"""Push a generation run's results to the repo without touching any existing branch.

    publish(out_dir, repo_dir, token)

Creates a NEW branch ``results/<stamp>`` from the clone's HEAD (code history kept), copies the run's files into
``runs/<stamp>/`` on it, commits and pushes that one branch. It never force-pushes and refuses to push to a name that
already exists on the remote, or to main/master. The token is sent in an HTTP header for the one push, not stored in the
remote URL, the git config or the output. Standard library only.
"""
import base64
import re
import shutil
import subprocess
import time
from pathlib import Path

REMOTE = "https://github.com/HereLiesAz/contrastruction"
FILES = ["accepted.jsonl", "rejected.jsonl", "attempts.jsonl", "report.json", "report.md", "targets.jsonl"]
PROTECTED = {"main", "master"}


def _git(repo, *args, header=None, check=True):
    cmd = ["git", "-C", str(repo)] + (["-c", "http.extraheader=" + header] if header else []) + list(args)
    r = subprocess.run(cmd, capture_output=True, text=True)
    if check and r.returncode:
        err = (r.stderr or r.stdout).strip()
        if header:
            err = err.replace(header.split(" ", 2)[-1], "***")
        raise RuntimeError("git %s failed: %s" % (args[0], err[-800:]))
    return r


def publish(out_dir, repo_dir, token, remote=REMOTE, stamp=None, branch=None):
    """Return the branch name pushed. Raises RuntimeError with a readable message on any refusal or failure."""
    out, repo = Path(out_dir), Path(repo_dir)
    if not token:
        raise RuntimeError("no GitHub token")
    if not (repo / ".git").exists():
        raise RuntimeError("%s is not a git clone" % repo)
    stamp = stamp or time.strftime("%Y%m%d-%H%M%S", time.gmtime())
    branch = branch or "results/" + stamp
    if not re.fullmatch(r"results/[A-Za-z0-9._-]+", branch) or branch in PROTECTED:
        raise RuntimeError("refusing branch name %r: results go to a new results/<stamp> branch only" % branch)
    header = "AUTHORIZATION: basic " + base64.b64encode(b"x-access-token:" + token.encode()).decode()
    if _git(repo, "ls-remote", "--heads", remote, "refs/heads/" + branch, header=header).stdout.strip():
        raise RuntimeError("branch %s already exists on the remote; not overwriting it" % branch)
    dest = repo / "runs" / stamp
    files = [f for f in FILES if (out / f).exists()]
    if not files:
        raise RuntimeError("nothing to publish: none of %s in %s" % (", ".join(FILES), out))
    _git(repo, "checkout", "-q", "-b", branch)
    dest.mkdir(parents=True, exist_ok=True)
    for f in files:
        shutil.copy(out / f, dest / f)
    if (out / "heldout").is_dir():
        shutil.copytree(out / "heldout", dest / "heldout", dirs_exist_ok=True)
    _git(repo, "add", "runs/" + stamp)
    _git(repo, "-c", "user.name=contrastruct-notebook", "-c", "user.email=noreply@users.noreply.github.com",
         "commit", "-q", "-m", "Results of free-teacher run " + stamp)
    _git(repo, "push", remote, "%s:refs/heads/%s" % (branch, branch), header=header)   # no --force, one explicit ref
    return branch
