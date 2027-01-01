---
title: Balance quotas and the skew warning
status: draft for Az to confirm; the move vocabulary and draft tags are Claude's, unconfirmed
code: contrastruct/balance.py (warnings only); tests/test_balance.py; draft tags in evals/seeds/moves_draft.json
---

# The moves are a family, and that is the method

Az (2027-01-01): every move is supposed to be self-referentially based, or at the very least adjacent to it, so seeing similarities is fine. [method.md](method.md) M5 (a) already requires it: every second reading must treat the target as referring to itself (its own act of saying, form, existence or assumptions). So supplement, undecidable, inversion, hierarchy exposure, aporia, self-reference, enacted denial and the rest are inflections of one move, the text turned back on its own saying or ranking. Resemblance between them is not skew and is not penalised here.

An earlier draft of this note capped any one move at 30% and flagged moves under 4%. That penalised the overlap the method needs. Removed. Move counts are now reported so the generator can be steered toward variety of inflection, nothing more.

# What is skew

The 100 seeds and the 24 smoke records lean in ways that are not the family resemblance. Measured on all 124 (move tags are draft):

~~~
second.undermines   hierarchy 103 (83%)   reading 21 (17%)
label               STATED 98 (79%)       INFERRED 26 (21%)
kind                forum_claim 42   pd_paragraph 32   rule 24   slogan 11   blog 5   synthetic 5   argument 4   corporate 1
pool                Hacker News 42   Project Gutenberg 28   Cornell LII 24   Wikipedia 12   Wikisource 8   blog pages 5   synthetic 5
author              Ambrose Bierce 6 of the 100 seeds (the only named author above 5%)
move (reported)     supplement 43   self_reference 24   hierarchy_exposure 17   undecidable 11   aporia 11   definition_by_lack 10   binary_inversion 4   ungrounded_premise 4
~~~

Two of these matter: `undermines` and STATED/INFERRED. A student trained on 83% hierarchy and 79% STATED learns to find a stated binary and undermine its ranking, and is weak where the text states no binary or the weakness is in the reading. Source concentration is the second: a third of the records are Hacker News comments. There is no topic tag in the records; `kind` and source pool stand in for domain until there is one.

# Moves: the vocabulary, for Az to confirm

"Move" here means what the second reading does. Names come from the table in [real-examples.md](real-examples.md), the JFK case in [method.md](method.md) 1.8.2, and two I saw in the seeds. Whether each is distinct from the others is Az's call; since they are a family, the question is only whether each is worth a separate tag when steering the generator.

~~~
move                 source    what it does                                                seed example
supplement           docs      the privileged side needs the suppressed one                P01 society needs government
undecidable          docs      a key term has two senses and the text needs both           S06 the Union, S21 "mini" and "just"
binary_inversion     docs      the ranking runs the other way when its terms are followed  S48 Bierce, S72 Emerson
hierarchy_exposure   docs      the ranking comes from wording or context, not content      S16 "costs", S37 price as wrong
aporia               docs      the premises lead to a point the text cannot pass           S07, S18, S42
self_reference       docs      the text is caught by its own claim or standard             S23 "basic logic", S25 screens
enacted_denial       Az        a denial raises what it denies                              E01 Hamlet, E02 to E04
definition_by_lack   proposed  a category exists only through what it is set against       S17 alien, S74 employee
ungrounded_premise   proposed  the claim rests on a ground nobody checked                  S59, S70, S77
~~~

**Enacted denial (Az decided 2027-01-01: its own move; the "lady doth protest too much" shape).** The act of denying something brings up what is denied. The JFK case is in [method.md](method.md) 1.8.2. The name is mine; the docs give the case and the verb "enacts". Four seed records are in `evals/seeds/enacted_denial.json`, kept apart from `stage1_seeds.json` so that file's counts stay 100: E01 the Player Queen's oath in Hamlet ("If, once a widow, ever I be wife!"), E02 and E03 Hacker News comments ("I'm not making excuses, but", "I am not a conspiracy theorist"), E04 a synthetic privacy assurance. Hand-written, unreviewed, `second.move` declared.

Left out on purpose: "second reading" and "method statement" (in the real-examples table) are not moves. Not added without Az: named Derrida moves the docs do not use (trace, iterability, the pharmakon); each would need seed examples first.

# Draft quotas for the P2 run (about 1,500 accepted rows)

~~~
axis          value                    target share   warning
undermines    hierarchy                60%            each value outside 30-70%
              reading                  40%
label         STATED                   60%            each value outside 30-70%
              INFERRED                 40%
cross-cell    label x undermines       no cell below 15% (STATED/hierarchy 36, STATED/reading 24, INFERRED/hierarchy 24, INFERRED/reading 16)   (target only; not checked by code)
kind          any one kind             at most 40%    above 40%
pool          any one source pool      at most 40%    above 40%
author        any one named author     at most 5%     above 5%, from 50 records (the scale-up plan wants 1% at the full run)
move          steering targets only, no cap and no floor:
              supplement 25, self_reference 15, hierarchy_exposure 12, undecidable 12, aporia 10, definition_by_lack 8, binary_inversion 8, ungrounded_premise 5, enacted_denial 5
              warning only if one move passes 60% (monoculture sanity check)
~~~

How they are applied: each target is assigned a cell before generation, and the teacher prompt says which `undermines` to aim at and which move to steer toward. The teacher declares `second.move`. At acceptance, a value past its band stops being accepted; thin ones keep being generated with a steering prompt. The move is an optional field, so the step validators and existing records are unchanged. The quotas are my proposal with no data behind them beyond the table above.

# The warning

`contrastruct/balance.py` reads a set of records and prints warnings only. It does not reject anything.

~~~
python3 -m contrastruct.balance evals/seeds/stage1_seeds.json --moves evals/seeds/moves_draft.json
~~~

Warnings: `undermines` or label outside 30-70%; one kind or one source pool above 40%; one named author above 5% (from 50 records; generic authors such as "Hacker News commenter" are not counted); one move above 60%. Below 20 records it says nothing. Records with no declared move and no sidecar tag are counted as untagged; there is no keyword guess (tried on a 15-record spot check, it matched my reading about a third of the time).

On the 124 seeds and smoke records:

~~~
WARN: undermines 'hierarchy' is 103/124 = 83%, outside 30%-70%
WARN: undermines 'reading' is 21/124 = 17%, outside 30%-70%
WARN: label 'STATED' is 98/124 = 79%, outside 30%-70%
WARN: label 'INFERRED' is 26/124 = 21%, outside 30%-70%
~~~

On the 100 seeds alone it adds `author 'Ambrose Bierce' is 6/100 = 6%, above the 5% cap`. No move warning fires on either set.

# Limits

- The move tags in `evals/seeds/moves_draft.json` are one pass by Claude on each record's differance text. Unconfirmed. They feed only the reported counts now, not a warning.
- A record often does more than one move; a single tag hides that.
- The bands and caps are mine, not findings.
- A balanced count does not make the second readings good. The judge and Az's read are still the quality gate.

# For Az

1. Confirm or correct the move list, and say whether the two proposed moves (`definition_by_lack`, `ungrounded_premise`) are worth separate tags.
2. Accept the bands and caps, or change them; in particular whether `kind` and pool at 40% and an author at 5% are right.
3. Do you want a topic tag on each record (for example law, work, politics, money) so domain concentration can be checked directly?
