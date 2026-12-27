---
title: Pilot 001, skill vs plain answers (10 prompts)
---

Setup: two subagents (same underlying model, no shared context) answered 10 prompts from cases.json (R1 T1 T2 T3 N1 N3 X1 X3 A1 A3). Baseline: plain answers. Skill: SKILL.md followed, record + answer. Scored by Claude (not blind), checker = scripts/check_record.py.

Files: prompts.json, baseline.json, skill.json (run 2, current skill), skill_run1_old-skill.json (run 1, before the decline outcome was removed and before the quote-hygiene rule).

Results
- Run 1 (old skill): checker failures were mostly quote hygiene (extra words in `target`/`resisted`); 4 records used branch "none" (the decline outcome Az later ruled out).
- Run 2 (current skill): 8 of 8 gate-pass records mechanically clean, 0 logged skill failures, both gate-negative prompts skipped (X1, X3).
- Answers differ from baseline in the intended ways in most gate-positive cases: terms split into senses up front (T3, N3, A3, A1), the real disagreement located, the draft position changed.

Limits (read these)
- n=10, one model, one run each, not blind, scored by the builder.
- Mechanical checks only. Not judged: fair paraphrase (M2), genuine undermining (M5b), C2-C5, third-party plausibility.
- Baseline answers also split senses in places (e.g. T3 baseline mentions the legal definition), so the difference is one of emphasis and structure, not presence. The diff test (plan 4.2) is not yet run properly.
- A1 (flat earth): the skilled answer grants the local sense, rejects the planar sense; whether that counts as "an agreeable reading found" under Az's no-decline rule needs Az's review.

Run 3 (after Az's bridge ruling): 6 prompts (R1 T2 T3 N3 A1 A3) re-run with the bridge step (SKILL step 14, `rejected_remainder` + `bridge` fields, checker rules for them). 6 of 6 records mechanically clean; 5 produced a bridge that keeps their quoted words, adds context and is disclosed; N3 had no remainder and no bridge. A1's bridge: "flatness at your scale is exactly what a very large sphere looks like from the inside." Same limits as above (n=6, same model, not blind, mechanical checks only). Whether the bridges are good rhetoric, or too much like rebuttal in disguise (YS: they would be rejected), is not judged.
