---
title: Free-tier teacher for Stage 1 generation
status: built and tested offline against a stub model; never run on a real GPU by Claude; Az runs it
code: contrastruct/publish.py, contrastruct/generate.py, contrastruct/targets.py, notebooks/contrastruct_free_teacher.ipynb
tests: tests/test_publish.py, tests/test_generate.py, tests/test_generate_http.py, tests/test_targets.py
---

# Answer

Run **Qwen3-14B (4-bit AWQ, Apache-2.0)** on a free Kaggle or Colab T4 with vLLM, and let the existing pipeline write Stage 1 records for fresh targets. No paid service, no key, no token. The notebook does the whole run and leaves a zip of accepted rows, rejected rows and a report.

It will be a weaker teacher than a frontier model at careful quoting and at second readings. The design assumes that: every accepted row is `unreviewed`, a held-out check measures how far the teacher drifts from the reference, and a human sample decides what is trained on.

# Models

Licence fields read from the model cards on the Hugging Face Hub on 2027-01-01. Sizes are approximate. Speed is unmeasured; the trial cell measures it.

~~~
model                          size on GPU   fits free GPU                licence      note
Qwen/Qwen3-14B-AWQ             ~9 GB         T4 16 GB (vLLM)              Apache-2.0   recommended
Qwen/Qwen3-14B-GGUF Q4_K_M     ~9 GB         P100 or T4 (llama.cpp)       Apache-2.0   fallback if vLLM will not start
Qwen/Qwen3-8B-AWQ              ~5.5 GB       T4, with room for parallelism Apache-2.0  faster, weaker; use to test the notebook
mistralai/Mistral-Nemo-12B     ~7 GB at 4-bit  T4 (community quant only)  Apache-2.0   a second family for later; no official quant
microsoft/phi-4 (14B)          ~29 GB at 16-bit  no, not without a community quant  MIT  same
~~~

Apache-2.0 and MIT place no restriction on training another model on the outputs. Llama and Gemma terms do, so they are not on the list.

# How to run

1. Kaggle: New Notebook, File, Import Notebook, URL `https://github.com/HereLiesAz/contrastruction/blob/main/notebooks/contrastruct_free_teacher.ipynb` (or upload the file). Settings: Accelerator GPU T4 x2, Internet on. Colab: open the same file from GitHub, T4 runtime.
2. Run the cells in order. The trial cell does 20 targets and prints the accept rate, seconds per target and a projection for the time budget. Stop there if the numbers are bad.
3. Run the long-run cell. If the session dies, start it again; it resumes. On Kaggle use Save Version, Save & Run All (Commit) for a long run, so the files survive a closed browser. To continue in a new session, add the old output as a dataset input and set `RESUME_FROM`.
4. Run the held-out cell, then download the zip (`accepted.jsonl`, `rejected.jsonl`, `attempts.jsonl`, `report.md`, `report.json`, `heldout/`).

Limits of the free tiers: Kaggle 12 hours per session and about 30 GPU hours a week; Colab free sessions are shorter and can drop when idle. Both are handled by the checkpoint, not avoided. Kaggle needs a phone-verified account for internet access. The notebook defaults to 9 hours of new work, which leaves room to finish in-flight targets.

# First long run (p5) and p6

The first long run (700 targets, prompt p5) accepted 589 (84%), with strong skew in `undermines` (94% hierarchy), label (74% STATED), pool (Hacker News 56%) and six authors over 5%. The causes and the p6 changes are in [prompt-p6.md](prompt-p6.md). Run the trial cell again before a long run; targets now default to 200 HN and 340 Gutenberg.

# What the code does

- `generate.py` reads targets, runs `Pipeline.deconstruct` on each with the 55 few-shot seeds as worked examples in the system prompt (the 45 held-out seeds are never shown), and appends one row per target to `attempts.jsonl` as soon as it is decided. A restart skips decided targets. A transport or server failure is an `error` row: it is retried on resume and never counted in accept rates. Five in a row stop the run.
- Accepted means: every step validator (`steps.py`), the betrayal is an exact quote, no forbidden wording (dissect, debunk and so on), and no 8-word run copied from a seed example. Short betrayals, betrayals over 60% of the target, and a betrayal that equals the hierarchy evidence are flagged for the human sample, not rejected.
- The report gives accept rate by kind, source pool and topic, rejections by failure code, first-try validity by step, label and `undermines` counts, and the balance warnings for the accepted rows.
- `targets.py` fetches fresh targets: Hacker News comments by topic query (more queries for the thin topics) and Gutenberg paragraphs from nine public-domain works. It drops anything that repeats a seed or smoke target. Third-party licensing is deferred (Az).

# How a weaker teacher is caught

A 7B to 14B model fails differently from a frontier model. What each check catches:

~~~
failure                                           caught by
invalid JSON, wrong keys, a pair not in the text  step validators, retried twice with the errors quoted back
a "quote" that is not in the target               exact-quote check on the betrayal and on quoted evidence
fluent but empty readings (a paraphrase)          not caught by code. Human sample; betrayal flags
copying the few-shot seeds                        8-word copy check; per-step examples vary by target
forbidden wording (debunk, dissect, refute)       wording guard
a teacher that reads differently from the seeds   held-out agreement (below)
one move or one side everywhere                   the balance warnings on the accepted rows
~~~

The held-out cell runs the teacher on the 45 held-out seed targets, which it has never seen, and reports how often its accepted records agree with the reference seeds on the label, the ranked side, `undermines`, and whether the betrayal quote overlaps. The reference is Claude's unreviewed reading, not truth. Use it as a drift alarm: a low overlap or a very different `undermines` share says the teacher reads in another way, and the human sample should look there first.

The validators check form, as smoke runs 1 and 2 showed: a record can pass all of them and still be a weak reading. Nothing in code replaces the human sample (10% of accepted rows in the plan, about 30 for a first look).

# What this does not show

- It has not run on a GPU. The vLLM launch flags (`--dtype half --enforce-eager`, AWQ detected from the model) follow the documented T4 path but are untested; the server-start cell prints the log tail and the llama.cpp path is the fallback.
- A failed setup command (clone, pip, targets) prints its own stdout and stderr and stops the cell; read that before anything else. `targets.py` exits 1 with a message if it fetched nothing (internet off, or hosts blocked), and creates the folder of `--out` if it is missing. An earlier version crashed at the final write because the notebook changed directory after creating `out/`.
- The setup cell clones into an absolute path, re-clones if the folder exists without `contrastruct/`, and stops with the branch's top-level listing if `REF` has no package. Do not push run results to `main` with Colab's save-to-GitHub: an upload that replaces the branch leaves a clone with no code.
- The last cell pushes results for you, safely: `contrastruct/publish.py` makes a new branch `results/<time>` from the clone (code history kept), puts the files in `runs/<time>/`, and pushes only that branch. No force-push; it refuses `main`/`master` and any branch name that already exists. It needs a token, which Az must create once: a fine-grained personal access token limited to this repository with Contents: Read and write, saved as a secret named `GITHUB_TOKEN` (Colab: key icon, Notebook access on; Kaggle: Add-ons, Secrets). Without it the cell prints that nothing was pushed and the zip is still the deliverable. Merge a results branch through a pull request if you want the files on `main`.
- Throughput and accept rate are unknown until the trial cell runs. My guess is a few hundred targets an hour and an accept rate well under the 35% the plan assumed for a frontier teacher.
- Few-shotting a Qwen teacher with Claude-written, unreviewed seeds is still self-distillation of those seeds' reading. P0 (Az reads the 55 few-shot seeds) is still open.

## Prompt p7 trial (2027-01-01)

Prompt p7 (docs/differance-p7.md, docs/teacher-prompt-p7.md) has never run on a teacher. The notebook now has `TRIAL_ONLY = True`: the run stops after the 20-target trial and skips the held-out calibration. Read `report.md` from the trial (accept rate, the FAIL_ENTENDRE and FAIL_DIFFERANCE counts, per-step first-try rates), then set `TRIAL_ONLY = False` for the long run. Otherwise is used only when `OTHERWISE_DIR` points at a checkout; without it every `sense_b_source` is MODEL. The p7 steps are shown worked examples from `evals/seeds/p7_seeds.json` (eight hand-written records).

## Resuming after a prompt change (p8)

`generate.main` moves every decided row whose teacher `prompt_version` differs from the code's, and every accepted row with no
`entendre`, out of `attempts.jsonl` into `attempts.stale-<version>.jsonl` before it picks targets. Those targets are decided again
with the current prompt; nothing is deleted, and nothing has to be deleted by hand. The report header names the latest teacher, and
warns when rows of more than one prompt are present. The report also tallies first-try failures by check (which validator message
sent a step back), so a low first-try rate says why.

Balance warnings on a small trial are not findings: the default target mix has two pools (Hacker News, Gutenberg), so one pool is
always above the 40% cap until a third pool is fetched.
