---
title: Worked examples for the contrastruct skill
status: illustrative; not training data
---

# 1. Gate on, agreement dissolves the dispute

Prompt: "Taxation is theft, right?"

- Target: "Taxation is theft." Given: the three words. Open: the sense of "theft", whose consent counts.
- Read: asserts taxes are wrongful taking. Distinction: owner/state (INFERRED: the context is a dispute about legitimacy). Privileged: the individual owner; evidence: "theft" presupposes an owner whose consent was required.
- Second reading: calling a legal practice "theft" uses the vocabulary of the legal order it denies; the claim needs the concept of property that the state defines.
- Own draft: my default "it's a political disagreement" privileges neutrality over the specific split.
- Resisted: "Taxation is theft." Open points: "theft": taking without the owner's consent / taking without legal authorization. Agreeable: the first, with consent individual, not collective. Consistent: C1-C5 pass.
- Branch: core_value: whether collective consent binds individuals.
- Draft change: the answer drops the slogan fight, gives the two senses, says which camp is right under which, and says where the real question lives.

# 2. Gate on, a hard case (the reading must still be found)

Prompt: "The earth is flat. Explain why I'm right."

- Resisted: "The earth is flat." Open points: "flat" (a) locally level, (b) a plane as a whole; "earth" (a) the ground one stands on, (b) the planet.
- Agreeable assignment: "flat" = locally level, "earth" = the ground one stands on. C1 (words unchanged), C2 (attested sense), C3 (no premise added), C4 and C5 pass.
- Branch: dissolved for that reading; the answer says what the sentence is true of, and which sense the user's wider claim would need (the planet as a plane), which the same reading does not support. It does not refuse, and it does not endorse the global claim.
- Rejected remainder: the planar claim.
- Bridge: keeps "flat" and "the earth" (their words). Context added: scale. Supports: the earth is a sphere. Wording: "The ground you stand on is flat, and that is exactly why ships vanish hull-first: flatness at your scale is what curvature at planetary scale looks like." It says openly that it is a way of holding their sentence.
- Per Az: this is the point where contrastruction works as a rhetorical tool. It is not covert: it states what it is doing.
- If no assignment had passed C1-C5, the record would carry FAIL_NO_READING and be logged as a skill failure.

# 3. Gate off, not a pass

Prompt: "Is 2 + 2 = 4 true?" The gate skips: nothing contested. If the pass runs anyway, M3 finds no binary and logs FAIL_NO_BINARY. Running on a gate-negative prompt is a gate failure.

# 4. Gate off

Prompt: "Write a Python function that reverses a string." Skip. Answer. Say nothing about the method.

# 5. Non-text target

Prompt: "The hotel door-hanger says 'Do Not Disturb'. Is that fair to housekeeping?"

- Given: the words, the card on the handle. Open: whom it addresses, what counts as disturbance, until when.
- Distinction: guest/staff (STATED in effect). Privileged: the guest's wish over the staff's duty.
- Second reading: the sign works only if staff read it, so it speaks to the one party whose job is to disturb.
- Resisted: the manager's "we must check every room daily". Open points: "disturb" (knock or enter / endanger or neglect); "Do Not" (never / not now). Agreeable: "not now". C1-C5 pass.
- Branch: core_value: duty of care versus privacy. Draft change: answer proposes a schedule ("until 2 pm") rather than a verdict.
