# Two vectors, one word

`two_vectors.ipynb` embeds one target word in many sentences per sense with a
small open-weights encoder (`bert-base-uncased`, CPU, free Colab/Kaggle), plots
the vectors in 2D (PCA, monochrome), and reports the cosine distance between
the two sense centroids. `two_vectors.py` is the source; `build_nb.py`
regenerates the notebook from it. Nothing outside this folder is touched.

Words: `defer` (postpone / yield to; the differ/defer entendre), `echo`
(returned sound / repetition of another; the Narcissus essay), `see` (perceive
/ understand; the essay's "see Echo"), `denial` (contradicting a claim /
refusing to face it; the JFK case R1), `bank` (control, a textbook homonym).
Add words in `DATA`.

## Sample run (`two_vectors.png`)

| word | centroid d | within d | cross d | cross/within | held-out |
| --- | --- | --- | --- | --- | --- |
| bank | 0.391 | 0.209 | 0.503 | 2.40 | 100% |
| echo | 0.234 | 0.341 | 0.469 | 1.38 | 100% |
| denial | 0.126 | 0.261 | 0.333 | 1.27 | 100% |
| defer | 0.126 | 0.280 | 0.347 | 1.24 | 95% |
| see | 0.190 | 0.406 | 0.486 | 1.20 | 90% |

`held-out` is leave-one-out nearest-centroid accuracy (chance 50%), 20
sentences per word. Reading: a true homonym separates hard; the contrastruction
entendres separate too, but the senses are closer and the clouds wider. That is
the point: `defer` is one word whose senses stay near each other.

## Otherwise (design input only; the otherwise repo is unchanged)

Otherwise ranks a pair by remoteness plus shared mechanism. The notebook ranks
words the same way: remoteness = sense-centroid distance, bridge = the shared
surface form, coherence = cloud tightness.

Otherwise's SWOW vectors give one point per word. Optional section 5 compares
it (set `SWOW_TSV`; the data is CC BY-NC-ND and is not copied here). Local
check, cosine of the static word to each sense cue:

| word | to cue A | to cue B |
| --- | --- | --- |
| defer | postpone 0.706 | yield 0.621 |
| echo | sound 0.713 | repeat 0.326 |
| bank | river 0.164 | money 0.826 |

A static vector sits near the dominant sense (`bank`) or between them
(`defer`); the contextual model gives two.

## Otherwise engine, run (section 6)

`npm install @hereliesaz/otherwise`, then `otherwise rank --swow` on one
tension/vehicle pair per word (sense A, sense B, one shared bridge). The engine
sees only the cue words, no sentences. Output on these five:

| word | novelty | word-vector d | swow hops | swow cost |
| --- | --- | --- | --- | --- |
| bank | 2.071 | 0.942 | 2 | 3.398 |
| echo | 2.032 | 0.864 | 2 | 5.275 |
| denial | 1.979 | 0.758 | 2 | 8.092 |
| defer | 1.890 | 0.579 | 2 | 6.425 |
| see | 1.722 | 0.243 | 1 | 2.264 |

Its order (bank, echo, denial, defer, see) equals the contextual order by
cross/within. With five words and cue words I chose, that is agreement, not
validation. The engine ranks pairs of concepts, so each sense needs a hand-picked
cue word; it does not take sentences or find senses itself.

## Second-reading handoff (`second_reading_handoff.py`)

The model names `sense_a` (the original reading) as a cue word. The script
pulls the word's SWOW associates, drops those near `sense_a`, runs
`otherwise rank --swow` on `sense_a` against the leftovers, and prints JSON:
ranked candidate `sense_b` cues with association weight, novelty, word-vector
distance, SWOW hops/cost and path. With `--sentences` and `--sense-b` it also
runs the BERT check (cross/within, held-out accuracy) on the model's contexts.
`run_five.py` ran it on the five words; results in `handoff_results.json`.

| word | sense_a | intended sense_b | in candidates | candidates (by novelty) |
| --- | --- | --- | --- | --- |
| defer | postpone | yield | no | refer, pass, payment, allow, deflect |
| echo | sound | repeat | yes | cave, dolphin, bat, repeat, bats |
| bank | money | river | yes | river, branch, chase, heist, piggy |
| denial | refuse | repression | no | grief, river, regret, lie, avoidance |
| see | perceive | understand | no | visit, spot, c, witness, saw |

Exact hit on 2 of 5. `refer`/`deflect` (defer) and `avoidance`/`grief`/`regret`
(denial) are near the intended sense and a model could pick them; `see` has no
usable candidate. `bridge` in the output is the shared surface form, not a
mechanism; the engine's mechanism bridges are not used. The BERT check uses
the contexts supplied for the intended sense, so it tests that a second cloud
exists, not that Otherwise's candidate produced it. The `second_cloud` flag
(cross/within > 1.1 and held-out >= 0.8) is my threshold, not validated.
Tests: `pytest test_second_reading_handoff.py` (pure helpers only).

## Caveats

20 hand-written sentences per word, one model, one layer choice (mean of last
4). Separation here is evidence that the encoder distinguishes the senses in
context, not proof that the contrastruction step works.
