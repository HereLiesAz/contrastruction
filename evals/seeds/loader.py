"""Stage 1 seed records: real web or public-domain targets with a hand-written deconstruction record each. See docs/seed-records.md."""
import json
from pathlib import Path

PATH = Path(__file__).resolve().parent / "stage1_seeds.json"
KINDS = {"pd_paragraph", "argument", "slogan", "corporate_text", "rule", "forum_claim", "blog_claim"}


def records():
    return json.loads(PATH.read_text(encoding="utf-8"))["records"]


def by_id(rid):
    return next(r for r in records() if r["id"] == rid)


def context(r):
    """The context dict the step validators in contrastruct/steps.py take, built from one seed record."""
    rec, t = r["record"], r["target"]
    return {"target": t, "target_text": t, "resisted_text": t, "reading": rec["reading"], "distinction": rec["distinction"],
            "privileged": rec["hierarchy"], "differance": rec["differance"], "second": rec["second"]}
