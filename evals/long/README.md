# Long-input fixtures and baseline

Step 1 of the plan in `docs/programmatic-lessons.md` (sections 0 and 0.1): five inputs of rising length with hand-written gold labels,
and a baseline of the current pipeline on them.

~~~
f1_sentence       6 words    one open term
f2_paragraph     99 words    one term, one sense, repeated (should stay one reading)
f3_shift        130 words    "bank" in three senses across the paragraph (river, money, safekeeping), 7 occurrences
f4_contradiction 421 words   a rule stated early (c1) and broken late (c2); two consistent decoys (d1, d2)
f5_chapter       709 words   "asset" (balance, valuable) and "charge" (fee, duty, accusation) shifting by section; c1/c2 and d1/d2
~~~

Markup in `fixtures/*.txt`: `{{term:sense|text}}` marks one occurrence with its gold sense; `<<c1|claim>>` marks a claim.
`fixtures.py` strips the markup and computes character offsets, so the gold cannot drift from the text.
Do not rewrite a fixture without re-checking its gold; `tests/test_long_fixtures.py` pins offsets, planted senses and pairs.

## Running

~~~
python3 -m evals.long.baseline --out evals/long/baseline-structural.json
python3 -m evals.long.baseline --live --backend anthropic      # needs ANTHROPIC_API_KEY
~~~

## What the baseline is, and is not

- **Structural probes (run, deterministic, no model).** They show what the record and validators cannot represent or mis-judge at length:
  one open-point key per span string (7 occurrences of "bank" in 3 senses have one key, and two senses for one span are accepted with no
  occurrence id); substring matching with no offsets recorded; one binary, one hierarchy, one position per record; characters sent per
  full pass (6.2k for the sentence, 62k for the chapter, before retries, from 15 steps that each embed the text); and the
  `revise` similarity check rejecting a one-word edit that changes the meaning as "essentially identical" on every fixture of 99 words or more.
- **Live run: NOT RUN.** No model key was available when this was built (`ANTHROPIC_API_KEY` unset). The harness is written and tested
  against a synthetic result, and `--live` reports `NOT RUN` rather than substituting canned replies. The live baseline numbers
  (multi-sense terms captured with enough senses, whether the late contradiction surfaces, calls, characters sent, failure codes)
  are still to be measured. Until they are, nothing here says how a real model behaves on long input.
- Scores for the live run are heuristics: the late conflict counts as surfaced if five consecutive words of the late claim appear in the
  answer or record. It is a cheap detector, not a judgment.
