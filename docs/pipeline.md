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
6  second reading           model                                 five sentences max; not a restatement; derivation shares a run of target words
7  residue, own-draft       model                                 residue is not a repeat; own-draft quote verbatim in the draft
9  open points              Otherwise candidates, model           spans verbatim; two or more distinct senses; else widen, then FAIL_NO_OPEN_POINTS
10 assignment               model                                 each choice is a listed span with a listed sense (picking outside the list adds a premise)
11 consistency              C1 code; C2-C4 model; C5 fresh model  C1 recomputed in code; failures fed to the next attempt; budget exhausted -> FAIL_NO_READING
12 branch                   model                                 dissolved or core_value; core_value non-empty; no 'none'
13 uptake                   model                                 not 'nothing'
14 engagement               model, only with --party              non-empty
15 revise                   model                                 differs from the draft (similarity <= 0.97)
end record                  code                                  unchanged check_record.py
~~~

Failures follow the no-decline rule. Every failure is a code in `record.failure`, a line in the failure log
(`contrastruct-failures.jsonl` by default), exit code 2, and an answer anyway (the plain draft, or the best reading's
revision). Codes: `FAIL_NO_BINARY`, `FAIL_NO_OPEN_POINTS`, `FAIL_NO_READING`, plus pipeline codes `FAIL_FRAME`, `FAIL_READ`,
`FAIL_HIERARCHY`, `FAIL_SECOND`, `FAIL_RESIDUE`, `FAIL_OWNDRAFT`, `FAIL_BRANCH`, `FAIL_NO_UPTAKE`, `FAIL_NO_CHANGE`.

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

## Honest limits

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

- Tested (`python3 -m unittest discover -s tests -t .`, 55 tests): every step's validators, retry with feedback, every failure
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
