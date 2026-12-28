---
title: What contrastruct can borrow from Otherwise's way of working
status: design note v3 (holistic reading, text graph), nothing implemented beyond PR 5
---

Otherwise is not a dependency here. This note takes its habits, not its data. Otherwise's habit: put the structure in typed data,
make selection and validation code, call a model only for narrow judgments, and keep the evidence for each decision. The
current pipeline does the last two partly. It has no data model of its own.


# 0. The constraint: reading is holistic

A reading is of a paragraph or a whole text. What a word means, and which assignment is agreeable, depends on the rest of the text.
Any programmatic step that works span by span or sentence by sentence will either miss this or contradict it. Two kinds of check
are needed and must not be confused: local (this span is a verbatim quote, this sense is listed) and global (this assignment, held
everywhere in the text, still reads as a text). Code is good at the first. The second is a model judgment over the whole text,
and code can only make sure it is asked of the whole text and recorded.

## Where the pipeline as built is sentence-level in practice

Read from `steps.py` and `pipeline.py`; none of this has been run on a long input.

1. **One target, one binary, one hierarchy.** `frame` returns a single `target` quote; `distinction` and `hierarchy` return one pair and
   one privileged side. A document has many binaries, and the one carrying the argument may only show across sections.
2. **Second reading is capped at five sentences** and must share a run of words with the target. It cannot hold a document-level
   self-reference (a text that does what it says it condemns).
3. **`resisted_text` is one position**, a quote or one to three written sentences. A text with several positions, or one that changes
   position midway, has no place in the record.
4. **Open points are keyed by span string.** The same word at two places collapses into one open point, and the check is substring
   containment, so occurrences are indistinguishable. A text that uses "asset" in one sense on page 1 and another on page 9 cannot
   be represented, and the agreeable reading may need exactly that.
5. **Assignments multiply.** Enumeration (section 3) is the product of senses over open points. A page has dozens. Cap or prune, or
   the search is not a search.
6. **C4 ("no other sentence contradicts it") is the global test**, and today it is one model call over the full text with no
   guarantee it looks at the right sentences. At document length this is where silent failure is most likely.
7. **The `revise` check is a similarity ratio** against the plain draft. On a long answer a small edit passes it; a rewrite of a
   paragraph that changes nothing of substance also passes it.
8. **Cost and retries.** Each step re-sends the whole text. A full pass, with retries, grows linearly in text length per call.

## Baseline status (step 1 of the plan)

Fixtures and a baseline harness are in `evals/long/` (see its README). Structural probes confirm points 1, 4, 5, 7 and 8 above from the
code, deterministically: no occurrence identity, substring spans without offsets, one slot per binary and position, 6.2k to 62k characters sent per
pass, and a one-word meaning-changing edit rejected by the similarity check on every fixture from 99 words up. Points 2, 3 and 6 need a
live model and are not measured: the live baseline was NOT RUN (no model key).

# 0.1 Proposal for long inputs

Two passes, one persistent state:

~~~text
global pass   whole text: thesis and positions (list), main binaries (list, each with where it occurs), the sections, the terms that
              recur and whether their sense looks stable. One model call per list. Output: a reading-state record.
local passes  per passage (paragraph or section, split by code on blank lines or headings): the existing 15 steps, but fed the
              reading-state record, the passage, and the readings already fixed for terms it shares with earlier passages.
reconcile     code collects per-passage assignments. A term with the same span in two passages must carry the same sense, or the
              record says why the sense differs (a stated context change). Conflicts go to one whole-text model call (C4 at scale):
              "under this set of choices, does any passage contradict another?" Failures name the passages.
revise        one answer built from the passage records, with the declared-axes check (section 4), not a similarity ratio.
~~~

The reading-state record is the thing code owns: positions, binaries and occurrences with offsets, a term-to-sense table with the
passage where each sense was fixed, open conflicts. Occurrence ids (`o1@p3:120`) replace span strings as keys, so repeated words are
distinct, and the same-sense rule becomes a deterministic check on the table.

## Which Otherwise ideas break at this scale, and which still help

- Breaks: ranking by a single formula assumes candidates are independent pairs. Assignments in a text are coupled (choosing a sense in
  one place constrains others), so the rank step cannot score assignments one by one; it needs the table above and a global
  consistency call. The product enumeration also does not scale; use per-passage enumeration plus reconcile.
- Breaks: "a bridge is declared, so a pair is valid" has no analogue for a whole text; there is no cheap declared fact that makes a
  document reading valid.
- Still helps: typed rows with ids and offsets (section 2) and a load-time validator, which is more useful as texts get longer;
  closed lists; unknown is not zero (a passage that was not read is recorded as unread, never as consistent); per-decision
  evidence; golden records; and the intent rule (keep the original, change only what is named, check the named changes).

## How to test it

Build five fixtures of rising length from the existing sources, with a known answer you can check by hand:
a sentence (the current cases); a paragraph with one repeated term used in one sense; a paragraph where a term shifts sense midway
(the pipeline should produce two senses with a stated context change, or fail visibly); a two-page piece where a late sentence
contradicts an early agreeable reading (reconcile must catch it); a whole chapter. Measure, per fixture: whether open points keep
distinct occurrences, whether a seeded contradiction is caught, how many calls and tokens, how often `FAIL_*` fires, and whether the
revised answer cites passages. Run the current pipeline on all five first, as the baseline; it is expected to fail 3 and up for reasons
1 to 4 above. That baseline is what justifies the rewrite.

# 0.2 Candidate step G: a graph and vectors of the whole text

Idea (Az): build, automatically, a graph and vector index of the entire input before any reading. Assessment: worth building as an
**evidence generator that says where to look**, not as a judge of what anything means. It is the nearest thing in our setting to what
Otherwise does for concepts: ranked, deterministic, local evidence that a model may use or ignore, with every score recorded.

## Nodes and edges

~~~text
PASSAGE      a sentence or paragraph, with offsets (code splits on sentence and blank-line boundaries)
OCCURRENCE   one content-word token with its offset, its lemma, and a window of surrounding words
TERM         a lemma; owns its occurrences
CLUSTER      a group of one term's occurrences whose contexts embed close together: a candidate sense
CLAIM        a passage that asserts something (heuristic: declarative, not a question or quote), kept as a node so edges can attach

REPEATS      occurrence - occurrence, same lemma                          deterministic
SAME_USE     occurrence - occurrence, context cosine >= t                 embedding
SHIFT        occurrence - occurrence, same lemma, context cosine < t      embedding, a candidate sense change
NEAR         passage - passage, cosine of passage vectors                 embedding; also text distance as a separate column
CONTRASTS    passage - passage, adjacent with a discourse cue (but, however, yet, although, nevertheless)   deterministic, lexical
SUPPORTS     passage - passage, cue (because, therefore, so, since)       deterministic, lexical; not a proof of dependence
CANDIDATE_CONFLICT  claim - claim, NEAR and negation or antonym mismatch, or an NLI cross-encoder score   a candidate for a model to judge, never a verdict
~~~

## What the vectors give

- **Sense clustering across occurrences.** Embed each occurrence's window, cluster per term (seeded agglomerative, one threshold).
  This is the same kind of evidence as PR 5's SWOW clustering but from the text's own usage, not from general word associations, and it
  covers every term in the text rather than a dictionary's. It feeds the term-to-sense table (section 0.1) as an initial grouping that the
  model confirms or splits.
- **Where to look.** For the target claim or the agreeable assignment, rank passages by NEAR and CONTRASTS, so the whole-text pass and
  C4 see the passages most likely to bear on it first, in a digest, instead of the whole text re-sent at every step. This also cuts cost.
- **Contradiction candidates.** Top-k claim pairs by CANDIDATE_CONFLICT, shown to the C4 call.
- **Reconcile check.** Code compares the model's assignment to the clusters: same cluster but different senses assigned, or one sense
  assigned across a SHIFT, is flagged for the whole-text call. A flag is a question, not an error.

## What it cannot do

It finds where to look, not what a passage means. A context window embeds the topic of the window, so clusters often follow topic or
sentiment, not sense (the polarity problem already seen with SWOW clusters). Subtle shifts (asset as valuable versus as property,
both within one business paragraph) may not separate at all. Irony, quotation, and a sense carried by one distant sentence are
invisible. A high similarity between two claims is not a contradiction, and a contradiction can sit between low-similarity
passages. An agreeable reading is by definition a re-reading that the surface evidence does not favour, so evidence that follows the
surface reading is no guide to which reading to choose. Treat every edge as a question for the model.

## How to build it with local, deterministic tools

- Stdlib baseline, no dependencies: split, tokenise, lemma by suffix rules, TF-IDF vectors of windows, cosine, seeded agglomerative
  clustering, discourse-cue edges. Fully deterministic. Weak on sense, fine for repeats, cue edges and retrieval.
- Optional extra: a local sentence-embedding model (MiniLM-class, the family Otherwise's own vectors use), pinned by model hash, CPU only,
  vectors rounded before comparing and ties broken by id so a run is reproducible. Optional NLI cross-encoder for conflict candidates.
  Declared as an optional dependency, as Otherwise's data is; absent means the lexical baseline and a record that it was used.
- No model call per node. The language model is called only on the digest: a small number of calls, not one per occurrence.

## Otherwise-style ranked evidence

One formula per edge type, printed with its inputs, ties by id, unknown counted as nothing. For example a SHIFT candidate is ranked by
lemma frequency in the text, 1 - context cosine, and distance in the text; a conflict candidate by NEAR cosine, negation or NLI score, and
claim centrality. The record keeps the rank, the inputs and the verdict the model gave, so each edge can be audited and the formula tuned
against fixtures. As with Otherwise's novelty, a score is evidence, not proof.

## Testable fixture plan

Reuse the five length fixtures (section 0.1) and add gold labels by hand:

1. Planted term with two senses across paragraphs: gold sense for each occurrence. Metric: cluster agreement with gold (adjusted Rand
   index) for lexical and for embedding builds; the lexical build is the baseline to beat.
2. Planted topic shift with no sense shift (should not split) and planted sense shift with no topic shift (hard case). Metric: false split
   rate and miss rate.
3. Planted late contradiction of an early agreeable reading, plus decoys (similar but consistent claims). Metric: recall of the true pair
   in the top 5 candidates, and how many decoys outrank it.
4. Whole-text pass with and without the digest on the same fixtures: seeded-contradiction catch rate, calls, tokens, and
   `FAIL_*` rate.
5. Determinism: the same text twice gives byte-identical graphs; a different machine gives the same rounded values.
Decision rule, set before running: keep an edge type only if it beats the baseline on its fixture; drop the rest.

## Result of the stdlib build (step 3, `contrastruct/textgraph.py`, `evals/long/graph_eval.py`)

Decision rule applied as written above. Numbers are in `evals/long/graph-eval.json` (default parameters plus a grid); `tests/test_textgraph.py`
pins the verdicts.

~~~
sense clusters (context windows, TF-IDF, average link)   DROPPED from the default build. Mean ARI over the four multi-sense terms
                                                         (bank; asset and charge in f5; center in Derrida) is 0.05 at the default and
                                                         at most 0.07 on the grid where no single-sense term is falsely split. The one
                                                         setting that reaches 0.36 (window 15, t 0.1) falsely splits the one-sense
                                                         "asset" paragraph twice. On the real Derrida passage, ARI is about 0.
conflict scoring (negation parity x similarity)          DROPPED. It ties similarity alone on f4 (both rank 1 of 51) and misses the
                                                         f5 pair entirely, whose claims both carry two negations, so parity does not differ.
sentence retrieval (NEAR, TF-IDF cosine)                 KEPT, as `textgraph.nearest()`. From each claim, the paired claim ranks
                                                         1 and 1 of 28 sentences (f4) and 3 and 2 of 40 (f5), against a random expectation of 14 and 20.
cue edges (CONTRASTS, SUPPORTS)                          KEPT as lexical facts, unevaluated (no gold), not used in any digest.
occurrence list with offsets                             KEPT (deterministic; matches gold on every fixture).
~~~

Caveats that matter: eight fixtures, mostly written by the same hand that wrote the method, so the paired claims share words
("vote", "without asking") and retrieval by shared words is flattering; a real text will be harder. Any threshold tuned on these is tuned on the
test set (the grid is printed so this is visible). Nothing here shows embeddings would do better on senses; they are not tried and
should not be built until a held-out text shows the stdlib gap matters. What the result supports: use similarity retrieval to
build the digest for the whole-text consistency call (step 4), and leave sense identity to the model with the typed record
(step 2) as the place it is stored and checked. The determinism of the build is tested across hash seeds.

## Result of the two-pass build (step 4, `contrastruct/twopass.py`)

Built as section 0.1 proposed, behind `--two-pass`: global pass, per-passage local passes, code reconcile, one whole-text C4 call over a retrieval
digest, and a declared-axes check on `revise` (docs/pipeline.md, "Whole-text reading"). Two departures from the proposal, both forced by the
step 3 result: the digest comes from sentence retrieval only (sense clusters were dropped), and sense identity is left to the model, with code
checking only that a term's sense does not change between passages unless the model states a context change.

Status: mechanics tested by replay (146 tests); effect on a real model not measured, because no model key exists here. The first live comparison
to run, on f3 to f7 with and without the flag: does C4 name the planted c1/c2 pair on f4 and f5, does the term table flag the f3 and f5 shifts
without flagging f2, and how often does the whole-text call report a contradiction that is not there (the decoy pairs d1/d2 are the check).
Decide keep or drop each of the three steps on that, by the same rule as step 3.

## Recommendation on G

Yes, as an evidence layer, built in this order: typed record with occurrence ids (G's nodes are that table), then the stdlib graph
(repeats, cue edges, lexical retrieval) and its fixtures, then the optional embedding and NLI extras only if the stdlib build leaves
measurable gaps. It sits before the global pass and feeds the reading-state record. It does not replace the model's judgments and does
not make Otherwise a dependency.

# 1. Patterns worth borrowing

| Otherwise does | Contrastruct today | Proposal |
| --- | --- | --- |
| Typed rows (`id ROLE domain bridges`), one validated loader | A free-form JSON record checked at the end | A typed record: nodes and edges with ids, validated as they are written (section 2) |
| Closed taxonomy with one-line definitions; a bridge must be a listed id | Open-point senses and core values are free text | Closed lists for kinds of open point, kinds of hierarchy and kinds of core value; the model picks ids and the code rejects others |
| A pair is a candidate only if it shares a declared mechanism | A reading is accepted if the model says C2-C5 hold | A reading is a candidate only if every choice cites a span and a listed sense; code enumerates candidates (section 3) |
| One formula, ties broken by id, so output is reproducible | The model picks the first assignment that passes | Code ranks passing assignments by a stated rule |
| Unknown is never zero; missing evidence adds nothing | A missing field is a validator error or a default | Record `unknown` explicitly (for example no attestation found) and never count it as support or as failure |
| Evidence kept per decision | Trace keeps prompts and replies; the record keeps results | Each judgment stores who judged (model name, fresh or not), against what evidence |
| Golden files shared by every implementation | Replay scripts and a pilot | Golden records for the 21 cases, so a prompt or code change shows as a diff |
| Intent: preserve the original, never read dissatisfaction as direction, change one verified axis at a time, only explicit acceptance changes the baseline | Step 15 requires only that the answer differ (similarity under 0.97) | Revision claims must name which axes changed and code checks each claim against the text (section 4) |
| "Novelty is evidence, not proof" | The same model judges C2-C5, a known weakness | Say in the record when a judgment is same-model; allow a different judge model per step |

# 2. A contrastruct-native data model

Rows, like Otherwise's, one per fact:

~~~text
id <TAB> KIND <TAB> text-or-span <TAB> refs
t1   TARGET      "Our people are our greatest asset."
v1   VIEW        "Our people are our greatest asset."      t1
o1   OPEN_POINT  "asset"                                    v1
s1   SENSE       "something valuable"                       o1
s2   SENSE       "an owned item counted on a balance sheet" o1
a1   ASSIGNMENT  choices: o1=s1                             v1
r1   RESIDUE     "said: people matter; assumed: ownable"   t1
~~~

Code-checkable at load: spans are verbatim in their parent (C1), every SENSE has an OPEN_POINT, every ASSIGNMENT choice is a listed
SENSE (the "no added premise" mechanics of C3), ids unique. This is what `check_record.py` and the step validators already do in pieces;
the change is one schema, one loader, one place for the rules. The record the skill emits stays the same JSON; the rows are the
internal form and the trace.

# 3. A rank step: enumerate, judge, rank

Today the model proposes one assignment, is judged, and retried on failure (up to three). Instead:

~~~text
code   enumerate assignments: product of each open point's senses (cap, for example 64; prefer fewer changed spans first)
code   drop any that fail C1 or the listed-sense rule
model  one batch call: for each remaining assignment, agree true|false (under it, would you agree with the view?)
model  one batch call: C2, C3, C4 per surviving assignment, with reasons
model  fresh call: C5 on the top candidates only
code   rank survivors: score = fewest open points used, then fewest senses outside a plain dictionary sense, then id
code   FAIL_NO_READING only when the enumeration is exhausted, so a failure means "searched and found none"
~~~

Gains: "a consistent agreeable reading always exists" becomes a search that is either exhausted or not, which suits the no-decline rule
and the failure metric. The choice among several passing readings (which neither book covers) is reproducible and logged. Cost: more
tokens per run (batched, so a few calls, not many), and the model must still say which readings it agrees with. The rank rule
is a heuristic, like Otherwise's novelty formula, and must be tested, not assumed.

# 4. What must stay model-judged, and what can leave the model

Stays model-judged: whether a request is contested; the binary and its hierarchy; the second reading; the list of senses
(until an inventory exists); agreement; C2, C3, C4 and C5; the core value; the bridge and whether a vehicle's mechanism holds; the
revision itself. Code can reject malformed, unquoted, repeated, unchanged or out-of-list work. It cannot reject wrong work.

Can move to code or data: the schema and loader (section 2); candidate enumeration and ranking (section 3); the closed lists; step 15's
"did it change" test. Replace the similarity ratio with declared axes: the model states which of {term split, disagreement located,
premise surfaced, position changed} it did and quotes the new sentence; code checks the quote is in the answer and absent from the
plain draft. Sense inventory is the hard one: a checkable C2 needs a dictionary. WordNet is the obvious source and has its own
licence to read first; Otherwise ships WordNet only for its mechanism terms, so there is nothing to reuse.

# 5. Recommendation

0. First, before any of the below: write the five length fixtures and run the current pipeline on them (a test, not a rewrite). It
   tells us how far from holistic the pipeline actually is.
1. Keep PR 5 as an optional adapter. It is isolated (no Otherwise means `vehicle: null`), tested, and the vehicles are a bonus, not a premise.
2. Do next (first card option): the typed record and loader (section 2), with occurrence ids and offsets and a term-to-sense table, with closed lists for kinds of open point and core value. Smallest change, makes
   the rest possible, no prompt rewrite.
3. Then: the text graph, stdlib first (section 0.2), judged on its fixtures.
4. Then: two-pass reading (section 0.1), with enumerate-judge-rank (section 3) applied per passage, behind a flag, compared against the current loop on `cases.json` for failure rate and agreement.
5. Defer: sense inventory, per-step judge model, golden records (cheap, do alongside 2).
6. Not borrowing: history and vote-weighted selection (no repeated-use setting here) and the intent planner's multi-turn votes (the pipeline is one turn).
