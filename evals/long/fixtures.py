"""Annotated long-input fixtures with hand-written gold labels.

Markup in evals/long/fixtures/*.txt (stripped to give the plain text the pipeline sees):
  {{term:sense|text}}   one occurrence of a term in a given sense; gold sense label for that occurrence
  <<id|text>>           a claim; two claims with the same letter-and-digit family are a planted pair:
                        c1/c2 = a real contradiction (late claim contradicts early claim);
                        d1/d2 = decoys, similar in topic and consistent with the rule
Offsets are character offsets into the plain text. The loader is the single place that turns markup into gold.
"""
import re
from pathlib import Path

DIR = Path(__file__).resolve().parent / "fixtures"
NAMES = ["f1_sentence", "f2_paragraph", "f3_shift", "f4_contradiction", "f5_chapter"]      # invented, rising length
REAL = ["f6_real_morningstar_jfk", "f7_real_derrida_center"]                              # real deconstructive writing
_MARK = re.compile(r"\{\{([a-z]+):([a-z]+)\|(.*?)\}\}|<<([a-z]\d)\|(.*?)>>", re.S)


def load(name):
    """-> {'name', 'text', 'occurrences': [{term, sense, start, end}], 'claims': [{id, start, end}], 'conflicts': [[id, id]]}"""
    src = (DIR / f"{name}.txt").read_text(encoding="utf-8").rstrip("\n")
    out, occ, claims, pos = [], [], [], 0
    for m in _MARK.finditer(src):
        out.append(src[pos:m.start()])
        base = sum(len(x) for x in out)
        if m.group(1):
            body = m.group(3)
            occ.append({"term": m.group(1), "sense": m.group(2), "start": base, "end": base + len(body)})
        else:
            body = m.group(5)
            claims.append({"id": m.group(4), "start": base, "end": base + len(body)})
        out.append(body)
        pos = m.end()
    out.append(src[pos:])
    text = "".join(out)
    ids = {c["id"] for c in claims}
    conflicts = [["c1", "c2"]] if {"c1", "c2"} <= ids else []
    return {"name": name, "text": text, "occurrences": occ, "claims": claims, "conflicts": conflicts}


def load_all():
    return [load(n) for n in NAMES]


def load_real():
    return [load(n) for n in REAL]


def references():
    import json
    return json.loads((DIR / "references.json").read_text(encoding="utf-8"))


def senses_by_term(fx):
    out = {}
    for o in fx["occurrences"]:
        out.setdefault(o["term"], []).append(o["sense"])
    return out
