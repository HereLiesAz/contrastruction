---
title: Stage 1 seed records
status: draft for Az to review and correct; 100 records, unreviewed
data: evals/seeds/stage1_seeds.json (loader: evals/seeds/loader.py, tests: tests/test_seed_records.py)
---

# Stage 1 seed records

One hundred hand-written deconstruction records (deconstruction only, no own text, no contrastruction) on **real text found on the web or in public-domain sources**, in the record schema the step validators accept (`contrastruct/steps.py`): reading, distinction, hierarchy, différance (5b), second reading, residue. They answer the gap named in [training-data-plan.md](training-data-plan.md) S1.3: the gold records in `evals/real/` are all Derrida and de Man.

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
| forum claim (batch 2) | 7 | Hacker News comments, retrieved 2026-12-31: remote work and 'lazy management', rent control and 'subsidy', 'I never signed a contract with my landlord', Netflix 'household', gym membership and discipline, vegan diets for cats, a parking fine called unfair | Hacker News (via the HN Algolia API) |
| public-domain paragraph (batch 2) | 2 | Wilde (Preface to Dorian Gray, on critics), Veblen (conspicuous consumption, ch. 4) | Project Gutenberg plain text, retrieved 2026-12-31 |
| rule (batch 2) | 1 | 47 USC 230(c)(1), 'publisher or speaker of any information provided by another' | Cornell LII, retrieved 2026-12-31 |
| forum claim (batch 3) | 4 | Hacker News comments, retrieved 2027-01-01: tipping against the invoice price, New Zealand without tipping, 'elites' and remote work, 'lazy' and remote first | Hacker News (via the HN Algolia API) |
| rule (batch 3) | 3 | 15 USC 45(a)(1) (unfair practices 'declared unlawful'), 26 USC 61(a) (gross income), 18 USC 1465 (presumption from a count of copies) | Cornell LII, retrieved 2027-01-01 |
| public-domain entry (batch 3) | 3 | Bierce, The Devil's Dictionary: Cynic, Education, Patience | Project Gutenberg plain text, retrieved 2027-01-01 |
| rule (batch 4) | 3 | 15 USC 1 (restraint of trade), 42 USC 1983 ('under color of' law), 17 USC 107 (fair use) | Cornell LII, retrieved 2027-01-01 |
| public-domain paragraph (batch 4) | 3 | Machiavelli (feared or loved), Adam Smith (the butcher, the brewer, the baker), Bierce (Admiration) | Project Gutenberg plain text, retrieved 2027-01-01 |
| forum claim (batch 4) | 4 | Hacker News comments, retrieved 2027-01-01: single units and family sized housing, lax enforcement and unpaid tickets, vegetarian dogs, life without a Facebook account | Hacker News (via the HN Algolia API) |
| slogan (batch 5) | 4 | Where's the beef?, Don't Tread on Me, Got Milk?, Think Small | Wikipedia article text, retrieved 2027-01-01 |
| public-domain paragraph (batch 5) | 1 | Twain, Pudd'nhead Wilson's Calendar epigram on courage | Project Gutenberg plain text, retrieved 2027-01-01 |
| rule (batch 5) | 2 | 42 USC 2000e-2(a)(1) (Title VII), 18 USC 1001 (false statements) | Cornell LII, retrieved 2027-01-01 |
| forum claim (batch 5) | 3 | Hacker News comments, retrieved 2027-01-01: 'stolen' against 'reallocated', Hobbes and a neighbour's dogs, attending against organizing an unpermitted party | Hacker News (via the HN Algolia API) |
| rule (batch 6) | 3 | 35 USC 101 (invents or discovers), 29 USC 203(g) ('suffer or permit to work') and 203(e)(1) (employee and employer) | Cornell LII, retrieved 2027-01-01 |
| public-domain paragraph (batch 6) | 4 | Emerson (foolish consistency), Wilde (yield to temptation), Franklin (little advantages against a thousand guineas), Bierce (Laziness) | Project Gutenberg plain text, retrieved 2027-01-01 |
| forum claim (batch 6) | 3 | Hacker News comments, retrieved 2027-01-01: open offices and introversion, an AI agent as a dog off its leash, professors denied tenure | Hacker News (via the HN Algolia API) |
| public-domain paragraph (batch 7) | 7 | Austen (a truth universally acknowledged), Thoreau (live deliberately), Swift (a melancholy object), Dickens (best and worst of times), Hobbes (solitary, poore, nasty), Wollstonecraft (power over themselves), Bierce (Religion) | Project Gutenberg plain text, retrieved 2027-01-01 |
| rule (batch 7) | 4 | 42 USC 1981 (as enjoyed by white citizens), 18 USC 241 (conspiracy against rights), 17 USC 102(a) (fixed in a tangible medium), 18 USC 1461 (the run of adjectives) | Cornell LII, retrieved 2027-01-01 |
| forum claim (batch 7) | 9 | Hacker News comments, retrieved 2027-01-01: cash-back subsidy, smart thermostats, musicians' pay, free speech on campus, fares as a regressive tax, sunscreen mandates, curriculum and parent preference, a lazy lawn, 'EST' versus 'Eastern Time' | Hacker News (via the HN Algolia API) |
| blog claim | 5 | Short passages from blog posts: Sivers on geography and time, Sivers on his own distribution, Kottke on an inbox 'good problem', Godin on 'inarticulate' pushback, Godin on breakage as 'cost center' | sive.rs, kottke.org, seths.blog (read in the desktop browser) |

Each record carries `source` (URL, retrieval date 2026-12-29, 2026-12-31 or 2027-01-01, who it came via, license) and a proposed `split`: 55 `fewshot` (teacher demonstrations), 45 `heldout` (evaluation, never shown to a teacher or used in training). Labels: 77 STATED, 23 INFERRED. Every record has a different signified, sign and betrayal quote (a test checks it), and both values of `undermines` occur.

## How it was checked

- All 30 targets were string-checked against the live source page on 2026-12-29 (whitespace normalised, zero-width characters removed). The three multi-paragraph Hacker News comments (S23, S24, S25) match word for word; the page text has no space at a paragraph break, and the targets use a single space there. The five blog targets (S26 to S30) match the live pages with whitespace removed.
- Batch 2 (S31 to S40) was fetched on 2026-12-31 from the new environment's allowed hosts and string-checked the same day: the Hacker News comments against the HN Algolia API item text, the Wilde and Veblen paragraphs against the Project Gutenberg plain-text files, and the statute sentence against the Cornell LII page. All ten match word for word after whitespace normalisation.
- Batch 3 (S41 to S50) was fetched on 2027-01-01 the same way, and string-checked that day: the HN comments against the HN Algolia API item text, the Bierce entries against the Gutenberg plain-text file, and the three statutes against the Cornell LII pages (whitespace removed, because LII's markup puts spaces before commas). All ten match.
- Batch 4 (S51 to S60) was fetched and string-checked on 2027-01-01 the same way as batch 3 (statutes against LII with whitespace removed, Gutenberg texts against the plain-text files, HN comments against the Algolia API item text). All ten match.
- Batch 5 (S61 to S70) was fetched and string-checked on 2027-01-01 the same way. The four slogans were checked against the text of the Wikipedia article page (fetched with an ordinary browser user agent; the Wikipedia API and some article pages returned HTTP 429 to an unidentified client). The Twain epigram was checked against the Gutenberg file, the statutes against LII (whitespace removed) and the HN comments against the Algolia item text. All ten match.
- Batch 6 (S71 to S80) was fetched and string-checked on 2027-01-01 the same way: statutes against LII (whitespace removed), Gutenberg texts against the plain-text files, HN comments against the Algolia item text. All ten match.
- Batch 7 (S81 to S100) was fetched and string-checked on 2027-01-01 the same way: statutes against LII (whitespace removed), Gutenberg texts against the plain-text files, HN comments against the Algolia item text. All twenty match.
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

## Limits of batch 2

- This is 10 records, a first batch toward the 60 to 100 asked for, not the full set. Each is written by reading its target, not generated from a template.
- Three of the ten are INFERRED (S33 consent/coercion, S37 principle/power, S40 author/host), so INFERRED is better covered but still a minority.
- The second readings of S36 (cats and veganism) and S40 (47 USC 230) are the most likely to need correcting: both are about claims where a reader may think the first reading should be defended, and the records are written to keep it available. Az may reject any.
- All nine allowed hosts answered from the new environment. The Wikisource API returned a rate-limit message to an unidentified client, so no record here depends on it.

## Limits of batch 3

- Batches 2 and 3 together add 20 records, so the set is 50 of the 60 to 100 asked for. No slogans were added: Wikipedia's API returned nothing to an unidentified client, and the slogans already in the set are the thin kind. New slogans need a source with longer copy.
- INFERRED is now 10 of 50. S41 (fair/unfair) and S43 (quantity/intent) are statute records whose binaries rest on what the statute leaves unwritten.
- The Bierce entries are aphorisms that already perform reversals, like S05. Az may want S48 to S50 held out of training for that reason, or dropped.
- S46 (elites and remote work) and S47 (WFH) sit near each other in topic, and S44 and S45 are both about tipping, with different binaries and betrayals. Say if the overlap is too much.

## Limits of batch 4

- The set is 60 records, the low end of the 60 to 100 asked for. Still no slogans (see batch 3).
- Only one more INFERRED was added (S51, free trade/restraint); 11 of 60 are INFERRED, so a batch chosen for INFERRED is the next gap.
- S58 and S59 are close to S36 and S37 in topic (enforcement and fines, diets for pets), with different binaries and betrayals; S57 and S60 sit near S33.
- The readings of S52 (custom as law) and S53 (fair use as the rule's own act) are the likeliest to read as legal claims. They are about the sentence, not a view of the law, and Az may correct the wording.

## Limits of batch 5

- The four slogans are 2 to 4 words, so each second reading rests on the slogan, its campaign and the reader's context. They are INFERRED by necessity and the readings are the least constrained by the text in the set. Use them for the INFERRED label, not as evidence for quotation.
- INFERRED is 17 of 70. Every slogan here has one, and so do S66 (merit/ascription) and S67 (speech/silence).
- S69 has a Hobbes reference in the comment itself. S68 (word accuracy) is close in move to S37 (fines as prices): each finds a measure that runs through the same currency as the thing it measures, with different binaries and betrayals.
- The set is 70 of the 60 to 100 asked for.

## Limits of batch 6

- The set is 80 of the 60 to 100 asked for.
- S73 and S74 are two definitions in the same statute section (203(g), 203(e)(1)) and read as a pair: one defines employing by permission, the other an employee by an employer. S80 is a fifth Bierce entry; Bierce's aphorisms already perform reversals, so S48 to S50, S56 and S80 could be held out as a group.
- INFERRED is 19 of 80 (S73, S80 are new).
- Three HN comments were picked from searches on everyday topics (open offices, a dog analogy, tenure). The dog-leash comment (S78) is dated 2026-12-19; the others are 2015.

## Limits of batch 7

- The set is 100, the top of the 60 to 100 asked for.
- INFERRED is 23 of 100 (S85, S91, S97, S99 are new).
- S85 (Hobbes) and S91 (18 USC 1461) are short (11 and 14 words); S87 is a sixth Bierce entry, so S48 to S50, S56, S80 and S87 could be held out as a group.
- S88 and S89 are both statutes that name the protected person against a group.
- The ten comments were picked from searches on everyday topics, not drawn at random. The statutes are cut at a clause boundary (S88, S89, S91), so each is a fragment of a longer sentence.
