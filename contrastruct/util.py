"""Small helpers shared by the pipeline: text normalisation, JSON extraction, checker loading."""
import importlib.util
import json
import os
import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent


def norm(s):
    """Same normalisation check_record.py uses for quote matching."""
    return re.sub(r"\s+", " ", str(s)).strip().lower()


def contains(haystack, needle):
    return bool(norm(needle)) and norm(needle) in norm(haystack)


def sentences(s):
    return [x for x in re.split(r"(?<=[.!?])\s+", str(s).strip()) if x]


def extract_json(raw):
    """First JSON object in a model reply, tolerating prose and code fences around it. Raises ValueError."""
    dec = json.JSONDecoder()
    for m in re.finditer(r"\{", raw):
        try:
            obj, _ = dec.raw_decode(raw[m.start():])
        except ValueError:
            continue
        if isinstance(obj, dict):
            return obj
    raise ValueError("no JSON object in reply")


def load_checker():
    """Import skills/contrastruct/scripts/check_record.py by path (single source of truth for the checks)."""
    path = Path(os.environ.get("CONTRASTRUCT_CHECKER", REPO_ROOT / "skills/contrastruct/scripts/check_record.py"))
    spec = importlib.util.spec_from_file_location("check_record", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod
