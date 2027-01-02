---
title: Prompt p8 (p7 first-try repair)
status: current
---
# Prompt p8

p8 changes wording and one validator check. The record schema stays `p7`; no stored record changes.

## Why

The first p7 free-teacher run (20 targets) accepted 18, but the différance step passed first try only 8 of 20 (p6: 85%).
The attempt log shows 18 failed différance calls on 12 of the 20 targets (a call can fail on more than one check): 11 loop, 7 betrayal, 3 `defers_to`.

- **Loop (11).** `loop must name both terms of the distinction`. The distinction step had produced terms of 5 to 14 words
  ("the limit of the author's method of guessing based on surface and shore characteristics"). The teacher paraphrased them, or
  inflected them (clement/clemency, compel/compelled). The check wanted every word of each term, so a faithful loop failed.
- **Betrayal (7).** `betrayal is not an exact quote`. The teacher joined two places in the text, or cut the middle out of a
  long sentence. The retry message quoted the closest words but did not say to use them; two of the retries failed the same way.

- **`defers_to` (3).** The teacher wrote a different term than the demoted one, each time on a long term. Short terms should cure it; the check is unchanged.

Both rejections of the run (Hobbes G3207-1, Veblen G833-11) came from these.

## What changed

| Where | Change | Guarantee kept |
|---|---|---|
| Distinction prompt | Terms at most six words: the head phrase that names a side, not a clause. | Unchanged. The validator does not cap length, because stored p5/p6 rows carry terms up to 16 words. |
| Différance prompt, `loop` | The two terms are printed in the instruction ("a" and "b") and the teacher is told to copy them. | Unchanged. |
| `loop` check (`util.term_named`) | A term is named if quoted, or if every content word has a same-word in the loop. Articles and prepositions are ignored. Same-word allows inflection or derivation (shared beginning covering all but the last two letters of the shorter word; words under four letters must be equal). A term of five or more content words may miss one. | The loop must still engage both sides. A loop that leaves a side out fails, as `test_p8_loop_tolerates_...` checks. |
| Différance prompt, `betrayal` | One unbroken stretch from one place, 3 to 20 words; if the bias shows twice pick one; never join places or trim a middle. | The exact-quote check is untouched. No ellipsis, no reworded quote. |
| Betrayal retry message | After the closest words, "Use that stretch, or any unbroken part of it, exactly as it stands". | Same. |

`term_in` (used for the STATED label) is not changed.

## Expected first-try rates

Not measured; the teacher was not run. Every first-call failure in the log is one of the three causes above. If the prompt moves the teacher as intended, the loop failures mostly vanish (short terms plus the looser check) and
the betrayal failures fall by about half. A reasonable expectation is 70 to 85% first try for différance, with 19 or 20 of 20
accepted. The next run decides it; the report's "first-try validity by step" table is the number to read.

## Not changed, for Az

- `undermines` is `hierarchy` for every row by design (p7), so 18 of 18 is expected, not a finding.
- `betrayal_is_evidence` (6) is a warning for the human sample: the quote the teacher picks as betrayal is also the quote it gave
  as hierarchy evidence. Not a failure, and not touched.
