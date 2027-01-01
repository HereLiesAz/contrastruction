---
title: Decisions and open questions
status: living record
---

# Decided (by Az)

1. **One method, two uses.** Contrastruction is a single operation. Use 1 reshapes the reader (AoP remark 105). Use 2 engages another party (YS). Only what is done with the agreeable reading differs.
2. **Two reasoning passes.** Inside one answer the model runs deconstruction, then contrastruction, then revises. Gated: skipped for code, arithmetic, lookups, formatting.
3. **Skill now, LoRA as fallback.** Only the skill is pursued. The LoRA is planned in full ([lora-fallback.md](lora-fallback.md)) and starts only if the skill fails its exit criteria.
4. **No "decline" outcome.** An agreeable reading always exists. Failing to find one is a failed experiment, logged (`FAIL_NO_READING`, `FAIL_NO_BINARY`, `FAIL_NO_OPEN_POINTS`) and counted as a metric, never presented as an answer. Harmful claims: the model may find the semantic split but must not end by endorsing the harm.
5. **Step 7 kept.** The method is also run on the model's own first answer (self-deconstruction). Neither book says this; it is what makes the method a way of thinking rather than a critique of others.
6. **Deconstruction source.** The Morningstar article is the step list (D-M) and the working stage. No step-by-step procedure exists in the primary sources. Primary-source work (D-P) is optional background, built only if D-M's tests show a gap.
7. **"Deconstruction" means the philosophical sense** (Derrida), not a general "take apart".
8. **Covert conditioning excluded.** YS's long-term "recondition that person" use is not built. Step 14 keeps only the honest bridge.

9. **Contrastruction depends on deconstruction (Az, 2026-12-28).** Contrastruction is not a way of explaining away the other view. It is possible only after deconstruction, because deconstruction frees the reading from an unjust semantic bias (the privilege of one sense). A contrastruction record must carry the `freed` link and a choice that moves off its default; checked by `check_record.py`. Without a completed deconstruction, no contrastruction runs and the failure is logged. Supersedes the earlier examples that only found a reading.
10. **Deconstruction is not dissection, reduction, destruction or debunking (Az, 2026-12-28).** It is Derrida's: it shows what a text's ranking of terms depends on and defers to, discards nothing, and refutes nothing. Stated in SKILL.md, the system prompt and the method docs; a test fails if skill docs or prompts describe it as taking apart.
11. **Differance is a named step, 5b (Az, 2026-12-28; spelling read as différance, to confirm).** Between hierarchy (5) and second reading (6), because the second reading is derived from it. It is one step: the signified trusted without justification, the sign it depends on, and the quoted passage that betrays the dependence (Az's later description of the step; no separate signified step). Grounded in the Derrida excerpts, R07 and R08 from Différance among them. Numbered 5b so step numbers elsewhere do not shift.

12. **Contrastruction is three deconstructions (Az, 2026-12-28).** Deconstruct the opposing text; separately deconstruct your own; read the two against and with each other in a third deconstruction, whose result is, at the least, common ground (required, checked). Supersedes the "freed reading" framing where they differ and replaces the earlier own-draft step (7) with the own-position deconstruction (7a). The no-decline rule stands: no common ground is a logged skill failure. The three stages are coarse placeholders; granular steps come later and their open questions are listed in method.md.
13. **Differance is a double entendre; the step is rebuilt (Az, 2027-01-01, prompt p7).** Differance = differ and defer. The step forces the deferral: a reading under which the favored side fails and the unfavored side succeeds, so the reader, betraying their own bias for the favored side, defers to the other. A double entendre is found first (step 3a) and always exists; every text yields one. Any reading will do, with any claims. `undermines` is no longer a choice (the deferral undermines the hierarchy). Enactment and the loop are fields. Otherwise is called on every record and is optional for validity. The p5/p6 data is kept and marked legacy. See [differance-p7.md](differance-p7.md).

# Open

1. **The five-point consistency test.** "Wholly consistent with the original" (YS) has no fixed original. The project proposes C1-C5 (verbatim, attested sense, no added premise, no contradiction, third-party plausibility). Not yet ruled on; meaning of "consistent with original" remains open.
2. **Visible versus hidden.** Proposed: hidden reasoning with effects shown in the answer, plus a visible mode (`/contrastruct`). Unconfirmed.
3. **Quotation rights.** Short attributed excerpts only until the rights position on the books is confirmed.
4. **Compute and base model** for the LoRA path, if ever triggered. No paid runs without go-ahead.
5. **Role of the `otherwise` skill.** Prototype reading (to confirm): deterministic evidence for open points (association-cluster sense candidates) and optional context frames when widening. See [pipeline.md](pipeline.md). Untested for effect; frames off by default.
6. **Scripted pipeline.** Prototype exists (`contrastruct/`). Open: a different model for C2-C5, and whether a scripted run beats the skill-in-context pilot.

Risks R1-R10 are in [phases-and-risks.md](phases-and-risks.md).
