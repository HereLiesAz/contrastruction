"""Check every catalog quote against its source text. Usage: python3 -m evals.pairs.verify
Sources: Morningstar essay and the Derrida lecture, from the project files (override with $MORNINGSTAR_TXT, $DERRIDA_TXT);
'examples:<id>' entries are checked against evals/real/examples.json. A missing source file is reported, not failed."""
import json
import os
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
MAX_WORDS = 40
QUOTES = str.maketrans({"\u2018": "'", "\u2019": "'", "\u201c": '"', "\u201d": '"'})   # curly quotes match straight ones
SOURCES = {
    "morningstar": os.environ.get("MORNINGSTAR_TXT", "/mnt/project-files/How To Deconstruct Almost Anything.txt"),
    "derrida_ssp": os.environ.get("DERRIDA_TXT", "/mnt/project-files/sources/Derrida - Structure, Sign, and Play.txt"),
    "aop": os.environ.get("AOP_TXT", "/mnt/project-files/sources/The Absurdity of Philosophy.txt"),
    "ys": os.environ.get("YS_TXT", "/mnt/project-files/you're stupid.txt"),
    "culler": os.environ.get("CULLER_TXT", "/mnt/project-files/sources/Culler - On Deconstruction.txt"),
}


def norm(s):
    s = s.replace("\ufeff", "").translate(QUOTES)
    return re.sub(r"\s+", " ", s).strip().casefold()


def catalog():
    return json.loads((HERE / "catalog.json").read_text(encoding="utf-8"))["pairs"]


def flags():
    """Passages in the books' own examples whose wording is dissection, destruction or debunking rather than Derrida's sense."""
    return json.loads((HERE / "catalog.json").read_text(encoding="utf-8")).get("flags", [])


def moves():
    """Culler's statements of the moves (reversal, displacement, supplement, undecidable): quotes only, no pair."""
    return json.loads((HERE / "catalog.json").read_text(encoding="utf-8")).get("moves", [])


def quotes(entry):
    return [entry["quote"]] + [entry[k] for k in ("signified_quote", "sign_quote", "betrayal_quote") if entry.get(k)]


def check():
    """Return (problems, skipped_sources). Every quote of a verified entry must occur in its source and stay under MAX_WORDS."""
    ex = {e["id"]: e for e in json.loads((HERE.parent / "real" / "examples.json").read_text(encoding="utf-8"))["examples"]}
    problems, skipped, texts = [], set(), {}
    for e in catalog() + flags() + moves():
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


def rows():
    """Sub-task row counts by split. Entries marked fit 'not_deconstruction' are described practices and are left out of the main counts."""
    from collections import Counter
    from .keys import key, split_of
    n = Counter()
    for e in catalog():
        if e["status"] != "verified" or e.get("fit") == "not_deconstruction":
            continue
        sp = split_of(key(e["pair"]))
        n[("IDENTIFY", sp)] += 1
        if e.get("privileged"):
            n[("PRIVILEGE", sp)] += 1
        if e.get("signified_quote") and e.get("sign_quote"):
            n[("SIGNIFIED", sp)] += 1
        if e.get("betrayal_quote"):
            n[("BETRAYAL", sp)] += 1
    return n


if __name__ == "__main__":
    probs, skipped = check()
    cat = catalog()
    print(f"{len(flags())} flagged passages, {len(moves())} Culler statements of the moves")
    print(f"{len(cat)} entries, {sum(e['status'] == 'verified' for e in cat)} verified; skipped sources: {skipped or 'none'}")
    from .keys import HELD_OUT, key
    keys = {key(e["pair"]) for e in cat}
    print(f"{len(keys)} pair keys, {len(keys & HELD_OUT)} held out")
    for sub in ("IDENTIFY", "PRIVILEGE", "SIGNIFIED", "BETRAYAL"):
        r = rows()
        print(f"  {sub}: train {r[(sub, 'train')]}, heldout {r[(sub, 'heldout')]}")
    for p in probs:
        print("PROBLEM:", p)
    raise SystemExit(1 if probs else 0)
