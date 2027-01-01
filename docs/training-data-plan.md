---
title: Training-text generation plan
status: plan only; no corpus generated; staged (Stage 1 deconstruction, then Stage 2 contrastruction); for Az's review
source: Az 2026-12-28, "what's important right now is that we can generate text that a model can be trained on"; "training the model on how to deconstruct is the first step. And that's why the morningstar essay"
---

# Priority and staging

The earlier plan put the skill first and the LoRA second ([lora-fallback.md](lora-fallback.md)). Az's current priority is the text itself: examples a model can be trained on. Az also fixed the order: **training the model to deconstruct comes first, and that is why the Morningstar essay is the method source** (decisions 6, 12). So the work is two stages, each with its own corpus, and Stage 2 does not start until Stage 1 works.

~~~
STAGE 1  deconstruction alone      one text in -> Morningstar steps + différance 5b out. No contrastruction.
STAGE 2  contrastruction           opposing deconstruction, own deconstruction, joint third reading with common ground, then the answer.
                                   Input modes SINGLE and PAIR. Needs a model (or data) that already deconstructs.
~~~

Both reuse the existing typed record, step 5b (différance), the step validators (`contrastruct/steps.py`) and `check_record.py`, so every example is mechanically validated.

Unchanged rules: no decline outcome (a failed generation is logged and discarded from training, never an answer); deconstruction is Derrida's, not dissection, reduction, destruction or debunking; contrastruction runs only after deconstruction, which is why Stage 1 comes first.

Honest note: the Morningstar article (HTD) is a hostile, simplified account. The method it states is a good steppable procedure and a risky ceiling (method.md 1.2, R6). Stage 1 teaches that procedure with the project's added checks (evidence for the hierarchy, a derived second reading, the quoted différance betrayal). It does not teach Derrida.

# STAGE 1: training deconstruction

## S1.1 What an example is

~~~
input      one text (or a described non-text), no opposing party, no "own position"
reasoning  M1 target, M2 reading, M3 distinction (STATED or INFERRED), M4 hierarchy + evidence,
           5b différance (signified, sign, unjustified trust, quoted betrayal, what it shows),
           M5 second reading + self-reference + undermining + derivation, residue
answer     none required for the core task; the output is the record itself
~~~

Stage 1 teaches the procedure as its own task: text in, deconstruction out. Whether an answer to a prompt is then revised by it belongs to Stage 2. Stage 1 has three output forms, in fixed proportions:

~~~
RECORD   the user asks for the deconstruction; the assistant returns the record (visible form)                          ~70%
GATED    an ordinary prompt; reasoning holds the record; the answer reflects the second reading and residue              ~20%
SKIP     gate-negative prompt (code, arithmetic, lookup, formatting); `{"gate":"skip"}`; normal short answer             ~10%
~~~

RECORD is the core. GATED and SKIP teach when to run it; a GATED answer uses only the deconstruction (no opposing party, no common ground, no agreeable reading yet).

Target kinds, so it does not learn one genre: claims, slogans, rules, short arguments, a paragraph of prose, a policy line, and a described non-text (object, layout, process, by observable features only, per M1). Harmful claims appear; the deconstruction is performed and the answer does not endorse the harm (decision 4). Targets with no obvious binary appear too, to teach INFERRED and to produce honest FAIL_NO_BINARY outcomes (below).

## S1.2 Format and fields

~~~
{
  "id": "...",
  "stage": 1,
  "form": "record | gated | skip",
  "method_version": "morningstar-5b-v1",
  "source": {"type": "real_seed | public_domain | synthetic", "ref": "...", "license": "..."},
  "split": "train | dev | heldout",
  "messages": [
    {"role": "user", "content": "<text, or request for its deconstruction>"},
    {"role": "assistant", "reasoning": "<record as JSON, fixed key order>", "content": "<record rendered, or answer>"}
  ],
  "checks": {"steps_valid": true, "checker_exit": 0, "judge": {}, "human": null}
}
~~~

- The record is exactly what the step validators and `check_record.py` accept: reading, distinction (pair, label, context), hierarchy (side, evidence), differance, second (text, self_reference, undermines, derivation), residue. No second schema.
- Fixed key order and delimiters. Quotes are verbatim, which the validators check.
- `method_version` so rows regenerate from traces when the method changes. Traces (prompts, raw replies, rejections) are kept, never trained on.

## S1.3 Sources

**A. Real seeds.** `evals/real/examples.json` (13 excerpts) and the 11 gold records in `evals/real/gold.json`: few-shot demonstrations for the teacher, the judge calibration set, and the held-out core. Not in training (copyright, and training on the test set ruins it). Plus the HTD article's own worked case (JFK) as the regression test, T1 of method.md 1.8.3. One hundred more records on real web and public-domain text outside high theory (slogans, rules, speeches, a corporate letter, forum comments, blog posts) are drafted in `evals/seeds/stage1_seeds.json`, see [seed-records.md](seed-records.md); unreviewed, with a proposed 55 few-shot / 45 held-out split.

**B. Public-domain and open texts.** Plato, Nietzsche, Mill, Twain and other public-domain translations and essays; historical speeches; openly licensed text corpora where the license permits training. Short passages (one sentence to three paragraphs). Check each corpus's license at ingestion.

**C. Synthetic targets.** A model writes varied short texts: slogans, rules, policy lines, claims, personal questions, ads, mission statements, with the binary sometimes stated and sometimes only inferable, plus described non-text targets. Instructed not to quote real works. Synthetic volume carries Stage 1, since HTD says almost anything can be treated as a text.

Licensing cautions (flagged, not resolved):

- Short attributed excerpts only from the books and primary sources until the rights position is confirmed (decisions.md open 3). The corpus holds none of their text.
- The teacher model's terms may restrict using its outputs to train another model. This decides whether the synthetic pool may be used for a LoRA. Check before generating at scale, or use an open-weights teacher whose license permits it.
- `source.license` on every row so a finding later removes a pool cleanly.

## S1.4 How the text is generated

The scripted pipeline (`contrastruct`, [pipeline.md](pipeline.md)) already runs steps 3 to 7 with a fixed prompt, a required JSON reply, a deterministic validator and retries per step. Stage 1 needs a mode that stops after the residue, before own text, joint reading and contrastruction. That mode (for example a `--deconstruct-only` flag) does not exist yet; it is the first piece of code this plan implies, a small change, to be built when Az approves the plan.

~~~
1  input    pool B/C target -> request
2  run      deconstruct-only; teacher backend; temperature set for variety; trace kept
3  gate     every step validator passes; checker exit 0; any FAIL_* -> failure log, not training
4  judge    blind second model: M2 is a fair paraphrase; M3 is a genuine contrast; M4 evidence is in the text; the betrayal quote really betrays the trust; M5 really undermines M2 or M4 and is derived, not asserted
5  dedupe   near-duplicate targets removed; no source shared across splits
6  human    Az reads a sample (S1.5)
7  emit     row by form: RECORD, GATED, SKIP
~~~

Failure handling:

- `FAIL_NO_BINARY`, `FAIL_DIFFERANCE`, `FAIL_SECOND`, `FAIL_RESIDUE`: logged with the trace and counted per pool and per target kind. Never trained on as a success. Never replaced by a fabricated record. By Az's rule a deconstruction always exists, so a persistent failure is a skill failure to study, not an answer: it goes to a review queue.
- Selection bias: filtering keeps what validators accept. If rejects concentrate in one kind of target (no stated binary, non-text), the trained model is blind there. The per-kind accept rate is published with the corpus.
- Do not teach the failure modes: F1 opposite opinion posing as a second reading, F2 pun without derivation, F3 invented binary, F4 hierarchy by assertion, F5 restated reading (method.md 1.8.1). Seeded F1-F5 negatives are the validator test set (T3) and rejected samples for a later preference stage.

## S1.5 Quality gates, held-out eval, pilot size

Gates, all required:

~~~
G1  step validators (steps.py)           quotes verbatim, side in the pair, evidence non-empty, betrayal exact, second not a restatement
G2  check_record.py exit 0               structure, differance fields, distinctness
G3  wording                              no dissection, reduction, destruction, debunking language (tests/test_dependency.py Wording)
G4  judge (blind)                        the meaning-level checks of S1.4 step 4
G5  dedupe and split by source
G6  human                                10% random of accepted rows, plus every row where judge and validators disagree
~~~

Held-out and eval: held-out targets come from sources never used in training, plus the 13 seeds. The tests are method.md T1 to T5: the JFK regression reproduces HTD's result; step validity at or above 80% on 30 varied targets; seeded failures F1-F5 rejected at 90%; FAIL_NO_BINARY rate reported (target at or below 10% on gate-positive targets); non-text targets still yield valid records. Baselines on the same set: the base model, and the base model with the skill in context. Training is worth its cost only if it beats both.

Pilot batch (first; to learn rates and check the examples are good, not to train a final model):

~~~
raw generations     ~800   (about 25% pool B passages, 75% pool C synthetic, incl. ~10% described non-text)
expected accepted   ~250-400   (rate unknown; the pilot measures it)
forms               ~70% RECORD, ~20% GATED, ~10% SKIP
held-out            ~50 targets + the 13 seeds, never trained on
human read          ~30 rows
~~~

Stop rule: accept rate below about 25%, or a fifth of validator-clean rows rejected by the human sample: stop, revise the generator prompts or the validators, rerun. A first small train on the pilot is allowed only to see whether the form is learnable (does the model emit a checkable record), not as a result.

## S1.6 Pair catalog and sub-task rows (Az, 2026-12-28)

Az: use the deconstructed pairs the Morningstar essay uses and, beyond it, the pairs Derrida himself used. The catalog is a source of examples for the individual steps, so each step can be trained and tested on its own before the whole record.

**Catalog.** `evals/pairs/catalog.json`, checked by `python3 -m evals.pairs.verify` and `tests/test_pairs.py`. Each entry: pair, privileged and suppressed term, a quote of at most 40 words, author, work, locator, kind, a status, and a note. Statuses:

~~~
verified               the quote occurs in the source text (string-checked against the project copy or evals/real/examples.json)
secondary_unverified   named in the literature as one of Derrida's pairs; from memory, NO quote, not checked against the text; verify before any use
~~~

**Batch 2 (built now): the project author's two books.** "The Absurdity of Philosophy" (AoP) and "You're Stupid" (YS), mined for deconstructed pairs and worked passages; quotes at most 40 words, string-checked like the rest, each entry marked `author_own` with locator (AoP printed pages; YS chapter) and a `fit` verdict on whether it is Derrida's sense.

~~~
YS      no worked deconstruction. "Deconstruct" occurs once, in passing. Two entries only, both flagged fit = not_deconstruction:
        good/evil framing (described as a political method) and writing/speech (a comparison of mediums).
        The book's "I beat my wife" ambiguity example belongs to step 9 (open points), not to the pair catalog.
AoP     12 entries: true/false, good/evil, man/woman (one sentence, p.33), true/false circular, signified/sign (p.32), speech/text (p.34),
        male/female worked example (p.35), I/world (p.33), natural/man-made (p.159), objectivity/subjectivity (p.21),
        definition/use (p.34), and the book's own two-reading procedure (p.161).
        fit: 4 derrida, 8 partial. 5 passages flagged (below).
~~~

Fit judgment. Counted as Derrida's sense: a binary is named, its privileged side is stated, and the passage shows the pair's dependence (A01-A03 hierarchy named; A05 the deferral from signified to sign). Counted as partial: the pair and privilege are usable but the passage simplifies or drifts (A06 reads différance as the speech/text binary broken down; A07 stops at reversal and says "destroying this construction and reconstructing"; A12 is the book's procedure and has the same two-reading shape as Morningstar step 5). Not counted as deconstruction: YS's two. Partial entries feed IDENTIFY and PRIVILEGE rows only; none feeds second-reading or differance rows.

**Flagged: wording that reads as dissection, destruction or debunking** (decisions 10). Five AoP passages and, from batch 3, one YS passage (F6, below), kept in `catalog.json` under `flags` with quotes, never as examples: "deconstruction slays it in a brutal display of its sword" (p.31); "the two readings render the text meaningless, and justice is served" (p.161; debunking, since the readings only remove the first reading's claim to be the only one); "Deconstructionism destroyed the whole of the western intellectual project" (p.169); "In destroying this construction and reconstructing again" (p.35); "we can use that dismantling to ironically say something" (p.33). The same book also says "Deconstruction without Justice is destruction without construction" (p.35), marking the line it means to keep. The pipeline's Wording test and the judge should treat these as negative examples when generating text, and no generated row may reuse their phrasing.

Text provenance. AoP had no text file; its text layer was extracted into `sources/The Absurdity of Philosophy.txt` (project files, not in the repo) and the pages quoted from (PDF 21, 32-35, 159, 161, 169; printed numbers) were compared with page images and matched. No font-map shift was found (common-word frequencies normal), but all other pages stay unreviewed. One artifact: a line-break hyphen shows as a stray character, so one quote starts mid-list (A09).

**Batch 3: passages that perform the moves without announcing them (Az, 2026-12-28).** Thirty-six entries, ids `U01`-`U36`, marked `announced: false` and `kind: unannounced_passage`. Selection rule: a whole paragraph read for a binary with a privileged side, a trusted signified relying on its sign, a reversal, an undecidable term, or the author's premise working against the author. Each has a quote of at most 40 words, string-checked against the text; AoP quotes were also compared with the page images (printed pp. 9, 17, 24, 39, 43, 45, 51, 52, 92, 94, 103, 118, 133, 135, 138, 151, 163, 164, 172; U29 is on a front-matter page without a printed number). Fit calls are stricter than the readers': 4 `derrida` (U05 first-hand/second-hand, U11 information/package, U12 sign/referent, U22 self/word), 32 `partial`. Nothing here is a worked deconstruction by the author; each is a place where the move is visible in the author's own prose.

Betrayal rows from the books are mostly not betrayals. In the passages where the dependence is quoted (U03, U04, U06, U11, U12, U13) the author states it openly ("They do not recognize his authority without his clothes"). Those entries carry `betrayal_kind: stated_openly`, and their BETRAYAL rows teach quoting the place where the text itself admits the dependence. Only U01 is a betrayal in the unwitting sense, and it is this project's reading: the author says "There is no Truth inherent to any sentence", then exempts widely held beliefs and keeps "its truth" (`betrayal_kind: project_reading`). Unwitting betrayal still comes from the teacher on Pool B/C text.

Coverage of the second pass, stated plainly. First run: YS roughly the first two thirds, AoP printed pp. 46-92 and 139-192. Three runs were then stopped by an API safeguard; Az asked to continue, and the three sections were split into nine smaller runs that all completed. Batch 3 continues below (U17-U36). Now read in full: all of YS prose (its last third is the final 174 lines of the prose plus the book's index, which holds no prose), and all of AoP except the passages noted next. Not read as prose: a stretch of mathematical notation on AoP PDF pp. 109-111 (garbled in the text layer), the bibliography tail (skimmed), and the front-matter copyright pages. Readers found 5-6 candidates per section and selection was mine; sections with weaker candidates yielded none. YS pages are located by chapter heading because the text has no page markers. Candidates left out on purpose: two passages about suicide and ignoring (AoP PDF 25-26; sensitive, not needed as examples), and several summaries of other philosophers.

One new flag, F6 (YS, chapter Derailment): "All of philosophy is language in an irrelevant and useless sense." Debunking wording, kept as a negative example only.

**Catalog totals: 78 entries, 72 verified, 50 of them the author's own (36 unannounced); 6 reported only; 6 flagged passages.**

**Batch 4: Culler, On Deconstruction (secondary source, Az, 2026-12-28).** Az supplied the full text of Jonathan Culler's *On Deconstruction* (Cornell UP, 1982). The PDF is a scan with no text layer, so the text was made by OCR (each two-page spread split into its pages) and saved as `sources/Culler - On Deconstruction.txt` with a header and fix log. It is unreviewed OCR except where quoted: every quote in the catalog was compared with the page image of its spread (printed pp. 85-244). Two accents (différance) were restored from the images. Culler is secondary: his accounts of Derrida, Nietzsche, de Man, Freud and Austin are not the primary texts, so entries carry `secondary: true`, `reports_on` (whose reading Culler describes), and printed page locators. Contents: 22 worked pairs (C01-C23, `fit: derrida`: cause/effect, speech/writing twice, presence/absence, nature/education, constative/performative, serious/staged promising, original/imitation, intention/iterability, inside/outside twice, poison/remedy, literal/figurative, conscious/unconscious, understanding/misunderstanding, man/woman, sanity/neurosis, arbitrary/motivated, nature/culture twice, metaphor/metonymy, truth/lie) and 12 statements of the moves under `moves` (CM01-CM12: reversal, displacement, supplement, différance, undecidables, recipe for the critic, context, differences within), quotes only. Moves have no pair and feed no rows; they are for the teacher prompt and for the judge's rubric on step wording. Culler gives no trusted-signified or betrayal quotes, so SIGNIFIED and BETRAYAL rows are unchanged. This batch adds 7 held-out IDENTIFY rows by pair key (presence/absence, inside/outside, literal/figurative, man/woman, nature/culture) and several speech/writing rows on the training side. Not mined: Culler's chapter 1 (reading and readers, printed pp. 1-83) and the index; the bibliography text was skimmed for pairs and quoted nowhere.

**Catalog totals now: 100 entries (22 Culler), 94 verified, 50 the author's own books, 6 reported only; 6 flagged passages; 12 statements of the moves.** Rows: IDENTIFY 92 (train 70, heldout 22), PRIVILEGE 84 (train 64, heldout 20), SIGNIFIED 11, BETRAYAL 7. The earlier totals above are those before batch 4.

~~~
Morningstar essay            10 verified   1 worked example, 4 listed dualities, 1 result pair, 4 pairs the essay itself uses
Derrida, SSP lecture (held)   8 verified   nature/culture, inside/outside, center/freeplay, origin/end, engineer/bricoleur,
                                           signified/signifier (trusted signified and sign quoted), presence/absence, center/supplement
Derrida, Différance, de Man   4 verified   active/passive, presence/trace, literal/figurative, grammar/rhetoric (evals/real/examples.json)
Author's books (AoP, YS)     50 verified   14 announced (batch 2), 36 unannounced (batch 3)
Derrida, other works          6 reported   secondary only, no quotes
~~~

Honest limits. The Morningstar essay is a short hostile account and contains one real deconstructed pair; the rest are listed examples and pairs the essay itself relies on. It is small by nature and cannot carry a catalog. The Derrida batch is limited to the one lecture we hold plus the web excerpts already string-checked. Speech/writing, the pair most associated with Derrida, is not verified: the lecture uses "speech" once and "writing" in an unrelated sense, so it sits in the reported group.

**Compiling more of Derrida's pairs (method).** 1. Prefer texts we can hold and string-check: the 1966 lecture (done), Différance (excerpts held), and anything Az uploads. 2. For each other work, locate a passage where Derrida or the translator names the opposition, copy at most 40 words, record author, work, edition and page. 3. Quote only what was read in the text; a pair known only from commentary stays `secondary_unverified` with the commentary as citation and no quote. 4. Never promote an entry to `verified` without running `verify.py` on the quote. 5. Where the source cannot be reached (network blocks most hosts; the built-in browser reads web pages but not PDFs), ask Az for the text or page images rather than reconstructing quotes. Target: about 25 verified pairs across works; the reported group gives the search list.

**From catalog to sub-task rows.** One catalog entry yields up to five single-step rows. Each row uses the real quote as the text; the answer fields come from the entry, checked by the same step validators:

~~~
IDENTIFY   input: the quote                       output: the distinction (pair, STATED or INFERRED)               needs: pair
PRIVILEGE  input: the quote + the pair            output: the privileged side + evidence from the quote            needs: privileged (null -> row skipped)
SIGNIFIED  input: the quote                       output: the trusted signified and the sign it depends on         needs: signified + sign (only where the text states them; D06)
BETRAYAL   input: the quote + signified + sign    output: the passage where the trust is betrayed (exact quote)    needs: betrayal quote; none in the first batch
SECOND     input: quote + distinction + privilege output: second reading with derivation                           teacher-generated, then validated
~~~

Row counts from the catalog now (python3 -m evals.pairs.verify prints them; entries marked not_deconstruction are left out):

~~~
IDENTIFY    70 rows   train 55, heldout 15
PRIVILEGE   63 rows   train 50, heldout 13
SIGNIFIED   11 rows   train 11, heldout 0      (D06, A05, and U01, U03, U04, U06, U11, U12, U13, U22, U28)
BETRAYAL     7 rows   train 7,  heldout 0      (U01, U04, U06, U11, U12, U13, U28: 6 stated openly, 1 project reading)
SECOND       teacher-generated on top of the above, then validated
~~~

SIGNIFIED and BETRAYAL stay thin: only passages that state a trusted signified and the sign it depends on, or quote a betrayal, can seed them, and the catalog has eleven and seven. Those rows come from the teacher on Pool B/C text. Entries with a null privileged side (listed dualities, nature/culture, origin/end, the circular true/false) support IDENTIFY only; supplying a privileged side there would be an invention.

Splitting by pair. Every row carries a `pair_key` (`evals/pairs/keys.py`: lowercased, articles stripped, synonyms merged: male/female with man/woman, text with writing, truth with true, sign with signifier, within/outside the structure with inside/outside). Splits are assigned by `pair_key`, never by row or text: a held-out pair is held out in every text. Held out now: the pairs of the 13 real seeds that are in the catalog (inside/outside, nature/culture, engineer/bricoleur, presence/absence, active/passive, presence/trace, literal/figurative, grammar/rhetoric), plus heterosexual/homosexual (the Morningstar regression case, method.md T1), man/woman (one pair across the essay, AoP and YS) and objectivity/subjectivity. That is 12 of 65 keys (consistency joins coherence/contradiction), now under a fifth: more pairs should be held out before any split is final (open question). The catalog is too small for this to be comfortable: held-out figures from 12 pairs are suggestive, not conclusive. Pool C synthetic targets draw their pairs from a wider list so training is not limited to the catalog, and the pair keys of every generated row are checked against HELD_OUT before the row is emitted.

Contamination to avoid: a Derrida pair named in training text and the same text in the held-out seeds. The 13 seeds (examples.json) stay out of training, and their pairs (R01-R12) are held out as keys even though the quotes differ.

# STAGE 2: training contrastruction (later phase)

Starts only when Stage 1 passes its gates, because contrastruction is possible only after deconstruction (decision 9) and Stage 2 examples contain Stage 1-quality deconstructions.

## S2.1 What an example is

~~~
input      the user text: a contested claim, a dispute, a loaded question, or an opposing text with the user's own position
reasoning  stage 1  deconstruct the opposing text (the Stage 1 record)
           stage 2  separately deconstruct own text (the stated position, or the model's own draft)
           stage 3  joint reading: against, with, common_ground (required), from_opposing, from_own, shows
           then     open points, agreeable assignment with `freed`, branch, uptake, bridge when something is still rejected
answer     the revised answer; must differ from the plain draft because of the above
~~~

Kinds: about 65% positive, 25% gate-skip, 10% hard (no stated binary, long text, harmful claim). The Stage 1 gates apply to the opposing and own deconstructions inside each row.

## S2.2 Two input modes (Az, 2026-12-28)

~~~
SINGLE  one side given. Own text = the model's first draft (`own.source` = `draft`). The model commits to a draft first.
PAIR    both sides given: opposing text and own text, each supplied (`own.source` = `input`, quoted). No draft.
~~~

PAIR fixes the own text, so stage 2 deconstructs a real text instead of a draft the model may flatter, and the joint reading has two verbatim texts for `from_opposing` and `from_own`. It also isolates method failures from draft failures. But most real requests are SINGLE, and a model trained only on PAIR never practises deconstructing its own draft. So both modes are included, tagged `input_mode`, and measured separately.

Schema additions to the Stage 1 row: `"stage": 2`, `"input_mode": "single | pair | none"`. PAIR user content carries `OPPOSING TEXT:` and `MY TEXT:` under fixed labels; both sides always land in the same split (the pair id is the split unit); `own.text` is the supplied text verbatim.

## S2.3 Sources

- **Real pairs (PAIR).** Texts that answer each other: an op-ed and its published reply, majority and dissent, opposing briefs, debate transcripts with training-permitting licenses, letters-to-the-editor exchanges, public-domain pamphlet exchanges, parliamentary and congressional debate. Trimmed by script to 1 to 3 paragraphs per side with offsets kept. Rarer, licensing per source, so expect hundreds, not thousands. US federal court opinions are public record; still check each publisher's terms.
- **Synthetic pairs.** A model writes a text with a clear position and an opposing text, across registers. The own side must be a real position, not a strawman of the opposing one (the judge checks this). Serves PAIR with both texts and SINGLE with the opposing text only.
- **Stage 1 corpus.** Stage 1 targets reused as single-side opposing texts.
- The 13 seeds stay out of training.

## S2.4 Generation and failure handling

The pipeline as it stands: the three deconstructions, `FAIL_OWN_*`, joint reading, the contrastruction steps and `check_record.py`. Added gates: C2-C5 by a blind judge; the diff test (the answer differs from the plain draft because of the record); the harm guard.

`FAIL_NO_COMMON_GROUND` (Az: common ground always exists): the joint reading found none. Not an outcome. The pipeline retries with the reasons quoted back; after the budget the row goes to the failure log with its trace, never to training, and the pair goes to a review queue. A PAIR failure here is more informative than a SINGLE one, since both texts are real: a pair that fails repeatedly is a possible method gap first and a bad pair second. The rate is reported per pool and per mode. `FAIL_NO_READING`, `FAIL_NO_OPEN_POINTS`, `FAIL_OWN_*`, `FAIL_NO_BINARY` get the same handling. Selection bias is reported as in Stage 1.

## S2.5 Pilot

Start with PAIR: the own text is fixed and quotable, and failures point at the method. SINGLE follows as a batch about a third the size, so the draft path is measured separately. Reported per mode.

~~~
raw generations     ~1,000 PAIR (about 40% real pairs where licensing allows, the rest synthetic); ~300 SINGLE second batch
expected accepted   ~300-450
held-out            ~60 inputs split across both modes + the 13 seeds
human read          ~40 rows
~~~

Same stop rule as Stage 1. Scale (to the 8-10k raw of the LoRA plan) only after the pilot passes and the substeps below are settled.

# Open questions for Az

1. **Stage 1 pilot size and code.** Is about 800 raw right, and may I add the `--deconstruct-only` mode to the pipeline once you approve this plan?
2. **Stage 1 output form.** RECORD (the model prints the deconstruction when asked) is the core. Should GATED and SKIP rows be in Stage 1 at all, or only in Stage 2, when the answer uses the whole method?
3. **The Stage 2 substeps are placeholders.** docs/method.md lists open questions for each Stage 2 step (how the opposing text is fixed when not quoted, what "against" and "with" are as steps, what makes common ground non-trivial, whether différance runs in all three stages). A model trained on placeholders learns the placeholders as the method. Stage 1 stands on firmer ground (the Morningstar steps plus 5b), a second reason to do it first. For Stage 2, the pilot should measure rates and failure modes only until the substeps are given.
4. **Non-trivial common ground.** Today: non-empty, quotes exact. A trivial one ("both want a good outcome") passes. Define the floor, or tell the judge to reject generic ones and measure how often that fires.
5. **Own text, supplied or drafted (Stage 2).** The PAIR/SINGLE mix, and whether a model trained mostly on PAIR still deconstructs its own draft. Recommend: start PAIR, add SINGLE, set the mix from the pilot.
6. **Teacher terms.** May the synthetic pool train an open model under the teacher's terms? If not, the teacher must be open-weights, at some quality cost.
7. **Seeds.** All 13 stay out of training; you may prefer the 11 gold records in training as anchors, with a thinner held-out set.
8. **Human review.** About 30 rows for the Stage 1 pilot and 40 for Stage 2: acceptable?
9. **Judge independence.** Same family acceptable for the pilot, or a different family from the start?
10. **Catalog growth and the books.** The catalog has 36 verified entries (30 pair keys, 11 held out) and 6 reported. For a held-out result that means something we need more keys, about 40. The books gave 14 entries but YS has no worked deconstruction and AoP's are partly in destruction wording (flagged). Please confirm the fit calls (4 derrida, 8 partial, 2 not_deconstruction) and the 5 flags. The text of Of Grammatology, Speech and Phenomena, Writing and Difference and others would let me verify the reported group; none is held. Upload what you have (text or page images), or tell me to stop at what we can reach. Is the aliased-pair-key split rule right?
11. **Visible mode share and the preference-pair stage** (rejected samples: F1-F5 negatives in Stage 1; plain draft, method explained but not performed, sycophantic collapse in Stage 2): in scope now or later?
