---
title: The deconstruct procedure, field by field
status: matches prompt p7 (docs/differance-p7.md); the prompts the teacher sees are in docs/teacher-prompt-p7.md
---

# Record

~~~
{
  "gate": "pass",
  "target": "<exact quote, or 'describe: ...' when it has no words>",
  "reading": "<one plain sentence>",
  "schema": "p7",
  "entendre": {"words": "<exact quote>", "sense_a": "...", "sense_b": "...", "sense_b_source": "MODEL|OTHERWISE", "bridge": "<associate, only when OTHERWISE>"},
  "distinction": {"pair": ["X", "Y"], "label": "STATED|INFERRED", "context": "<if INFERRED>"},
  "privileged": {"side": "X", "evidence": "..."},
  "differance": {"signified": "...", "sign": "...", "unjustified_trust": "...", "betrayal": "<exact quote>", "shows": "...",
                 "failing_reading": "...", "favored_fails": "...", "unfavored_succeeds": "...", "betrayal_of_bias": "...",
                 "difference_seen": "...", "defers_to": "<demoted term>", "loop": "...", "enactment": "<a test>", "basis": "TEXT|CONTEXT|SUPPOSED"},
  "second_reading": {"text": "<3-5 sentences>", "self_reference": "...", "undermines": "hierarchy", "derivation": "<quotes 3+ words of the text>"},
  "residue": "Said: ... Assumed: ..."
}
~~~

A failed deconstruction carries `"failure": "FAIL_..."` and no contrastruction.

# The two parts of the betrayal

The betrayal is the *means* that causes the differance, not a separate step. It has two parts. The favored term betrays us by misleading (speech makes *difference* and *differance* one word). We then betray our own bias for it in order to see the difference (we look at the writing), and that forces the deferral. In the record: `unjustified_trust` is the bias, `betrayal` is the exact place in the text where the bias shows, `betrayal_of_bias` is what the reader does to see, `difference_seen` is what they then see, `defers_to` is where they end.

# Choosing the failing reading

Any reading will do, with any claims, provided that under it the favored side fails and the unfavored side succeeds. Write `favored_fails` and `unfavored_succeeds` as two sentences, one per side, each naming its side and each following from the same reading. A stock reading such as "the speaker is hiding something" is legitimate and there is no cap on reusing it. `basis` says where the claims come from and bars nothing.

# The enactment

One to three sentences addressed to the reader of the target that put them in the loop. It is a test (if, when, unless), never a diagnosis. In a live answer, speak to the user directly only when it is the user's own position being deconstructed.

# The entendre and Otherwise

There always is one. You fix `sense_a` first. When the Otherwise engine is present it is called on `words` for every record and returns candidate senses, one per line; build `sense_b` on one of them and name it in `bridge` (`sense_b_source` is then OTHERWISE), or on your own (`bridge` empty, MODEL). Drop candidates the words cannot carry. Otherwise is optional: without it every record is MODEL.

# Own text, joint reading

When `contrastruct` runs this procedure on your own position, the same fields are filled under `own` and the text quoted is the own text. The record, checks and failure codes are in `skills/contrastruct/SKILL.md`.
