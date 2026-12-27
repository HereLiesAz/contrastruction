---
title: Skill design
status: design; skill v0 is in skills/contrastruct
source: build plan section 2
---



# 2. Skill / plugin design

## 2.1 Structure

~~~
contrastruction/
  .claude-plugin/plugin.json
  skills/contrastruct/
    SKILL.md                  # trigger, gate, two-stage procedure, output contract
    references/
      method-deconstruct.md   # section 1.7 steps 2-7, any subject
      method-contrastruct.md  # section 1.7 steps 8-14; consistency test C1-C5
      examples.md             # worked cases incl. gate-off and adversarial cases
      anti-patterns.md        # "explaining instead of doing", sycophancy, fake ambiguity
  commands/contrastruct.md    # /contrastruct <text> visible mode
  scripts/check_record.py     # mechanical verifier: verbatim, structure, diff
  evals/                      # section 4 harness
~~~

## 2.2 Making it fire without being invoked

A skill that must be called by name will mostly not run. Options, strongest first:

- **Always-on description.** Skill description phrased on prompt features (contested, disagreement, definitional, loaded binary), not on the words "deconstruction" or "contrastruction".
- **Hook.** A prompt-submit hook that appends one short reminder (gate rules + "run the pass in reasoning before answering"). Cheap, reliable in Claude Code.
- **Project/system instruction** where plugins are not available: a ~300-word condensed version of SKILL.md.

## 2.3 The anti-"explain it" mechanism

The skill's output contract demands the artifact (1.2, 1.3) in the model's reasoning, with quoted spans. Models can describe a method without quotes; they cannot fill `ambiguities[]` with real quoted spans and two senses without doing the work. `check_record.py` verifies that quotes occur in the source text, senses differ, and `draft_change` is non-empty. Used in the eval and in data filtering (section 3), not at runtime.

## 2.4 The "otherwise" skill

Candidate role: generate alternative sense/context frames for the ambiguity inventory (Stage 2 step 2), where the shared-mechanism ranking supplies readings the model would not produce by default. It has no consistency filter, so C1-C5 stay in contrastruction. I have not inspected the otherwise repo or skill; treat this as a hypothesis to test, not a design commitment. Test: does adding it raise the diversity of valid senses without raising C-failures?

## 2.5 Exit criteria for the skill phase

- Fires on >= 80% of gate-positive prompts and <= 10% of gate-negative, unprompted.
- >= 90% of fired records pass `check_record.py`.
- Beats base model in blind comparison (section 4) on at least the "pass changes the answer" rubric.
- You have personally approved >= 50 examples as "that is the method". These become the gold set.
