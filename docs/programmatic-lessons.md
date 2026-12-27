---
title: What contrastruct can borrow from Otherwise's way of working
status: design note, nothing implemented beyond PR 5
---

Otherwise is not a dependency here. This note takes its habits, not its data. Otherwise's habit: put the structure in typed data,
make selection and validation code, call a model only for narrow judgments, and keep the evidence for each decision. The
current pipeline does the last two partly. It has no data model of its own.

# 1. Patterns worth borrowing

| Otherwise does | Contrastruct today | Proposal |
| --- | --- | --- |
| Typed rows (`id ROLE domain bridges`), one validated loader | A free-form JSON record checked at the end | A typed record: nodes and edges with ids, validated as they are written (section 2) |
| Closed taxonomy with one-line definitions; a bridge must be a listed id | Open-point senses and core values are free text | Closed lists for kinds of open point, kinds of hierarchy and kinds of core value; the model picks ids and the code rejects others |
| A pair is a candidate only if it shares a declared mechanism | A reading is accepted if the model says C2-C5 hold | A reading is a candidate only if every choice cites a span and a listed sense; code enumerates candidates (section 3) |
| One formula, ties broken by id, so output is reproducible | The model picks the first assignment that passes | Code ranks passing assignments by a stated rule |
| Unknown is never zero; missing evidence adds nothing | A missing field is a validator error or a default | Record `unknown` explicitly (for example no attestation found) and never count it as support or as failure |
| Evidence kept per decision | Trace keeps prompts and replies; the record keeps results | Each judgment stores who judged (model name, fresh or not), against what evidence |
| Golden files shared by every implementation | Replay scripts and a pilot | Golden records for the 21 cases, so a prompt or code change shows as a diff |
| Intent: preserve the original, never read dissatisfaction as direction, change one verified axis at a time, only explicit acceptance changes the baseline | Step 15 requires only that the answer differ (similarity under 0.97) | Revision claims must name which axes changed and code checks each claim against the text (section 4) |
| "Novelty is evidence, not proof" | The same model judges C2-C5, a known weakness | Say in the record when a judgment is same-model; allow a different judge model per step |

# 2. A contrastruct-native data model

Rows, like Otherwise's, one per fact:

~~~text
id <TAB> KIND <TAB> text-or-span <TAB> refs
t1   TARGET      "Our people are our greatest asset."
v1   VIEW        "Our people are our greatest asset."      t1
o1   OPEN_POINT  "asset"                                    v1
s1   SENSE       "something valuable"                       o1
s2   SENSE       "an owned item counted on a balance sheet" o1
a1   ASSIGNMENT  choices: o1=s1                             v1
r1   RESIDUE     "said: people matter; assumed: ownable"   t1
~~~

Code-checkable at load: spans are verbatim in their parent (C1), every SENSE has an OPEN_POINT, every ASSIGNMENT choice is a listed
SENSE (the "no added premise" mechanics of C3), ids unique. This is what `check_record.py` and the step validators already do in pieces;
the change is one schema, one loader, one place for the rules. The record the skill emits stays the same JSON; the rows are the
internal form and the trace.

# 3. A rank step: enumerate, judge, rank

Today the model proposes one assignment, is judged, and retried on failure (up to three). Instead:

~~~text
code   enumerate assignments: product of each open point's senses (cap, for example 64; prefer fewer changed spans first)
code   drop any that fail C1 or the listed-sense rule
model  one batch call: for each remaining assignment, agree true|false (under it, would you agree with the view?)
model  one batch call: C2, C3, C4 per surviving assignment, with reasons
model  fresh call: C5 on the top candidates only
code   rank survivors: score = fewest open points used, then fewest senses outside a plain dictionary sense, then id
code   FAIL_NO_READING only when the enumeration is exhausted, so a failure means "searched and found none"
~~~

Gains: "a consistent agreeable reading always exists" becomes a search that is either exhausted or not, which suits the no-decline rule
and the failure metric. The choice among several passing readings (which neither book covers) is reproducible and logged. Cost: more
tokens per run (batched, so a few calls, not many), and the model must still say which readings it agrees with. The rank rule
is a heuristic, like Otherwise's novelty formula, and must be tested, not assumed.

# 4. What must stay model-judged, and what can leave the model

Stays model-judged: whether a request is contested; the binary and its hierarchy; the second reading; the list of senses
(until an inventory exists); agreement; C2, C3, C4 and C5; the core value; the bridge and whether a vehicle's mechanism holds; the
revision itself. Code can reject malformed, unquoted, repeated, unchanged or out-of-list work. It cannot reject wrong work.

Can move to code or data: the schema and loader (section 2); candidate enumeration and ranking (section 3); the closed lists; step 15's
"did it change" test. Replace the similarity ratio with declared axes: the model states which of {term split, disagreement located,
premise surfaced, position changed} it did and quotes the new sentence; code checks the quote is in the answer and absent from the
plain draft. Sense inventory is the hard one: a checkable C2 needs a dictionary. WordNet is the obvious source and has its own
licence to read first; Otherwise ships WordNet only for its mechanism terms, so there is nothing to reuse.

# 5. Recommendation

1. Keep PR 5 as an optional adapter. It is isolated (no Otherwise means `vehicle: null`), tested, and the vehicles are a bonus, not a premise.
2. Do next: the typed record and loader (section 2) with closed lists for kinds of open point and core value. Smallest change, makes
   the rest possible, no prompt rewrite.
3. Then: enumerate-judge-rank (section 3), behind a flag, compared against the current loop on `cases.json` for failure rate and agreement.
4. Defer: sense inventory, per-step judge model, golden records (cheap, do alongside 2).
5. Not borrowing: history and vote-weighted selection (no repeated-use setting here) and the intent planner's multi-turn votes (the pipeline is one turn).
