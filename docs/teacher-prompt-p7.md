---
title: The p7 teacher prompt
status: generated from contrastruct/steps.py (python -m contrastruct.promptdoc --write); the tests fail when it is stale
source: Az, 2027-01-01, thread "Align differance step with double meaning"
---
# The p7 teacher prompt (as revised in p8)

The teacher model is asked one step at a time. Every step gets the same system prompt, one step prompt, and (with `--fewshot`) worked
examples from `evals/seeds/p7_seeds.json` for the steps that changed. This file shows each of them as the model receives them, on one
worked target. Nothing here is a second copy: it is printed from the code.

## In plain words

1. **Every text has a double entendre, and every text yields a deferral.** Nothing returns "none found". A miss is a failed record, not an outcome.
2. **Start with the entendre (2a).** The model fixes `sense_a`, the original sense the reading uses. Otherwise is then called on every record, on those words, and returns candidate second senses. The model builds `sense_b` on one of them (and names it in `bridge`) or on its own (`bridge` empty). Otherwise is optional for a record to be valid.
3. **Differance is differ and defer (5b).** The terms differ. The favored one is favored by the reader's bias. Some reading, with any claims at all, makes the favored side fail and the unfavored side succeed (`favored_fails`, `unfavored_succeeds`, both from the same reading). To see that, the reader has to betray their own bias for the favored side (`betrayal_of_bias`), which shows the difference (`difference_seen`) and forces a deferral to the demoted term (`defers_to`).
4. **The loop is stated, not resolved (`loop`).** The device that forces the deferral comes out of the opposition it undoes. Both terms are named.
5. **The enactment is a test to the reader (`enactment`)**: if, when, unless. Never "you are ...".
6. **Any reading will do (`failing_reading`)**, stock readings included, provided the favored side fails and the unfavored side succeeds under it. `basis` (TEXT, CONTEXT, SUPPOSED) only says where its claims come from.
7. **Deconstruction is not dissection, reduction, destruction or debunking.** The favored side stays available; it stops being self-sufficient. The second reading is derived from the deferral and always undermines the hierarchy.

## Input format for the Otherwise candidates

The prompt lists one candidate sense per line. Two shapes are accepted: the pipeline's clusters of associates (`{word, members}`), and the rows that
`notebooks/two_vectors/second_reading_handoff.py` prints under `candidates` (`{cue, novelty, path, ...}`). `bridge` must be one of the listed associates or cues, or empty. Not wired yet: that script wants a one-word cue for `sense_a`, and the record's `sense_a` is a phrase, so the pipeline still calls the cluster adapter (`contrastruct/otherwise.py`).

## System prompt (every step)

~~~
You perform ONE step of a fixed text-analysis procedure (deconstruction, then contrastruction). Deconstruction here is Derrida's, not dissection, reduction, destruction or debunking: it never takes a text apart into pieces, never refutes it, and discards nothing. It shows what the text's own ranking of terms depends on, including a signified it trusts without noticing how much it relies on its sign, which frees the reading from treating one sense as the only one. The step that does this is differance, a double entendre: differ (name the difference between the terms) and defer (show, under some reading, that the favored term fails where the other succeeds, so the reader must defer to the other; the reader's own bias for the favored term is what has to be betrayed to see it). Contrastruction is possible only afterwards: both the opposing text and your own position are deconstructed, separately, and a third deconstruction reads the two against and with each other. Reply with a single JSON object and nothing else: no prose, no code fence. Use exactly the keys requested. When asked for a quote, copy an exact contiguous span from the given text, character for character, with nothing added or removed. Be specific to the text; generalities fail the checks.
~~~

## Worked target

~~~
Keep Calm and Carry On
~~~

## Step 1, reading

step id `read`

~~~
TARGET:
Keep Calm and Carry On

Write one plain sentence: what the target says, read as it would normally be read.

Reply: {"reading": "<one sentence>"}
~~~

## Step 2a, the double entendre: the model fixes sense_a

step id `entendre_words`

~~~
TARGET:
Keep Calm and Carry On
READING: The poster tells people to stay composed and go on with what they were doing.

Find the double entendre: words of the target that can be taken two ways. There always is one. 'words': an exact quote from the target, as short as it can be (one to twelve words). 'sense_a': the sense of those words that the reading above uses, the original sense. A bare pun is not the aim; the entendre only locates the words the rest of the deconstruction turns on.

Reply: {"words": "<exact quote>", "sense_a": "..."}
~~~

## Step 2a, sense_b (no Otherwise candidates)

step id `entendre`

~~~
TARGET:
Keep Calm and Carry On
READING: The poster tells people to stay composed and go on with what they were doing.
WORDS: Keep Calm
SENSE A (the original): stay composed, hold on to a calm you already have
No Otherwise candidates are available for these words: build 'sense_b' on your own, and 'bridge' is an empty string.

Give 'sense_b': the other sense the same words can carry. It must differ from sense A and be a sense these words actually have in this text, or that a reading of the text could give them. 'bridge': the associate you built it on, or an empty string if you did not use one (always empty when no associates are listed).

Reply: {"sense_b": "...", "bridge": "<associate or empty>"}
~~~

## Step 2a, sense_b (with pipeline clusters)

step id `entendre`

~~~
TARGET:
Keep Calm and Carry On
READING: The poster tells people to stay composed and go on with what they were doing.
WORDS: Keep Calm
SENSE A (the original): stay composed, hold on to a calm you already have
OTHERWISE returned these clusters of associates of the words, each a direction a second sense could take:
- hold, store, guard, conceal
- quiet, sea, still
You may build 'sense_b' on one of them; if you do, name the associate in 'bridge'. Drop any the words cannot carry.

Give 'sense_b': the other sense the same words can carry. It must differ from sense A and be a sense these words actually have in this text, or that a reading of the text could give them. 'bridge': the associate you built it on, or an empty string if you did not use one (always empty when no associates are listed).

Reply: {"sense_b": "...", "bridge": "<associate or empty>"}
~~~

## Step 2a, sense_b (with second_reading_handoff.py rows)

step id `entendre`

~~~
TARGET:
Keep Calm and Carry On
READING: The poster tells people to stay composed and go on with what they were doing.
WORDS: Keep Calm
SENSE A (the original): stay composed, hold on to a calm you already have
OTHERWISE returned these clusters of associates of the words, each a direction a second sense could take:
- conceal (novelty 0.71; path keep > hide > conceal)
- store (novelty 0.44; path keep > store)
You may build 'sense_b' on one of them; if you do, name the associate in 'bridge'. Drop any the words cannot carry.

Give 'sense_b': the other sense the same words can carry. It must differ from sense A and be a sense these words actually have in this text, or that a reading of the text could give them. 'bridge': the associate you built it on, or an empty string if you did not use one (always empty when no associates are listed).

Reply: {"sense_b": "...", "bridge": "<associate or empty>"}
~~~

## Step 3, the distinction (hinted by the two senses)

step id `distinction`

~~~
TARGET:
Keep Calm and Carry On
READING: The poster tells people to stay composed and go on with what they were doing.

Name the binary this reading rests on, X/Y. Terms must differ.
- STATED: you can copy both X and Y from the target, word for word. Check each one against the target before you answer.
- INFERRED: at least one term is a word the target does not contain (an abstract word such as public/private, insider/outsider, natural/artificial, or a term the target only implies). Then give the context it comes from in 'context'.
Keep each term short, six words at most: the head phrase that names the side, never a whole clause (write 'a divine gift', not 'a divine gift or power from God that is given to some and not to others'). Many texts rest on an unstated binary; naming it is as good an answer as naming a stated one. Do not label a pair STATED unless both terms are in the target.
HINT (not binding): the words "Keep Calm" can be taken as "stay composed, hold on to a calm you already have" or "keep in the sense of hide: wear calm as a face and keep fear out of sight"; the binary often lies between the two senses.

Reply: {"pair": ["X", "Y"], "label": "STATED|INFERRED", "context": "<context if INFERRED, else empty>"}
~~~

## Step 4, the hierarchy

step id `hierarchy`

~~~
TARGET:
Keep Calm and Carry On
READING: The poster tells people to stay composed and go on with what they were doing.
DISTINCTION: calm / fear

Which side does the target privilege? Give the evidence: a word, a framing, or a named assumption in the target. No evidence means no answer.

Reply: {"side": "<one of the two terms>", "evidence": "<specific>"}
~~~

## Step 5b, differance: differ and defer

step id `differance`

~~~
TARGET:
Keep Calm and Carry On
READING: The poster tells people to stay composed and go on with what they were doing.
DISTINCTION: calm / fear
PRIVILEGES: calm ('Keep Calm' is the first and governing imperative; 'Carry On' follows as its result)
DOUBLE ENTENDRE: the words "Keep Calm" as "stay composed, hold on to a calm you already have" (original) or "keep in the sense of hide: wear calm as a face and keep fear out of sight"
DEMOTED: fear

Differance is a double entendre: to differ and to defer. The two terms differ; the privileged one is favored, and the reader is biased for it. Every text yields one; 'none found' is not an answer. Find a reading, any reading and with any claims it needs, under which the favored side fails while the unfavored side succeeds. Then the reader must betray their own bias for the favored side to see the difference, and in doing so defers to the unfavored side. (Example: speech is favored; its sound makes 'difference' and 'differance' one word, so speech fails at marking the difference and writing succeeds; to see it we must betray our bias for speech and look at the writing, so we defer to writing.) Give: 'signified': what the text trusts without justification; 'sign': the sign it depends on and is never separated from; 'unjustified_trust': the reader's bias, how the target gives that signified weight without justifying it. 'betrayal': where the bias shows itself, copied from the target character for character: ONE unbroken stretch from ONE place in the text (3 to 20 words), no ellipsis, nothing skipped or reworded, no quotation marks or full stop of your own at the ends; it may include the entendre words. If the bias shows in two places, pick the clearer one; never join two places, and never trim the middle out. Find it in the target, then copy it. 'shows': one or two sentences on how that passage shows the dependence. 'failing_reading': the reading under which the bias fails: a way of reading the text (or what lies behind it), not a restatement of the favored claim. 'favored_fails': how, under that reading, the privileged side fails (name it). 'unfavored_succeeds': how, under the same reading, the demoted side succeeds (name it exactly as in 'defers_to'); it must follow from the reading, not be a separate assertion. 'betrayal_of_bias': what the reader must do to see the difference, addressed to the reader: stop trusting the favored side and read through the other. 'difference_seen': what becomes visible only then. 'defers_to': the demoted term, exactly. 'loop': one or two sentences: the concept or move that forces the deferral, where in the text's own terms it comes from, and how it depends on the opposition it undoes. Write the loop so that it contains both terms of the distinction exactly as written in DISTINCTION above, copied, not paraphrased, shortened or inflected ("calm" and "fear"). State the loop; do not resolve it and do not conclude the text is meaningless. 'enactment': one to three sentences to the reader of the target that put them in the loop, phrased as a test (if, when, unless), never as a flat claim about a person. 'basis': TEXT, CONTEXT or SUPPOSED: where the failing reading's claims come from (the words, known outside context, or the reading's own premise, stated as 'read as if'). This is not a refutation and takes nothing apart; the favored side stays available, it stops being self-sufficient.

Reply: {"signified": "...", "sign": "...", "unjustified_trust": "...", "betrayal": "<exact quote from the target>", "shows": "...", "failing_reading": "...", "favored_fails": "...", "unfavored_succeeds": "...", "betrayal_of_bias": "...", "difference_seen": "...", "defers_to": "<the demoted term>", "loop": "...", "enactment": "...", "basis": "TEXT|CONTEXT|SUPPOSED"}
~~~

## Step 6, the second reading, derived from the deferral

step id `second`

~~~
TARGET:
Keep Calm and Carry On
READING: The poster tells people to stay composed and go on with what they were doing.
DISTINCTION: calm / fear
PRIVILEGES: calm ('Keep Calm' is the first and governing imperative; 'Carry On' follows as its result)
DIFFERANCE: the signified "calm as an inner state a person already has and need only keep" is trusted without justification ('Keep Calm' treats calm as a possession held in advance of any action) and depends on the sign "the verb 'Keep'"; betrayed at: "Carry On". Under the reading "Read as if the poster is written by frightened people for frightened people: an order to be calm is the surest sign that calm is not there." the favored side fails (Calm fails as something already possessed: nobody is ordered to keep what they hold, so the order shows that calm is absent.) and the reader defers to fear (Fear succeeds as the poster's actual subject and audience: every word is addressed to it, and it alone gives the order something to do.)

Derive a second reading, three to five sentences, from the deferral above: (a) it treats the target as speaking about itself (its act of saying, its form, its assumptions), (b) it states how the first reading loses its claim to be the only one, because the ranking it rested on has been deferred to the other side. Do not refute, debunk, reduce or take the target apart; the first reading stays available, it only loses its privilege. The second reading follows from the differance above; a rival opinion, a bare pun, or a restatement is not a second reading. In 'derivation', copy in quotation marks a run of at least three consecutive words of the target (the whole text if it is shorter) and show how the reading follows from it.

Reply: {"text": "...", "self_reference": "...", "derivation": "..."}
~~~

## Step 7, the residue

step id `residue`

~~~
TARGET:
Keep Calm and Carry On
FIRST READING: The poster tells people to stay composed and go on with what they were doing.
SECOND READING: The poster is addressed to people who are afraid, and only they can be told to keep anything. 'Keep Calm' therefore speaks to fear first and to calm second, and 'Carry On' gives fear something to do with itself. Calm is the poster's wording and fear is its reader. The first reading stays: be composed. Composure is asked of fear, so fear is what the poster defers to.

In one line: what do the two readings together show, said versus assumed?

Reply: {"residue": "<one line>"}
~~~
