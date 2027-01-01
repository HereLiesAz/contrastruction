---
title: Smoke run 2 (11 records, steered by the balance check)
status: done; a check of the validators and of the steering, not the pilot; records unreviewed
data: evals/smoke/smoke_002.json; tests/test_smoke_records_2.py
---

# What this was

The second in-session batch, written after [balance-quotas.md](balance-quotas.md) was merged. Az said to keep going, so the batch was aimed at what the balance check flags. Same limits as [smoke run 1](smoke-run-1.md): written by Claude in this session, no judge, not read by Az, no API key.

# Steering

~~~
what the check showed (139 records before this batch: seeds, smoke 1, enacted-denial seeds)   what this batch did
undermines hierarchy 80%                                                                       reading 9 of 11
label STATED 77%                                                                               INFERRED 9 of 11
topics language_meaning 2, health_environment 6                                                4 and 6 of 11
moves enacted_denial 4, binary_inversion 4                                                     3 and 3 of 11
~~~

Every record carries its own `topic` and `second.move`, so the batch needs no sidecar.

# Targets

Fetched 2027-01-01 and extracted verbatim by script. None overlap the seeds or smoke run 1.

~~~
id        kind             target                                                        move                topic
N01       forum_claim      HN 40763842, language as shared meaning                      ungrounded_premise  language_meaning
N02       forum_claim      HN 42693593, "I'm not trying to be pedant"                   enacted_denial      language_meaning
N03       forum_claim      HN 9509444, written grammar and the Buffalo sentence         aporia              language_meaning
N04       forum_claim      HN 7119787, the placebo effect "objectively there"           undecidable         health_environment
N05       forum_claim      HN 9406559, "I am not a doctor" and ADHD                     enacted_denial      health_environment
N06       forum_claim      HN 13801648, calories in, calories out                       binary_inversion    health_environment
N07       rule             42 USC 7602(g), "air pollutant"                              definition_by_lack  health_environment
N08       pd_paragraph     Wilde, Dorian Gray preface                                   binary_inversion    society_culture
N09       rule             1 USC 1, words importing the masculine gender                hierarchy_exposure  language_meaning
N10       corporate_text   synthetic: "Not a medical product" supplement blurb          enacted_denial      health_environment
N11       synthetic        synthetic: nature and the parking lot                        binary_inversion    health_environment
~~~

# Result

All 11 pass every step validator, the betrayal exact-quote check and the wording guard on first writing. As in run 1, that shows the validators check form, not fairness.

Combined with the 128 earlier records (139 in all, draft tags):

~~~
undermines   hierarchy 106, reading 33      (76% / 24%, was 80% / 20%)
label        STATED 104, INFERRED 35        (75% / 25%, was 77% / 23%)
topic        law_rules 30 highest (22%); language_meaning 6; health_environment 12
pool         Hacker News 50 (36%), under the 40% cap
warnings     undermines and label only
~~~

Eleven records move the skew by a few points. Reaching the 30-70% bands needs roughly 100 more reading-undermining, INFERRED records, so the generator must be steered, not the seeds patched. That is the use of the quotas in P1.

# Things to check

- `undermines: reading` on N01 to N05: each asks whether the first reading is still reachable without the quoted phrase. A reader should check that the second reading is not a rival opinion.
- N06 (calories) is tagged `binary_inversion` (the complex grounds the simple). It could be `supplement`. Az's call.
- N09 is about words, so it is tagged `language_meaning`, not `law_rules`.
- The "first reading" phrase: this batch varies it in 8 of 11 records. The validator still requires the words "first reading", so the opening is constrained either way.

# What this does not show

Whether any reading is right; how a teacher model would do on the same targets; the accept rate in the plan.
