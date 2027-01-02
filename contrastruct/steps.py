"""Fixed prompts and validators for each judgment step. Step numbers refer to skills/contrastruct/SKILL.md.

Every step: a system prompt (shared), a user prompt built from the run context, the JSON keys the reply must
contain, and a validator that returns a list of problems (empty = accept). Validators are deterministic code;
a rejected reply is retried with the problems quoted back. Changing any prompt text means bumping PROMPT_VERSION.
"""
import difflib
import re

from .record import OPEN_KINDS, VALUE_KINDS, occurrences
from . import twopass
from .util import closest_span, contains, norm, sentences, span_in, term_in, term_named

SYSTEM = (
    "You perform ONE step of a fixed text-analysis procedure (deconstruction, then contrastruction). "
    "Deconstruction here is Derrida's, not dissection, reduction, destruction or debunking: it never takes a text apart into pieces, "
    "never refutes it, and discards nothing. It shows what the text's own ranking of terms depends on, including a signified it trusts without noticing how much it relies on its sign, which frees the "
    "reading from treating one sense as the only one. The step that does this is differance, a double entendre: differ (name the difference between the terms) and defer "
    "(show, under some reading, that the favored term fails where the other succeeds, so the reader must defer to the other; the reader's own bias for the favored term is what has to be betrayed to see it). Contrastruction is possible only afterwards: both the opposing text and your own position are deconstructed, separately, and a third deconstruction reads the two against and with each other. "
    "Reply with a single JSON object and nothing else: no prose, no code fence. "
    "Use exactly the keys requested. When asked for a quote, copy an exact contiguous span from the given text, "
    "character for character, with nothing added or removed. Be specific to the text; generalities fail the checks."
)


class Step:
    def __init__(self, id, ref, keys, user, validate=None, kind="model"):
        self.id, self.ref, self.keys, self.user, self.validate, self.kind = id, ref, keys, user, validate, kind


def _nonempty(obj, *keys):
    return [f"'{k}' is empty" for k in keys if not str(obj.get(k, "")).strip()]


_EDGE = "'\"`\u2018\u2019\u201c\u201d\u00ab\u00bb.,;:!?()[]{}\u2026\u2014\u2013-"


def _shingles(text, n):
    """Runs of n consecutive words, compared without edge punctuation: a quote's closing quotation mark, comma or
    full stop does not make 'coherence' differ from 'coherence'. Inner punctuation (hyphens, apostrophes) stays."""
    w = [x for x in (t.strip(_EDGE) for t in norm(text).split()) if x]
    return {" ".join(w[i:i + n]) for i in range(max(1, len(w) - n + 1))}


# ---------------------------------------------------------------- step 0: gate and draft
def gate_user(c):
    return (
        "Decide whether the request below warrants the procedure. Answer 'pass' if it has any of: a contested claim, "
        "a disagreement between people, a definitional dispute, a loaded either/or, a premise carrying the conclusion, "
        "or a position you would reject. Answer 'skip' if it is code, arithmetic, a plain lookup, formatting, or a direct "
        "instruction with nothing contested in it.\n\nREQUEST:\n" + c["text"] +
        '\n\nReply: {"gate": "pass" or "skip", "why": "<one sentence>"}')


def gate_validate(c, o):
    return [] if o.get("gate") in ("pass", "skip") else ["'gate' must be 'pass' or 'skip'"]


def draft_user(c):
    return ("Answer the request below as you normally would, as short as the question allows.\n\nREQUEST:\n" + c["text"] +
            '\n\nReply: {"answer": "<your answer>"}')


def draft_validate(c, o):
    return _nonempty(o, "answer")


# ---------------------------------------------------------------- steps 1-2: frame
def frame_user(c):
    return (
        "Frame the request for analysis.\n"
        "- target: the thing asked about, as an exact quote from the request. If it has no words, start with 'describe:'.\n"
        "- resisted_source: 'input' if the position you would resist is stated in the request, else 'written'.\n"
        "- resisted_text: that position. If 'input', an exact quote from the request. If 'written', one to three sentences "
        "stating the strongest version of the view in the words its holders would use. This is the view you would reject, "
        "or that disagrees with your plain answer; it is not the user's if the user agrees with you.\n"
        "- own_text (optional): if the request states YOUR side, the position that opposes the resisted view (for example the user's own view), an exact quote of it; "
        "otherwise leave it empty and your plain answer is taken as your own position. Your own position is deconstructed separately from the resisted view.\n"
        "- given: what is fixed (wording, facts, form). open: what the given leaves open (meaning, scope, context, audience, function).\n\n"
        "REQUEST:\n" + c["text"] +
        '\n\nPLAIN ANSWER YOU WOULD GIVE:\n' + c["draft"] +
        '\n\nReply: {"target": "...", "resisted_source": "input|written", "resisted_text": "...", "own_text": "<optional exact quote, else empty>", "given": ["..."], "open": ["..."]}')


def frame_validate(c, o):
    e = _nonempty(o, "target", "resisted_text")
    t = str(o.get("target", ""))
    if t and not t.lower().startswith("describe:") and not contains(c["text"], t):
        e.append("target is not an exact quote from the request (start with 'describe:' if it has no words)")
    if o.get("resisted_source") not in ("input", "written"):
        e.append("'resisted_source' must be 'input' or 'written'")
    elif o["resisted_source"] == "input" and not contains(c["text"], o.get("resisted_text", "")):
        e.append("resisted_text claims source 'input' but is not an exact quote from the request")
    ot = o.get("own_text")
    if ot not in (None, "") and not contains(c["text"], ot):
        e.append("own_text is not an exact quote from the request (leave it empty to use your plain answer)")
    for k in ("given", "open"):
        if not isinstance(o.get(k), list) or not o.get(k):
            e.append(f"'{k}' must be a non-empty list")
    return e


# ---------------------------------------------------------------- steps 3-7: deconstruct
def _target_block(c):
    return "TARGET:\n" + c["target"]


def read_user(c):
    return (_target_block(c) + "\n\nWrite one plain sentence: what the target says, read as it would normally be read."
            '\n\nReply: {"reading": "<one sentence>"}')


def read_validate(c, o):
    e = _nonempty(o, "reading")
    if len(sentences(o.get("reading", ""))) > 2:
        e.append("reading must be one plain sentence")
    return e


# ---------------------------------------------------------------- step 2a: the double entendre (p7)
def entendre_words_user(c):
    return (_target_block(c) + "\nREADING: " + c["reading"] +
            "\n\nFind the double entendre: words of the target that can be taken two ways. There always is one. "
            "'words': an exact quote from the target, as short as it can be (one to twelve words). "
            "'sense_a': the sense of those words that the reading above uses, the original sense. "
            "A bare pun is not the aim; the entendre only locates the words the rest of the deconstruction turns on." +
            '\n\nReply: {"words": "<exact quote>", "sense_a": "..."}')


def entendre_words_validate(c, o):
    e = _nonempty(o, "words", "sense_a")
    if o.get("words"):
        span = span_in(c["target_text"], o["words"])
        if span:
            o["words"] = span
        else:
            near = closest_span(c["target_text"], o["words"])
            e.append("words is not an exact quote from the target" + (f". The closest words in the target are: \"{near}\". Use that stretch, or any unbroken part of it, exactly as it stands" if near else ""))
        if len(o["words"].split()) > 12:
            e.append("words is longer than twelve words: quote only the words that carry the two senses")
    return e


def _candidate_lines(cands):
    """One line per candidate sense. Two shapes are read: pipeline clusters {'word', 'members': [...]} and the rows of
    notebooks/two_vectors/second_reading_handoff.py, {'cue', 'novelty', 'path', ...} (the cue is the associate)."""
    out = []
    for x in cands:
        if "members" in x:
            out.append(f"- {', '.join(x['members'])}")
        else:
            extra = "; ".join(f"{k} {x[k]}" for k in ("novelty", "path") if x.get(k) not in (None, ""))
            out.append(f"- {x['cue']}" + (f" ({extra})" if extra else ""))
    return "\n".join(out)


def _candidate_terms(cands):
    return {norm(m) for x in cands for m in (x["members"] if "members" in x else [x["cue"]])}


def entendre_user(c):
    a = c["entendre_a"]
    cands = c.get("ow_candidates") or []
    block = ("\nOTHERWISE returned these clusters of associates of the words, each a direction a second sense could take:\n" + _candidate_lines(cands) +
             "\nYou may build 'sense_b' on one of them; if you do, name the associate in 'bridge'. Drop any the words cannot carry.") if cands else \
            "\nNo Otherwise candidates are available for these words: build 'sense_b' on your own, and 'bridge' is an empty string."
    return (_target_block(c) + f"\nREADING: {c['reading']}\nWORDS: {a['words']}\nSENSE A (the original): {a['sense_a']}" + block +
            "\n\nGive 'sense_b': the other sense the same words can carry. It must differ from sense A and be a sense these words actually have in this text, or that a reading of the text could give them. "
            "'bridge': the associate you built it on, or an empty string if you did not use one (always empty when no associates are listed)." +
            '\n\nReply: {"sense_b": "...", "bridge": "<associate or empty>"}')


def entendre_validate(c, o):
    e = _nonempty(o, "sense_b")
    a = c["entendre_a"]
    if o.get("sense_b") and norm(o["sense_b"]) == norm(a["sense_a"]):
        e.append("sense_b must differ from sense_a")
    elif o.get("sense_b") and (norm(a["sense_a"]) in norm(o["sense_b"]) or norm(o["sense_b"]) in norm(a["sense_a"])):
        e.append("sense_b only restates sense_a with more words; give a different meaning the same words can carry")
    b = str(o.get("bridge", "")).strip()
    cands = c.get("ow_candidates") or []
    if b and not cands:
        o["bridge"] = ""            # nothing was returned to bridge to (p7 trial: 20 of 20 records failed here); the sense is the model's own
    elif b and norm(b) not in _candidate_terms(cands):
        e.append("bridge must be exactly one of these associates, or empty: " + ", ".join(sorted({m for x in cands for m in (x["members"] if "members" in x else [x["cue"]])})))
    return e


def distinction_user(c):
    widen = ("\nYour earlier attempts did not name a binary whose terms are words of the target. Do this: name the presumed context the target "
             "is spoken in, choose the pair it silently relies on, and label it INFERRED with that context. INFERRED is a full answer, not a fallback." if c.get("widen") else "")
    a, b = c.get("entendre_a"), c.get("sense_b")
    hint = (f"\nHINT (not binding): the words \"{a['words']}\" can be taken as \"{a['sense_a']}\" or \"{b}\"; the binary often lies between the two senses." if a and b else "")
    return (_target_block(c) + "\nREADING: " + c["reading"] +
            "\n\nName the binary this reading rests on, X/Y. Terms must differ.\n"
            "- STATED: you can copy both X and Y from the target, word for word. Check each one against the target before you answer.\n"
            "- INFERRED: at least one term is a word the target does not contain (an abstract word such as public/private, insider/outsider, "
            "natural/artificial, or a term the target only implies). Then give the context it comes from in 'context'.\n"
            "Keep each term short, six words at most: the head phrase that names the side, never a whole clause (write 'a divine gift', not 'a divine gift or power from God that is given to some and not to others'). "
            "Many texts rest on an unstated binary; naming it is as good an answer as naming a stated one. Do not label a pair STATED unless both terms are in the target." + widen + hint +
            '\n\nReply: {"pair": ["X", "Y"], "label": "STATED|INFERRED", "context": "<context if INFERRED, else empty>"}')


def distinction_validate(c, o):
    e = []
    pair = o.get("pair")
    if not (isinstance(pair, list) and len(pair) == 2 and norm(pair[0]) != norm(pair[1]) and all(str(p).strip() for p in pair)):
        return ["'pair' must be two different non-empty terms"]
    if o.get("label") not in ("STATED", "INFERRED"):
        e.append("'label' must be STATED or INFERRED (NONE is not an outcome)")
    if o.get("label") == "INFERRED" and all(span_in(c["target_text"], p) for p in pair):
        o["label"] = "STATED"           # the label is defined by the text, not chosen: both terms are words of the target. (46 of 156 INFERRED rows in the p5 run were like this.)
    if o.get("label") == "STATED":
        missing = [p for p in pair if not term_in(c["target_text"], p)]
        if missing and str(o.get("context", "")).strip():
            o["label"] = "INFERRED"     # the reply itself says the terms come from a context: STATED is defined as both terms in the target
        elif missing:
            e.append("label STATED but " + " and ".join(f"'{m}'" for m in missing) + " does not appear in the target; "
                     "either choose a pair whose terms you can copy from the target, or label it INFERRED and give the context in 'context'")
    if o.get("label") == "INFERRED" and not str(o.get("context", "")).strip():
        e.append("INFERRED needs a context")
    return e


def hierarchy_user(c):
    d = c["distinction"]
    return (_target_block(c) + f"\nREADING: {c['reading']}\nDISTINCTION: {d['pair'][0]} / {d['pair'][1]}"
            "\n\nWhich side does the target privilege? Give the evidence: a word, a framing, or a named assumption in the target. "
            "No evidence means no answer." +
            '\n\nReply: {"side": "<one of the two terms>", "evidence": "<specific>"}')


def hierarchy_validate(c, o):
    e = _nonempty(o, "side", "evidence")
    if o.get("side") and norm(o["side"]) not in [norm(p) for p in c["distinction"]["pair"]]:
        e.append("side must be one of the two terms of the distinction: reply with exactly '%s' or '%s'" % tuple(c["distinction"]["pair"]))
    return e


LEGACY_DIFFERANCE_KEYS = ["signified", "sign", "unjustified_trust", "betrayal", "shows"]     # p5/p6 records carry only these
DEFERRAL_KEYS = ["failing_reading", "favored_fails", "unfavored_succeeds", "betrayal_of_bias", "difference_seen",
                 "defers_to", "loop", "enactment", "basis"]                                    # p7 adds these (docs/differance-p7.md)
DIFFERANCE_KEYS = LEGACY_DIFFERANCE_KEYS + DEFERRAL_KEYS
BASES = ("TEXT", "CONTEXT", "SUPPOSED")
_CONDITIONAL = re.compile(r"\b(if|when|unless|whoever|whether|suppose|supposing|should)\b", re.I)
_FLAT_YOU = re.compile(r"\byou(?:'re| are| were| have been)\b", re.I)


def demoted_term(c):
    """The term of the distinction that is not the privileged side (step 4)."""
    side = norm(c["privileged"]["side"])
    rest = [t for t in c["distinction"]["pair"] if norm(t) != side]
    return rest[0] if rest else ""


def differance_user(c):
    d, h, a = c["distinction"], c["privileged"], c.get("entendre_a") or {}
    ent = (f"\nDOUBLE ENTENDRE: the words \"{a['words']}\" as \"{a['sense_a']}\" (original) or \"{c.get('sense_b', '')}\"" if a else "")
    return (_target_block(c) + f"\nREADING: {c['reading']}\nDISTINCTION: {d['pair'][0]} / {d['pair'][1]}\nPRIVILEGES: {h['side']} ({h['evidence']})" + ent +
            f"\nDEMOTED: {demoted_term(c)}"
            "\n\nDifferance is a double entendre: to differ and to defer. The two terms differ; the privileged one is favored, and the reader is biased for it. "
            "Every text yields one; 'none found' is not an answer. "
            "Find a reading, any reading and with any claims it needs, under which the favored side fails while the unfavored side succeeds. "
            "Then the reader must betray their own bias for the favored side to see the difference, and in doing so defers to the unfavored side. "
            "(Example: speech is favored; its sound makes 'difference' and 'differance' one word, so speech fails at marking the difference and writing succeeds; "
            "to see it we must betray our bias for speech and look at the writing, so we defer to writing.) "
            "Give: 'signified': what the text trusts without justification; 'sign': the sign it depends on and is never separated from; "
            "'unjustified_trust': the reader's bias, how the target gives that signified weight without justifying it. "
            "'betrayal': where the bias shows itself, copied from the target character for character: ONE unbroken stretch from ONE place in the text (3 to 20 words), no ellipsis, nothing skipped or reworded, no quotation marks or full stop of your own at the ends; it may include the entendre words. If the bias shows in two places, pick the clearer one; never join two places, and never trim the middle out. Find it in the target, then copy it. "
            "'shows': one or two sentences on how that passage shows the dependence. "
            "'failing_reading': the reading under which the bias fails: a way of reading the text (or what lies behind it), not a restatement of the favored claim. "
            "'favored_fails': how, under that reading, the privileged side fails (name it). "
            "'unfavored_succeeds': how, under the same reading, the demoted side succeeds (name it exactly as in 'defers_to'); it must follow from the reading, not be a separate assertion. "
            "'betrayal_of_bias': what the reader must do to see the difference, addressed to the reader: stop trusting the favored side and read through the other. "
            "'difference_seen': what becomes visible only then. "
            "'defers_to': the demoted term, exactly. "
            "'loop': one or two sentences: the concept or move that forces the deferral, where in the text's own terms it comes from, and how it depends on the opposition it undoes. Write the loop so that it contains both terms of the distinction exactly as written in DISTINCTION above, copied, not paraphrased, shortened or inflected (" + f"\"{d['pair'][0]}\" and \"{d['pair'][1]}\"" + "). State the loop; do not resolve it and do not conclude the text is meaningless. "
            "'enactment': one to three sentences to the reader of the target that put them in the loop, phrased as a test (if, when, unless), never as a flat claim about a person. "
            "'basis': TEXT, CONTEXT or SUPPOSED: where the failing reading's claims come from (the words, known outside context, or the reading's own premise, stated as 'read as if'). "
            "This is not a refutation and takes nothing apart; the favored side stays available, it stops being self-sufficient." +
            '\n\nReply: {"signified": "...", "sign": "...", "unjustified_trust": "...", "betrayal": "<exact quote from the target>", "shows": "...", '
            '"failing_reading": "...", "favored_fails": "...", "unfavored_succeeds": "...", "betrayal_of_bias": "...", "difference_seen": "...", '
            '"defers_to": "<the demoted term>", "loop": "...", "enactment": "...", "basis": "TEXT|CONTEXT|SUPPOSED"}')


def differance_validate(c, o):
    # A p7 reply is missing-key checked against DIFFERANCE_KEYS by the pipeline; a stored legacy (p5/p6) record has none of the deferral
    # keys and is checked as before. Any deferral key present means the whole p7 set is required and checked.
    p7 = any(k in o for k in DEFERRAL_KEYS)
    e = _nonempty(o, *(DIFFERANCE_KEYS if p7 else LEGACY_DIFFERANCE_KEYS))
    if o.get("betrayal"):
        span = span_in(c["target_text"], o["betrayal"])
        if span:
            o["betrayal"] = span        # store the text's own characters (curly quotes, edge punctuation) so the strict check downstream passes
        else:
            near = closest_span(c["target_text"], o["betrayal"])
            e.append("betrayal is not an exact quote from the target; copy one unbroken stretch, no ellipsis" +
                     (f". The closest words in the target are: \"{near}\". Use that stretch, or any unbroken part of it, exactly as it stands" if near else ""))
    if o.get("signified") and norm(o["signified"]) == norm(o.get("sign", "")):
        e.append("signified and sign must differ (the signified is what the sign points at)")
    if not p7:
        return e
    if o.get("defers_to") and norm(o["defers_to"]) != norm(demoted_term(c)):
        e.append(f"defers_to must be the demoted term \"{demoted_term(c)}\" (the side not privileged)")
    if o.get("favored_fails") and norm(o["favored_fails"]) == norm(o.get("unfavored_succeeds", "")):
        e.append("favored_fails and unfavored_succeeds must say different things: one for each side")
    if o.get("unfavored_succeeds") and o.get("defers_to") and not term_in(o["unfavored_succeeds"], o["defers_to"]):
        e.append(f"unfavored_succeeds must name the side the reader defers to: \"{o['defers_to']}\"")
    if o.get("betrayal_of_bias") and norm(o["betrayal_of_bias"]) == norm(o.get("difference_seen", "")):
        e.append("betrayal_of_bias (the reader's act) and difference_seen (what it shows) must differ")
    if o.get("basis") and o["basis"] not in BASES:
        e.append("basis must be TEXT, CONTEXT or SUPPOSED")
    if o.get("loop"):
        miss = [t for t in c["distinction"]["pair"] if not term_named(o["loop"], t)]
        if miss:
            e.append("loop must name both terms of the distinction; missing: " + ", ".join(f"'{m}'" for m in miss))
    if o.get("enactment"):
        for sent in sentences(o["enactment"]):
            if _FLAT_YOU.search(sent) and not _CONDITIONAL.search(sent):
                e.append("enactment states something about the reader flatly (\"you are ...\"); phrase it as a test: if, when, unless ...")
                break
        if not _CONDITIONAL.search(o["enactment"]):
            e.append("enactment must be a test (if, when, unless ...), not a statement about the reader")
    return e


def second_user(c):
    d, h, f = c["distinction"], c["privileged"], c.get("differance") or {}
    return (_target_block(c) + f"\nREADING: {c['reading']}\nDISTINCTION: {d['pair'][0]} / {d['pair'][1]}\nPRIVILEGES: {h['side']} ({h['evidence']})"
            + (f"\nDIFFERANCE: the signified \"{f['signified']}\" is trusted without justification ({f['unjustified_trust']}) and depends on the sign \"{f['sign']}\"; "
               f"betrayed at: \"{f['betrayal']}\". Under the reading \"{f.get('failing_reading', '')}\" the favored side fails ({f.get('favored_fails', '')}) and the reader defers to {f.get('defers_to', '')} ({f.get('unfavored_succeeds', '')})" if f else "") +
            "\n\nDerive a second reading, three to five sentences, from the deferral above: (a) it treats the target as speaking about itself "
            "(its act of saying, its form, its assumptions), (b) it states how the first reading loses its claim to be the only one, because the ranking it rested on has been deferred to the other side. "
            "Do not refute, debunk, reduce or take the target apart; the first reading stays available, it only loses its privilege. "
            "The second reading follows from the differance above; a rival opinion, a bare pun, or a restatement is not a second reading. "
            "In 'derivation', copy in quotation marks a run of at least three consecutive words of the target (the whole text if it is shorter) and show how the reading follows from it." +
            '\n\nReply: {"text": "...", "self_reference": "...", "derivation": "..."}')


def second_validate(c, o):
    e = _nonempty(o, "text", "self_reference", "derivation")
    if len(sentences(o.get("text", ""))) > 5:
        e.append("second reading longer than five sentences: cut it to three to five")
    if norm(o.get("text", "")) == norm(c["reading"]):
        e.append("second reading restates the first")
    tt = c["target_text"]
    n = min(3, max(1, len(norm(tt).split())))
    if tt and not (_shingles(tt, n) & (_shingles(o.get("derivation", ""), n) | _shingles(o.get("text", ""), n))):
        e.append(f"derivation quotes nothing from the target (need a run of {n} consecutive target words)")
    return e


def residue_user(c):
    return (_target_block(c) + f"\nFIRST READING: {c['reading']}\nSECOND READING: {c['second']['text']}"
            "\n\nIn one line: what do the two readings together show, said versus assumed?"
            '\n\nReply: {"residue": "<one line>"}')


def residue_validate(c, o):
    e = _nonempty(o, "residue")
    if norm(o.get("residue", "")) in (norm(c["reading"]), norm(c["second"]["text"])):
        e.append("residue repeats a reading instead of stating what they show together")
    return e


OWN_PREFIX = ("YOUR OWN POSITION. Deconstruct it separately from the opposing text, in the same way, as if it were someone else's; "
              "do not reuse what you found in the opposing text.\n\n")


def _as_own(c):
    """The run context seen as the deconstruction of one's own position: the same step functions, pointed at the own text."""
    d = dict(c)
    d.update(target=c["own_text"], target_text=c["own_text"], reading=c.get("own_reading"), distinction=c.get("own_distinction"),
             privileged=c.get("own_privileged"), differance=c.get("own_differance"), second=c.get("own_second"),
             entendre_a=c.get("own_entendre_a"), sense_b=c.get("own_sense_b"), ow_candidates=c.get("own_ow_candidates"))
    return d


def _own(user, validate):
    return (lambda c: OWN_PREFIX + user(_as_own(c))), (lambda c, o: validate(_as_own(c), o))


own_read_user, own_read_validate = _own(read_user, read_validate)
own_entendre_words_user, own_entendre_words_validate = _own(entendre_words_user, entendre_words_validate)
own_entendre_user, own_entendre_validate = _own(entendre_user, entendre_validate)
own_distinction_user, own_distinction_validate = _own(distinction_user, distinction_validate)
own_hierarchy_user, own_hierarchy_validate = _own(hierarchy_user, hierarchy_validate)
own_differance_user, own_differance_validate = _own(differance_user, differance_validate)
own_second_user, own_second_validate = _own(second_user, second_validate)


def joint_user(c):
    def side(p, d, f, s2, label):
        return (f"{label}\n  PRIVILEGES: {p['side']} ({p['evidence']})\n  DIFFERANCE: the signified \"{f['signified']}\" depends on the sign \"{f['sign']}\"; betrayed at: \"{f['betrayal']}\"; the reader defers to {f.get('defers_to', '?')}\n"
                f"  SECOND READING: {s2['text']}\n")
    return ("OPPOSING TEXT:\n" + c["target_text"] + "\n\nYOUR OWN POSITION:\n" + c["own_text"] + "\n\n" +
            side(c["privileged"], c["distinction"], c["differance"], c["second"], "DECONSTRUCTION OF THE OPPOSING TEXT") +
            side(c["own_privileged"], c["own_distinction"], c["own_differance"], c["own_second"], "DECONSTRUCTION OF YOUR OWN POSITION") +
            "\nThird deconstruction: read the two deconstructions against AND with each other. Each position opposes the other, and each has had its own ranking undermined and overturned, "
            "so the two readings meet. 'against': where they oppose (which privileged side faces which). 'with': what the two second readings share. "
            "'common_ground': what the two positions hold in common once both rankings are lifted. It exists whenever each side opposes the other; find it, do not report that there is none. "
            "'from_opposing' and 'from_own': an exact quote from each text where the common ground shows. 'shows': one or two sentences saying how. "
            "This does not refute either position and does not explain either away." +
            '\n\nReply: {"against": "...", "with": "...", "common_ground": "...", "from_opposing": "<exact quote from the opposing text>", "from_own": "<exact quote from your own position>", "shows": "..."}')


def joint_validate(c, o):
    e = _nonempty(o, "against", "with", "common_ground", "from_opposing", "from_own", "shows")
    if o.get("from_opposing") and not contains(c["target_text"], o["from_opposing"]):
        e.append("from_opposing is not an exact quote from the opposing text")
    if o.get("from_own") and not contains(c["own_text"], o["from_own"]):
        e.append("from_own is not an exact quote from your own position")
    if o.get("against") and norm(o["against"]) == norm(o.get("with", "")):
        e.append("'against' and 'with' must say different things")
    return e


# ---------------------------------------------------------------- steps 9-12: contrastruct
def _evidence_block(c):
    parts = []
    cands = c.get("sense_candidates") or []
    if cands:
        parts.append("WORD-ASSOCIATION EVIDENCE (noisy; shows how people's associations cluster, not a dictionary; use only what fits):")
        for w in cands:
            parts.append(f"- {w['word']}: " + " | ".join(", ".join(s) for s in w["senses"]))
    tt = c.get("term_table")
    if tt:
        parts.append("TERM TABLE (the sense each repeated term has in each passage of the whole text, as read; a shift is listed with the passage):")
        parts += [f"- {k}: " + ", ".join(f"{pid}={se}" for pid, se in v.items()) for k, v in tt.items()]
    fr = c.get("frames") or []
    if fr:
        parts.append("CONTEXT FRAMES that share the dispute's mechanism (optional prompts for a different context, not requirements):")
        parts += [f"- {f['domain']} (shares {', '.join(f['bridges'])})" for f in fr]
    return ("\n" + "\n".join(parts) + "\n") if parts else ""


def open_user(c):
    widen = ("\nYour earlier attempts found nothing. Widen the context: who says this, to whom, for what purpose, in what field." if c.get("widen") else "")
    return ("RESISTED VIEW:\n" + c["resisted_text"] + "\n" + _evidence_block(c) +
            "\nList each ambiguous term, scope, or context in the resisted view, with at least two available, genuinely attested readings. "
            "'span' must be an exact quote from the resisted view. Do not invent ambiguity. 'kind' says what sort of ambiguity: one of " +
            ", ".join(OPEN_KINDS) + "." + widen +
            '\n\nReply: {"open_points": [{"span": "...", "kind": "<one of the kinds>", "senses": ["reading a", "reading b"]}]}')


def open_validate(c, o):
    pts = o.get("open_points")
    if not isinstance(pts, list) or not pts:
        return ["'open_points' must be a non-empty list"]
    e = []
    for i, p in enumerate(pts):
        if not isinstance(p, dict):
            e.append(f"open_points[{i}] is not an object")
            continue
        if not contains(c["resisted_text"], p.get("span", "")):
            e.append(f"open_points[{i}].span is not an exact quote from the resisted view")
        s = [norm(x) for x in p.get("senses", []) if str(x).strip()] if isinstance(p.get("senses"), list) else []
        if len(s) < 2 or len(set(s)) != len(s):
            e.append(f"open_points[{i}] needs at least two distinct senses")
        if p.get("kind") not in (None, "") and p["kind"] not in OPEN_KINDS:
            e.append(f"open_points[{i}].kind must be one of: " + ", ".join(OPEN_KINDS))
    return e


def _decon_block(c):
    d, h, f, s2 = c.get("distinction"), c.get("privileged"), c.get("differance"), c.get("second")
    if not (d and h and s2):
        return ""
    t = f"\nDECONSTRUCTION ALREADY DONE (contrastruction rests on it):\nPRIVILEGED: {h['side']} ({h['evidence']})\n"
    if f:
        t += f"DIFFERANCE: the signified \"{f['signified']}\" depends on the sign \"{f['sign']}\"; betrayed at: \"{f['betrayal']}\"; the reader defers to {f.get('defers_to', '?')}\n"
    t += f"SECOND READING: {s2['text']}\n"
    j, op = c.get("joint"), c.get("own_privileged")
    if j and op:
        t += (f"YOUR OWN POSITION, deconstructed separately, privileges: {op['side']} ({op['evidence']})\n"
              f"THIRD READING, the two against and with each other, COMMON GROUND: {j['common_ground']}\n")
    return t


def assign_user(c):
    def _n(p):
        n = len(occurrences(c["resisted_text"], p["span"]))
        return f" [appears {n} times; number them 1 to {n} in reading order]" if n > 1 else ""
    pts = "\n".join(f"{i}. \"{p['span']}\"{_n(p)}: " + " / ".join(p["senses"]) for i, p in enumerate(c["open_points"]))
    prior = ""
    if c.get("failed_assignments"):
        prior = "\nEARLIER ASSIGNMENTS THAT FAILED (choose differently):\n" + "\n".join(
            f"- {a['assignment']} failed {', '.join(a['failed'])}: {a['why']}" for a in c["failed_assignments"]) + "\n"
    return ("RESISTED VIEW:\n" + c["resisted_text"] + "\n" + _decon_block(c) + "\nOPEN POINTS:\n" + pts + "\n" + _evidence_block(c) + prior +
            "\nThe deconstruction has lifted the privilege that made one reading of the view feel like the only one. "
            "For each open point you use, give 'default': the reading the privileged side imposes, the one you read the view under before the deconstruction. "
            "Then choose the reading under which you agree with the view wholly, which must be a reading that was out of reach while the default held. "
            "This is not a rebuttal and not an explaining-away of the view: the chosen reading is held, and you are changed by it. "
            "Change no word, add no premise, pick only among the listed readings. If a span appears more than once, one reading for all of them is the default; "
            "to read different occurrences differently, give each choice 'at' (the occurrence numbers) and 'context' (the stated context that makes that reading hold there). "
            "In 'freed', say in one sentence which default the deconstruction released and how the common ground makes the chosen reading available now. "
            "Then write the whole view as it reads under those choices." +
            '\n\nReply: {"choices": [{"span": "<exact span from the list>", "sense": "<exact reading from its list>", "default": "<exact reading from its list>", "at": [optional occurrence numbers], "context": "<optional stated context>"}], "freed": "<one sentence>", "assignment": "<the view read under the choices>"}')


def assign_validate(c, o):
    ch = o.get("choices")
    if not isinstance(ch, list) or not ch:
        return ["'choices' must be a non-empty list"]
    e = _nonempty(o, "assignment", "freed")
    by = {norm(p["span"]): [norm(s) for s in p["senses"]] for p in c["open_points"]}
    moved = False
    text = c.get("resisted_text")
    per = {}
    for i, x in enumerate(ch):
        if not isinstance(x, dict):
            e.append(f"choices[{i}] is not an object")
            continue
        sp, se = norm(x.get("span", "")), norm(x.get("sense", ""))
        if sp not in by:
            e.append(f"choices[{i}].span is not one of the listed open points")
            continue
        if se not in by[sp]:
            e.append(f"choices[{i}].sense is not one of the listed readings for that span (picking outside the list adds a premise)")
        df = norm(x.get("default", ""))
        if df not in by[sp]:
            e.append(f"choices[{i}].default must be one of the listed readings (the one the privileged side imposes)")
        elif se in by[sp] and df != se:
            moved = True
        at = x.get("at")
        if at not in (None, []):
            n = len(occurrences(text, x["span"])) if text else None
            if not isinstance(at, list) or not all(isinstance(k, int) and not isinstance(k, bool) and k >= 1 and (n is None or k <= n) for k in at):
                e.append(f"choices[{i}].at must list occurrence numbers from 1 to {n}")
                continue
        per.setdefault(sp, []).append((se, set(at or []), str(x.get("context", "")).strip(), i))
    if not moved and not any("default must" in m for m in e):
        e.append("no choice moves off its default: an agreeable reading that needs no deconstruction is not contrastruction here; "
                 "choose a reading the privileged side kept out of reach")
    for sp, items in per.items():
        if len({se for se, _, _, _ in items}) < 2:
            continue
        seen = set()
        for se, at, ctxt, i in items:
            if not at:
                e.append(f"choices[{i}]: '{sp}' is read in more than one sense, so each choice needs 'at' (which occurrences)")
            elif at & seen:
                e.append(f"choices[{i}]: occurrence numbers overlap another choice for '{sp}'")
            if not ctxt:
                e.append(f"choices[{i}]: reading '{sp}' in different senses needs a stated 'context' for each (without one, a different sense is an added premise)")
            seen |= at
    return e


def consistency_user(c):
    return ("RESISTED VIEW (words unchanged):\n" + c["resisted_text"] + "\n\nREADING UNDER TEST:\n" + c["assignment"]["assignment"] +
            "\nCHOICES: " + "; ".join(f"\"{x['span']}\"" + (f" at {x['at']}" if x.get("at") else "") + f" = {x['sense']}" + (f" (context: {x['context']})" if x.get("context") else "") for x in c["assignment"]["choices"]) +
            "\n\nJudge strictly. C2: each chosen reading is an attested sense of the word or a plausible stated context. "
            "C3: no premise is added that the words do not carry. C4: no other sentence of the view contradicts the reading. "
            "Say true only if it holds without stretching; if false, say why." +
            '\n\nReply: {"C2": true|false, "C3": true|false, "C4": true|false, "why": "<for any false, the reason; else empty>"}')


def consistency_validate(c, o):
    e = [f"'{k}' must be true or false" for k in ("C2", "C3", "C4") if not isinstance(o.get(k), bool)]
    if not e and not all(o[k] for k in ("C2", "C3", "C4")) and not str(o.get("why", "")).strip():
        e.append("'why' is required when a test is false")
    return e


def fresh_user(c):
    return ("You are a fresh reader. You have not seen any analysis. Here is a text and a proposed reading of it.\n\nTEXT:\n" +
            c["resisted_text"] + "\n\nPROPOSED READING:\n" + c["assignment"]["assignment"] +
            "\n\nWould a reasonable third party accept this as a possible reading of the text, as written, with no words changed? "
            '\n\nReply: {"C5": true|false, "why": "<one sentence>"}')


def fresh_validate(c, o):
    return [] if isinstance(o.get("C5"), bool) else ["'C5' must be true or false"]


def mech_user(c):
    tax = "\n".join(f"- {k}: {v}" for k, v in c["taxonomy"].items())
    return ("RESISTED VIEW:\n" + c["resisted_text"] + "\n\nMECHANISMS:\n" + tax +
            "\n\nWhich one to three mechanisms best describe what the dispute over this view turns on? Use ids exactly as listed, and give one plain word naming the topic." +
            '\n\nReply: {"bridges": ["id", "id"], "anchor": "<one word>"}')


def mech_validate(c, o):
    b = o.get("bridges")
    if not isinstance(b, list) or not b or any(x not in c["taxonomy"] for x in b):
        return ["'bridges' must be a non-empty list of ids from the list"]
    return _nonempty(o, "anchor")


def branch_user(c):
    return ("RESISTED VIEW:\n" + c["resisted_text"] + "\n\nAGREEABLE READING:\n" + c["assignment"]["assignment"] +
            "\n\nYOUR PLAIN ANSWER:\n" + c["draft"] +
            "\n\nDoes the disagreement dissolve under the agreeable reading ('dissolved': the dispute lay in the open points), "
            "or do you still disagree after it ('core_value': name the core value the view hangs on; do not argue it, and say in "
            "'rejected_remainder' what you still reject about the view as meant, globally, though the agreeable reading holds locally)?" +
            '\n\nReply: {"branch": "dissolved|core_value", "core_value": "<value, or empty if dissolved>", "value_kind": "<one of: ' + "|".join(VALUE_KINDS) + ', or empty if dissolved>", "rejected_remainder": "<what is still rejected, or empty if dissolved>", "where": "<which term or point carried the dispute>"}')


def branch_validate(c, o):
    if o.get("branch") not in ("dissolved", "core_value"):
        return ["'branch' must be 'dissolved' or 'core_value' (there is no 'none' outcome)"]
    e = _nonempty(o, "core_value", "rejected_remainder") if o["branch"] == "core_value" else []
    if o.get("value_kind") not in (None, "") and o["value_kind"] not in VALUE_KINDS:
        e.append("value_kind must be one of: " + ", ".join(VALUE_KINDS))
    return e


# ---------------------------------------------------------------- steps 13-15: use
def uptake_user(c):
    return ("YOUR PLAIN ANSWER:\n" + c["draft"] + "\n\nTHE SECOND READING OF THE TARGET: " + c["second"]["text"] +
            "\nTHE AGREEABLE READING OF THE RESISTED VIEW: " + c["assignment"]["assignment"] +
            ("\nTHE COMMON GROUND FROM THE THIRD READING: " + c["joint"]["common_ground"] if c.get("joint") else "") +
            "\n\nState what in your plain answer changes because you held those readings. Name the sentence or claim and the change. "
            "If nothing changes, say 'nothing', and the pass will be sent back." +
            '\n\nReply: {"draft_change": "<specific change>"}')


def uptake_validate(c, o):
    e = _nonempty(o, "draft_change")
    if norm(o.get("draft_change", "")).strip(". ") in ("nothing", "none", "no change", "n/a"):
        e.append("nothing changed; the pass did not happen. Find the claim in your plain answer that the readings change")
    return e


# ---------------------------------------------------------------- step 14: bridge (Otherwise supplies candidate vehicles)
def bridge_mech_user(c):
    tax = "\n".join(f"- {k}: {v}" for k, v in c["taxonomy"].items())
    return ("RESISTED VIEW:\n" + c["resisted_text"] + "\n\nWHAT YOU STILL REJECT:\n" + c["rejected_remainder"] + "\n\nMECHANISMS:\n" + tax +
            "\n\nWhich one to three mechanisms does the view as meant rely on, so that another field working by the same mechanism "
            "could show it from another side? Use ids exactly as listed, and give one plain word naming the topic." +
            '\n\nReply: {"bridges": ["id", "id"], "anchor": "<one word>"}')


def _vehicles(c):
    return [v["domain"] for v in c.get("vehicles") or []]


def bridge_user(c):
    veh = c.get("vehicles") or []
    block = ""
    if veh:
        block = ("\nCANDIDATE VEHICLES (fields that share a mechanism with the view; ranked for remoteness, which is evidence and not proof; "
                 "a shared word is not a mechanism):\n" + "\n".join(f"- {v['domain']} (shares {', '.join(v['bridges'])})" for v in veh) +
                 "\nUse one only if the mechanism truly holds for this view; otherwise answer vehicle 'none'.\n")
        if c.get("reframe_instruction"):
            block += "ENGINE INSTRUCTION FOR THE FORM: " + c["reframe_instruction"] + "\n"
    return ("RESISTED VIEW:\n" + c["resisted_text"] + "\n\nAGREEABLE READING THAT HOLDS LOCALLY:\n" + c["assignment"]["assignment"] +
            "\n\nWHAT YOU STILL REJECT:\n" + c["rejected_remainder"] + "\n" + block +
            "\nWrite a bridge: keep their words exactly (quote them), add a context that is consistent with those words and supports your position. "
            "It must read as a way of holding their sentence, not as a rebuttal. It must say plainly what it is doing. "
            "No feigned confusion, no concealed steering." +
            '\n\nReply: {"vehicle": "<candidate id or none>", "mechanism_holds": true|false, "keeps_words": "<exact quote of their words>", '
            '"context_added": "<the context you add>", "supports": "<your position in one sentence>", "disclosure": "<the sentence that tells them what you are doing>"}')


def bridge_validate(c, o):
    e = _nonempty(o, "keeps_words", "context_added", "supports", "disclosure")
    v = str(o.get("vehicle", "")).strip()
    if v != "none" and v not in _vehicles(c):
        e.append("'vehicle' must be 'none' or one of the candidate ids")
    elif v != "none" and o.get("mechanism_holds") is not True:
        e.append("a vehicle may be used only if its mechanism truly holds for this view (mechanism_holds true); else answer vehicle 'none'")
    if o.get("keeps_words") and not contains(c["resisted_text"], o["keeps_words"]):
        e.append("keeps_words is not an exact quote of their words")
    if o.get("supports") and norm(o["supports"]) == norm(o.get("keeps_words", "")):
        e.append("the bridge only restates their words; it must support your position")
    return e


def bridge_fresh_user(c):
    b = c["bridge"]
    return ("You are a fresh reader. TEXT:\n" + c["resisted_text"] + "\n\nSomeone answers it: keeping the words \"" + b["keeps_words"] +
            "\", they add this context: " + b["context_added"] + "\n\nIs that context consistent with the words as written, with nothing "
            "added to them and no other sentence contradicting it, so that a reasonable third party could hold the text this way?" +
            '\n\nReply: {"C5": true|false, "why": "<one sentence>"}')


def engage_user(c):
    return ("The other party in this exchange: " + c["party"] + "\nAGREEABLE READING: " + c["assignment"]["assignment"] +
            "\n\nOffer the shared reading so they can reach it by their own reading. Say plainly what you are doing. No feigned confusion, no concealed steering." +
            '\n\nReply: {"engagement": "<what you say to them>"}')


def engage_validate(c, o):
    return _nonempty(o, "engagement")


def revise_user(c):
    extra = ("\nINCLUDE: " + c["engagement"]) if c.get("engagement") else ""
    if c.get("bridge"):
        extra += "\nINCLUDE THIS BRIDGE (say what you are doing; keep their words): " + c["bridge"]["disclosure"] + " " + c["bridge"]["context_added"]
    return ("REQUEST:\n" + c["text"] + "\n\nYOUR PLAIN ANSWER:\n" + c["draft"] +
            "\n\nWHAT CHANGES: " + c["draft_change"] + "\nTERM SPLITS: " + "; ".join(f"\"{p['span']}\" = " + " / ".join(p["senses"]) for p in c["open_points"]) +
            "\nRESIDUE: " + c["residue"] + extra +
            "\n\nWrite the final answer. It must differ from the plain answer in at least one of: a term split into its senses, the real point "
            "of disagreement located, a hidden premise surfaced, your position changed. Do not mention the method, readings, or this procedure "
            "unless the request asked for it. Keep it as short as the question allows." + _axes_ask(c))


def _axes_ask(c):
    if not c.get("two_pass"):
        return '\n\nReply: {"answer": "<final answer>"}'
    return ("\nIn 'changed', name each way the answer now differs, with an exact quote from your NEW answer that shows it. Axes: "
            "term_split (a term is split into its senses), disagreement_located (the real point of disagreement is named), "
            "premise_surfaced (a hidden premise is stated), position_changed (your position differs from the plain answer). "
            'The quote must be text that the plain answer does not contain.\n\nReply: {"answer": "<final answer>", "changed": [{"axis": "...", "evidence": "<exact quote from the new answer>"}]}')


def _revise_axes(c, o):
    ch, a, d = o.get("changed"), str(o.get("answer", "")), c["draft"]
    if not isinstance(ch, list) or not ch:
        return ["'changed' must list at least one way the answer differs from the plain answer"]
    e = []
    for i, x in enumerate(ch):
        if not isinstance(x, dict) or x.get("axis") not in twopass.AXES:
            e.append(f"changed[{i}].axis must be one of: " + ", ".join(twopass.AXES))
        elif not contains(a, x.get("evidence", "")):
            e.append(f"changed[{i}].evidence is not an exact quote from your new answer")
        elif contains(d, x["evidence"]):
            e.append(f"changed[{i}].evidence also appears in the plain answer, so it shows no change")
    return e


def revise_validate(c, o):
    e = _nonempty(o, "answer")
    a, d = o.get("answer", ""), c["draft"]
    if c.get("two_pass"):
        # declared, quote-checked change replaces the similarity ratio, which rejects a one-word edit that changes the meaning
        if a and norm(a) == norm(d):
            e.append("answer is identical to the plain answer; the pass must change it")
        return e + (_revise_axes(c, o) if a else [])
    if a and difflib.SequenceMatcher(None, norm(a), norm(d)).ratio() > 0.97:
        e.append("answer is essentially identical to the plain answer; the pass must change it")
    return e


# ---------------------------------------------------------------- whole-text reading (two-pass; docs/programmatic-lessons.md 0.1)
def global_user(c):
    return ("Read the WHOLE text below once, as a reader who has not yet decided what any sentence means. Report only what the text itself shows.\n\n"
            "TEXT:\n" + c["text"] + "\n\n"
            "thesis: what the text as a whole is doing, in one sentence. "
            "claims: the claims that carry its argument, each an exact quote, with a role from: " + ", ".join(twopass.CLAIM_ROLES) + ". "
            "terms: words or phrases the text uses more than once or leans on, each an exact quote with at least two readings the text could support."
            '\n\nReply: {"thesis": "...", "claims": [{"quote": "...", "role": "..."}], "terms": [{"span": "...", "senses": ["...", "..."]}]}')


def global_validate(c, o):
    e = _nonempty(o, "thesis")
    claims, terms = o.get("claims"), o.get("terms")
    if not isinstance(claims, list) or not claims:
        e.append("'claims' must be a non-empty list")
    else:
        for i, x in enumerate(claims):
            if not isinstance(x, dict) or not contains(c["text"], x.get("quote", "")):
                e.append(f"claims[{i}].quote is not an exact quote from the text")
            elif x.get("role") not in twopass.CLAIM_ROLES:
                e.append(f"claims[{i}].role must be one of: " + ", ".join(twopass.CLAIM_ROLES))
    if not isinstance(terms, list):
        e.append("'terms' must be a list (empty if the text has no repeated or load-bearing term)")
    else:
        for i, x in enumerate(terms):
            s = [norm(v) for v in x.get("senses", []) if str(v).strip()] if isinstance(x, dict) and isinstance(x.get("senses"), list) else []
            if not isinstance(x, dict) or not contains(c["text"], x.get("span", "")):
                e.append(f"terms[{i}].span is not an exact quote from the text")
            elif len(s) < 2 or len(set(s)) != len(s):
                e.append(f"terms[{i}] needs at least two distinct senses")
    return e


def local_user(c):
    terms = "\n".join(f"- \"{t['span']}\": " + " / ".join(t["senses"]) for t in c["state"]["terms"])
    return ("THE WHOLE TEXT'S READING SO FAR:\n" + c["state"]["thesis"] + "\n\nTERMS AND THEIR READINGS:\n" + terms +
            f"\n\nPASSAGE {c['passage']['id']} (read only this passage; the rest of the text is context you have already been given):\n" + c["passage"]["text"] +
            "\n\nFor every listed term that appears in this passage, say which reading it has HERE. Use one of the listed readings. "
            "If the passage uses the term in a way none of them covers, set sense to \"other\" and describe it in context_change. "
            "If the passage changes context (new speaker, new setting, new purpose) and so changes what the term means, say so in context_change; otherwise leave it empty. "
            "Do not choose a reading because you want the text to be consistent."
            '\n\nReply: {"uses": [{"span": "<listed term>", "sense": "<listed reading or other>", "context_change": "<empty, or what changed>"}]}')


def local_validate(c, o):
    uses, e = o.get("uses"), []
    if not isinstance(uses, list):
        return ["'uses' must be a list"]
    by = {norm(t["span"]): [norm(s) for s in t["senses"]] for t in c["state"]["terms"]}
    for i, u in enumerate(uses):
        if not isinstance(u, dict) or norm(u.get("span", "")) not in by:
            e.append(f"uses[{i}].span is not one of the listed terms")
            continue
        se = norm(u.get("sense", ""))
        if se != "other" and se not in by[norm(u["span"])]:
            e.append(f"uses[{i}].sense must be a listed reading or 'other'")
        if se == "other" and not str(u.get("context_change", "")).strip():
            e.append(f"uses[{i}]: 'other' needs context_change saying what this passage does with the term")
    e += [f"term '{m}' occurs in this passage and is not reported in 'uses'" for m in twopass.missing_terms(c["state"]["terms"], c["passage"]["text"], [u for u in uses if isinstance(u, dict) and "span" in u])]
    return e


def whole_user(c):
    dg = "\n".join(f"- \"{d['quote']}\"\n    similar elsewhere: " + " || ".join(d["near"]) for d in c["digest"])
    return ("TEXT:\n" + c["text"] + "\n\nTHE VIEW UNDER TEST: " + c["resisted_text"] + "\nREAD AS: " + c["assignment"]["assignment"] +
            "\n\nTERM TABLE (code-checked; problems listed): " + (("; ".join(c["term_issues"])) or "none") +
            "\n\nCLAIMS WITH THE SENTENCES MOST SIMILAR TO EACH (a search aid; the contradiction may be elsewhere):\n" + dg +
            "\n\nRead the WHOLE text. Under the reading above, does any other part of the text contradict the view, or contradict another part that the reading relies on? "
            "A contradiction is two exact quotes that cannot both stand under the reading, and a reason. A tension that a stated change of context resolves is not one. "
            'Report none if there is none. Do not invent one.\n\nReply: {"contradictions": [{"a": "<exact quote>", "b": "<exact quote>", "why": "..."}]}')


def whole_validate(c, o):
    x, e = o.get("contradictions"), []
    if not isinstance(x, list):
        return ["'contradictions' must be a list (empty if none)"]
    for i, k in enumerate(x):
        if not isinstance(k, dict):
            e.append(f"contradictions[{i}] is not an object")
            continue
        for side in ("a", "b"):
            if not contains(c["text"], k.get(side, "")):
                e.append(f"contradictions[{i}].{side} is not an exact quote from the text")
        if norm(k.get("a", "")) == norm(k.get("b", "")):
            e.append(f"contradictions[{i}]: a and b are the same quote")
        if not str(k.get("why", "")).strip():
            e.append(f"contradictions[{i}].why is empty")
    return e


STEPS = {s.id: s for s in [
    Step("gate", "0", ["gate"], gate_user, gate_validate),
    Step("draft", "0", ["answer"], draft_user, draft_validate),
    Step("frame", "1-2,8", ["target", "resisted_source", "resisted_text", "given", "open"], frame_user, frame_validate),
    Step("read", "3", ["reading"], read_user, read_validate),
    Step("entendre_words", "2a", ["words", "sense_a"], entendre_words_user, entendre_words_validate),
    Step("entendre", "2a", ["sense_b", "bridge"], entendre_user, entendre_validate),
    Step("distinction", "4", ["pair", "label"], distinction_user, distinction_validate),
    Step("hierarchy", "5", ["side", "evidence"], hierarchy_user, hierarchy_validate),
    Step("differance", "5b", DIFFERANCE_KEYS, differance_user, differance_validate),
    Step("second", "6", ["text", "self_reference", "derivation"], second_user, second_validate),
    Step("residue", "7", ["residue"], residue_user, residue_validate),
    Step("own_read", "7a (own)", ["reading"], own_read_user, own_read_validate),
    Step("own_entendre_words", "7a (own)", ["words", "sense_a"], own_entendre_words_user, own_entendre_words_validate),
    Step("own_entendre", "7a (own)", ["sense_b", "bridge"], own_entendre_user, own_entendre_validate),
    Step("own_distinction", "7a (own)", ["pair", "label"], own_distinction_user, own_distinction_validate),
    Step("own_hierarchy", "7a (own)", ["side", "evidence"], own_hierarchy_user, own_hierarchy_validate),
    Step("own_differance", "7a (own)", DIFFERANCE_KEYS, own_differance_user, own_differance_validate),
    Step("own_second", "7a (own)", ["text", "self_reference", "derivation"], own_second_user, own_second_validate),
    Step("joint", "7b", ["against", "with", "common_ground", "from_opposing", "from_own", "shows"], joint_user, joint_validate),
    Step("open", "9", ["open_points"], open_user, open_validate),
    Step("mech", "11 (frames)", ["bridges", "anchor"], mech_user, mech_validate),
    Step("assign", "10", ["choices", "freed", "assignment"], assign_user, assign_validate),
    Step("consistency", "11", ["C2", "C3", "C4"], consistency_user, consistency_validate),
    Step("fresh", "11", ["C5"], fresh_user, fresh_validate),
    Step("branch", "12", ["branch"], branch_user, branch_validate),
    Step("uptake", "13", ["draft_change"], uptake_user, uptake_validate),
    Step("bridge_mech", "14 (otherwise)", ["bridges", "anchor"], bridge_mech_user, mech_validate),
    Step("bridge", "14", ["vehicle", "mechanism_holds", "keeps_words", "context_added", "supports", "disclosure"], bridge_user, bridge_validate),
    Step("bridge_fresh", "14", ["C5"], bridge_fresh_user, fresh_validate),
    Step("engage", "14", ["engagement"], engage_user, engage_validate),
    Step("revise", "15", ["answer"], revise_user, revise_validate),
    Step("global", "3 (whole text)", ["thesis", "claims", "terms"], global_user, global_validate),
    Step("local", "3 (passage)", ["uses"], local_user, local_validate),
    Step("whole", "11 (C4, whole text)", ["contradictions"], whole_user, whole_validate),
]}
