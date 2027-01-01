# Two vectors, one word

`two_vectors.ipynb` embeds one target word in many sentences per sense with a
small open-weights encoder (`bert-base-uncased`, CPU, free Colab/Kaggle), plots
the vectors in 2D (PCA, monochrome), and reports the cosine distance between
the two sense centroids. `two_vectors.py` is the source; `build_nb.py`
regenerates the notebook from it. Nothing outside this folder is touched.

Words: `defer` (postpone / yield to; the differ/defer entendre), `echo`
(returned sound / repetition of another; the Narcissus essay), `bank`
(control, a textbook homonym). Add words in `DATA`.

## Sample run (`two_vectors.png`)

| word | centroid d | within d | cross d | cross/within | held-out |
| --- | --- | --- | --- | --- | --- |
| bank | 0.391 | 0.209 | 0.503 | 2.40 | 100% |
| echo | 0.234 | 0.341 | 0.469 | 1.38 | 100% |
| defer | 0.126 | 0.280 | 0.347 | 1.24 | 95% |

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

## Caveats

20 hand-written sentences per word, one model, one layer choice (mean of last
4). Separation here is evidence that the encoder distinguishes the senses in
context, not proof that the contrastruction step works.
