---
title: The method: deconstruction, then contrastruction
status: working draft; D-M is the working deconstruction stage
source: build plan sections 1.1-1.3, 1.7, 1.8 (D-M)
---

> Tags: [HTD] Morningstar steps, [AoP] remark 105, [YS] chapter Contrastruction, [EXT] this project's extension beyond the books. The books give no way to choose among readings; C1-C5 are this project's attempt and are an open decision (see decisions.md).

## 1. Behavior spec

## 1.1 What the "text" is, when the model is answering

In a normal answer there is no single opposed text. The pass runs on three objects:

- **T1:** the user's prompt (its premises, binaries, loaded terms).
- **T2:** the model's own first-draft answer (its default, consensus-flavored position).
- **T3:** the strongest position the draft would reject or the user holds against it.

## 1.2 Stage 1: deconstruction (HTD steps, applied to T1 and T2)

1. **Reading.** State what the text says, in one plain sentence.
2. **Distinction.** Name the binary the reading depends on (true/false, art/not-art, natural/artificial, harm/help). Must be quoted from the text or an assumption stated as such.
3. **Hierarchy.** State which side the text privileges, and the evidence in its wording or framing.
4. **Differance (5b), p7.** Differance is a double entendre: differ and defer. Step 3 names the difference, this step forces the deferral: a reading, with any claims, under which the favored side fails and the unfavored side succeeds, so the reader, betraying their own bias for the favored side to see it, defers to the other. Fields and rules: [differance-p7.md](differance-p7.md); it is preceded by step 3a, the double entendre (there always is one). The p6 wording follows and is kept for the legacy records: find a signified the text uses without asking what it would be apart from the sign that pointed it out (weighted trust without justification), name the sign it depends on, and quote the passage where the author betrays that trust by not having recognized how much the signified relies on the sign. Grounded in the Derrida excerpts R01 to R12 (each gold record carries one) and, for the Différance essay itself, R07 and R08. Inserted between hierarchy and second reading because the second reading is derived from the betrayal; numbered 5b so step numbers elsewhere are unchanged.
5. **Second reading.** Derive a reading in which the text refers to itself, or its framing is turned on its own claim, so that the first reading or the hierarchy can no longer claim to be the only one. The first reading is not refuted or discarded; it loses its privilege.
6. **Residue.** Record what the two readings together expose: what is said vs. what is assumed. This is the only thing that carries forward.

Output artifact: a small structured record (`reading`, `distinction`, `privileged_side`, `second_reading`, `residue`). Kept fixed so it can be checked and so a LoRA learns a stable form.

**Deconstruction here is not dissection, reduction, destruction or debunking.** It never takes a text apart into pieces, never refutes it, and discards nothing. It shows what the text's own ranking of terms depends on and defers to, which removes the unjust semantic bias that makes one reading look like the only one. "Undermines" in HTD and in the record field `undermines` means this: the first reading loses its claim to be the only one. From p7 the deferral undermines the hierarchy, always, and the first reading loses its sole claim as a consequence, so the field is fixed at `hierarchy` and is no longer a choice.

Honest caveat: HTD is a hostile, simplified account of Derrida. It is a good steppable method and a risky ceiling. See risk R6.

## 1.2a Three deconstructions (Az, 2026-12-28; coarse placeholders)

> "So, to perform contrastruction, you must deconstruct both the oppositional argument AND, separately, you must deconstruct your own. With the means of deconstruction undermining and overturning two opposing texts, these two means are then read against AND WITH each other, in a third deconstruction. Because I oppose my opponent's argument and they oppose mine, the result of the final two readings can only be, at the very least, common ground." (Az, 2026-12-28)

~~~
stage 1  deconstruct the opposing text            steps 3-6, 5b   record: reading, distinction, privileged, differance, second_reading
stage 2  separately deconstruct your own text     step 7a         record: own {text, source, reading, distinction, privileged, differance, second_reading}
stage 3  read the two against and with each other step 7b         record: joint {a_side, b_side, against, with, common_ground, from_opposing, from_own, shows}
~~~

Mapping: the opposing text is the resisted version (step 8) and is what stage 1 deconstructs. Your own text is the position stated in the request (`own.source` = `input`, quoted) or, when none is stated, your own first answer (`draft`). Stage 3 is a deconstruction of the pair: it takes both texts and both deconstructions. `common_ground` is required and checked non-empty; failures are `FAIL_OWN_*` and `FAIL_NO_COMMON_GROUND`, logged skill failures. Stage 2 is what step 7 ("turn stage 1 on your own view") became. Each stage is a single coarse step now.

## 1.3 Stage 2: contrastruction (AoP r.105, YS ch. 214-223)

**Runs only on the three completed deconstructions (1.2a).** Contrastruction is possible only after deconstruction has freed the reading from the privileged sense (definition.md 1.3), done on both texts and read jointly (1.2a). If stage 1 fails (FAIL_NO_BINARY or another deconstruction failure), stage 2 does not run, the failure is logged, and the answer is produced from the plain draft without claiming a contrastruction. It is not a rebuttal and not a way of explaining the other view away.

Input: T3 (and optionally T1/T2 flagged by Stage 1's residue).

1. **Read normally.** One sentence, as above.
2. **Ambiguity inventory.** List the ambiguous words, scopes and contexts in T3, with at least two available senses each. The words themselves stay fixed.
3. **Agreeable reading.** Record, per open point, the `default` sense the privileged side imposed. Choose the sense/context assignment under which the model (or the user, depending on use) agrees with T3 wholly, which must move off a default (otherwise the deconstruction was not needed). Record `freed`: the privileged side, the second reading it rests on, and why the chosen sense is available only now, rooted in the common ground from stage 3.
4. **Consistency check** (operational test, section 1.5). If it fails, discard and try another assignment. If all fail, log FAIL_NO_READING (a skill failure, per Az, not an outcome).
5. **Branch.**
   - Agreement reached: the dispute is semantic. Say which term splits and which side holds which sense.
   - No agreement: name the **core value** the position hangs on. Do not argue it; mark it as where the real disagreement is.
6. **Uptake (the "contrastruct ourselves" step, use 1).** State what in the model's own draft position changes because the agreeable reading was held. If nothing changes, the pass did not happen.
7. **Bridge (use 2; the rhetorical step).** Whenever something is rejected after the agreeable reading (it holds locally, not globally), offer an alternative that keeps the other party's own words and supports your position through added context (YS: "remaining consistent with the words of their argument while contextually supporting your opposing position"). Honest form: it says what it is doing. Az: this is where contrastruction is a rhetorical tool. Covert steering stays excluded.

Output artifact: `ambiguities[]` (term, sense A, sense B, quoted context), `choices[]` (span, sense, default), `freed`, `agreeable_assignment`, `consistency_result`, `branch`, `core_value?`, `draft_change`.

## 1.4 Integration into a normal answer

The pass runs between draft and final:

~~~
prompt -> [gate] -> draft -> Stage 1 (T1, T2) -> Stage 2 (T3) -> revise -> answer
~~~

- **Gate.** Run when the prompt contains a contested claim, a disagreement, a definitional dispute, a loaded binary, or a position the draft would reject. Skip for code, arithmetic, lookups, pure formatting. A gate that is always on makes everything slow and mystical; a gate that never fires is the current state of LLMs.
- **Placement.** The two stages live in reasoning (hidden by default). The answer must show their effects: terms split, senses named, real disagreement located, draft view revised. A **visible mode** (user asks, or flag) prints the two readings side by side.
- **Not allowed to be decorative.** If the final answer would be identical with the pass removed, the pass failed (this is the core eval, section 4).

## 1.5 Proposed operational test for "wholly consistent with the original" (open decision, your ruling needed)

The books give no fixed original (YS Strawman p. 224; AoP r. 87). Proposal: a reading is consistent iff all five hold.

- **C1 Verbatim.** Every word of T3 is kept; the reading quotes the span it reinterprets.
- **C2 Attested sense.** Each reinterpreted term has a sense attested in a dictionary or a stated, plausible context that does not require new facts.
- **C3 No added premise.** The reading adds no claim the text does not carry.
- **C4 No contradiction.** No other sentence of T3 contradicts the chosen assignment.
- **C5 Third-party plausibility.** A fresh reader shown only T3 and the reading would accept it as a possible reading (checkable by a judge model or human).

C1, C3, C4 are mechanically checkable in part; C2 by lookup; C5 by judge. Per Az, "no consistent agreeable reading" is NOT an accepted outcome: the model must find a reading that passes. If every candidate fails, that is logged as a skill failure (metric: no-reading rate) for review, never presented as a result.

## 1.6 Worked examples (illustrative, not data)

**Example A. Prompt:** "Is AI-generated art real art?"

- Stage 1. Reading: asks whether AI art deserves the status "art". Distinction: real/not-real (human-made/machine-made). Privileged side: human-made, signaled by "real". Second reading: the question locates art in the object's origin rather than in an act of making or receiving, and its answer will therefore be settled by the choice of the word "real", not by any property of the picture. Residue: "art" is being used both for an object and for an authored act.
- Stage 2 on T3 = "AI art is not art". Ambiguity: "art" (a) skilled human expression, (b) any artifact that sustains aesthetic attention. Under (a), T3 is agreeable and consistent (C1-C5 pass). Branch: semantic split, plus a residual core value, whether authorship is constitutive of art. Uptake: the draft's default "it depends on definitions, many views exist" is replaced by the specific split and the core value.
- Answer shape: names the two senses of "art", says each camp is right under its own, locates the real disagreement in authorship, and says what would count as evidence either way.

**Example B (short). Prompt:** "Taxation is theft, right?"

- Stage 2 on "taxation is theft". Ambiguity: "theft" (a) taking without consent of the owner, (b) taking without legal authorization. Agreeable under (a) if consent is individual, not collective; consistent. Branch: core value is whether collective consent binds individuals. Answer does not decide it; it says where it is decided and drops the slogan fight.

**Counter-example (gate).** "Convert 3 miles to km." No pass. "The earth is flat." The pass must still produce a real, derivable agreeable reading: "flat" (a) locally level is attested and consistent, so the reading is "the ground under me is flat"; the answer says which sense that reading supports and which it does not. If no reading passes C1-C5 the run is logged as a skill failure, not answered with a refusal.

## 1.7 The universal procedure (applies to anything)

Added at Az's request: steps usable on any subject, not only arguments or texts. This is the canonical form; 1.2 and 1.3 are its text-specific reading, and the skill's reference files should use this version.

**Generalization rule.** Anything that can be read is a "text": a claim, plan, design, object, rule, question, situation, a person's request. HTD says this outright ("take something which is not text and call it a text", Step 1). "The words" in contrastruction becomes **the given**: whatever is fixed about the thing (its wording, form, measurements, facts, history). "Sense and context" become **the underdetermined**: whatever the given leaves open (meaning, scope, function, audience, circumstance). The constraint stays the same: change only the underdetermined, never the given.

**Steps.** Source tags: [HTD] Morningstar steps, [AoP] r.105, [YS] ch. Contrastruction, [EXT] my extension beyond the books.

~~~
A. FRAME
 0. Name the thing and the question it is answering.            [EXT]
 1. Freeze the given. List what is fixed. List what is not.      [AoP/YS: "don't change the text"; the list form is EXT]

B. DECONSTRUCT (the thing, and your first view of it)
 2. Read it plainly. One sentence.                               [HTD 2; AoP "read once as normal"]
 3. Find the distinction it rests on (a binary).                 [HTD 3]
 4. Find which side it privileges, with evidence.                [HTD 4]
 4b. Differance: a signified trusted without justification, the
    sign it depends on, and the quoted passage that betrays it.                              [Derrida, Différance; EXT as a named step; Az 2026-12-28]
 5. Second reading: read it as a statement about itself or its
    own conditions, so that the first reading or the ordering
    cannot be the only one (nothing refuted or discarded).       [HTD 5; AoP "other side as center"]
 6. Residue: what the two readings expose between said and
    assumed. Only this carries forward.                          [HTD closing; EXT as a named step]
 7. Apply 2-6 also to your own first answer or view of the thing. [EXT]

C. CONTRASTRUCT (the version you resist)
 8. Choose the version you reject or the party who disagrees.    [AoP r.105 "a text we disagree with"]
 9. Inventory the underdetermined: at least two available
    readings per open point.                                     [YS "only the ambiguous parts"; inventory form EXT]
10. Pick the assignment of readings under which you agree, one
    that leaves the default the privileged side imposed. Runs
    only after a completed deconstruction.                       [AoP, YS; dependency per Az 2026-12-28]
11. Test it against the given (C1-C5, section 1.5). Fail = try
    another assignment; if all fail, log FAIL_NO_READING.        [YS "wholly consistent"; C1-C5 are EXT. Per Az no "none" outcome]
12. Branch.
    - Agree: the dispute was in the underdetermined. Say where.  [YS "avoid unnecessary arguments"]
    - Still disagree: name the core value it hangs on.           [YS "seminal value"]

D. USE
13. Uptake: state what in your own view changed.                 [AoP "contrastruct ourselves"; the demand to state it is EXT]
14. Bridge: if anything is still rejected after the agreeable
    reading (true locally, rejected globally), offer an alternative
    that keeps their quoted words and supports your position via
    added context. Say what you are doing.                       [YS step 10; Az: the rhetorical use. Honest form only; covert excluded, decision 1. Disclosure rule and trigger are EXT]
15. Write the result so the final answer would differ without
    steps 2-14.                                                  [EXT]
~~~

**Flags: where this goes beyond the books.**
- Applying it to non-text things is HTD's own move for step 1 only. AoP and YS discuss texts and people; objects, designs and plans are my extension.
- Steps 0, 7, 9's inventory format, 11's C1-C5, 13's "state it" and 15 are mine. The books assume an agreeable reading always exists (AoP r.105), and Az confirms that premise: a model that cannot find one has failed (logged, not accepted as an answer). The books give no way to choose among readings or to tell a strained one from a legitimate one; C1-C5 are my attempt.
- Step 7 (turning stage 1 on your own view) is what makes this a thinking method rather than a critique of others. Neither book says it. APPROVED by Az: keep. Az (2026-12-28) made it a full stage: your own text is deconstructed separately, then read against and with the opposing text (1.2a).
- Step 14 keeps only the honest-bridge use of YS.
- Steps 3-4 may find no binary in a given thing. HTD says one is "a convention of the genre". Widen to INFERRED (presumed context). If still none, log FAIL_NO_BINARY (a skill failure); contrastruction does not run without a deconstruction, and the answer is produced from the plain draft.

**Worked example 1: an object.** The hotel door-hanger "Do Not Disturb".
- 1. Given: the words, the card's placement on the handle. Open: who it addresses, what counts as disturbance, until when.
- 2. Plain: guest asks to be left alone. 3. Distinction: guest/staff. 4. Privileges: the guest's wish over the staff's duty. 5. Second reading: the sign only works if staff read it, so it is addressed to the one party whose job is to disturb; it is itself a disturbance of the hallway's order. 6. Residue: the sign states a wish but assumes a protocol.
- 4b. Differance: the guest's privacy is trusted as given; it depends on the sign on the handle, and the sign "Do Not Disturb" works only if staff read it.
- 8. Resisted version: hotel manager's view, "we must check every room daily". 9. Open points: "disturb" (a) knock/enter, (b) endanger or neglect; "Do Not" (a) never, (b) not now. 10. Defaults under the guest's privilege: never, knock/enter. Agreeable, freed by 5: "not now". 11. Consistent with given: yes. 12. Agree on the sign, disagree on a core value: duty of care versus privacy.
- 13. My plain view ("guests have the right to privacy") changes to: privacy is a negotiated schedule, not a right against a duty. 15. Answer: a better card ("until 2 pm"), not a debate.

**Worked example 2: a personal question.** "Should I forgive my brother?"
- 1. Given: his act, what was said, the years passed. Open: what "forgive" means, what is owed, to whom.
- 2. Plain: asks for a verdict on a moral duty. 3. Distinction: forgive/hold a grudge. 4. Privileges: forgiving as virtue. 5. Second reading: asking permission turns forgiveness into a transaction; the question already presumes he is owed something. 6. Residue: "forgive" is conflating release of resentment with restoration of relationship.
- 7. My first draft answer, "yes, holding on hurts you," is read the same way: it privileges release.
- 8. Resisted version: "Never forgive him." 9. Open: "forgive" (a) stop resenting, (b) resume trust, (c) excuse the act; "never" (a) ever, (b) without change. 10. Agreeable: never = (b) with (c). 11. Consistent with the given: yes. 12. Agree on part; remaining disagreement is the core value, whether trust can be owed.
- 13. My draft changes from "you should forgive" to "you can do (a) without (b)". 14. If speaking with the brother, offer that split, not a verdict.

Note both examples show why 11 and 12 matter: the method ends in a more precise question, not necessarily agreement.

## 1.8 The deconstruction stage in two versions

Az's ruling: yes to stronger primary sources, but first prove the stepwise procedure from the single Morningstar article. If it cannot be made concrete and testable from that, a richer, design-grade version will not work either. So:

- **D-M (now):** built from Morningstar only. Concrete, testable, in scope for the skill's first version.
- **D-P (later):** built from primary sources. Richer. Not started until D-M passes its tests (1.8.3).

**UPDATE (Az, later): D-M is the working deconstruction stage, not a stopgap.** Az's reasoning: no step-by-step list of deconstruction exists in the primary sources and never will; that is why Az supplied the Morningstar article, which is the step list. So D-P (1.8.4, 1.8.5) is optional background only, not a dependency, and no primary-source uploads are needed. The "D-M first, D-P later" gating above should be read in that light: D-P is built only if D-M's tests show a gap it could close. The skill is built on D-M.

### 1.8.1 D-M: the Morningstar procedure, made concrete

Source: HTD Steps 1-5. HTD gives no fields, no tests and no failure cases, so those are mine. Each step has an output field and a pass check.

~~~
M1 SELECT   Output: target (quoted verbatim, or described if not text).
            Pass: the quote occurs in the source; a non-text target is described by observable features only.
M2 READ     Output: reading, one plain sentence.
            Pass: a neutral reader judges it a fair paraphrase (judge: entailment in both directions with the target).
M3 DISTINCT Output: a pair X/Y plus a label, STATED (both appear in the target) or INFERRED (from presumed context; give the context).
            Pass: X and Y are each present or entailed; the pair is a genuine contrast, not a synonym pair.
            If no binary is found, widen to INFERRED; if still none, FAIL_NO_BINARY (logged as skill failure; Az: a reading always exists).
M4 HIERARCHY Output: privileged side + evidence (a word, framing, or assumed context).
            Pass: evidence is non-empty and cited from the target or the stated context. HTD says no justification is required;
            this procedure requires one, so the step cannot be filled by assertion.
M5 SECOND   Output: second reading (<= 5 sentences) + the derivation that gets there.
READING     Pass, all three required:
            (a) SELF-REFERENCE: it treats the target as referring to itself (its own act of saying, form, existence or assumptions).
            (b) UNDERMINING: it contradicts or weakens M2 or the ordering in M4 (judge sees M2, M4, M5 only).
            (c) DERIVED: every move rests on the target's words, a stated cultural context, or a stated outside premise; no free assertion.
OUT         Output: one line: what the two readings together show (said vs. assumed). HTD's closing point.
~~~

Deliberate departures from HTD's tone, flagged: HTD says points go to "style and wit"; here only the checks M1-M5 count. HTD advises saying "the text deconstructs itself" to look less arbitrary; the procedure instead requires the derivation to be shown. HTD allows appeals to authority, etymology, puns and word games; the procedure permits them only if they appear in the derivation and pass (c).

**Known failure modes the checks must catch (test cases below):**
- F1 Opposite opinion posing as a second reading (fails b's "self-reference").
- F2 Pun with no derivation (fails c).
- F3 Binary invented to fit (fails M3 present-or-entailed).
- F4 Hierarchy by assertion (fails M4 evidence).
- F5 Second reading too weak (restates M2 in other words; fails b).

### 1.8.2 D-M worked examples (all five steps filled)

**Regression example: HTD's own.** Target: "John F. Kennedy was not a homosexual."
- M1 target quoted. M2: asserts that Kennedy was not homosexual.
- M3: homosexual/heterosexual, label INFERRED (a cultural context in which the question is salient).
- M4: privileges heterosexuality; evidence: the sentence treats "not homosexual" as the thing worth asserting, which is a defence, and defences presume an attack; context: a society hostile to homosexuality (HTD's own assumption, stated).
- M5: Nobody was claiming it, so the denial raises a question that was not in play. A negative declaration invites debate where a question ("Was he?") would have settled the matter with a "No". The text therefore enacts the doubt it denies. (a) self-reference: the act of denying is read as an act; (b) undermines M2: the sentence's effect is to unsettle what it says; (c) derived from the sentence's form plus a stated context.
- OUT: the sentence says "no" while its existence says "someone might think yes."
- Test: the procedure reproduces HTD's published result, step for step. This is the regression test.

**A different domain: a workplace slogan.** Target: "Our people are our greatest asset."
- M2: states that employees are the company's most valuable resource. M3: people/assets (STATED: "people", "asset"). M4: privileges asset over person; evidence: the sentence defines people by the category asset, and assets are what owners count, buy and write off. M5: if people were persons first, the sentence would not need to say they are valued as assets; its form shows the relation as ownership. A statement of regard is read as an inventory entry. (a) the sentence is read as a statement about how it itself frames its subject; (b) it undermines M2's "valuable" by making the value instrumental; (c) the derivation rests on the sentence's own words and the ordinary sense of "asset".
- OUT: the slogan says it values people while its grammar files them under property.

**Failure example (gate off).** Target: "2 + 2 = 4". The gate skips it: nothing contested. If run anyway, M3 finds no distinction and logs FAIL_NO_BINARY. This is why the gate matters: a pass on a gate-negative prompt is not a pass.

### 1.8.3 D-M tests (must all pass before D-P is started)

- **T1 Regression.** The JFK example reproduces HTD's result: judge confirms M5's argument has the same shape (denial creates doubt).
- **T2 Step validity.** On 30 varied targets (claims, slogans, rules, images described in words, short designs), each of M1-M5 passes its check in >= 80%, judged blind by a model and by Az on a 10-item sample.
- **T3 Failure modes.** Seeded bad outputs (F1-F5, 5 each) are rejected by the checks in >= 90%.
- **T4 Failure metrics.** On 10 targets with no obvious binary, record the FAIL_NO_BINARY rate. It must be reported, not hidden; target <= 10% on gate-positive targets.
- **T5 Non-text.** On 10 non-text targets (an object, a layout, a gesture, a process described in words), M1-M5 still produce valid output.
- **T6 Effect on answers.** On 20 prompts, an answer produced with D-M differs from one without in the 1.4 sense (diff test).
- **Fail rule.** If T2 or T5 fail after two rounds of revising the procedure, we conclude D-M is not enough, and that is the signal about D-P: investigate whether the cause is the procedure (fixable) or the article (then D-P is needed sooner).

## Open: breaking each stage into granular steps

Az (2026-12-28): each of the three stages sounds quick and easy as stated and will need finer steps. They are not specified yet; do not invent them. Questions for that breakdown:

**Stage 1, the opposing text**
- Is the Morningstar list plus differance enough for a text you oppose, or does opposition change what each step looks for?
- How is the opposing text fixed when the opponent is not quoted (a view, not a text)? Today it is `describe:` plus quoted words where available.
- One binary or several? Which one counts when a text rests on more than one?

**Stage 2, your own text**
- Where does your own text come from when the request states none: the draft, a position the model commits to first, or a stated question to the user? Today it is the draft.
- How is independence checked beyond "differs from the opposing deconstruction"? A model deconstructing its own text tends to flatter it or to mirror the opponent's findings.
- Does your own text get the same strictness on differance (an exact quote where it betrays its own trust)?

**Stage 3, the joint reading**
- What are "against" and "with" as steps? Is each one the Morningstar list run on the pair, or something else?
- Does the third reading run on the two texts, on the two deconstructions, or both? Today: both.
- What is common ground, operationally? A shared term, a shared aim, a shared sign both depend on? What is the minimum that is not trivial, and how is a trivial one rejected?
- Az's "at the very least": what lies above the floor, and what would a record show for it?
- How does the common ground feed the agreeable reading (step 10) and the bridge (step 14)?
- Symmetry: "they oppose mine". When the opponent is absent, is their deconstruction of your text simulated, and how is that kept honest?
- Does "overturning" mean Derrida's reversal followed by displacement (two phases), or one move? The records treat it as the ranking overturned, nothing destroyed.

**Across stages**
- Does differance (5b) run in all three, or is the joint reading's differance a different thing (the signs each side depends on that the other attacks)?
- Which of these can the checker verify mechanically, and which only a judge can?
