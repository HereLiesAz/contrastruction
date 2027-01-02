# Documentation

Read in this order.

1. [definition.md](definition.md): what contrastruction is, what it is for, tensions in the sources. Authors' words are quoted; project readings are marked `[INFERRED]`.
2. [method.md](method.md): the behavior spec and the universal procedure (frame, deconstruct, contrastruct, use). Each step is tagged by source: `[HTD]`, `[AoP]`, `[YS]`, or `[EXT]` (this project's extension).
3. [skill-design.md](skill-design.md): how the skill is built and made to fire.
4. [test-plan.md](test-plan.md): how we tell doing from describing.
5. [lora-fallback.md](lora-fallback.md): planned fallback, not pursued.
6. [training-data-plan.md](training-data-plan.md): plan for generating training text (priority since 2026-12-28); no corpus yet.
7. [decisions.md](decisions.md): what is decided and what is open.
8. [phases-and-risks.md](phases-and-risks.md): build order and risks.
9. [primary-sources-background.md](primary-sources-background.md): optional Derrida-based background. Not a dependency.
9. [pipeline.md](pipeline.md): the scripted `contrastruct` CLI, what is deterministic, the Otherwise integration.
10. [real-examples.md](real-examples.md): real excerpts of deconstructive moves (Derrida, de Man), mapped to the skill steps; fixtures in `evals/real/`.
11. [seed-records.md](seed-records.md): 100 draft Stage 1 deconstruction records on real web and public-domain text; data in `evals/seeds/`.
12. [scale-up-plan.md](scale-up-plan.md): plan to grow the 100 seeds to a trainable corpus (sizes, pipeline, validation, diversity, splits, Stage 2 reuse); plan only.
13. [smoke-run-1.md](smoke-run-1.md): 24 in-session Stage 1 records run through the validators; what the result does and does not show; data in `evals/smoke/`.
14. [balance-quotas.md](balance-quotas.md): skew warnings (`undermines`, label, kind, source, author); the move family and vocabulary to confirm; four enacted-denial seeds in `evals/seeds/enacted_denial.json`.
15. [smoke-run-2.md](smoke-run-2.md): 11 in-session records aimed at the balance check (thin topics, INFERRED, reading, enacted denial, binary inversion); data in `evals/smoke/`.
16. [free-teacher.md](free-teacher.md): a free Kaggle or Colab teacher (Qwen3-14B AWQ) for Stage 1 generation; `notebooks/contrastruct_free_teacher.ipynb`; how a weaker teacher is caught.
17. [prompt-p6.md](prompt-p6.md): diagnosis of the 700-target p5 run and what prompt p6, the checks and the sampling change.
18. [differance-p7.md](differance-p7.md): differance as a double entendre (differ and defer), the entendre step and the deferral fields.
19. [teacher-prompt-p7.md](teacher-prompt-p7.md): the p7 teacher prompt as the model sees it, generated from the code.
20. `skills/deconstruct/` and `skills/contrastruct/`: the two skills. `deconstruct` holds the method once (steps 1 to 7, p7); `contrastruct` runs it three times and adds the contrastruction. Worked examples are checked by tests/test_skill_p7.py.

Convention: markdown code blocks use tildes (`~~~`).
- [prompt-p8.md](prompt-p8.md): p8 repair of the p7 first-try différance failures (short distinction terms, verbatim loop terms, one-place betrayal, inflection-tolerant loop check).
