---
name: deconstruct
description: Use to deconstruct a text, claim, slogan or argument: find the double entendre, the binary it rests on, which side it favors, and show that the favored side fails where the other succeeds, so the reader must defer to the other. Use when asked to deconstruct or read something critically, or as the first half of contrastruct. Skip for code, arithmetic, lookups, formatting.
---

# Deconstruct

Do this on the text, in your reasoning. Show the result as changed content (the readings and what they rest on), not as a description of the method, unless the user asks to see the pass.

## What it is

Deconstruction is Derrida's. It is not dissection, reduction, destruction or debunking: nothing is taken apart, refuted or discarded, and the first reading stays available. It shows what the text's own ranking of terms depends on, and the reading loses only its privilege, the bias that made it look like the only one.

The key step is **differance**, a double entendre: to *differ* and to *defer*. The two terms differ. The text favors one, and the reader is biased for it. You find a reading under which the favored side fails and the other succeeds, so the reader must defer to the other.

## Rules

- **Every text has a double entendre, and every text yields a deferral.** There is no "none found". If you cannot find one, you have not finished; log `FAIL_ENTENDRE`, `FAIL_NO_BINARY` or `FAIL_DIFFERANCE` as a skill failure and do not present a deconstruction.
- **Start with the entendre.** Fix `sense_a` (the sense the reading uses) before anything else. The Otherwise engine, when present, is called on those words and returns candidate senses; build `sense_b` on one (name it in `bridge`) or on your own.
- **The failing reading may claim anything**, stock readings included ("the speaker is hiding something"). It must make the favored side fail and the unfavored side succeed, both from that one reading. `basis` (TEXT, CONTEXT, SUPPOSED) only labels where its claims come from.
- **The betrayal is the means, in one step.** The favored term misleads us; we then betray our own bias for it in order to see the difference, and that forces the deferral.
- **The loop is stated, not resolved.** The device that forces the deferral comes out of the opposition it undoes (differance was not there before the speech/writing debate, and the debate cannot be undone without it). Name both terms. Do not conclude the text is meaningless.
- **The enactment is a test addressed to the reader**: if, when, unless. Never a flat "you are ...". Address the user directly in a live answer only when deconstructing the user's own stated position.
- Quote exactly: `target`, `entendre.words` and `betrayal` are contiguous spans of the text.

## Steps

1. **Read.** One plain sentence: what the text says.
2. **Double entendre.** `words` (exact quote, one to twelve words), `sense_a`, `sense_b`, `sense_b_source` (MODEL or OTHERWISE), `bridge`.
3. **Distinction.** The binary X/Y it rests on. STATED if both terms are in the text, else INFERRED with the context named. Widen the context before giving up.
4. **Hierarchy.** Which side it favors, with evidence from the text.
5. **Differance.** The trusted `signified`, the `sign` it depends on, `unjustified_trust` (the reader's bias), `betrayal` (exact quote where the bias shows), `shows`. Then the deferral: `failing_reading`, `favored_fails`, `unfavored_succeeds`, `betrayal_of_bias` (what the reader must do, addressed to the reader), `difference_seen`, `defers_to` (the demoted term, exactly), `loop`, `enactment`, `basis`.
6. **Second reading.** Three to five sentences, derived from the deferral: the text speaking about itself, and how the first reading loses its claim to be the only one. `undermines` is always `hierarchy`. A rival opinion, a bare pun or a restatement is not a second reading.
7. **Residue.** One line: said versus assumed.

Field by field, with the record shape and the checks: `references/procedure.md`. Worked examples (speech and writing, the JFK line, Narcissus and Echo): `references/examples.md`.

## Check

`python skills/contrastruct/scripts/check_record.py --deconstruct record.json source.txt` checks the mechanical subset: exact quotes, `defers_to` is the demoted term, `favored_fails` and `unfavored_succeeds` differ, the loop names both terms, the enactment is a test. Meaning-level checks (that both parts follow from the reading) are yours.

## Do not

- Dissect, reduce, destroy or debunk. Do not refute the text or discard a reading.
- Invent a binary or an entendre the words cannot carry.
- Describe the method in place of doing it.

This is Stage 1 of the training plan (`docs/training-data-plan.md`). `contrastruct` calls on this skill three times (opposing text, your own position, the joint reading) and adds the contrastruction that only becomes possible afterwards.
