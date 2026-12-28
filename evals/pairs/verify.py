"""Check every catalog quote against its source text. Usage: python3 -m evals.pairs.verify
Sources: Morningstar essay and the Derrida lecture, from the project files (override with $MORNINGSTAR_TXT, $DERRIDA_TXT);
'examples:<id>' entries are checked against evals/real/examples.json. A missing source file is reported, not failed."""
import json
import os
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
MAX_WORDS = 40
SOURCES = {
    "morningstar": os.environ.get("MORNINGSTAR_TXT", "/mnt/project-files/How To Deconstruct Almost Anything.txt"),
    "derrida_ssp": os.environ.get("DERRIDA_TXT", "/mnt/project-files/sources/Derrida - Structure, Sign, and Play.txt"),
}


def norm(s):
    return re.sub(r"\s+", " ", s.replace("\ufeff", "")).strip().casefold()


def catalog():
    return json.loads((HERE / "catalog.json").read_text(encoding="utf-8"))["pairs"]


def quotes(entry):
    return [entry["quote"]] + [entry[k] for k in ("signified_quote", "sign_quote", "betrayal_quote") if entry.get(k)]


def check():
    """Return (problems, skipped_sources). Every quote of a verified entry must occur in its source and stay under MAX_WORDS."""
    ex = {e["id"]: e for e in json.loads((HERE.parent / "real" / "examples.json").read_text(encoding="utf-8"))["examples"]}
    problems, skipped, texts = [], set(), {}
    for e in catalog():
        if e["status"] != "verified":
            if e.get("quote"):
                problems.append(f"{e['id']}: unverified entry must carry no quote")
            continue
        src = e["source"]
        if src.startswith("examples:"):
            text = norm(ex[src.split(":", 1)[1]]["excerpt"])
        else:
            if src not in texts:
                p = Path(SOURCES[src])
                texts[src] = norm(p.read_text(encoding="utf-8")) if p.exists() else None
            text = texts[src]
            if text is None:
                skipped.add(src)
                continue
        for q in quotes(e):
            if len(q.split()) > MAX_WORDS:
                problems.append(f"{e['id']}: quote over {MAX_WORDS} words")
            if norm(q) not in text:
                problems.append(f"{e['id']}: not in {src}: {q[:60]}")
    return problems, sorted(skipped)


if __name__ == "__main__":
    probs, skipped = check()
    cat = catalog()
    print(f"{len(cat)} entries, {sum(e['status'] == 'verified' for e in cat)} verified; skipped sources: {skipped or 'none'}")
    for p in probs:
        print("PROBLEM:", p)
    raise SystemExit(1 if probs else 0)
