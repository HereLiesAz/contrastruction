"""Run second_reading_handoff on the five words of two_vectors.py.
The intended sense_b cue per word is the one used in PR 34; the script reports
whether Otherwise's candidates contained it and whether the BERT check finds a
second cloud. Writes handoff_results.json."""
import ast, json, re, sys
from pathlib import Path
import second_reading_handoff as h

here = Path(__file__).parent
src = (here / "two_vectors.py").read_text()
data = ast.literal_eval(re.search(r"^DATA = (\{.*?^\})\n", src, re.S | re.M).group(1))
SENSE_A = {"defer": ("postpone", "yield"), "echo": ("sound", "repeat"), "bank": ("money", "river"),
           "denial": ("refuse", "repression"), "see": ("perceive", "understand")}
out = {}
for w, (a, b) in SENSE_A.items():
    # sense A of the notebook is the first sense listed there; swap so sense_a is the original cue
    orig_is_A = data[w]["A"][0] and True
    res = h.handoff(w, a)
    sents = {k: data[w][k][1] for k in "AB"}
    if w == "bank":  # notebook lists river first; the model's sense_a here is money
        sents = {"A": data[w]["B"][1], "B": data[w]["A"][1]}
    res["intended_sense_b"] = b
    res["intended_in_candidates"] = b in [c["cue"] for c in res["candidates"]]
    res["bert_check"] = h.second_cloud(sents)
    out[w] = res
    print(w, "| sense_a", a, "| intended", b, "in candidates:", res["intended_in_candidates"],
          "| top:", [c["cue"] for c in res["candidates"]], "| bert:", res["bert_check"], file=sys.stderr)
(here / "handoff_results.json").write_text(json.dumps(out, indent=1))
