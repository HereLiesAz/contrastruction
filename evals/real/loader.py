"""Real deconstructive excerpts with annotations. See docs/real-examples.md.

as_fixture(entry) gives the shape evals.long.fixtures.load() returns, so pipeline and graph tests can take a real excerpt as input.
"""
import json
import re
from pathlib import Path

PATH = Path(__file__).resolve().parent / "examples.json"
MAX_WORDS = 60            # fair-use ceiling per excerpt; tests enforce it


def _data():
    return json.loads(PATH.read_text(encoding="utf-8"))


def examples():
    return _data()["examples"]


def moves():
    return set(_data()["moves"])


def by_id(example_id):
    return next(e for e in examples() if e["id"] == example_id)


def norm(s):
    """Whitespace-insensitive form used for verbatim checks against source text."""
    return re.sub(r"\s+", " ", s).strip()


def as_fixture(entry):
    text = entry.get("fixture_text", entry["excerpt"])
    return {"name": entry["id"], "text": text, "occurrences": [], "claims": [], "conflicts": []}


GOLD_PATH = Path(__file__).resolve().parent / "gold.json"


def gold():
    """{example id: hand-written step 3-6 record (reading, distinction, hierarchy, second) and, where the excerpt is step 9 material, an open-point set with an agreeable assignment}.
    This project's reading of the excerpt, not the author's. Tests feed it to the step validators and the pipeline."""
    return json.loads(GOLD_PATH.read_text(encoding="utf-8"))


OWN_PATH = Path(__file__).resolve().parent / "own.json"


def own():
    """The shared own position every gold excerpt is read against (Az: your own text is deconstructed separately, then the two are read against and with each other)."""
    return json.loads(OWN_PATH.read_text(encoding="utf-8"))
