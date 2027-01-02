"""Writes docs/teacher-prompt-p7.md: the prompt the teacher model sees at each step of prompt p7, rendered from steps.py with a
worked context, so the document cannot drift from the code (tests/test_p7.py compares the two).

    python -m contrastruct.promptdoc --write     # regenerate the file
    python -m contrastruct.promptdoc --check     # exit 1 when the file is stale
"""
import argparse
import json
import sys
from pathlib import Path

from . import steps as S

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "teacher-prompt-p7.md"
SEED = ROOT / "evals" / "seeds" / "p7_seeds.json"
SEED_ID = "S10_keep_calm_carry_on"

INTRO = """\
---
title: The p7 teacher prompt
status: generated from contrastruct/steps.py (python -m contrastruct.promptdoc --write); the tests fail when it is stale
source: Az, 2027-01-01, thread "Align differance step with double meaning"
---
# The p7 teacher prompt (as revised in p8)

The teacher model is asked one step at a time. Every step gets the same system prompt, one step prompt, and (with `--fewshot`) worked
examples from `evals/seeds/p7_seeds.json` for the steps that changed. This file shows each of them as the model receives them, on one
worked target. Nothing here is a second copy: it is printed from the code.

## In plain words

1. **Every text has a double entendre, and every text yields a deferral.** Nothing returns "none found". A miss is a failed record, not an outcome.
2. **Start with the entendre (2a).** The model fixes `sense_a`, the original sense the reading uses. Otherwise is then called on every record, on those words, and returns candidate second senses. The model builds `sense_b` on one of them (and names it in `bridge`) or on its own (`bridge` empty). Otherwise is optional for a record to be valid.
3. **Differance is differ and defer (5b).** The terms differ. The favored one is favored by the reader's bias. Some reading, with any claims at all, makes the favored side fail and the unfavored side succeed (`favored_fails`, `unfavored_succeeds`, both from the same reading). To see that, the reader has to betray their own bias for the favored side (`betrayal_of_bias`), which shows the difference (`difference_seen`) and forces a deferral to the demoted term (`defers_to`).
4. **The loop is stated, not resolved (`loop`).** The device that forces the deferral comes out of the opposition it undoes. Both terms are named.
5. **The enactment is a test to the reader (`enactment`)**: if, when, unless. Never "you are ...".
6. **Any reading will do (`failing_reading`)**, stock readings included, provided the favored side fails and the unfavored side succeeds under it. `basis` (TEXT, CONTEXT, SUPPOSED) only says where its claims come from.
7. **Deconstruction is not dissection, reduction, destruction or debunking.** The favored side stays available; it stops being self-sufficient. The second reading is derived from the deferral and always undermines the hierarchy.

## Input format for the Otherwise candidates

The prompt lists one candidate sense per line. Two shapes are accepted: the pipeline's clusters of associates (`{word, members}`), and the rows that
`notebooks/two_vectors/second_reading_handoff.py` prints under `candidates` (`{cue, novelty, path, ...}`). `bridge` must be one of the listed associates or cues, or empty. Not wired yet: that script wants a one-word cue for `sense_a`, and the record's `sense_a` is a phrase, so the pipeline still calls the cluster adapter (`contrastruct/otherwise.py`).
"""


def _ctx():
    s = next(r for r in json.loads(SEED.read_text(encoding="utf-8"))["records"] if r["id"] == SEED_ID)
    r, t = s["record"], s["target"]
    e = r["entendre"]
    return {"target": t, "target_text": t, "reading": r["reading"], "distinction": r["distinction"], "privileged": r["hierarchy"],
            "entendre_a": {"words": e["words"], "sense_a": e["sense_a"]}, "sense_b": e["sense_b"], "differance": r["differance"],
            "second": r["second"], "ow_candidates": []}


def render():
    c = _ctx()
    out = [INTRO, "## System prompt (every step)\n\n~~~\n" + S.SYSTEM + "\n~~~\n", f"## Worked target\n\n~~~\n{c['target']}\n~~~\n"]
    steps = [("read", "Step 1, reading", c), ("entendre_words", "Step 2a, the double entendre: the model fixes sense_a", c),
             ("entendre", "Step 2a, sense_b (no Otherwise candidates)", c),
             ("entendre", "Step 2a, sense_b (with pipeline clusters)",
              {**c, "ow_candidates": [{"word": "Keep", "members": ["hold", "store", "guard", "conceal"]}, {"word": "Calm", "members": ["quiet", "sea", "still"]}]}),
             ("entendre", "Step 2a, sense_b (with second_reading_handoff.py rows)",
              {**c, "ow_candidates": [{"cue": "conceal", "novelty": 0.71, "path": "keep > hide > conceal"}, {"cue": "store", "novelty": 0.44, "path": "keep > store"}]}),
             ("distinction", "Step 3, the distinction (hinted by the two senses)", c), ("hierarchy", "Step 4, the hierarchy", c),
             ("differance", "Step 5b, differance: differ and defer", c), ("second", "Step 6, the second reading, derived from the deferral", c),
             ("residue", "Step 7, the residue", c)]
    for sid, title, ctx in steps:
        out.append(f"## {title}\n\nstep id `{sid}`\n\n~~~\n{S.STEPS[sid].user(ctx)}\n~~~\n")
    return "\n".join(out)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args(argv)
    text = render()
    if a.write:
        OUT.write_text(text, encoding="utf-8")
        return 0
    if a.check:
        ok = OUT.exists() and OUT.read_text(encoding="utf-8") == text
        print("teacher prompt doc is current" if ok else "teacher prompt doc is stale: run python -m contrastruct.promptdoc --write")
        return 0 if ok else 1
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
