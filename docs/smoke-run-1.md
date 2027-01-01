---
title: Smoke run 1 (24 records, in-session)
status: done; a check of the validators, not the pilot; records unreviewed
data: evals/smoke/smoke_001.json; tests/test_smoke_records.py
---

# What this was

Az chose not to supply an API key, so the ~800-generation pilot in [scale-up-plan.md](scale-up-plan.md) did not run. This is the small substitute: 24 Stage 1 records written in this session by Claude, then run through the same validators as the seeds. The seed-review gate (P0) was waived by Az's go-ahead; the 55 few-shot seeds have not been read by Az.

It is **not** a teacher-generated sample. The writer is the same model family as the seeds' writer, no judge saw the records, and Az has not read them. The plan's accept rate cannot be measured this way, and this run does not measure it.

# Targets

Fetched 2027-01-01 and extracted verbatim from source text by script (Project Gutenberg, Cornell LII, HN Algolia API). None overlap the 100 seeds. Synthetic targets are marked `kind: synthetic`.

~~~
kind            n   targets
pd_paragraph    8   Paine; Madison (Fed. 10, Fed. 51); Emerson; Marx and Engels; Mill; Declaration of Independence; Burke
rule            4   18 USC 1343; 18 USC 2(a); 26 USC 7201; 42 USC 12102(1)
forum_claim     7   HN comments: standardized tests and politics; "accomplishment" and participation trophies; homelessness as a "choice"; plastic straws; bike lanes (two); an "environmental bubble"
synthetic       5   bank slogan; expense policy; career cliché; juice ad; a park bench (described object, a non-text target)
label           STATED 21, INFERRED 3
~~~

A dropped target: Gutenberg 46333 is not Rousseau's text (a commentary), so the Rousseau passage was removed. Carnegie was not found in the file used. Sanity check: the plan asks for about 60/40 STATED/INFERRED; this run is 88/12, skewed by the writer.

# Results

~~~
first-pass validators (steps.py, betrayal exact quote, wording, length)   24 of 24 accepted
by kind                                                                   pd 8/8, rule 4/4, forum 7/7, synthetic 5/5
by label                                                                  STATED 21/21, INFERRED 3/3
~~~

Every record passed on first writing. That is not good news. It shows the step validators check form (exact quotes, sides in the pair, non-empty fields), so a writer who knows them passes. A per-cell accept rate from these validators alone would be close to 100% and would say nothing about whether the readings are fair. The judge and the human sample in the plan are the real gates.

# Checks from the plan, run on these 24 and on the 100 seeds

The plan's stricter betrayal rules, applied as written:

~~~
rule                                                  these 24 failing   the 100 seeds failing
betrayal shorter than 4 words                         2                  16
betrayal longer than 60% of the target                1                  7
betrayal overlaps a quote in the hierarchy evidence   3                  29
derivation cites only the betrayal quote              14                 68
~~~

Reading: the last rule fails 68 of the 100 seeds as well, so the records are not the problem; the rule is. A derivation naturally cites the passage that betrays the trust. Recommend dropping "the derivation cites material outside the betrayal" from the plan and keeping the other three as warnings (not rejections) for the human sample. Two-word betrayals (slogans) are expected and stay flagged, not failed.

Other patterns:

- All 24 second readings contain "first reading stays available", as do all 100 seeds (the test requires "first reading"). The phrase is universal, so it will dominate the student's output unless the validator requirement is loosened or the phrase varied.
- `undermines`: hierarchy 23, reading 1. The seeds are 80/20. A writer drifts to one value; the plan's balance control should cover this field.
- The openings of the 24 second readings all differ (no repeated first three words).

# What this does not show

- Whether the readings are right. A reader should start with P04 (Emerson), P06 (Mill) and H03 (homelessness), which lean on a quoted phrase doing a lot of work, and with Y05 (park bench), the only non-text target.
- Rates per cell, cost per accepted row, teacher variance or judge agreement, the reasons for the pilot.

# Next, if Az wants to continue without a key

1. Az reads these 24 and the 55 few-shot seeds and marks each keep, fix or drop. That makes the calibration set the judge needs.
2. Recalibrate the strict rules as above.
3. With no API key, a further run could use in-session batches (more of these), at low volume. A second, different writer would make the next run more informative than more of the same.
