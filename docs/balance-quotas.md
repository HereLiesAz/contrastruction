---
title: Balance quotas and the move-cap warning
status: draft for Az to confirm; the move vocabulary and tags are Claude's, unconfirmed
code: contrastruct/balance.py (warnings only); tests/test_balance.py; draft tags in evals/seeds/moves_draft.json
---

# Why

The 100 seeds and the 24 smoke records lean one way. Measured on all 124 (tags below are draft):

~~~
second.undermines   hierarchy 103 (83%)   reading 21 (17%)
label               STATED 98 (79%)       INFERRED 26 (21%)
move                supplement 43 (35%)   self_reference 24   hierarchy_exposure 17   undecidable 11   aporia 11
                    definition_by_lack 10   binary_inversion 4   ungrounded_premise 4   enacted_denial 0
~~~

Most differance steps say the same thing: the privileged side depends on the suppressed one, or on a word the text does not examine. A student trained on that distribution learns that move. See [scale-up-plan.md](scale-up-plan.md) section 3.

# Moves: the vocabulary, for Az to confirm

"Move" here means what the second reading does. The names come from the table in [real-examples.md](real-examples.md) (the Derrida and de Man excerpts), plus the JFK case in [method.md](method.md) 1.8.2, plus two I saw in the seeds that the docs do not name. Whether each counts as distinct is Az's call.

~~~
move                 source    what it does                                              seed example
supplement           docs      the privileged side needs the suppressed one              P01 society needs government
undecidable          docs      a key term has two senses and the text needs both         S06 the Union, S21 "mini" and "just"
binary_inversion     docs      the ranking runs the other way when its terms are followed  S48 Bierce, S72 Emerson
hierarchy_exposure   docs      the ranking comes from wording or context, not content    S16 "costs", S37 price as wrong
aporia               docs      the premises lead to a point the text cannot pass         S07, S18, S42
self_reference       docs      the text does, in saying it, what it says or forbids      S23 "basic logic", S25 screens
enacted_denial       docs      a denial raises the question it denies                    none yet (the JFK case)
definition_by_lack   proposed  a category exists only through what it is set against     S17 alien, S74 employee
ungrounded_premise   proposed  the claim rests on a ground nobody checked                S59, S70, S77
~~~

Left out on purpose: "second reading" and "method statement" (in the real-examples table) are not moves; they name a record step and a kind of quotation. Not added without Az: named Derrida moves that the docs do not use (for example trace, iterability, the pharmakon). Each would need its own seed examples first.

**Missing in the seeds:** enacted_denial (0), binary_inversion (4), ungrounded_premise (4). The generator should be steered to those, and Az should say whether enacted_denial is a move of its own or a case of self_reference.

# Draft quotas for the P2 run (about 1,500 accepted rows)

~~~
axis          value                    target share   cap / band
move          supplement               25%            cap 30% (the warning)
              self_reference           15%
              hierarchy_exposure       12%
              undecidable              12%
              aporia                   10%
              definition_by_lack        8%
              binary_inversion          8%
              ungrounded_premise        5%
              enacted_denial            5%
              (each docs move below 4% is reported as thin)
undermines    hierarchy                60%            band 30-70%
              reading                  40%
label         STATED                   60%            band 30-70%
              INFERRED                 40%
cross-cell    label x undermines       no cell below 15% (STATED/hierarchy 36, STATED/reading 24, INFERRED/hierarchy 24, INFERRED/reading 16)
~~~

How they are applied: each target is assigned a cell before generation, and the teacher prompt says which `undermines` and which move to aim at. The teacher must declare `second.move`. At acceptance, a value that has reached its cap stops being accepted; thin values keep being generated with a steering prompt. The move is an optional field, so the step validators and existing records are unchanged. The quotas are my proposal and have no data behind them beyond the table above.

# The warning

`contrastruct/balance.py` reads a set of records and prints warnings only. It does not reject anything.

~~~
python3 -m contrastruct.balance evals/seeds/stage1_seeds.json --moves evals/seeds/moves_draft.json
~~~

It warns when: one move is above the cap (default 30%, `--cap`); a docs move is below 4%; more than a quarter of records have no move; `undermines` or `label` is outside its band. Below 20 records it says nothing. Records with no declared move and no sidecar tag are counted as untagged; there is no keyword guess. A guess was tried on a 15-record spot check and matched my reading about a third of the time, so it was removed.

On the 124 seeds and smoke records with my draft tags it gives:

~~~
WARN: move 'supplement' is 43/124 = 35%, above the 30% cap
WARN: move 'binary_inversion' is thin: 4/124
WARN: move 'enacted_denial' is thin: 0/124
WARN: undermines 'hierarchy' is 103/124 = 83%, outside 30%-70%
WARN: undermines 'reading' is 21/124 = 17%, outside 30%-70%
WARN: label 'STATED' is 98/124 = 79%, outside 30%-70%
WARN: label 'INFERRED' is 26/124 = 21%, outside 30%-70%
~~~

# Limits

- The move tags in `evals/seeds/moves_draft.json` are one pass by Claude on each record's differance text. They are unconfirmed. The supplement share (35%) is close to the cap, so a few retags could move it under or over. Treat it as "about a third", not as a measurement.
- A record often does more than one move; a single tag hides that. If Az wants two tags per record, the warning counts each.
- The cap and bands are the coordinator's 30% and my 30-70%. They are warnings, not findings.
- A balanced count does not make the second readings good. The judge and Az's read are still the quality gate.

# For Az

1. Which of the nine moves count as distinct? Is enacted_denial separate from self_reference?
2. Confirm or correct the draft tags (124 in `evals/seeds/moves_draft.json`), starting with the 12 not tagged supplement or self_reference.
3. Accept the quota table, or change it.
