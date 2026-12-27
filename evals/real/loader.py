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
