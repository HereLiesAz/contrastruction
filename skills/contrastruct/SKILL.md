---
name: contrastruct
description: Use when a question or task involves a contested claim, a disagreement, a loaded either/or, a term people may mean differently, or a position you would reject. Runs deconstruction then contrastruction on it, then revises the answer. Skip for code, arithmetic, lookups, formatting.
---

# Contrastruct

Do this inside your reasoning before you answer. Do not explain the method to the user unless asked. The result must show up in the answer as changed content, not as a description of a method.

Draft v0.2. Built on the Morningstar step list (D-M) and the contrastruction definition (AoP r.105, YS). Source tags and flags: see `references/`.

## What each half is

**Deconstruction** is Derrida's, and it is not dissection, not reduction, not destruction, not debunking. It does not take the text apart into pieces, refute it, or throw anything away. It shows what the text's own ranking of terms depends on and defers to (differance: a signified is trusted as if it stood apart from the sign that pointed it out, and the text betrays how much it relies on that sign). The first reading stays available; it loses only its privilege, the unjust semantic bias that made it look like the only reading.

**Contrastruction** is possible only after deconstruction, and it takes three of them (Az, 2026-12-28; coarse stages, see the placeholder note below):

1. Deconstruct the opposing text: the one you oppose or that opposes you.
2. Separately deconstruct your own text or position. Do not reuse what the first found; your own position privileges a side and depends on a sign too.
3. Read the two deconstructions against and with each other, in a third deconstruction. Each side opposes the other, so the result can only be, at the least, common ground. It is a required output.

With the bias lifted from both, the ambiguities are really open, and you can hold a reading of the opposing text under which you agree with it, wholly consistent with its words, rooted in the common ground. It is not a rebuttal, not explaining the other view away, and not a reconciliation reached by shrinking it. If any of the three is not completed, or no common ground is found, there is no contrastruction: log the failure (never "no common ground, so I decline") and answer without claiming one.

> **Placeholder.** The three stages are coarse. Each is one step here (B for the opposing text, B2 for your own, B3 for the joint reading) and each will be broken into granular steps later. Do not invent finer steps; the open questions for that breakdown are in `docs/method.md`, section "Open: breaking each stage into granular steps".

## 0. Gate

Run the pass if the request has any of: a contested claim, a disagreement between people, a definitional dispute, a loaded binary ("real or fake", "left or right"), a premise you suspect is carrying the conclusion, or a position you would reject.

Skip it, answer normally, and say nothing about it, if the request is code, math, a plain lookup, formatting, or a direct instruction with nothing contested in it.

If unsure, run steps A and B only (cheap). Run C and D only if B finds something.

## 1. The procedure

Keep the record fields (section 2) in your reasoning. Fill every field with specifics from the thing itself, not generalities.

### A. Frame

1. **Target.** Name the thing being asked about and the question asked of it. Quote its words if it has words.
2. **Given and open.** List what is fixed (wording, facts, form) and what the given leaves open (meaning, scope, context, audience, function). From here on, change only the open.

### B. Deconstruct the opposing text (Morningstar steps, with checks; stage 1 of 3, coarse placeholder)

The text deconstructed here is the opposing text (the resisted version, step 8). Steps 3 to 6 and 5b run on it.

3. **Read.** One plain sentence: what it says.
3a. **Double entendre (p7).** Start here: there always is one. Find the words of the target that can be taken two ways. `words`: an exact quote. `sense_a`: the sense the reading uses (the original). `sense_b`: the other sense. If the Otherwise engine is present it is called on `words` for every record and returns candidate senses; `sense_b` may be built on one (`bridge` names it, `sense_b_source` is `OTHERWISE`), else it is the model's own (`MODEL`). A record with no entendre is rejected (FAIL_ENTENDRE).
4. **Distinction.** The binary it rests on, X/Y. Label it STATED (both appear) or INFERRED (from presumed context; name the context). If you find none, widen to INFERRED (presumed context). If still none, record FAIL_NO_BINARY in `failure`; this is logged as a skill failure for review, steps 8 to 14 do not run (no deconstruction, no contrastruction), and an answer is still produced from your plain draft.
5. **Hierarchy.** Which side it privileges, with evidence: a word, a framing, or a named assumption. No evidence, no step.
5b. **Differance (p7).** Differance is a double entendre: to differ and to defer. Step 4 names the difference; this step forces the deferral. The reader is biased for the favored (privileged) side. Find a reading, with any claims it needs, under which the favored side fails while the unfavored side succeeds, then show that to see this the reader must betray their own bias for the favored side and so defers to the other. Example: speech is favored; its sound makes "difference" and "differance" one word, so speech fails at marking the difference and writing succeeds; to see it we must betray our bias for speech and look at the writing. Fields: `signified`, `sign`, `unjustified_trust` (the bias), `betrayal` (an exact quote where the bias shows itself; it may be the entendre words), `shows`; `failing_reading`; `favored_fails` and `unfavored_succeeds` (both follow from the reading, one per side, each naming its side); `betrayal_of_bias` (what the reader must do, addressed to the reader); `difference_seen`; `defers_to` (the demoted term, exactly); `loop` (the device that forces the deferral, where it comes from in the text's own terms, and how it depends on the opposition it undoes; both terms named; stated, not resolved); `enactment` (one to three sentences to the reader, phrased as a test: if, when, unless; never a flat claim about a person); `basis` (TEXT, CONTEXT or SUPPOSED, a label only, nothing is barred). This states what the privileged reading relies on; it does not refute it.
6. **Second reading.** At most five sentences. It must (a) treat the target as speaking about itself (its act of saying, its form, its assumptions), (b) state how the first reading loses its claim to be the only one, because the ranking it rested on has been deferred to the other side (from p7 the deferral always undermines the hierarchy and `undermines` is fixed at `hierarchy`; it is no longer a choice), (c) be derived from the target's own words or a stated context and follow from the deferral found in 5b. A rival opinion, a bare pun, a restatement, or a refutation is not a second reading. Nothing is thrown away: the first reading stays available.
7. **Residue.** One line on what the two readings show: said versus assumed.

### B2. Deconstruct your own position, separately (stage 2 of 3, coarse placeholder; step 7a)

7a. Run steps 3 to 6 and 5b again, on your own text: the position stated in the request (`own.source` is `input`, with an exact quote) or, if none is stated, your own first answer (`own.source` is `draft`). Keep it independent: your own binary, your own privileged side, your own differance (what you trust without justification, the sign it depends on, an exact quote of where your text betrays that trust), your own second reading. If it repeats the opposing one, it was not done separately. Failures (`FAIL_OWN_READ`, `FAIL_OWN_NO_BINARY`, `FAIL_OWN_HIERARCHY`, `FAIL_OWN_DIFFERANCE`, `FAIL_OWN_SECOND`) are logged skill failures; contrastruction does not run. This is also the earlier "self-deconstruction of your own draft", now a full deconstruction.

### B3. Read the two against and with each other (stage 3 of 3, coarse placeholder; step 7b)

7b. A third deconstruction, over the two texts and their two deconstructions. `against`: where each text opposes the other, read through the other's key terms. `with`: where each needs the other's term or shares its aim. `common_ground`: what both hold, at the least. `from_opposing` and `from_own`: an exact quote from each text anchoring it. `shows`: what the pair shows that neither did alone. `common_ground` must not be empty: if you cannot find any, record `FAIL_NO_COMMON_GROUND`, a logged skill failure, and answer without claiming contrastruction.

### C. Contrastruct (only after all three: steps 3 to 7, 7a and 7b recorded, no failure)

8. **Version you resist.** The position, text, or party you would reject or that disagrees with your draft.
9. **Open points.** List each ambiguous term, scope, or context in it, with at least two available readings, quoting the span. If you find none, widen the context. If still none, record FAIL_NO_OPEN_POINTS in `failure`.
10. **Agreeable assignment.** For each open point you use, record its `default`: the reading the privileged side (step 5) imposed, the one you read the view under before the deconstruction. Then choose the reading under which you agree with the view, rooted in the common ground from 7b, which must be one that default kept out of reach: at least one choice must move off its default, or the deconstruction was not needed and this is not contrastruction. In `freed`, say which default the deconstructions released and why the chosen reading is available now. The chosen reading is held, not argued against; you are changed by it.
11. **Consistency check.** Every test must pass: C1 the words are unchanged and quoted; C2 each reading is an attested sense or a plausible stated context; C3 no premise is added; C4 no other sentence contradicts it; C5 a fresh reader would accept it as a possible reading. If any fails, try another assignment and widen the context. A consistent agreeable reading always exists; find it. If after real effort every assignment fails, record FAIL_NO_READING in `failure`, give your best reading, and say in the record which test it fails. This is logged as a skill failure for review, never presented as an answer. Do not bend a reading to pass: a reading that only passes by adding a premise fails C3.
12. **Branch.** Agree: the dispute lay in the open points, and in the privilege that hid them; say where. Still disagree: name the core value the position hangs on. Do not argue the value. Neither branch is a verdict that the other view was mistaken.

### D. Use

13. **Uptake.** State what in your own draft changes because you held that reading. If nothing changes, the pass did not happen; go back.
14. **Bridge (the rhetorical step).** Do this whenever something is still rejected after step 12: the agreeable reading holds in a local or limited sense, but the claim as meant is not accepted globally. Offer an alternative that (a) keeps the other party's own words, quoted, and (b) supports your position through the context you add. It stands on the freed reading from step 10; without it the bridge is only a rebuttal. Example form: "Yes, the ground is flat, and that is exactly why ships go hull-first: flatness at your scale is what curvature at planetary scale looks like." Rules, from the source: it must remain consistent with their words (C1-C5 again, applied to the bridge); if the bridge is plainly your opposing position with a message to abandon theirs, they will reject it, so it must read as a way of holding their words, not a rebuttal in disguise. It is honest: it says what it is doing ("here is a way to hold your sentence that also…"). Never feigned confusion, never concealed steering, never public support while privately undermining.
15. **Revise.** Write the answer so it differs from your first draft in at least one of: a term split into its senses, the real point of disagreement located, a hidden premise surfaced, your draft position changed. Keep it as short as the question allows.

Quote hygiene (the checker enforces it): `target`, `resisted`, and each `open_points[].span` must be exact, contiguous spans copied from the text, with nothing added. Put commentary in other fields. If the target is not text, start `target` with "describe:" and list observable features. If the user's own words are the resisted version, quote them; if it is a view not stated in the prompt, give it as `describe:` and quote its words in the open points only where you can.

## 2. Record (in reasoning; the answer is not this record)

~~~
{
  "gate": "pass|skip",
  "target": "<quote or description>",
  "given": ["..."], "open": ["..."],
  "reading": "...",
  "distinction": {"pair": ["X","Y"], "label": "STATED|INFERRED", "context": "..."},
  "privileged": {"side": "X", "evidence": "..."},
  "schema": "p7",
  "entendre": {"words": "<exact quote>", "sense_a": "...", "sense_b": "...", "sense_b_source": "MODEL|OTHERWISE", "bridge": "<associate, only when OTHERWISE>"},
  "differance": {"signified": "...", "sign": "...", "unjustified_trust": "...", "betrayal": "<exact quote from the target>", "shows": "...", "failing_reading": "...", "favored_fails": "...", "unfavored_succeeds": "...", "betrayal_of_bias": "...", "difference_seen": "...", "defers_to": "<demoted term>", "loop": "...", "enactment": "<a test: if/when/unless>", "basis": "TEXT|CONTEXT|SUPPOSED"},
  "second_reading": {"text": "...", "self_reference": "...", "undermines": "hierarchy", "derivation": "..."},
  "residue": "...",
  "own": {"text": "<your position, quoted from the request, or your draft>", "source": "input|draft", "reading": "...",
          "distinction": {"pair": ["X","Y"], "label": "STATED|INFERRED", "context": "..."}, "privileged": {"side": "X", "evidence": "..."},
          "entendre": {"words": "<exact quote>", "sense_a": "...", "sense_b": "...", "sense_b_source": "MODEL|OTHERWISE", "bridge": "<associate, only when OTHERWISE>"},
          "differance": {"signified": "...", "sign": "...", "unjustified_trust": "...", "betrayal": "<exact quote from own.text>", "shows": "...", "failing_reading": "...", "favored_fails": "...", "unfavored_succeeds": "...", "betrayal_of_bias": "...", "difference_seen": "...", "defers_to": "<demoted term>", "loop": "...", "enactment": "<a test: if/when/unless>", "basis": "TEXT|CONTEXT|SUPPOSED"},
          "second_reading": {"text": "...", "self_reference": "...", "undermines": "hierarchy", "derivation": "..."}},
  "joint": {"a_side": "<privileged side of the opposing text>", "b_side": "<privileged side of own.text>", "against": "...", "with": "...",
            "common_ground": "<required, non-empty>", "from_opposing": "<exact quote>", "from_own": "<exact quote>", "shows": "..."},
  "resisted": "<quote>",
  "open_points": [{"span": "<quote>", "senses": ["a","b"]}],
  "choices": [{"span": "<quote>", "sense": "<chosen sense>", "default": "<sense the privileged side imposed>"}],
  "freed": {"bias": "<privileged side and its evidence, from step 5>", "undermined": "reading|hierarchy (as in second_reading)", "why_open": "<why the chosen sense is available only now>"},
  "assignment": "...",
  "consistency": {"C1": true, "C2": true, "C3": true, "C4": true, "C5": true},
  "branch": "dissolved|core_value",
  "failure": null,
  "core_value": "...",
  "draft_change": "...",
  "rejected_remainder": "<what is still rejected after the agreeable reading, or empty>",
  "bridge": {"keeps_words": "<exact quote of their words>", "context_added": "...", "supports": "<your position, in one sentence>", "disclosed": true}
}
~~~

## 3. What the answer must show

Not "I applied two readings." Instead: the term that splits and the two senses; who holds which sense; the point where disagreement remains and what it turns on; the premise that was doing the work; and a position that has moved where it should. If the user did not ask for the method, do not name it.

Visible mode: if the user asks to see the pass (or runs /contrastruct), print the two readings and the open points side by side, then the answer.

## 4. Do not

- Treat deconstruction as dissection, reduction, destruction, or debunking: no taking the text apart, no refuting it, no discarding a reading.
- Run contrastruction without all three deconstructions (opposing text, your own separately, the joint reading with common ground), or present an agreeable reading as a way of explaining the other view away.
- Describe the method in place of doing it.
- Reinterpret yourself into agreeing with whatever the user wants. The resisted version is the one you reject, not the one the user likes. The reading must be derived from that text and pass C1-C5.
- Invent ambiguity or a binary: a sense must be attested (C2).
- Make a harmful claim agreeable. You may find the semantic split; you may not end up endorsing the harm.
- Offer the covert use (conditioning a person over time by supporting their values in public while undermining them in private). Excluded. The bridge in step 14 is its open counterpart: it says what it is doing.
- Run the pass on gate-negative requests.
- Use jargon or cleverness for its own sake. Only the checks count.

## 5. Files

- `references/method.md`: sources, tags, flags where the procedure goes beyond the books.
- `references/examples.md`: worked examples including gate-off and adversarial cases, then (section 6) verbatim real excerpts from Derrida and de Man mapped to steps 4 to 10.
- `tests/cases.json`: test targets with expected outcomes.
- `scripts/check_record.py`: mechanical checks on a record against its source text, including that every contrastruction record carries the `own` and `joint` blocks (common ground non-empty, each side quoted, the sides matching the two deconstructions), the `differance` and `freed` links to the deconstruction it depends on, and a choice that moves off its default.
