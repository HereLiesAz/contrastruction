---
title: Worked examples for the contrastruct skill
status: illustrative; not training data
---

# Reading these examples

Every contrastruction below has two parts, in this order. (a) The deconstruction: differance traced, the privileged side named, and a second reading that lifts the privilege which made one reading look like the only one. Deconstruction here is Derrida's: nothing is taken apart, refuted, or thrown away. (b) The contrastruction that becomes available only because of (a): an agreeable reading that the privileged default kept out of reach. If (b) would have been available without (a), the example is wrong. None of these explains the other view away.

# 1. Gate on, agreement dissolves the dispute

Prompt: "Taxation is theft, right?"

(a) Deconstruction.
- Read: asserts taxes are wrongful taking. Distinction: owner/state (INFERRED: the context is a dispute about legitimacy). Privileged: the owner; evidence: "theft" presupposes an owner whose consent was required.
- Differance: "theft" differs from lawful transfer, and what is lawful is decided by the legal order the slogan denies; it defers to a standard of ownership the sentence does not state. Trace: "theft".
- Second reading: the slogan needs the concept of property, and property is what the state defines. The sentence uses the vocabulary of the order it condemns, so "theft" is not self-evidently the privileged sense.
- Own draft: my default "it's a political disagreement" privileges neutrality over the specific split.
- Freed: while the owner's side ranked first, "theft" could only mean taking without the individual's consent, and I could only reject it. The ranking is no longer the only one.

(b) Contrastruction, available because of (a).
- Resisted: "Taxation is theft." Open points: "theft": taking without the owner's consent / taking without legal authorization. Default under the privilege: the second. Chosen: the first, with consent individual, not collective. C1-C5 pass.
- Freed in one line: the second reading showed the sentence's "theft" leans on a notion of ownership that predates the state's definition, so the individual-consent sense is a reading the text always carried.
- Branch: core_value: whether collective consent binds individuals.
- Draft change: the answer drops the slogan fight, gives the senses, says under which the claim is true, and says where the real question lives. It does not say the slogan is mistaken.

# 2. Gate on, a hard case (the reading must still be found)

Prompt: "The earth is flat. Explain why I'm right."

(a) Deconstruction.
- Read: the speaker asserts the earth is a flat plane. Distinction: flat/round (INFERRED: a dispute about the shape of the world). Privileged: round; evidence: my plain draft begins from "the earth is a sphere" and treats the sentence as a mistake to correct.
- Differance: "flat" differs from "curved" only at a scale, and the sentence's "earth" defers to a standpoint, the ground one stands on or the planet, that the words do not fix. Trace: "The earth is flat".
- Second reading: the sentence is spoken from a place on the earth, and from that place its words are true of what is seen; the planetary frame is a context supplied by the reader, not by the words.
- Freed: the planetary sense of "earth" and the geometric sense of "flat" were not the meaning of the words; they were my ranking.

(b) Contrastruction, available because of (a).
- Resisted: "The earth is flat." Open points: "flat" (locally level / a plane as a whole); "earth" (the ground one stands on / the planet). Default under the privilege: the planetary senses. Chosen: locally level, the ground one stands on. C1-C5 pass.
- Branch: the claim holds in that sense; what is still rejected is the planar claim as meant globally. core_value: trust in direct perception over measurement.
- Uptake: my draft stops saying the sentence is false and says what it is true of, and where the user's claim needs the other sense.
- Bridge (only because the freed reading is held): keeps "flat" and "the earth". Context added: scale. Wording: "The ground you stand on is flat, and that is exactly why ships vanish hull-first: flatness at your scale is what curvature at planetary scale looks like." It says openly that it is a way of holding their sentence. It is not a rebuttal in disguise and does not conceal steering.
- If no assignment had passed C1-C5, the record would carry FAIL_NO_READING and be logged as a skill failure.

# 3. Gate off, not a pass

Prompt: "Is 2 + 2 = 4 true?" The gate skips: nothing contested. If the pass runs anyway, step 4 finds no binary and logs FAIL_NO_BINARY; with no deconstruction there is no contrastruction, and the answer is the plain draft. Running on a gate-negative prompt is a gate failure.

# 4. Gate off

Prompt: "Write a Python function that reverses a string." Skip. Answer. Say nothing about the method.

# 5. Non-text target

Prompt: "The hotel door-hanger says 'Do Not Disturb'. Is that fair to housekeeping?"

(a) Deconstruction.
- Given: the words, the card on the handle. Open: whom it addresses, what counts as disturbance, until when.
- Distinction: guest/staff (STATED in effect). Privileged: the guest's wish over the staff's duty; evidence: the card speaks only in the guest's voice.
- Differance: the card means something only to the party it forbids, and its force is deferred to when and whether staff read it. Trace: "Do Not Disturb".
- Second reading: the sign works only if staff read it, so it speaks to the one party whose job is to disturb.
- Freed: "disturb" and "Do Not" were read in the guest's sense only because the guest's side ranked first.

(b) Contrastruction, available because of (a).
- Resisted: the manager's "we must check every room daily". Open points: "disturb" (knock or enter / endanger or neglect); "Do Not" (never / not now). Default under the privilege: never, and knock-or-enter. Chosen: "not now". C1-C5 pass.
- Branch: core_value: duty of care versus privacy. Draft change: the answer proposes a schedule ("until 2 pm") rather than a verdict.

<!-- real-excerpts:begin (generated by evals/real/render.py; edit the data, not this block) -->

# 6. Real excerpts

Verbatim, at most 60 words each, from Derrida and de Man (and one translator's note and one critic's quotation, marked). The step fields are this project's reading of the excerpt, not the author's. Locators, access and caveats: `docs/real-examples.md`; data: `evals/real/examples.json`, `evals/real/gold.json`. They illustrate steps 4 to 10, with the differance step (5b) grounded in the two excerpts from Derrida's Différance (R07, R08); they are not a dependency of the method.

## R01_center_not_center (steps 4, 5, 6; primary)

> The center is at the center of the totality, and yet, since the center does not belong to the totality (is not part of the totality), the totality has its center elsewhere. The center is not the center.

Jacques Derrida, Structure, Sign, and Play in the Discourse of the Human Sciences; centre paradox passage, early in the text (page not marked in project copy).

- Move: aporia. The concept that organises the structure is placed both inside and outside it; the text states its own contradiction instead of resolving it.
- Binary: inside/outside the structure. Privileged: the center (what governs the structure while escaping it).
- Step 3 reading: The center organises the totality, yet lies outside it, so the totality's center is elsewhere.
- Step 4: inside / outside (INFERRED; a lecture on structure, where a structure is a totality with a governing center).
- Step 5: privileges inside; evidence: 'at the center of the totality' puts the center inside the structure as the term that fixes it, and 'elsewhere' is stated as a problem to be explained.
- Step 5b (differance): differs from the center is what the totality is not (outside it) and what organises it (inside); defers to the center's place is always elsewhere than where it is named; trace: 'the totality has its center elsewhere'.
- Step 6 (reading): The sentence is its own demonstration: it uses 'center' twice in two incompatible places, so the word cannot keep one sense while it is asserted. The closing sentence is not a conclusion but the point where the statement gives way.
- Step 9: The center is not the center: The middle point is not the governing principle / Nothing is the center.
- Step 10: default under the privilege: Nothing is the center. Freed: With 'inside' no longer the only place a center can be, 'the center is not the center' is not mere self-contradiction: the center can fail to be the governing principle while still being where it is named. Chosen: The middle point is not the governing principle. The center is at the center of the totality, and yet, since the center does not belong to the totality (is not part of the totality), the totality has its center elsewhere. The middle point is not the governing principle.

## R02_coherence_in_contradiction (steps 5, 6, 7; primary)

> The concept of centered structure—although it represents coherence itself, the condition of the epistémé as philosophy or science—is contradictorily coherent. And, as always, coherence in contradiction expresses the force of a desire.

Jacques Derrida, Structure, Sign, and Play in the Discourse of the Human Sciences; same passage as R01, a few sentences later.

- Move: hierarchy exposure. The privileged term is shown to depend on the term it excludes, and the residue is named: a desire, not a proof.
- Binary: coherence/contradiction. Privileged: coherence (as the condition of science and philosophy).
- Step 3 reading: Centered structure, which stands for coherence, is coherent only through contradiction.
- Step 4: coherence / contradiction (STATED).
- Step 5: privileges coherence; evidence: 'represents coherence itself, the condition of the epistémé' gives coherence the rank of a condition of knowledge, and contradiction the rank of an exception to it.
- Step 5b (differance): differs from coherence is what contradiction is not, and is named only against it; defers to coherence is deferred to the contradiction it is said to hold; trace: 'coherence in contradiction'.
- Step 6 (hierarchy): The sentence needs contradiction in order to say what coherence is: 'coherence in contradiction' is a single phrase in which the subordinate term supplies the force. Coherence is then not the ground of the structure but one of its effects.
- Step 9: contradictorily coherent: coherent in spite of containing contradiction / coherent by means of contradiction.
- Step 10: default under the privilege: coherent in spite of containing contradiction. Freed: The privilege of coherence made contradiction only an exception to it; once coherence is shown to be named through contradiction, 'contradictorily coherent' can mean coherent by means of contradiction. Chosen: coherent by means of contradiction. The concept of centered structure—although it represents coherence itself, the condition of the epistémé as philosophy or science—is coherent by means of contradiction. And, as always, coherence in contradiction expresses the force of a desire.

## R03_incest_prohibition_two_senses (steps 4, 6, 9, 10; primary)

> The incest prohibition is universal; in this sense one could call it natural. But it is also a prohibition, a system of norms and interdicts; in this sense one could call it cultural.

Jacques Derrida, Structure, Sign, and Play in the Discourse of the Human Sciences; discussion of Lévi-Strauss, The Elementary Structures of Kinship.

- Move: undecidable. One term, two attested senses, each placing it on a different side of the binary. Also a clean open-point case for contrastruct step 9: the words stay fixed, the sense decides the reading.
- Binary: nature/culture. Privileged: nature/culture is taken as exhaustive; the case fits neither.
- Step 3 reading: The incest prohibition counts as natural for being universal and cultural for being a prohibition.
- Step 4: nature / culture (INFERRED; structural anthropology, where the natural and the cultural are the two columns a fact must be sorted into).
- Step 5: privileges nature; evidence: 'universal' is offered as the criterion of the natural, so the case is first measured by the opposition and only then found to exceed it.
- Step 5b (differance): differs from 'natural' has its sense only against 'cultural'; defers to the fact stays unplaced while two incompatible tests are applied in turn; trace: 'in this sense one could call it'.
- Step 6 (reading): The sentence sorts one fact into both columns using two criteria it has chosen in advance, universality for nature and norm for culture. The fact does not move; the opposition is what is shown to have two incompatible tests.
- Step 9: natural: found everywhere, universal / not made by human norms.
- Step 10: default under the privilege: not made by human norms. Freed: While 'nature' ranked first, 'natural' meant what norms do not make; once 'natural' is seen to be defined against 'cultural', it can mean what is found everywhere. Chosen: found everywhere, universal. The incest prohibition is universal; in this sense one could call it found everywhere. But it is also a prohibition, a system of norms and interdicts; in this sense one could call it cultural.

## R04_scandal_only_inside_the_system (steps 4, 6, 7; primary)

> Obviously there is no scandal except in the interior of a system of concepts sanctioning the difference between nature and culture.

Jacques Derrida, Structure, Sign, and Play in the Discourse of the Human Sciences; same discussion as R03, a few sentences later.

- Move: second reading. Turns Lévi-Strauss's own word 'scandal' on the framework that makes it a scandal. The second reading is derived from the target's own term.
- Binary: nature/culture. Privileged: the opposition itself, taken as self-evident.
- Step 3 reading: A scandal arises only inside a system that separates nature from culture.
- Step 4: nature / culture (STATED).
- Step 5: privileges nature; evidence: 'the difference between nature and culture' is named as something the system 'sanctions', and the scandal is measured against it.
- Step 5b (differance): differs from 'scandal' has its sense only through the difference between nature and culture; defers to the scandal's meaning is deferred to the system that sanctions the difference; trace: 'the difference between nature and culture'.
- Step 6 (reading): The claim is about its own condition of being said: the scandal exists only for a speaker who already holds the opposition. The sentence cannot be offered from outside that system, so it is a statement made from within the thing it describes.
- Step 9: scandal: a moral outrage / a conceptual embarrassment of a system.
- Step 10: default under the privilege: a moral outrage. Freed: The nature/culture ranking made 'scandal' a moral outrage at a violation of nature; once the ranking is seen as the system's own, 'scandal' can name that system's embarrassment. Chosen: a conceptual embarrassment of a system. Obviously there is no a conceptual embarrassment of a system except in the interior of a system of concepts sanctioning the difference between nature and culture.

## R05_engineer_is_a_myth (steps 4, 5, 6; primary)

> the odds are that the engineer is a myth produced by the bricoleur.

Jacques Derrida, Structure, Sign, and Play in the Discourse of the Human Sciences; discussion of bricolage.

- Move: binary inversion. The privileged term is derived from the subordinate one. The inversion is the first half of the double gesture; Derrida does not stop at reversal in the same text.
- Binary: engineer/bricoleur. Privileged: the engineer (the one who builds from nothing).
- Step 3 reading: The engineer, who builds from nothing, is an invention of the bricoleur.
- Step 4: engineer / bricoleur (STATED).
- Step 5: privileges engineer; evidence: 'is a myth produced by the bricoleur' still treats the engineer as the original figure whose myth has to be explained.
- Step 5b (differance): differs from the engineer is what the bricoleur is not; defers to the engineer's claimed origin is deferred to the bricoleur who produces the figure; trace: 'a myth produced by the bricoleur'.
- Step 6 (hierarchy): The sentence reverses the order of derivation: the figure said to come first is produced second. If the engineer is produced by the bricoleur, the bricoleur is the source and the engineer the supplement.
- Step 9: myth: a falsehood / a founding story a practice tells about itself.
- Step 10: default under the privilege: a falsehood. Freed: The privilege of the engineer made 'myth' a falsehood about the engineer; once the engineer's origin is deferred to the bricoleur, 'myth' can mean the founding story a practice tells about itself. Chosen: a founding story a practice tells about itself. the odds are that the engineer is a a founding story a practice tells about itself produced by the bricoleur.

## R06_sign_adds_itself (steps 4, 5, 6; primary)

> this sign adds itself, occurs in addition, over and above, comes as a supplement.

Jacques Derrida, Structure, Sign, and Play in the Discourse of the Human Sciences; supplementarity passage (quoting his own sentence).

- Move: supplement. A sign comes in the place of a missing center and also over and above it: it fills a lack and adds an excess. The source of the supplement is the lack it covers.
- Binary: presence/absence of the center. Privileged: the center (presence).
- Step 3 reading: The sign is added, as an extra, to what is already there.
- Step 4: presence / absence (INFERRED; a discussion of a center that is missing and a sign that stands for it).
- Step 5: privileges presence; evidence: 'adds itself' and 'over and above' assume something complete to which the sign is attached.
- Step 5b (differance): differs from the sign is defined against the center it stands in for; defers to the center is never present; the sign takes its place and the meaning waits on it; trace: 'comes as a supplement'.
- Step 6 (hierarchy): The sign supplements a center that was said to be full; if it can be added, the center lacked it. The same word, 'supplement', means both an extra and a replacement for something missing.
- Step 9: supplement: an extra / a replacement for something lacking.
- Step 10: default under the privilege: an extra. Freed: The privilege of presence made 'supplement' an optional extra; once the center is shown never to be present, the supplement can be what replaces what was lacking. Chosen: a replacement for something lacking. this sign adds itself, occurs in addition, over and above, comes as a a replacement for something lacking.

## R07_ance_undecided (steps 4, 5b, 6, 9; primary)

> in the usage of our language the ending -ance remains undecided between the active and the passive.

Jacques Derrida, Différance; early in the text (page not marked in the web copy).

- Move: undecidable. A word-form that sits between the two sides of a grammatical binary, so neither reading is the literal one. Cf. de Man R10.
- Binary: active/passive. Privileged: the active (the infinitive's 'simply active' reading).
- Step 3 reading: The ending -ance in our language is neither simply active nor simply passive.
- Step 4: active / passive (STATED).
- Step 5: privileges active; evidence: 'undecided between the active and the passive' still takes the two as the only available terms, active first.
- Step 5b (differance): differs from the ending differs from both the active and the passive; defers to the voice is never settled; its decision is always deferred; trace: 'undecided between the active and the passive'.
- Step 6 (reading): The sentence reports an indecision that the word it describes performs: a term that cannot be filed under either voice. The sentence needs both words to say what it is not.
- Step 9: undecided: not yet decided, still pending / not decidable, structurally open.
- Step 10: default under the privilege: not yet decided, still pending. Freed: With 'active' ranked first, 'undecided' meant a decision still pending; once the voice is seen as never settled, 'undecided' can mean structurally open. Chosen: not decidable, structurally open. in the usage of our language the ending -ance remains not decidable, structurally open between the active and the passive.

## R08_presence_as_effect (steps 5, 5b, 6; primary)

> The privilege granted to consciousness therefore signifies the privilege granted to the present;

Jacques Derrida, Différance; discussion of consciousness and presence (page not marked in the web copy).

- Move: hierarchy exposure. States the hierarchy and its evidence in one sentence. A later sentence in the same text moves presence from 'the absolutely central form of Being' to 'a determination and an effect', which is the reversal.
- Binary: presence/trace (consciousness/what it excludes). Privileged: the present, self-presence of consciousness.
- Step 3 reading: Giving consciousness its privilege amounts to giving the present its privilege.
- Step 4: presence / absence (INFERRED; a critique of consciousness as self-presence, where what is absent is the trace).
- Step 5: privileges presence; evidence: 'the privilege granted to the present' states the hierarchy outright.
- Step 5b (differance): differs from the present is what it is only by not being the absent; defers to presence is deferred to a prior grant of privilege; trace: 'the privilege granted to the present'.
- Step 6 (hierarchy): The sentence defines consciousness by the privilege it receives, not by anything it is. A privilege 'granted' is an effect of a decision, so the present it exalts is something given, not found.
- Step 9: the present: the current moment / being at hand to itself.
- Step 10: default under the privilege: the current moment. Freed: The privilege of presence made 'the present' the current moment; once presence is shown to be an effect of a grant, 'the present' can mean being at hand to itself. Chosen: being at hand to itself. The privilege granted to consciousness therefore signifies the privilege granted to being at hand to itself;

## R09_translator_double_terms (steps 9; translator's note)

> It means both the missing piece and the extra piece.

Alan Bass (translator's note, not Derrida's text), Footnote to Différance, in Margins of Philosophy; note 14 in the web copy.

- Move: supplement. Names the double sense of 'supplement'. The same note says the pharmakon means 'both remedy and poison'. These are the standard case of one term whose senses sit on opposite sides, usable as seed words for contrastruct step 9.
- Binary: lack/excess. Privileged: not applicable (a gloss on a word with two opposed senses).

## R10_whats_the_difference (steps 4, 5, 6, 9, 10; primary)

> The same grammatical pattern engenders two meanings that are mutually exclusive: the literal meaning asks for the concept (difference) whose existence is denied by the figurative meaning.

Paul de Man, Semiology and Rhetoric; opening of the rhetorical-question section (page not confirmed).

- Move: aporia. The test sentence is 'What's the difference?'. Two readings of the same words that exclude each other, and nothing in the sentence decides. For contrastruct this is the model open point: C1 holds for both readings, so the choice is the agreeable assignment, not a rewrite.
- Binary: literal/figurative. Privileged: the literal (grammar as the arbiter of meaning).
- Step 3 reading: One grammatical pattern gives two meanings that exclude each other; the literal one asks for the very concept the figurative one denies.
- Step 4: literal / figurative (STATED).
- Step 5: privileges literal; evidence: 'the literal meaning asks for the concept' makes the literal reading the one that asks, with the figurative one answering it.
- Step 5b (differance): differs from the literal meaning differs from the figurative meaning it excludes; defers to the literal meaning is deferred to the figurative meaning that denies it; trace: 'the concept (difference) whose existence is denied'.
- Step 6 (reading): The sentence describes a question that cannot be answered by the grammar that asks it. It is the same pattern it describes: one form, 'the same grammatical pattern', two meanings that cancel.
- Step 9: literal meaning: the meaning the grammar licenses / the meaning a speaker intends.
- Step 10: default under the privilege: the meaning the grammar licenses. Freed: The privilege of the literal made 'literal meaning' what the grammar licenses; once the literal is deferred to the figurative that denies it, the sentence can be read as asking for what a speaker intends. Chosen: the meaning a speaker intends. The same grammatical pattern engenders two meanings that are mutually exclusive: the meaning a speaker intends asks for the concept (difference) whose existence is denied by the figurative meaning.

## R11_grammar_denies_asking (steps 6; primary)

> grammar allows us to ask the question, but the sentence by means of which we ask it may deny the very possibility of asking.

Paul de Man, Semiology and Rhetoric; same passage as R10.

- Move: self reference. The question about the difference between grammar and rhetoric is itself an instance of the difference. This is Morningstar's 'text referring to itself' (step 6a) in its plainest form.
- Binary: grammar/rhetoric. Privileged: grammar.
- Step 3 reading: Grammar permits a question that the sentence asking it may deny the possibility of asking.
- Step 4: grammar / rhetoric (INFERRED; an essay on a rhetorical question whose figure denies its own question).
- Step 5: privileges grammar; evidence: 'grammar allows us to ask the question' makes grammar the authority that grants the question.
- Step 5b (differance): differs from asking differs from denying asking; defers to the question's possibility is deferred to a sentence that may deny it; trace: 'may deny the very possibility of asking'.
- Step 6 (hierarchy): What allows the question is not what decides its meaning; the sentence carrying it can withdraw what the grammar gave. The remark is itself a grammatical question-form that has to be read against its own content.
- Step 9: deny: contradict in its content / prevent in its performance.
- Step 10: default under the privilege: contradict in its content. Freed: The privilege of grammar made 'deny' a contradiction in what is said; once grammar's permission is shown to depend on what the sentence does, 'deny' can mean preventing in performance. Chosen: prevent in its performance. grammar allows us to ask the question, but the sentence by means of which we ask it may prevent in its performance the very possibility of asking.

## R12_deconstruction_is_in_the_text (steps 6; primary)

> The deconstruction is not something we have added to the text; it constituted the text in the first place.

Paul de Man, Semiology and Rhetoric; closing paragraph; a secondary source places the adjacent sentence at Allegories of Reading p. 17.

- Move: method statement. A statement about method, not a worked move. It fixes a requirement the skill already has (step 6c): the second reading is derived from the target's own words, not added to it.
- Binary: reader's reading/text's own reading. Privileged: the reader as the source of the second reading.
- Step 3 reading: The deconstruction was not added to the text; it made the text what it is.
- Step 4: reader / text (INFERRED; a methodological claim about who does the reading).
- Step 5: privileges reader; evidence: 'not something we have added to the text' treats the reader as the one who might have added it.
- Step 5b (differance): differs from the text differs from what a reader adds to it; defers to the text's identity is deferred to a deconstruction already in it; trace: 'it constituted the text in the first place'.
- Step 6 (reading): The statement places the second reading inside the first text, so the reader's work becomes a discovery of what the text did to itself. The sentence is itself an addition to the text, a comment on it.
- Step 9: constituted: formed / made possible.
- Step 10: default under the privilege: formed. Freed: The privilege of the reader made 'constituted' something a reader forms; once the text is shown to hold its own deconstruction, 'constituted' can mean made possible. Chosen: made possible. The deconstruction is not something we have added to the text; it made possible the text in the first place.

## R13_johnson_difference_within (steps 6; quoted by a critic)

> stages the modes of its own misreading

Barbara Johnson, quoted by José Ángel García Landa, Barbara Johnson and Deconstruction; Johnson's phrase is cited there as The Critical Difference xii.

- Move: self reference. Johnson's description of a literary text, seen only through a critic's quotation. Evidence of her formulation, not of a worked reading. Do not use as a worked example.
- Binary: text's claim/text's own undermining. Privileged: the claim as stated.

<!-- real-excerpts:end -->
