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

## Real deconstructive writing (added at Az's request)

~~~
f6_real_morningstar_jfk   Morningstar's own example sentence, "John F. Kennedy was not a homosexual."
f7_real_derrida_center    a 100-word excerpt of Derrida, "Structure, Sign, and Play" (1970 translation), on the center
~~~

`references.json` holds what a deconstruction stage should find, as verbatim strings:
- f6: Morningstar's worked example is the only complete deconstruction we hold: distinction (homosexual/heterosexual), privileged side
  (heterosexuality), and the second reading ("the text can be read as questioning the very assertion that it is making"), with his argument.
  `tests/test_long_fixtures.py` checks each string against `sources/How To Deconstruct Almost Anything.txt`.
- f7: the excerpt contains the self-undermining statement ("The center is not the center.") and the paradox the passage names. The
  gold senses of "center" (principle, which governs the structure; location, the middle of the totality) are **this project's hand
  labels, not Derrida's**. The Derrida text lives in project files, not the repo; the test checks the excerpt against it when present
  (`DERRIDA_TXT` or `/mnt/project-files/sources/`) and skips otherwise.

### What is still needed from Az (not held, so not quoted)

~~~
- A second Derrida passage with a worked reading of a text (for example the Rousseau reading in Of Grammatology, or "Plato's Pharmacy"),
  with title and the passage, so the second-reading stage has a reference that is Derrida's own reading of another text, not only a statement
  of his own thesis.
- Any published deconstructive reading of a short text (Culler, On Deconstruction, was named earlier and is unavailable): title, page, passage.
- Any one passage of a real deconstruction that Az trusts as good, to calibrate the stage against.
~~~

The text-graph step (step 3) is to be tested on f6 and f7 as well: for f7, the two senses of "center" in one 100-word passage are the
hard case of sense clustering (shared topic, different sense).

## Text graph evaluation (step 3)

~~~
python3 -m evals.long.graph_eval --grid --out evals/long/graph-eval.json
~~~

Applies the decision rule in `graph_eval.py` and records the result and the parameter grid. Outcome: lexical sense clustering and
negation-based conflict scoring did not beat their baselines and are off by default (`textgraph.build(..., experimental=True)` still
computes them); similarity retrieval did and is `textgraph.nearest()`. See `docs/programmatic-lessons.md`, "Result of the stdlib build".
