"""Small helpers shared by the pipeline: text normalisation, JSON extraction, checker loading."""
import importlib.util
import json
import os
import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent


def norm(s):
    """Same normalisation check_record.py uses for quote matching."""
    return re.sub(r"\s+", " ", str(s)).strip().lower()


def contains(haystack, needle):
    return bool(norm(needle)) and norm(needle) in norm(haystack)


_FOLD = str.maketrans({"\u2018": "'", "\u2019": "'", "\u201c": '"', "\u201d": '"', "\u2014": "-", "\u2013": "-", "\u00a0": " "})
_EDGE_CHARS = "'\"`\u00ab\u00bb.,;:!?()[]{}-\u2026 "


def _fold(s):
    """Lower-case, curly quotes and dashes straightened. Same length as the input, so offsets carry over."""
    return str(s).translate(_FOLD).lower()


def span_in(haystack, needle):
    """The exact substring of `haystack` that `needle` quotes, or None. A quote still has to be a contiguous span of the
    text; what is forgiven is only what a model gets wrong without changing a word: curly versus straight quotes,
    dashes, case, runs of whitespace, and quotation marks or punctuation added at either end (the closing full stop of a
    quote taken from mid-sentence). Returning the span lets the caller store the text's own characters."""
    n = " ".join(_fold(needle).split()).strip(_EDGE_CHARS)
    if not n:
        return None
    # collapse whitespace in the haystack while remembering where each kept character came from
    h, idx, prev_space = [], [], False
    for i, ch in enumerate(_fold(haystack)):
        if ch.isspace():
            if prev_space:
                continue
            ch, prev_space = " ", True
        else:
            prev_space = False
        h.append(ch)
        idx.append(i)
    at = "".join(h).find(n)
    if at < 0:
        return None
    raw = str(haystack)
    return raw[idx[at]:idx[at + len(n) - 1] + 1]


def closest_span(haystack, needle, slack=3):
    """The stretch of `haystack` most like `needle`, for quoting back to a model that got a quote wrong. Word level: the
    longest run of words they share, widened to the length of the needle. None when they share nothing."""
    hw, nw = str(haystack).split(), str(needle).split()
    if not hw or not nw:
        return None
    from difflib import SequenceMatcher
    m = SequenceMatcher(None, [_fold(w).strip(_EDGE_CHARS) for w in hw], [_fold(w).strip(_EDGE_CHARS) for w in nw], autojunk=False).find_longest_match(0, len(hw), 0, len(nw))
    if not m.size:
        return None
    a = max(0, m.a - m.b)
    return " ".join(hw[a:a + len(nw) + slack])


def _stem(w):
    w = re.sub(r"[^a-z']", "", _fold(w)).replace("'", "")
    for suf in ("ing", "ies", "ed", "es", "s", "ly"):
        if len(w) > len(suf) + 3 and w.endswith(suf):
            return w[:-len(suf)]
    return w


def term_in(haystack, term):
    """A term counts as in the text if it quotes a span of it, or if every word of it has a same-stem word in the text
    (so 'remote workers' matches 'remote work', 'the market' matches 'markets'). Used only for the STATED label."""
    if span_in(haystack, term):
        return True
    words = [_stem(w) for w in str(term).split() if _stem(w)]
    have = {_stem(w) for w in str(haystack).split()}
    return bool(words) and all(w in have for w in words)


def sentences(s):
    return [x for x in re.split(r"(?<=[.!?])\s+", str(s).strip()) if x]


def extract_json(raw):
    """First JSON object in a model reply, tolerating prose and code fences around it. Raises ValueError."""
    dec = json.JSONDecoder()
    for m in re.finditer(r"\{", raw):
        try:
            obj, _ = dec.raw_decode(raw[m.start():])
        except ValueError:
            continue
        if isinstance(obj, dict):
            return obj
    raise ValueError("no JSON object in reply")


def load_checker():
    """Import skills/contrastruct/scripts/check_record.py by path (single source of truth for the checks)."""
    path = Path(os.environ.get("CONTRASTRUCT_CHECKER", REPO_ROOT / "skills/contrastruct/scripts/check_record.py"))
    spec = importlib.util.spec_from_file_location("check_record", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod
