"""Whole-text reading: passages, retrieval digest, and the code-side reconcile of a term across passages.

The model does the reading; this module does the bookkeeping that a model call cannot be trusted to do:
cut the text into passages with offsets, pick which sentences to show beside a claim (textgraph.nearest),
and check that a term keeps one sense across passages unless a context change is stated.
Deterministic, stdlib only. Design and evidence: docs/programmatic-lessons.md, sections 0.1 and "Result of the stdlib build".
"""
import re

from . import textgraph
from .record import occurrences
from .util import norm

MIN_WORDS = 120          # below this the text is one passage; the two-pass reading adds nothing
HEADING_WORDS = 8        # a paragraph shorter than this is a heading and is joined to the next one
CHUNK_SENTENCES = 6      # a single long paragraph is cut into runs of this many sentences
CLAIM_ROLES = ("assertion", "rule", "exception", "example", "concession")
AXES = ("term_split", "disagreement_located", "premise_surfaced", "position_changed")


def passages(text, min_words=MIN_WORDS, chunk=CHUNK_SENTENCES):
    """[{id, start, end, text}] in reading order. Paragraphs; one long paragraph is cut by sentences. [] when the text is short or has one passage."""
    if len(text.split()) < min_words:
        return []
    spans = [(m.start(), m.end()) for m in re.finditer(r"\S(?:.*?\S)?(?=\n\s*\n|\s*\Z)", text, re.S)]
    if len(spans) == 1:
        sents = textgraph.sentences(text)
        spans = [(sents[i][0], sents[min(i + chunk, len(sents)) - 1][1]) for i in range(0, len(sents), chunk)]
    merged, carry = [], None            # a heading-sized paragraph belongs to the passage it heads
    for a, b in spans:
        a = carry if carry is not None else a
        carry = a if len(text[a:b].split()) < HEADING_WORDS and (a, b) != spans[-1] else None
        if carry is None:
            merged.append((a, b))
    if carry is not None:
        merged.append((carry, spans[-1][1]))
    out = [{"id": f"p{i + 1}", "start": a, "end": b, "text": text[a:b]} for i, (a, b) in enumerate(merged)]
    return out if len(out) >= 2 else []


def locate(text, quote):
    """(start, end) of the first whitespace-tolerant occurrence of quote in text, case-insensitive, or None."""
    words = quote.split()
    if not words:
        return None
    m = re.search(r"\s+".join(re.escape(w) for w in words), text, re.I)
    return (m.start(), m.end()) if m else None


def digest(text, quotes, k=2, per_chars=400, total_chars=6000):
    """For each quoted claim, the k sentences of the text most similar to it, in text order, trimmed.
    [{quote, near: [text]}]. Where to look, not what it means: the model judges every pair."""
    out, used = [], 0
    for q in quotes:
        span = locate(text, q)
        if not span:
            continue
        near = sorted(textgraph.nearest(text, span, k=k), key=lambda r: r[0])
        rows = [text[a:b].strip()[:per_chars] for a, b, _ in near]
        used += sum(len(r) for r in rows)
        if used > total_chars:
            break
        out.append({"quote": q, "near": rows})
    return out


def term_table(state_terms, locals_):
    """Which sense each state term has in each passage, plus the problems code can see.
    locals_: {passage_id: [{span, sense, context_change}]} in reading order. -> ({span: {pid: sense}}, [issue strings])"""
    table, issues = {}, []
    for pid, uses in locals_.items():
        for u in uses:
            table.setdefault(norm(u["span"]), {})[pid] = u["sense"]
    for t in state_terms:
        key = norm(t["span"])
        senses = table.get(key, {})
        if len({norm(s) for s in senses.values()}) < 2:
            continue
        prev = None
        for pid, uses in locals_.items():
            for u in uses:
                if norm(u["span"]) != key:
                    continue
                if prev is not None and norm(u["sense"]) != norm(prev) and not str(u.get("context_change", "")).strip():
                    issues.append(f"'{t['span']}' is read as '{u['sense']}' in {pid} but as '{prev}' in the passage before, with no context change stated")
                prev = u["sense"]
    return table, issues


def missing_terms(state_terms, passage_text, uses):
    """State terms that occur in the passage (whole word) but were not reported by the local pass."""
    seen = {norm(u["span"]) for u in uses}
    return [t["span"] for t in state_terms if norm(t["span"]) not in seen and occurrences(passage_text, t["span"])]
