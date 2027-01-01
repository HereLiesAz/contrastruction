---
title: Prompt p6, diagnosis of the p5 free-teacher run
status: code and tests done; not run on a model. Whether p6 lifts the accept rate and moves the skew is unknown until Az runs the trial cell.
code: contrastruct/steps.py, util.py, generate.py, targets.py, pipeline.py
tests: tests/test_p6.py (plus updates in test_generate.py, test_generate_http.py, test_pipeline.py)
---

# What the p5 run was

700 targets (400 Hacker News, 300 Gutenberg), Qwen3-14B teacher, two few-shot seeds per step. 589 accepted (84%), 111 rejected, 0 errors. I read the run's zip (`attempts.jsonl`, `rejected.jsonl`, `accepted.jsonl`, the held-out folder). Rejected rows keep only the last validator message, and the per-call messages were not logged, so some causes below are read from code and counts, not from the model's words. Each is marked.

# Diagnosis

~~~
symptom                                    cause                                                          how sure
FAIL_NO_BINARY 47 (every one the same      The model calls the pair STATED although a term is not in      sure of the message, fairly sure of the cause
  message: "label STATED but both terms    the target (it names an abstract pair such as public/private).
  do not appear in the target")            The prompt said only "STATED if both terms appear". The
                                           retry message did not name the missing term, and the widen
                                           retry repeated the same instruction. Retries rescued 89 of
                                           209 first-try failures and 5 of the next 120.
                                           These rejections are the INFERRED cases, so they also cost
                                           the run its INFERRED share.
FAIL_DIFFERANCE 51 (every one "betrayal    Not curly quotes (only 7 of the 51 targets have any).          code read, not the model's words
  is not an exact quote")                  The check was a bare lowercase substring test, so a quote
                                           that gains a closing full stop or quotation mark, or that
                                           the model tidied, failed, and the retry only said "not an
                                           exact quote" without showing what the text says. 37 of the
                                           51 are Hacker News comments (informal punctuation).
FAIL_HIERARCHY 5                           "side" was not exactly one of the two terms; the message
                                           did not list them.
second: 70% first try, 99% after one       Probably the five-sentence limit and the three-word quote     guess; per-call errors were not logged
  retry (FAIL_SECOND 2)                    from the target in 'derivation'. Costs time, not rows.
undermines hierarchy 94%                   Three things push the same way. (1) second_user told the      sure of 1 and 3; 2 is arithmetic
                                           model to "overturn the ranking", which is what `hierarchy`
                                           means. (2) The hierarchy step comes first and its answer
                                           sits in the prompt. (3) The two few-shot seeds are drawn
                                           from a pool that is 75% hierarchy. Nothing in code aimed
                                           `undermines`, although docs/balance-quotas.md said the
                                           prompt would.
STATED 74% (seeds 82%)                     Three things. The seed pool is 82% STATED, so the teacher      sure
                                           sees mostly STATED examples. The 47 NO_BINARY rejections
                                           are mostly INFERRED and were thrown away. And the label was
                                           never checked the other way: 46 of the 156 accepted
                                           INFERRED rows (29%) have both terms literally in the
                                           target, which makes them STATED by the method's own
                                           definition (the seeds: 2 of 23).
betrayal_is_evidence 187 (32%)             The differance prompt lists the hierarchy evidence just
                                           above the request for the betrayal, and nothing said to
                                           choose a different stretch.
Hacker News 56%                            The target mix was 400 HN to 300 Gutenberg; HN accepts less.
Six authors at 5-6%                        Nine works, 33 paragraphs each: 33 of 589 is 5.6%.
~~~

# Two readings of the held-out numbers

- `same_undermines` 87% looks good and is not. The reference is 87% hierarchy (39 of 45), so a teacher that says `hierarchy` every time scores 87%. The teacher matched the baseline, no more. `same_label` 67% is below its baseline (always STATED: 71%).
- `same_side` 36% is not a measure of the ranking. The rate counts a match only when the two sides share a word, and the two pairs share a term in 49% of the records, so most of the misses are different pairs, not opposite rankings. The reported `n` is the number of matches (14), not the number compared (39).
- The held-out report now prints the always-majority baseline beside each rate and `same_side_given_shared_term`.

# What changed in p6

Prompts and checks (`steps.py`, `util.py`):

- `distinction`: the prompt states the rule (STATED only if you can copy both terms; INFERRED is a full answer), and the widen retry says so. A term counts as in the target if it quotes a span of it, or every word has a same-stem word in it (plural and simple inflection). A STATED reply with a missing term is told which term. A STATED reply that also gives a context is read as INFERRED. An INFERRED reply whose terms are both in the target is relabelled STATED. The label now follows the text.
- `differance`: the betrayal check forgives only what changes no word (curly versus straight quotes, dashes, case, spacing, edge punctuation). A passing quote is replaced by the text's own characters, so the stored quote always passes the strict check downstream. A failing quote is answered with the closest words in the target. The prompt asks for one unbroken stretch of 6 to 30 words, no ellipsis, different from the hierarchy evidence.
- `hierarchy`: the error lists the two allowed answers.
- `second`: each target has an aim, `hierarchy` or `reading`, and the prompt says what each means (hierarchy: the ranked-below side carries the ranked-above one; reading: the first reading is one among others, without arguing about the ranking). The aim is printed as a line `AIM: ...`, and a reply with the other `undermines` is rejected with the aim's definition quoted. Length "three to five sentences"; the derivation quote is asked for in quotation marks.

Steering and sampling (`generate.py`, `targets.py`, `pipeline.py`):

- `aim_for(id)`: 40% `reading`, 60% `hierarchy`, fixed by a hash of the id (a resume repeats it). `Pipeline.deconstruct(text, aim=None)`.
- Few-shot: the distinction step always shows one STATED and one INFERRED seed; the second step shows seeds with the aimed `undermines`. Other steps are as before.
- Targets: eight more works (Emerson, Nietzsche, Machiavelli, Montaigne, Tocqueville, Locke's Essay, Russell's Our Knowledge, More), 15 authors in all; at most 24 paragraphs from one author (24 of about 460 accepted is 4.5%); the defaults are 200 HN and 340 Gutenberg, which puts HN near 36% of a run that accepts 85% of Gutenberg and 82% of HN. The extra works lean to the thin topics (language_meaning, character_morals).
- `attempts.jsonl` keeps the validator messages of every failed call (first 160 characters each), so the next diagnosis reads the model's mistakes, not only the last one, and each row records its `aim`.

# Not changed, on purpose

- The betrayal-is-evidence overlap stays a flag for the human sample, not a rejection. Whether to reject it depends on how the p6 rate falls; the prompt change is the first test.
- Similarity between second-reading moves is not skew (Az, 2027-01-01) and nothing here touches `move`.
- The balance bands and caps (30-70%, 40%, 5%). The caps were warnings on accepted rows; this change moves the inputs, not the bands.
- A 6-of-12 failure on `rule` targets in the 45-target mixed run is not diagnosed: 12 rows and no messages. The same message logging will show it.

# Expected, and how to tell

Guesses, not measurements. NO_BINARY and DIFFERANCE rejections should fall to a handful each (the causes are code-visible); `undermines` should land near 60/40 if the model obeys the aim; INFERRED should rise above the 26% because the rejected INFERRED cases are kept and the few-shot shows them. The trial cell (20 targets) is too small for the shares; read the failed-call messages and the aim-versus-`undermines` agreement there, and the shares after the long run. If the aimed `reading` records come out as rival opinions, that is the first thing the human sample should look at, because the teacher is now being asked for something it rarely produced unprompted.

# Open

- Whether `reading`-aimed second readings are good. Only the human sample can say.
- Target share 40% `reading` is the balance doc's proposal, not a decision by Az.
