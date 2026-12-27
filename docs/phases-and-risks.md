---
title: Phases, risks, open questions
status: plan
source: build plan sections 5-6
---



# 5. Phases

~~~
P0  Decisions (section 6)                        you
P1a D-M (section 1.8) concrete + tests T1-T6      me   <- first; gate for everything below
P1b Skill v0 + check_record.py + eval harness     me
P1c D-P (1.8.4-1.8.5): OPTIONAL background only    me, only if D-M tests show a gap
P2  Gold set: you approve 50-150 examples         you + me
P3  Skill v1 tuned on P2; exit criteria 2.5       me
--- active scope ends here; below only if the section 3 trigger is met ---
P4  Data generation + filtering                   me
P5  Pilot LoRA 8B, evaluate, iterate              me (GPU rental needs your OK)
P6  Main LoRA 14B, DPO round, final eval          me
~~~

# 6. Risks and open questions for Az

## Decisions needed

1. **Covert long-term conditioning (YS).** Recommend leaving it out. Build steps 1-6 and 8 of the definition doc (core-value detection, tone shift, getting the opponent's argument in simple terms) and not the "recondition that person / publicly support while implicitly undermining" steps. Reasons: it is the opposite of the honest-bridge use, it would be a trained manipulation capability in a public model, and nothing in the stated goal needs it.
2. **"Wholly consistent with the original."** Accept C1-C5 as the operational test, or give your own.
3. **Visible vs. hidden.** Default hidden reasoning with effects shown in the answer, plus a visible mode. OK?
4. **Right to decline.** DECIDED (Az): no. The model may not answer "no consistent reading exists"; by premise a reading always exists, and failing to find one is a failed experiment. Implemented as a logged skill failure and a metric (no-reading rate), not an accepted outcome. Harmful claims are a separate matter: the reading may find a semantic split but must not end by endorsing the harm.
5. **Who holds rights to the books for training use?** Dataset volume does not depend on them, but the gold set and examples will quote them. Tell me if you hold the rights or if I should keep quotations to short, attributed excerpts.
6. **Method sources.** ANSWERED (Az): yes to stronger primary sources, but prove the procedure from the Morningstar article first. See 1.8. Still need from Az: can you supply Culler's "On Deconstruction" or other primary texts, and which Derrida texts matter to you?
7. **Compute.** Local GPU, rented GPU, or Hugging Face Jobs? I will not start paid runs without your go-ahead.
8. **Base model.** Any preference or license constraint?

## Risks

- **R1 Sycophancy.** "Find the agreeable reading" is one word from "agree with the user". Mitigation: Stage 2 runs on T3 (the position the model resists), C1-C5, and the adversarial suite. There is no decline path (Az), so failures are logged and reviewed instead.
- **R2 Fake ambiguity.** Models will invent senses to look thorough. Mitigation: attested-sense check (C2), fake-ambiguity tests.
- **R3 Teacher circularity.** Teachers do not do this either, so synthetic data can be fluent performance of the method with none of the substance. Mitigation: mechanical verification, diff test, your gold set as the only ground truth.
- **R4 Ceremony.** LoRA learns the form (headers, "two readings") not the operation. Mitigation: pass lives in reasoning, answer is judged on effects, DPO against "explains it" and "decorative pass".
- **R5 Relativism.** Everything becomes "semantic dispute". Mitigation: required branch for core values; judged on whether the answer still locates real disagreement.
- **R6 Caricature ceiling.** HTD reduces deconstruction to a formula and says critics are rewarded for cleverness. Training on it could teach cleverness-as-method. Mitigation: judged on (4) "genuinely undermines", not stylistic points; consider primary sources.
- **R7 Capability regression and verbosity** from LoRA. Mitigation: gate-negative data, regression suite, token budget.
- **R8 Ethical tension in the source itself** (honest bridge vs covert steering, definition doc section 4). A model trained on both inherits both. Mitigation: decision 1.
- **R9 Evaluation by the people who built it.** The judge and the generator share blind spots. Mitigation: you as the final judge on the gold set; separate judge model.
- **R10 Cost creep** at P4-P6. Mitigation: phase gates; no paid compute without your yes.
