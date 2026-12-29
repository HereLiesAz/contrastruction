---
title: Stage 1 seed records
status: draft for Az to review and correct; 30 records, unreviewed
data: evals/seeds/stage1_seeds.json (loader: evals/seeds/loader.py, tests: tests/test_seed_records.py)
---

# Stage 1 seed records

Thirty hand-written deconstruction records (deconstruction only, no own text, no contrastruction) on **real text found on the web or in public-domain sources**, in the record schema the step validators accept (`contrastruct/steps.py`): reading, distinction, hierarchy, différance (5b), second reading, residue. They answer the gap named in [training-data-plan.md](training-data-plan.md) S1.3: the gold records in `evals/real/` are all Derrida and de Man.

They are drafts. The records are this project's reading, not the authors'. Az reads them, corrects them, and may reject any.

## What is in it

| Kind | n | Targets | Source |
|---|---|---|---|
| public-domain paragraph | 4 | Mill (harm principle), Twain (Reasoning Animal), Emerson (names and nature), Thoreau (quiet desperation) | Wikisource |
| argument | 4 | Douglass (Fourth of July), Lincoln to Greeley, Declaration of Sentiments, Thoreau (governs least) | Wikisource |
| slogan | 7 | Think different, Keep Calm and Carry On, Loose lips sink ships, Just Do It, Your Courage..., Freedom Is in Peril, Careless Talk Costs Lives | Wikipedia |
| corporate text | 1 | Google's "Don't be evil" letter (IPO prospectus, 2004) | Wikipedia, quoting the filing |
| rule | 4 | 8 USC 1101(a)(3), 42 USC 12131(2), 17 USC 102(b), 36 CFR 2.1(a)(1)(i) | Cornell LII |
| forum claim | 5 | Everyday disputes from Hacker News comments: homeowners' associations as governments, a noisy neighbour with 'no recourse', jurors as 'stupid', Uber and tipping, kids' screen time and 'bad parents' | Hacker News (via the HN Algolia API) |
| blog claim | 5 | Short passages from blog posts: Sivers on geography and time, Sivers on his own distribution, Kottke on an inbox 'good problem', Godin on 'inarticulate' pushback, Godin on breakage as 'cost center' | sive.rs, kottke.org, seths.blog (read in the desktop browser) |

Each record carries `source` (URL, retrieval date 2026-12-29, who it came via, license) and a proposed `split`: 18 `fewshot` (teacher demonstrations), 12 `heldout` (evaluation, never shown to a teacher or used in training). Labels: 25 STATED, 5 INFERRED. Every record has a different signified, sign and betrayal quote (a test checks it), and both values of `undermines` occur.

## How it was checked

- All 30 targets were string-checked against the live source page on 2026-12-29 (whitespace normalised, zero-width characters removed). The three multi-paragraph Hacker News comments (S23, S24, S25) match word for word; the page text has no space at a paragraph break, and the targets use a single space there. The five blog targets (S26 to S30) match the live pages with whitespace removed.
- `tests/test_seed_records.py`: every record passes each step validator, the betrayal is an exact quote of the target, STATED terms are in the target and INFERRED ones give a context, the second reading says the first stays available, and the wording stays clear of dissection, reduction, destruction and debunking.
- What the tests cannot judge: whether each reading is fair, each binary genuine, each differance a real dependence and each second reading derived and not merely clever. That needs a judge and Az's eye.

## Limits and gaps

- **Forum claims are Hacker News only, and tech-leaning.** Reddit was refused (the desktop browser would not open it, and the build environment blocks it), so the five everyday disputes come from Hacker News comments, found by searching for everyday topics, not by a random draw. They are short, mostly one-comment claims with no reply chain, and the commenters' names are omitted. Copyright stays with the commenters; short quotation only.
- **Thin where short.** Seven slogans are two to nine words, so the second reading rests on little text. They test INFERRED well and the quotation requirement poorly.
- **No non-text targets, no harmful claims, no GATED or SKIP rows**, all of which the plan wants.
- **Register.** Nineteenth-century US prose, US statute, and World War II posters. No contemporary prose, no non-US text.
- **Licensing.** Public-domain texts are free to use. The slogans are short phrases (trademarked in some cases) taken from Wikipedia page text, licensed CC BY-SA 4.0; the statutes are US government works. Short attributed quotation only; check before any wider reuse.
- **The Douglass record (S05)** is the least comfortable: the target is already an ironic reversal, and the record reads the day's own vocabulary as the thing the speaker claims. Az may want that one corrected or dropped.

## Wording

Each second reading keeps the first reading available (the tests require "first reading" in it) and loses it only its privilege. Nothing is refuted, reduced or taken apart.

## Limits of the blog batch

- The bloggers are named, well-known public writers (Sivers, Kottke, Godin), not anonymous personal blogs. Their posts are short and polished; real personal-blog disputes would be messier. Az can supply posts.
- Copyright stays with the authors; each target is a short quotation with its URL.
- Four of five blog records are STATED and none is INFERRED, so the INFERRED label stays thin (5 of 30).
