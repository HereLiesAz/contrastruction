---
title: Real deconstructive examples
status: first collection; 16 excerpts (13 from primary or quoted writing, 3 encyclopedia glosses), all string-checked against the text they came from
data: evals/real/examples.json (loader: evals/real/loader.py, tests: tests/test_real_examples.py)
---

# Real deconstructive examples

Short verbatim excerpts (60 words at most each, enforced by a test) from writing by Derrida and de Man, mapped to the step numbers in `skills/contrastruct/SKILL.md` section 1. They are for illustrating and testing the method, not a dependency of it. The mapping fields (`binary`, `privileged`, `move_note`, `steps`) are this project's reading, not the authors'. Morningstar's JFK example is already held as fixture `f6_real_morningstar_jfk`; Derrida's centre passage as `f7_real_derrida_center`.

## What is in it

| id | author, work | move | binary | steps |
|---|---|---|---|---|
| R01 | Derrida, Structure, Sign, and Play | aporia | inside/outside the structure | 4, 5, 6 |
| R02 | same | hierarchy exposure | coherence/contradiction | 5, 6, 7 |
| R03 | same | undecidable (two senses) | nature/culture | 4, 6, 9, 10 |
| R04 | same | second reading | nature/culture | 4, 6, 7 |
| R05 | same | binary inversion | engineer/bricoleur | 4, 5, 6 |
| R06 | same | supplement | presence/absence of the centre | 4, 5, 6 |
| R07 | Derrida, Différance | undecidable | active/passive | 4, 6, 9 |
| R08 | same | hierarchy exposure | presence/trace | 5, 6 |
| R09 | A. Bass, translator's note to Différance | supplement (double sense) | lack/excess | 9 |
| R10 | de Man, Semiology and Rhetoric | aporia | literal/figurative | 4, 5, 6, 9, 10 |
| R11 | same | self-reference | grammar/rhetoric | 6 |
| R12 | same | method statement | reader's reading/text's own | 6 |
| R13 | B. Johnson, as quoted by García Landa | self-reference | claim/undermining | 6 |
| R14 | Britannica, Deconstruction | method statement | primary/derivative | 6 |
| R15 | same | hierarchy exposure | speech/writing | 5, 6, 7 |
| R16 | same | method statement | what a text says/what it does | 4, 6 |

## Use for contrastruct

R03, R07, R09 and R10 double as step 9 material (open points): a term whose senses sit on opposite sides, so that the agreeable assignment (step 10) is a choice of sense with the words unchanged. R10's test sentence, "What's the difference?", is the cleanest case: two readings that exclude each other, both passing C1.

## Using it in tests

~~~python
from evals.real.loader import examples, by_id, as_fixture
fx = as_fixture(by_id("R10_whats_the_difference"))   # same shape as evals.long.fixtures.load()
~~~

Excerpts from the Derrida lecture are checked verbatim against `/mnt/project-files/sources/Derrida - Structure, Sign, and Play.txt` (or `$DERRIDA_TXT`) and skipped when it is absent. The web excerpts (R07 to R13) were string-checked against the page text on 2026-12-27; the sources are not stored in the repo, so the repo cannot re-check them.

## Use as evaluation input (gold records and tests)

`evals/real/gold.json` holds, for 11 of the 13 excerpts (R09 and R13 are a translator's note and a critic's quotation, not worked examples), a hand-written record of steps 3 to 6 (including differance, 5b, traced to a quote in the excerpt) and an open-point set with, per choice, the default the privileged side imposes, the agreeable sense that leaves it, and a `freed` sentence. It is this project's reading, not the authors'. `tests/test_real_gold.py` runs it:

- every gold step passes its step validator (`contrastruct/steps.py`), and a scripted pipeline run over each excerpt ends `ok` with no checker failures;
- seeded bad records on real text are rejected (wrong STATED label, side outside the pair, restated reading, span not in the text, sense not listed);
- the agreeable assignment changes only the chosen span (C1);
- the six lecture excerpts joined into one text split into six passages with true offsets, the text graph finds the terms the binaries turn on, and retrieval puts "The center is not the center." beside "the totality has its center elsewhere";
- `skills/contrastruct/references/examples.md` section 6 and the step index in `method.md` are generated from the data by `python3 -m evals.real.render` and a test fails when they drift.

What the run found, reported as skill findings and not hidden:

- Gold authoring was caught twice by the validators: a STATED label on terms the excerpt does not contain (R03), and a "second reading" whose only shared run with the target was attached to a closing quotation mark (R02). The second was a checker weakness: `_shingles` split on whitespace only, so `'coherence in contradiction'` did not match `coherence in contradiction`. **Fixed:** `_shingles` now strips edge punctuation and quotation marks (inner hyphens and apostrophes stay); regression test in `tests/test_pipeline.py`.
- A hand-written assignment dropped the excerpt's second sentence (R03). The new C1 test caught it.
- Retrieval finds nothing for a quote that sits in a one-sentence passage (R05 to R06, the supplement link). **Fixed:** `textgraph.nearest` tops up too-few word matches with the sentences adjacent to the quote (cosine 0.0), so the supplement sentence now appears beside R05's quote. Word matches still come first and are never displaced. The tests assert the fix.
- The pipeline and validators ran only against scripted replies. Whether a live model produces records like the gold on these excerpts is untested.

## Caveats

- **Page numbers are mostly missing.** The lecture copy has no page markers, and the Différance and de Man pages are web copies without them. Locators are descriptive. Fill in pages from the printed editions before quoting these in anything formal.
- **The de Man page is an excerpted reprint** (several passages with gaps), not the full essay. R12's adjacent sentence is cited elsewhere to *Allegories of Reading* p. 17; that is not confirmed here.
- **R09 is a translator's note**, not Derrida's. **R13 is a quotation seen through a critic**, evidence of Johnson's wording only; it is not a worked example.
- The Différance copy is the Bass translation, as posted on a course page. Its fidelity to the printed book is unchecked.

R14 to R16 are encyclopedic glosses (tier `secondary_quote`, 12 words at most), checked verbatim against `sources/Britannica - Deconstruction.txt` by a test. Evidence of the standard account, not worked readings; they are not in `gold.json`. Source notes and flagged wording: `sources/README.md`.

## What could not be reached

- **Barbara Johnson**: no full text of The Critical Difference, "Rigorous Unreliability", or her Poe reading was available; only the one quotation in R13.
- **Culler, *On Deconstruction***: lending-only; not readable. Nothing quoted.
- **Derrida, Of Grammatology (supplement/Rousseau), Plato's Pharmacy, Positions ("violent hierarchy", the double gesture)**: found only as scanned PDFs the browser could not read as text, or as summaries. Nothing quoted. These are the most useful next additions, and need page images or a text copy.
- **The crawler** (`azcamehere/otherwise-crawler`): read access worked and it was cloned. It is a bulk acquisition tool for open corpora (OpenAlex, Crossref, arXiv, Wikipedia, Gutenberg and others), run from GitHub Actions, and keeps no source text. It cannot target a named passage in a named book, and it could not be run from here. It was not used; the excerpts came from web pages read in the browser.
- The build container's network blocks most hosts, so pages were read through the desktop browser instead.
