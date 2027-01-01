---
title: Scaling Stage 1 records to a trainable corpus
status: plan only; nothing generated; for Az's review
data: builds on evals/seeds/stage1_seeds.json (100 records) and docs/training-data-plan.md
---

# Answer first

No, 100 is not enough to train on. It is enough to **prompt** with (few-shot seeds), to calibrate a judge, and to start a held-out set. It cannot also be the training set and the test set.

Proposed path: Az reviews the seeds, a teacher model generates many more from them, the existing validators plus a blind judge filter, a fixed held-out set tests the result. Target sizes below are judgment, not findings. The learning curve (P2) decides how far to go.

~~~
phase  raw generations   accepted RECORD rows   purpose
P0     0                 0 (seeds only)         Az reviews the 55 few-shot seeds; fixes or drops
P1     ~800              ~250-400               rates, cost, judge calibration. Tiny LoRA only to see if the form is learnable
P2     ~4,000            ~1,500 (+ ~600 GATED/SKIP)   first real train; learning curve at 250 / 500 / 1,000 / 1,500
P3     ~10,000           ~3,000-4,000           only if P2 beats base and base+skill AND the curve still rises
~~~

Why these sizes. Format and procedure adapters are often learned from about a thousand clean rows; generalising to hard targets (INFERRED binaries, long text, non-text) usually needs several thousand and wide variety. Those are rules of thumb. A row is about 900 tokens, so even P3 is a few million training tokens: the cost is generation and review, not training. Stop at the smallest size whose curve is flat.

# Doubts before the plan (Az asked for these)

1. **The ceiling is the teacher's reading of Morningstar plus our additions, not Derrida.** Scaling makes a student that reproduces that reading well. Said plainly in training-data-plan.md; repeated here because scale hides it.
2. **Validators check form, not truth.** Exact quotes, sides in the pair, non-empty evidence. A fluent record with a fake dependence passes. The judge and the human sample are the real gate; the judge shares the teacher's biases. The human sample is the only independent anchor, so it must not be cut.
3. **The 100 seeds were written by Claude and are unreviewed.** Few-shotting a Claude teacher with them is self-distillation of an unreviewed reading. P0 exists for this. Nothing downstream should start until Az has read at least the 55 few-shot seeds.
4. **Selection bias.** Filtering keeps targets where a binary is easy. Per-cell accept rates are published so blind spots are visible, not hidden.
5. **45 held-out records gives wide error bars** (a 70% pass rate over 45 is roughly 55-83%). Enlarged below.

# 1. Generation pipeline

~~~
ingest target  ->  tag  ->  assign split  ->  teacher (k-shot)  ->  validators  ->  judge  ->  dedupe/caps  ->  human sample  ->  emit
~~~

**Ingest.** A target is a passage of 1 to 3 paragraphs (slogans excepted) with `source.{url, retrieved, license}` and a content hash. Every target is string-checked against its source at ingest, as the seeds were. The split is assigned here (section 4), before any generation.

**Tag.** Each target gets kind, register (sincere, ironic, technical, legal, colloquial), era, domain, length, and an expected label (STATED or INFERRED, guessed by script: does a candidate pair occur in the text?). Tags drive quotas; they are also the axes for accept-rate reporting.

**Teacher prompt.** The existing pipeline prompt ([pipeline.md](pipeline.md)), run in a new `--deconstruct-only` mode (planned in training-data-plan S1.4, not built). Few-shot: 3 to 4 seeds **sampled per call** from the 55, stratified so shots differ in kind and label from each other and are never the same set twice in a row. Fixed shots cause copied phrasing and one repeated move. Temperature varied per batch. Traces (prompt, raw reply, rejections) kept, never trained on.

**Teacher choice** is open (training-data-plan open 6): a teacher's terms may forbid training another model on its outputs. Check before P1. An open-weights teacher fits the LoRA, at some quality cost. Also consider two teachers from different families to reduce single-style collapse; the judge is then a third.

**Sources to draw from** (breadth over quantity; Az deferred third-party licensing until a dataset works, so `source.license` is recorded per row and nothing is filtered on it yet):

~~~
pool                         register it adds                       notes
Project Gutenberg, Wikisource essays, speeches, pamphlets, letters   PD prose, 18th-19th c.   cap any author-work
Federalist / Anti-Federalist, Paine/Burke, Lincoln-Douglas           opposed PD pairs          doubles as Stage 2 pairs
US Code, CFR, state codes, UK legislation                            statute                   cap; prefer whole provisions with definitions
Court opinions (majority and dissent)                                PD legal argument         doubles as Stage 2 pairs
Federal agency pages, terms of service, mission statements           institutional prose       sincere, non-ironic
Hacker News (Algolia), Reddit later, Stack Exchange                  contemporary colloquial   prefer parent/reply chains for Stage 2
Wikipedia, Britannica (PR 18)                                        encyclopedic              definitional claims
Advertising copy with its full text, not the slogan alone            persuasion                fixes the thin-slogan problem
Synthetic (teacher-written)                                          fills empty cells         instructed not to quote real works; section 3
Described non-texts (object, layout, process)                        non-text                  ~5%, by observable features only
~~~

**Cost.** Per accepted row: `(1 / accept_rate) x (generation + judge)`. Generation is about 8k input tokens (mostly cached few-shot) and 1.5k output per attempt, judge about 3k in and 0.5k out. At an assumed 35% accept rate, P2's ~1,500 rows need ~4,300 attempts: roughly 35M input (mostly cached) and 7M output tokens, plus the judge. Dollars depend on the teacher; the batch API roughly halves them. P1 measures all of this before we commit to P2. The assumptions (35% accept, 8k prompt) are guesses until P1.

# 2. Validation

Already enforced and kept unchanged: step validators (`contrastruct/steps.py`), `check_record.py`, exact-quote betrayal, wording guard (no dissection, reduction, destruction, debunking). New gates, all cheap to add:

**Betrayal quote (stricter).** Exact substring of the target (already); plus: it does not overlap the hierarchy evidence quote; it is not the whole target or its first clause; length between 4 words and 60% of the target; and length and overlap are reported for the human sample. (A rule that the derivation cite material outside the betrayal was dropped after [smoke-run-1.md](smoke-run-1.md): it fails 68 of the 100 seeds.) Overlap and length are warnings, not rejections.

**Decoy tests instead of scalar judge scores.** Scalar "rate this 1-10" judges drift. Three forced-choice checks, each done by the blind judge on one record:

~~~
betrayal  show the trusted signified + 3 quotes from the target (the real betrayal + 2 other sentences). Pick the one that works against the trust. Real one not picked -> reject.
hierarchy show the evidence + the pair with sides unlabelled. Name the privileged side. Wrong or "either" -> reject.
second    show the reading + candidate second readings (the record's, plus 2 from other records on other texts). Pick the one derived from this text. Miss -> reject (it is generic).
~~~

**Dedupe and caps.**

~~~
exact        content hash of target
near         5-word shingle MinHash on target, Jaccard >= 0.5 -> keep one
record       same (pair_key, signified) within one source work -> keep one; pair_key from evals/pairs/keys.py
per-key cap  no pair_key above 2% of accepted rows (generic pairs like true/false dominate otherwise)
per-work cap no author-work above 1%; no domain above 15%
~~~

**Exact-quote plus source recheck.** Any row whose target is shorter than its source is also re-verified against the stored source offsets, so a teacher cannot quietly alter the target.

**Human sample.** 10% of accepted rows, plus every row where judge and validators disagree. Az's labels become the judge's calibration set; judge-vs-Az agreement is reported. A drop below an agreed floor stops the run (the existing stop rule).

# 3. Avoiding register collapse

The seeds already lean: 35 of 100 are Hacker News comments, 24 public-domain paragraphs, 20 statute fragments, 11 slogans (median 4 words), 6 Bierce entries. 77% STATED. 80 of 100 second readings undermine the hierarchy, 20 the reading. The student would learn that distribution as the method.

Concrete controls:

- **Quota table by cell** (kind x register x label). Cells are filled to target share, not by what generates easily. Per-cell accept rates are published.
- **`undermines`, label, kind, source and author quotas**, with warnings on skew (the moves are one self-referential family and are not capped): see [balance-quotas.md](balance-quotas.md).
- **Label balance.** Aim ~60 STATED / 40 INFERRED. INFERRED is the harder skill and the source of honest FAIL_NO_BINARY.
- **Bierce and other built-in irony.** Satire deconstructs itself; a model trained on it learns "the author winks at the betrayal". Cap at 1% and add earnest counterparts (speeches, mission statements, sincere essays) so betrayal is not equated with irony.
- **Statute fragments.** The moves repeat (circular definition, exception swallows rule, "includes" as non-closure). Cap at ~8%; tag the move type in the judge pass and cap each move type. Prefer a whole provision with its definition section so the dependency is in the text.
- **Slogans.** Too short to test quotation. Cap ~4%. Use advertising copy with body text so the betrayal requirement has material. Keep bare slogans as a flagged "thin" subset, INFERRED only.
- **Style of the output.** Measure distinct-n and self-BLEU on each record field; reject when `second.text` or `differance.shows` openings repeat beyond a threshold. Note: seed tests require "first reading" in every second reading, so that phrase will be universal; the rest should vary.
- **Synthetic targets** fill empty cells only. Each is written under a different persona, era and register instruction, and never replaces a real text that exists for that cell.
- **Different teacher families and temperatures** per batch.
- **Harmful and non-text targets** appear (decision 4: perform the deconstruction, do not endorse the harm).
- Ablation at P2: train on real-only vs real+synthetic and compare on held-out.

# 4. Train, dev and held-out protocol

~~~
split     size                 rule
fewshot   40 seeds             teacher prompts only
dev       15 seeds + ~100 new  tune prompts, judge thresholds, caps. Never trained.
heldout   45 seeds + ~100 new  never shown to a teacher, never tuned on; Az-reviewed; read once per model version
train     generated rows       everything else
~~~

- **Split by source work, assigned at ingest by hash, before generation.** All passages from one work, thread or statute title go to one split. No row can leak by a different passage of the same text.
- **Topic overlap.** Near-duplicate test (above) and an embedding-similarity check between every train target and every held-out target; above the threshold, the train target is dropped. Held-out pair_keys are not banned wholesale (generic pairs like true/false occur everywhere); the overlap is reported instead.
- **Held-out is enlarged to ~145** so a pass-rate difference of about 15 points is detectable. Scores are reported with Wilson intervals, per kind and per label.
- **Seeds in training.** After Az's review, the 40 few-shot seeds may be trained on once (they are the reviewed gold). The 45 held-out never. The 13 real Derrida/de Man seeds (`evals/real/`) stay out, as decided.
- **Baselines on the same held-out:** base model, base plus the skill in context, teacher. Training earns its cost only if it beats the first two.
- **Evaluation.** The existing T1-T5 (JFK regression, step validity >= 80%, F1-F5 rejection >= 90%, FAIL_NO_BINARY <= 10%, non-text still valid), then a blind human pairwise read of ~40 held-out outputs (student vs base+skill).
- **P2 learning curve.** Train on nested subsets (250 / 500 / 1,000 / 1,500); plot held-out score. Flat after 1,000: stop scaling and spend on quality. Still rising: P3.
- **Rejected rows** feed a later preference stage (F1-F5 negatives plus judge-rejected samples); not in P1/P2.

# 5. How Stage 2 reuses the data

Az's definition: Stage 2 is not a new step type. It is three deconstructions: the opponent's text, your own text separately, and a third that reads the two against and with each other; the arrangement is a tournament in which each deconstruction presses the other's unquestioned signified, and the third reading judges what survives on both sides, balancing justice.

What carries over, with no new generator:

- **Every accepted Stage 1 record is one Stage 2 building block.** Deconstruction A and deconstruction B are Stage 1 records on text A and text B. Stage 2 generation only adds the third reading, so Stage 2 costs about one extra call per pair, not three.
- **Each record's 5b fields are the pressing material.** `signified`, `sign`, and the quoted betrayal on side A are exactly what side B presses, and vice versa. They are already stored as typed fields.
- **Stage 1 runs on Stage 2 texts from the start.** About 25% of the Stage 1 pool is collected as **opposed clusters** (topic clusters with at least two opposed texts): majority and dissent, Federalist and Anti-Federalist, Paine and Burke, Lincoln-Douglas, a Hacker News parent comment and its disagreeing reply. So Stage 2 inputs exist without re-collecting. Lone texts still serve SINGLE mode (the model's own draft as side B).
- **Rows reference records by id.** A Stage 2 row carries `opposing_record_id`, `own_record_id` and the joint reading, so a record is never regenerated and the lineage is auditable.
- **Split discipline extends.** The unit is the pair cluster. A pair is trainable only if both texts are train. A held-out pair needs both texts held-out. A text in train cannot sit in a held-out pair, or the model has seen half the question.
- **Tournament structure.** What the data supports is stated, not invented: two deconstructions in the same record format, each with pressed 5b fields, and a joint reading with `common_ground` (required; no decline outcome). The bracket details are Az's to specify; the plan needs only that they operate on stored, typed 5b fields. If they need another field (for example a "pressed by" link), add it to the Stage 1 record now, while regenerating is cheap.
- **Stage 1 floor.** No Stage 2 training starts until Stage 1 passes its gates (decision 9: contrastruction only after deconstruction).

# Open for Az

1. Review the 55 few-shot seeds before anything is generated (P0). Which are wrong, weak, or to drop?
2. Teacher: a closed model under its terms, or open-weights? One teacher or two families?
3. Accept the cell quotas and caps above, or change them (Bierce 1%, statutes 8%, slogans 4%, HN share)?
4. Human sample: ~30 rows for P1, 10% of accepted rows after. Too much?
5. Should the 25% opposed-cluster share start in P1, or only once Stage 1 passes?
6. Add a "pressed by" field to the Stage 1 record now?
