---
title: Scripted pipeline (`contrastruct` CLI)
status: prototype v0.1; mechanics tested, model quality not yet measured
---

# What it is

A command that takes text in and gives the revised answer out, running the 15-step procedure of
[SKILL.md](../skills/contrastruct/SKILL.md) as code. Everything that can be code is code. Each judgment step is one
model call with a fixed prompt, a required JSON reply, and a deterministic validator. A rejected reply is retried with
the reasons quoted back. The finished record goes through the unchanged `check_record.py`.

~~~
python3 -m contrastruct "Our people are our greatest asset. Is that a good thing for a company to say?"
echo "..." | bin/contrastruct - --visible --record rec.json --trace trace.json
~~~

Run from a checkout: the checker is loaded from `skills/contrastruct/scripts/check_record.py` (override with `CONTRASTRUCT_CHECKER`).
Standard library only, Python 3.9 or later.

# Backends

Never hardcoded keys; everything comes from the environment.

~~~
anthropic (default)  ANTHROPIC_API_KEY, CONTRASTRUCT_MODEL (default claude-sonnet-5-6), ANTHROPIC_BASE_URL
openai               CONTRASTRUCT_BASE_URL (e.g. http://localhost:11434/v1), CONTRASTRUCT_MODEL, CONTRASTRUCT_API_KEY (optional)
replay               --script FILE of canned replies; no model; for tests and dry runs
all HTTP backends    CONTRASTRUCT_TEMPERATURE (unset by default), CONTRASTRUCT_MAX_TOKENS, CONTRASTRUCT_TIMEOUT
~~~

`openai` means any OpenAI-compatible `/chat/completions` server, which covers local models (Ollama, llama.cpp, vLLM).

# Flow and what is deterministic

~~~
SKILL step                  how                                   deterministic part
0  gate                     code pre-gate, then model             code and arithmetic skip in code; unusable reply -> run the pass
   draft                    model                                 non-empty
1-2 frame, 8 resisted       model                                 target and quotes verbatim in the input; 'written' views flagged
3  read                     model                                 at most two sentences
4  distinction              model, retry, widen, retry            two different terms; STATED terms both in target; INFERRED has context; else FAIL_NO_BINARY
5  hierarchy                model                                 side is one of the pair; evidence non-empty
5b differance               model                                 signified, sign, unjustified_trust, betrayal, shows non-empty; signified differs from sign; betrayal is an exact quote of the target; else FAIL_DIFFERANCE
6  second reading           model                                 five sentences max; not a restatement; derivation shares a run of target words; prompt carries the differance
7  residue                  model                                 residue is not a repeat
7a own position (5 calls)   model                                 own_read, own_distinction, own_hierarchy, own_differance, own_second: the same validators on the own text (input quote or draft), with its own context; betrayal quoted from the own text; else FAIL_OWN_*
7b joint reading            model                                 against, with, common_ground, from_opposing, from_own, shows non-empty; the quotes are exact in each text; against differs from with; else FAIL_NO_COMMON_GROUND
9  open points              Otherwise candidates, model           spans verbatim; two or more distinct senses; else widen, then FAIL_NO_OPEN_POINTS
10 assignment               model                                 each choice is a listed span with a listed sense (picking outside the list adds a premise), a listed default, and at least one choice moves off its default; 'freed' non-empty; prompt carries the deconstruction. Runs only if steps 3-7, 7a and 7b completed
11 consistency              C1 code; C2-C4 model; C5 fresh model  C1 recomputed in code; failures fed to the next attempt; budget exhausted -> FAIL_NO_READING
12 branch                   model                                 dissolved or core_value; core_value non-empty; no 'none'
13 uptake                   model                                 not 'nothing'
14 bridge                   Otherwise vehicles, model, fresh C5   only when branch is core_value; vehicle is a listed candidate with mechanism_holds true, or 'none'; keeps_words verbatim; fresh reader accepts the context
14 engagement               model, only with --party              non-empty
15 revise                   model                                 differs from the draft (similarity <= 0.97)
end record                  code                                  unchanged check_record.py
~~~

A failure in steps 3-7, 7a or 7b stops the run before contrastruction (it needs the three completed deconstructions); the record then carries no agreeable reading and the checker rejects one if present. Failures follow the no-decline rule. Every failure is a code in `record.failure`, a line in the failure log
(`contrastruct-failures.jsonl` by default), exit code 2, and an answer anyway (the plain draft, or the best reading's
revision). Codes: `FAIL_NO_BINARY`, `FAIL_NO_OPEN_POINTS`, `FAIL_NO_READING`, plus pipeline codes `FAIL_FRAME`, `FAIL_READ`,
`FAIL_HIERARCHY`, `FAIL_DIFFERANCE`, `FAIL_SECOND`, `FAIL_RESIDUE`, `FAIL_OWN_READ`, `FAIL_OWN_NO_BINARY`, `FAIL_OWN_HIERARCHY`, `FAIL_OWN_DIFFERANCE`, `FAIL_OWN_SECOND`, `FAIL_NO_COMMON_GROUND`, `FAIL_BRANCH`, `FAIL_BRIDGE`, `FAIL_NO_UPTAKE`, `FAIL_NO_CHANGE`.

Exit codes: 0 ok or gate skip, 1 mechanical checks failed, 2 skill failure logged, 3 backend or configuration error, 4 usage.

## What cannot be made deterministic

The decisions that are the method: whether a request is contested, what the target's binary is, what a second reading is,
which senses a word has, whether a reading adds a premise (C3), whether it contradicts another sentence (C4), whether a third
party would accept it (C5, a fresh call with no analysis shown, but the same model), whether the disagreement dissolves, and
what the revision says. Code can only reject malformed, unquoted, repeated or unchanged work. It cannot reject wrong work.
A model that fills every field plausibly will pass all validators. Whether the pass improves answers is measured by the test
plan, not by this tool. The same-model judge is a known weakness; a different model for C2-C5 is a later option.

# Otherwise

## Reading to confirm

The coordinator's reading of "this is where Otherwise might be needed", which Az should confirm or correct: Otherwise
supplies deterministic, local evidence for the open-point and widening steps, so the model judges and writes instead of
inventing senses from nothing. It is **not** a general sense dictionary. Its bundle holds a SWOW association graph and word
vectors, a mechanism taxonomy, a ranking engine for remote-but-mechanism-sharing pairs, and WordNet/VerbNet text only for its
own mechanism terms.

## What is used

Optional. Set `OTHERWISE_DIR` (or `--otherwise-dir`) to a checkout or unpacked skill of HereLiesAz/otherwise. Without it the
pipeline runs and records `otherwise: absent`. Nothing is copied into this repo: SWOW is CC BY-NC-ND and the norms CC BY-SA
(see Otherwise `NOTICE.md`).

~~~
sense candidates   Python, reads data/swow/edges.tsv and word-vectors.tsv (documented formats). For each content word of the
                   resisted view that is a SWOW cue: its 20 strongest associates, clustered by vector cosine (average link,
                   0.25). Words whose associates split into two or more heavy clusters go into the open-points prompt as
                   evidence. Example, "asset": money/value/wealth | property/belongings/ownership | benefit/good.
frames (--frames)  when the first open-points or assignment attempt fails: a model call names one to three mechanism ids from
                   Otherwise's taxonomy and one topic word; `node bin/rank.mjs --library --anchors <id>` returns remote domains
                   that share them; the top three go into the retry prompt as optional alternative contexts.
~~~

### Bridge vehicles (step 14), the use the Otherwise docs support

Otherwise is a possibility engine: from a tension typed with mechanism ids it ranks remote fields that share a mechanism, and builds a prompt
for a mode. Its RHETORICAL_REFRAME mode (vehicle, pivot to the thesis, closing device) is the shape of the bridge. When the branch is
`core_value`, the pipeline records `rejected_remainder` and runs:

~~~
model  bridge_mech   one to three mechanism ids from Otherwise's taxonomy that the view as meant relies on
code   node bin/rank.mjs --library --anchors <id>        top five vehicles sharing them (deterministic)
code   node bin/rank.mjs --prompt RHETORICAL_REFRAME ... its instruction line goes into the bridge prompt
model  bridge        pick a listed vehicle only if the mechanism truly holds (else 'none'); quote their words; add context; disclose
code   validators    vehicle listed or 'none'; mechanism_holds true; keeps_words verbatim; supports is not a restatement
model  bridge_fresh  fresh-reader C5 on the added context; false -> FAIL_BRIDGE (logged, no decline)
~~~

Novelty and remoteness are evidence, not proof (Otherwise's own rule), so the model must judge the mechanism and the record says
so: `bridge.vehicle = {id, mechanisms, novelty, source: otherwise, mechanism_judged_by_model}`. Without Otherwise the bridge is still
written, with `vehicle: null`. The sense clustering and `--frames` described above predate this reading of the Otherwise docs and
are kept unchanged as ablation arms (Az's choice); they are not the engine's intended use. Not yet measured: bridge acceptability with
vs without vehicles. Intent discovery (Otherwise's other half) is not used; see `plan/otherwise-integration-proposal.md`.

## Typed record (`contrastruct/record.py`)

Every run builds typed rows (`TARGET`, `VIEW`, `OPEN_POINT`, `OCCURRENCE`, `SENSE`, `CHOICE`), one per fact, with ids and character
offsets, and validates them in code: unique ids, right parent kinds, offsets that give the stated text, choices that name a listed
sense, one choice per occurrence, and a stated context whenever one span is read in more than one sense. Rows are in `record.rows`
and a `record.validate` trace entry; the skill's JSON record is otherwise unchanged. Assignments may now say which occurrences
(`at`) and why (`context`), so a term that shifts sense can be recorded (a span read in two senses without `at` and `context` is
rejected, where it was silently accepted before). Open points and core values take optional `kind` / `value_kind` from closed
lists (`OPEN_KINDS`, `VALUE_KINDS`; the value list is provisional). Not checked by code: whether a sense is attested or a context is
plausible. Baseline before and after: `evals/long/baseline-structural-step1.json` and `evals/long/baseline-structural.json`.

# Honest limits

- Association clusters are noisy. They can split by polarity rather than sense ("real": authentic ... | fake ...), and miss
  senses the associations do not show ("art", "theft" give one cluster). They are evidence the model may ignore, not a sense
  inventory. `consistency_result` entries in the trace record whether each chosen sense is supported by a cluster, so the value
  of the evidence can be measured.
- Frames are the build plan's section 2.4 hypothesis, not a result: "a remote domain that shares the mechanism" may or may not
  help find a different context for a term. Off by default. Ablation (frames on vs off, candidates on vs off) is how to test it.
- The Otherwise ranker has no consistency filter, so C1-C5 stay in this pipeline.
- Tested against the real bundled data on the author's checkout (word candidates and `rank.mjs`), and against a tiny
  synthetic data tree in the test suite.

# What was and was not tested

- Tested (`python3 -m unittest discover -s tests -t .`, 146 tests): every step's validators, retry with feedback, every failure
  code and its logging, exit codes, the checker integration (the record passes the unmodified `check_record.py`), the Anthropic and
  OpenAI-compatible request shapes against a local stub server, the Otherwise adapter on a synthetic tree, and (when
  `OTHERWISE_DIR` is set) on the real data.
- **Not tested:** a run against a live model. No API key was available when this was built. The prompts are untested drafts;
  expect to revise them (bump `PROMPT_VERSION`) after the first real runs. The first real measurement should be `cases.json`
  through this CLI versus the skill-in-context pilot.
- The record's `resisted` text may be model-written (`resisted_source: written`) when the resisted view is not in the input. The
  checker then verifies spans against that written text, which is circular for those cases. The flag is in the record.

# Prompt and trace

Prompts live in `contrastruct/steps.py`, versioned by `PROMPT_VERSION`. `--trace FILE` writes every prompt sent, every raw
reply, and every rejection, so a run is auditable and a replay script can be cut from it.

## Whole-text reading (`--two-pass`, `contrastruct/twopass.py`)

Off by default; the single-pass procedure is unchanged without the flag. With it, and when the input has at least 120 words and two or more
passages, the run adds three model steps and one code step before step 3. A shorter or single-passage input skips them (the trace says so).

~~~
global   one call over the whole text      thesis, claims (exact quotes, with a role), terms (exact quotes, two or more readings each)
local    one call per passage              for each listed term in the passage: which listed reading it has HERE, or "other" with a stated context change
reconcile  code (twopass.term_table)       the sense of each term per passage; a shift with no stated context change is listed as an issue
whole    one call, in place of the span-only C4   whole text + the reading under test + the retrieval digest; returns contradictions as exact-quote pairs
~~~

Passages are paragraphs, with a heading-sized paragraph (under eight words) joined to the one it heads; one long paragraph is cut into runs of six
sentences. The digest shows, beside each claim, the two sentences of the text most similar to it (`textgraph.nearest`, TF-IDF cosine, the one
graph edge type that beat its baseline; when fewer than two share words with the claim, the sentences adjacent to it fill the slots). It is a search aid: the model reads the whole text and judges every pair.

What goes into the record: `reading_state` (thesis, claims, terms, passage offsets), `term_table`, `term_issues`, `contradictions`. The term table
is also shown to the `open` and `assign` steps. A contradiction found by `whole` sets C4 false and is quoted into the retry feedback. A failed
global or local pass logs `FAIL_WHOLE_READ` and the single-pass procedure carries on without the state.

With the flag, `revise` also asks for `changed`: one or more of term_split, disagreement_located, premise_surfaced, position_changed, each with an exact
quote from the new answer that the plain answer does not contain. That check replaces the 0.97 similarity ratio (which rejects a one-word edit
that reverses the claim) with one the code can verify. Without the flag the ratio stays.

Not yet shown: that any of this makes a model read a long text better. The replay tests prove the mechanics (offsets, digest, table, quote
checks, failure paths). The prompts are untested drafts until a live run. The live comparison is `python3 -m evals.long.baseline --live` against
the same fixtures with and without `--two-pass`; it reports NOT RUN without a key.
