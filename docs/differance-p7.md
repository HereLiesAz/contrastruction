---
status: built (prompt p7); not yet run on a teacher
source: Az, 2027-01-01 thread "Align differance step with double meaning"; audit in the project files (plan/differance-audit.md)
---
# Differance, as a double entendre (prompt p7)

## The definition

Differance is a double entendre: to differ and to defer. To deconstruct a pair:

1. Identify the **difference** between the terms (steps 4 and 5 name the pair and the privileged side).
2. Force the abandonment of the privileged term by showing its specific shortcomings against the other, so that the reader must **defer** to the demoted term. This forced deferral is the differance step.

Nothing is dissected, reduced, destroyed or debunked. The privileged side stays available; it stops being self-sufficient.

The means is a **betrayal, in two parts**. The favored term betrays us by misleading (speech makes *difference* and *differance* one word). We then betray our own bias for it in order to see the difference (we look at the writing). The second betrayal forces the deferral.

The word itself carries the loop: differance is the tool that deconstructs speech over writing and is also a product of that deconstruction. It was not there before the debate and the debate cannot be undone without it.

## What a record now carries

Step 3a, the double entendre (required; there always is one):

~~~
entendre: {words: <exact quote>, sense_a: <the sense the reading uses>, sense_b: <the other sense>,
           sense_b_source: MODEL | OTHERWISE, bridge: <associate, only when OTHERWISE>}
~~~

Step 5b, differance (the five p6 fields stay, and the deferral is added):

~~~
signified, sign, unjustified_trust (the reader's bias), betrayal (exact quote where the bias shows itself), shows
failing_reading       a reading, with any claims, under which the favored side fails and the unfavored side succeeds
favored_fails         how the privileged side fails under that reading (names it)
unfavored_succeeds    how the demoted side succeeds under the same reading (names it)
betrayal_of_bias      what the reader must do to see the difference (addressed to the reader)
difference_seen       what becomes visible only then
defers_to             the demoted term, exactly
loop                  the device that forces the deferral, where it comes from in the text's own terms, and how it
                      depends on the opposition it undoes; both terms named; stated, not resolved
enactment             one to three sentences to the reader, phrased as a test (if, when, unless), never a flat claim about a person
basis                 TEXT | CONTEXT | SUPPOSED, a label only; claim content is unrestricted
~~~

The record is tagged `schema: p7`.

## Rules (Az)

- **Every text yields a double entendre, a failing reading and a deferral.** No "none found" outcome. A record without one is rejected (FAIL_ENTENDRE or FAIL_DIFFERANCE) as a pipeline or skill failure.
- **Any reading will do**, with any claims, provided the favored side fails and the unfavored side succeeds under it. A stock reading ("the speaker is hiding something") is legitimate. There is no per-batch cap or tally of reading kinds.
- **`undermines` is no longer a choice.** The deferral undermines the hierarchy, always; the second reading states how the first reading loses its claim to be the only one. The field is kept and fixed at `hierarchy` in p7 records. The 60/40 hierarchy/reading aim is gone (`READING_SHARE = 0`), and the balance check skips `undermines` for p7 records.
- **Enactment is in the record**, as a test addressed to the reader of the target, never a diagnosis. In a live answer the model addresses the user directly only when deconstructing the user's own stated position.
- **Otherwise is called on every record when it is present** (the model fixes `sense_a`, Otherwise returns candidate senses for those words, the model builds `sense_b`). It is optional for validity: without it, `sense_b_source` is `MODEL`. Candidates that the words cannot carry are dropped.

## What the code checks, and what it cannot

Checked in code (`steps.py`, `check_record.py`): the entendre words are an exact quote; the two senses differ; `bridge` is one of Otherwise's associates and is set exactly when the source is OTHERWISE; the betrayal is an exact quote; `defers_to` is the demoted term; `favored_fails` and `unfavored_succeeds` differ; `betrayal_of_bias` and `difference_seen` differ; `loop` names both terms; `enactment` is a test, with no flat "you are ..."; `basis` is one of the three labels; the second reading's `undermines` is `hierarchy`.

Not checkable by code, left to the judge and the human sample: that both parts really follow from the failing reading, that each sense lands on its side, that the words really carry both senses, that the loop is the text's own and not imported. The validators check form, as in every earlier run.

## Legacy data

The 589 accepted p5 records and the rest of the first run (`accepted.jsonl`, `rejected.jsonl`, `attempts.jsonl`, `heldout/`) are kept byte for byte and marked legacy in `legacy.json` (`python -m contrastruct.legacy --check`). They have no entendre and no deferral fields. The seeds and gold records used for few-shot are p6 and have none either, so the entendre steps run without worked examples and the new 5b fields show only through the prompt's own example. Writing p7 seeds is the next piece of data work.

## Not done

No teacher run and no regeneration (asked not to spend them). The p7 prompts are untested on a real model.
