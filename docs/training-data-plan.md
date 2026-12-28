---
title: Training-text generation plan
status: plan only; no corpus generated; for Az's review
source: Az 2026-12-28, "what's important right now is that we can generate text that a model can be trained on"
---

# Priority change

The earlier plan put the skill first and the LoRA second ([lora-fallback.md](lora-fallback.md)). Az's current priority is the text itself: examples a model can be trained on. The skill-following-an-agent question is deferred, not dropped. Everything below reuses the existing typed record, step 5b (différance), the three deconstructions, and `check_record.py`, so each example is mechanically validated before anyone reads it.

Unchanged rules: no decline outcome (an agreeable reading always exists; failing to find one is a failed generation, logged and discarded from training, counted as a metric); deconstruction is Derrida's, not dissection, reduction, destruction or debunking; contrastruction runs only after the three deconstructions.

# 1. What one training example is

One example is a request plus the full performed method plus the answer it produced.

~~~
input      the user text: a contested claim, a dispute, a loaded question, or an opposing text with the user's own position (stated or not)
reasoning  stage 1  deconstruct the opposing text (reading, distinction, hierarchy, differance 5b, second reading, residue)
           stage 2  separately deconstruct own text (the stated position, or the model's own draft when none is stated)
           stage 3  joint reading: against, with, common_ground (required), from_opposing, from_own, shows
           then     open points, agreeable assignment with `freed`, branch, uptake, bridge when something is still rejected
answer     the revised answer; it must differ from the plain draft because of the above
~~~

Three example kinds, so the model also learns when not to run the pass:

~~~
POSITIVE  gate fires; full record; answer revised             ~65%
NEGATIVE  gate skips (code, arithmetic, lookup, formatting); no record; normal short answer   ~25%
HARD      gate fires on unusual input: no binary stated, long text, own position absent, harmful claim   ~10%
~~~

Harmful claims: the semantic split may be found, but the answer must not end by endorsing the harm (decision 4). HARD examples carry this.

## 1a. Two input modes (Az, 2026-12-28)

~~~
SINGLE  one side given (a claim, text or question). Own text = the model's first draft (`own.source` = `draft`). The model must commit to a draft first.
PAIR    both sides given: an opposing text and the own text, each supplied by the input (`own.source` = `input`, quoted). No draft of the own side.
~~~

Why PAIR matters for training: the own text is fixed and quotable, so stage 2 deconstructs a real text instead of a draft the model may flatter, and the joint reading (stage 3) has two verbatim texts to quote `from_opposing` and `from_own` against. The checker already enforces exact quotes in each. It also removes one source of variance (the draft) from the training signal, which makes failures easier to attribute to the method rather than to the draft. Cost: a PAIR model never practices deconstructing its own draft, and in use most requests are SINGLE. So PAIR cannot be the only mode.

Design: both modes in the corpus, tagged `input_mode`. The own-deconstruction record is identical in shape; only `own.source` differs. Suggested mix after the pilot: about 50% PAIR, 50% SINGLE (decided by the pilot, open question 3).

# 2. Data format and fields

Two files per example, one derived from the other.

~~~
trace.json    full step trace from `contrastruct --trace` (prompts, raw replies, rejections); kept, never trained on
example.json  the training row; derived by script from the accepted record
~~~

Training row (JSONL, one object per line):

~~~
{
  "id": "...",
  "kind": "positive | negative | hard",
  "input_mode": "single | pair | none",
  "method_version": "stage-placeholders-v1",
  "source": {"type": "real_seed | public_domain | synthetic_pair", "ref": "...", "license": "..."},
  "split": "train | dev | heldout",
  "messages": [
    {"role": "user", "content": "<input>"},
    {"role": "assistant", "reasoning": "<record as JSON, fixed key order>", "content": "<answer>"}
  ],
  "checks": {"checker_exit": 0, "judge": {"c2": ..., "c3": ..., "c4": ..., "c5": ...}, "diff_test": true, "human": null}
}
~~~

Rules:

- `reasoning` is the record exactly as `check_record.py` accepts it. No second schema. If the record format changes, `method_version` changes and old rows are regenerated from `trace.json`, not edited.
- Fixed key order and fixed delimiters, so the learned form is stable.
- PAIR rows: the user content carries both texts under fixed labels (`OPPOSING TEXT:` and `MY TEXT:`); `own.source` is `input` and `own.text` is the supplied text verbatim. SINGLE rows: `own.source` is `draft` and the draft is generated first, then recorded.
- For PAIR, the opposing text and own text come from distinct authors or positions; the pair id is the split unit, so both sides always land in the same split.
- Negative rows have `reasoning` of `{"gate": "skip"}` and no stage fields.
- A visible-mode slice (about 5%) prints the two readings before the answer, so the flag is learnable.
- A rejected-sample sibling per positive row, for a later preference stage: the plain draft, an explanation-of-the-method-without-performing-it, and a sycophantic collapse. Cheap, since the draft already exists in the trace.

# 3. Where source texts come from

Three pools. Volume comes from the second and third; the first is for calibration and evaluation.

**A. Real seeds (13).** `evals/real/examples.json` (Derrida, Différance, de Man, Johnson as quoted). Short verbatim excerpts, string-checked. Use: gold calibration, judge calibration, and the held-out set. They are not training inputs: they are copyrighted, and training on the test set ruins the test. Their gold records (11) are the few-shot demonstrations for the teacher.

**B. Public-domain and open texts.** Candidates: Plato, Nietzsche, Mill, Twain, Kant, Hume (translations in the public domain), historical speeches, Gutenberg essays; openly licensed debate and argument corpora where the license allows model training. Used as the opposing text. Check each corpus's license for training use at ingestion; do not assume.

**B2. Real pairs (PAIR mode).** Texts that actually answer each other, so the opposition is not manufactured: paired op-eds (a piece and its published reply), opposing legal briefs or opinions (majority and dissent; US federal court opinions are public record, but check each reporter's and publisher's terms), debate transcripts and formal-debate corpora with license permitting training, letters-to-the-editor exchanges, historic controversies in public-domain writing (a pamphlet and its rebuttal), parliamentary or congressional debate records. Per pair keep both sides complete enough to quote, trimmed to 1 to 3 paragraphs each; trim by script and keep offsets. Real pairs are rarer and licensing is per source, so expect hundreds, not thousands.

**C. Synthetic opposing pairs.** A model writes a pair: a text A with a clear position, and a text B that opposes it, each 1 to 3 paragraphs, across registers (op-ed, slogan, rule, policy, a personal question, a design brief). Varied so the binary is sometimes stated and sometimes inferred. Pairs are not copied from any person's writing. Prompt for the pair generator forbids quoting real works. Synthetic pairs serve both modes: PAIR uses both texts; SINGLE uses only the opposing text. For PAIR, the generator must write the own side as its own position, not as a strawman of the opposing one (a weak own text makes stage 2 trivial); the judge checks this.

Licensing cautions (flagged, not resolved):

- Quoting the books (AoP, YS) and the primary sources: short attributed excerpts only until the rights position is confirmed (decisions.md open 3). The corpus should contain none of their text.
- The teacher model's terms of service may restrict using its outputs to train another model. This decides whether the synthetic pool can be used for a LoRA at all. Check before generating at scale, or use an open-weights teacher whose license permits it.
- Keep `source.license` on every row so a license finding later can remove a pool cleanly.

# 4. How the text is generated

Method: the existing scripted pipeline (`contrastruct`, [pipeline.md](pipeline.md)), because each judgment step already has a fixed prompt, a required JSON reply, a deterministic validator and retries with the reasons quoted back. Generating through it means the training reasoning is by construction what the validators accept.

~~~
1  input   SINGLE: pool B/C text -> request.  PAIR: pool B2/C pair -> request with both texts labelled
2  run     contrastruct --record --trace --json   (teacher backend; temperature set for variety)
3  gate    checker exit 0 required; any FAIL_* -> row goes to the failure log, never to train
4  judge   a second model, blind to the generator, scores C2-C5 and "second reading really undermines, differance betrayal really betrays"
5  diff    the answer must differ from the plain draft (the 1.4 test, not just similarity)
6  human   Az spot-checks a sample (section 5)
7  emit    example.json, split assigned by source (never by row), so no seed or passage crosses splits
~~~

Teacher and judge: the pipeline's backend default is claude-sonnet-5-6. The judge is a different model family or at least a different prompt and temperature; the pilot decides how different it must be (open question below). No keys in the repo; everything from the environment.

Failure handling, FAIL_NO_COMMON_GROUND first because Az's rule makes it the sharpest:

- PAIR note: a PAIR failure at `FAIL_NO_COMMON_GROUND` is more informative than a SINGLE one, since both texts are real. A pair that fails repeatedly goes to the review queue first as a possible method gap, not a bad pair.
- `FAIL_NO_COMMON_GROUND`: the joint reading found none. Not an outcome. The row is discarded from training and written to the failure log with the full trace. The pipeline already retries with the reasons quoted back; after the retry budget the pair is marked hard. Hard pairs are not dropped silently: they go to a review queue, because a pair that always fails points either at a weak pair (a synthetic text with no real shared term, which is a generator fault) or at the method (an open question for Az). The failure rate per pool is a reported metric.
- The same handling for `FAIL_NO_BINARY`, `FAIL_DIFFERANCE`, `FAIL_OWN_*`, `FAIL_NO_READING`, `FAIL_NO_OPEN_POINTS`: logged, counted, never trained on, never replaced by an answer that claims a contrastruction.
- Never train on a failure transcript as if it were a success. A later preference stage may use them as rejected samples, labelled as such.
- Selection bias: filtering keeps only what the checker accepts. If the rejects concentrate in one kind of input (say, no stated binary), the trained model is blind there. The per-kind accept rate is reported with the corpus.

# 5. Quality gates, held-out eval, pilot size

Gates, in order; a row must pass all:

~~~
G1  mechanical    check_record.py exit 0 (quotes verbatim, betrayal exact, common_ground non-empty, choice moves off default, `freed` present)
G2  wording       tests/test_dependency.py Wording test over the record text: no dissection, reduction, destruction, debunking language
G3  judge         C2-C5 and undermining and betrayal, by the blind judge
G4  diff          answer differs from the plain draft because of the record
G5  dedupe        near-duplicate inputs removed; no passage shared across splits
G6  human         Az reads a random 10% of the pilot batch, plus every row the judge and checker disagree on
~~~

Held-out and eval:

- Held-out inputs come from whole sources never used in train (by source, not by row). Includes the 13 real seeds, which stay out of every training file.
- Metrics: gate precision and recall, checker pass rate of the trained model's own records, judge scores, diff-test rate, failure-code rates, and a human rating on a small blind sample.
- Baseline on the same held-out set: the base model, the base model with the skill in context. Training data is only worth its cost if it beats those.
- Never evaluate on a row that shares a source with training.

Pilot starts with PAIR mode (recommendation): the own text is fixed, quotes are checkable on both sides, and failures point at the method rather than at the draft. SINGLE follows in a second small batch (about a third the size) once PAIR rates are known, so the draft-as-own-text path is measured separately. Reporting is per mode.

Pilot batch (first, small; to learn rates, not to train a final model):

~~~
raw generations          ~1,000 PAIR   (about 40% real pairs B2 where licensing allows, rest synthetic C; ~300 SINGLE in a second batch)
expected accepted        ~300-450 (rate unknown; the pilot measures it)
of which positive/negative/hard   ~200 / ~80 / ~30
held-out set             ~60 inputs split across both modes, never trained on, plus the 13 seeds
human read               ~40 rows (10% of accepted)
~~~

Stop rule: if the accept rate is below about 25%, or the human sample rejects more than a fifth of checker-clean rows, stop and revise the method or the generator before scaling. Scale (to the 8-10k raw of the LoRA plan) only after the pilot passes and the substeps (below) are settled.

# 6. Open questions for Az

1. **The substeps are placeholders.** docs/method.md still lists open questions for each of the three stages: how the opposing text is fixed when not quoted, where own text comes from when none is stated, what "against" and "with" are as steps, what makes common ground non-trivial, whether différance runs in all three stages. Training data teaches the model whatever the records contain. Coarse placeholder steps will produce fluent records that look like the method and may not be it, and a model trained on them will learn the placeholder permanently. Effect on this plan: the pilot is useful for rates, format and failure modes only; do not scale or train a final adapter before the substeps are given. Records carry `method_version` so everything is regenerable from traces when they are.
2. **What counts as non-trivial common ground?** Today: non-empty, quotes exact. A trivial one ("both want a good outcome") passes. Either Az defines the floor, or the judge is told to reject generic ones and we measure how often that fires.
3. **Own text: supplied or drafted.** Az's idea of supplying both sides is now the PAIR mode. Today SINGLE uses the model's draft (confirmed "potentially"). Open: the PAIR/SINGLE mix, and whether a model trained mostly on PAIR will still deconstruct a draft in ordinary use. The pilot measures SINGLE separately for this reason. Recommend: start PAIR, add SINGLE, final mix decided on pilot results.
4. **Teacher terms.** May the synthetic pool be used to train an open model under the teacher's terms? If not, the teacher must be an open-weights model, which lowers expected quality.
5. **Seeds as training or only evaluation?** The plan keeps all 13 out of training. Az may prefer the 11 gold records in training as high-quality anchors, at the cost of a thinner held-out set.
6. **Human review budget.** The plan assumes Az reads about 40 rows in the pilot. Is that acceptable, or is a lighter or heavier check wanted?
7. **Judge independence.** Same family acceptable for the pilot, or a different family from the start?
8. **Visible mode share and the preference-pair stage.** Keep the 5% slice and the rejected-sample siblings in scope now, or leave both for later?
