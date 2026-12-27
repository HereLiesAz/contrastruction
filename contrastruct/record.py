"""Typed record: one row per fact, with ids and character offsets, and a loader that validates the rules code can check.

Design: docs/programmatic-lessons.md section 2. The rows are an internal and trace form; the JSON record the skill emits is unchanged.
Row format (tab-separated, text JSON-quoted so it is one line):   id  KIND  parent  start  end  text

  TARGET      the thing asked about                       parent ""  (offsets into the request, or -1 for a 'describe:' target)
  VIEW        the resisted view                           parent target id; offsets into the request or -1 when written by the model
  OPEN_POINT  an ambiguous span                           parent view id; text is the span; kind in OPEN_KINDS
  OCCURRENCE  one place the span occurs in the view       parent open point; offsets into the view text
  SENSE       one available reading of an open point      parent open point; text is the reading
  CHOICE      the sense assigned to one occurrence        parent occurrence; text is the sense id; context is the stated context

What the loader checks (deterministic): ids unique; parents exist and have the right kind; offsets fit and the text at the offsets
is the row's text; a SENSE belongs to an OPEN_POINT; each CHOICE names a listed sense of its own open point; an occurrence has at
most one CHOICE; occurrences of one span assigned different senses must each carry a stated context. What it cannot check: whether a
sense is attested or a context is plausible (model-judged, C2/C3/C4/C5).
"""
import json
import re

OPEN_KINDS = ("lexical", "scope", "referent", "context", "quantifier", "modality", "register", "other")
VALUE_KINDS = ("harm_care", "fairness", "liberty", "loyalty", "authority", "sanctity", "identity", "survival", "other")   # provisional
KINDS = ("TARGET", "VIEW", "OPEN_POINT", "OCCURRENCE", "SENSE", "CHOICE")
PARENT = {"TARGET": None, "VIEW": "TARGET", "OPEN_POINT": "VIEW", "OCCURRENCE": "OPEN_POINT", "SENSE": "OPEN_POINT", "CHOICE": "OCCURRENCE"}


def occurrences(text, span):
    """[(start, end)] of every occurrence of span in text, in order. Whole-word matches, plus a plain plural ('s'/'es'); if none, plain substring matches."""
    if not span.strip():
        return []
    pat = re.compile(r"(?<!\w)" + re.escape(span) + r"(?:e?s)?(?!\w)", re.I)
    found = [(m.start(), m.end()) for m in pat.finditer(text)]
    if not found:
        found = [(m.start(), m.end()) for m in re.finditer(re.escape(span), text, re.I)]
    return found


class Row:
    def __init__(self, id, kind, parent, start, end, text, context=""):
        self.id, self.kind, self.parent, self.start, self.end, self.text, self.context = id, kind, parent, start, end, text, context

    def dumps(self):
        return "\t".join([self.id, self.kind, self.parent or "", str(self.start), str(self.end), json.dumps(self.text, ensure_ascii=False),
                          json.dumps(self.context, ensure_ascii=False)])

    @classmethod
    def loads(cls, line):
        p = line.rstrip("\n").split("\t")
        if len(p) != 7:
            raise ValueError(f"row needs 7 tab-separated fields, got {len(p)}: {line[:60]!r}")
        try:
            return cls(p[0], p[1], p[2] or None, int(p[3]), int(p[4]), json.loads(p[5]), json.loads(p[6]))
        except ValueError as e:
            raise ValueError(f"bad row {p[0]}: {e}") from None


def build(request, rec):
    """Rows from a pipeline record (the JSON the pipeline builds) and the original request text."""
    rows = []
    tgt = str(rec.get("target", ""))
    ts = request.find(tgt) if tgt and not tgt.lower().startswith("describe:") else -1
    rows.append(Row("t1", "TARGET", None, ts, ts + len(tgt) if ts >= 0 else -1, tgt))
    view = str(rec.get("resisted", ""))
    vs = request.find(view) if rec.get("resisted_source") != "written" and view else -1
    rows.append(Row("v1", "VIEW", "t1", vs, vs + len(view) if vs >= 0 else -1, view))
    for i, p in enumerate(rec.get("open_points", []), 1):
        oid = f"o{i}"
        rows.append(Row(oid, "OPEN_POINT", "v1", -1, -1, p["span"], p.get("kind", "")))
        for j, (a, b) in enumerate(occurrences(view, p["span"]), 1):
            rows.append(Row(f"{oid}.{j}", "OCCURRENCE", oid, a, b, view[a:b]))
        for k, s in enumerate(p["senses"], 1):
            rows.append(Row(f"{oid}s{k}", "SENSE", oid, -1, -1, s))
    asg = rec.get("assignment_choices") or []
    by_span = {r.text.lower(): r for r in rows if r.kind == "OPEN_POINT"}
    for ch in asg:
        op = by_span.get(str(ch["span"]).lower())
        if not op:
            continue
        occ = [r for r in rows if r.kind == "OCCURRENCE" and r.parent == op.id]
        sense = next((r for r in rows if r.kind == "SENSE" and r.parent == op.id and r.text.lower() == str(ch["sense"]).lower()), None)
        for n in (ch.get("at") or range(1, len(occ) + 1)):
            if 1 <= n <= len(occ) and sense:
                rows.append(Row(f"{occ[n - 1].id}c", "CHOICE", occ[n - 1].id, -1, -1, sense.id, ch.get("context", "")))
    return rows


def validate(rows, request=""):
    """List of problems (empty = valid)."""
    errs, by_id = [], {}
    for r in rows:
        if r.kind not in KINDS:
            errs.append(f"{r.id}: unknown kind {r.kind}")
        if r.id in by_id:
            errs.append(f"{r.id}: duplicate id")
        by_id[r.id] = r
    texts = {}
    for r in rows:
        want = PARENT.get(r.kind)
        par = by_id.get(r.parent) if r.parent else None
        if want and (par is None or par.kind != want):
            errs.append(f"{r.id}: {r.kind} needs a {want} parent")
            continue
        if not want and r.parent:
            errs.append(f"{r.id}: {r.kind} takes no parent")
        if r.kind in ("TARGET", "VIEW") and r.start >= 0:
            if request[r.start:r.end] != r.text:
                errs.append(f"{r.id}: text at {r.start}:{r.end} is not the row's text")
        if r.kind == "VIEW":
            texts[r.id] = r.text
        if r.kind == "OCCURRENCE":
            view = by_id[by_id[r.parent].parent].text
            span = by_id[r.parent].text.lower()
            if view[r.start:r.end] != r.text or not r.text.lower().startswith(span) or len(r.text) - len(span) > 2:
                errs.append(f"{r.id}: offsets do not give the open point's span in the view")
        if r.kind == "OPEN_POINT" and r.context and r.context not in OPEN_KINDS:
            errs.append(f"{r.id}: kind '{r.context}' is not in the closed list")
        if r.kind == "CHOICE":
            sense = by_id.get(r.text)
            occ = by_id[r.parent]
            if sense is None or sense.kind != "SENSE" or sense.parent != occ.parent:
                errs.append(f"{r.id}: choice is not a listed sense of its own open point")
    seen = {}
    for r in rows:
        if r.kind == "CHOICE":
            if r.parent in seen:
                errs.append(f"{r.parent}: more than one choice for one occurrence")
            seen[r.parent] = r
    by_op = {}
    for r in seen.values():
        by_op.setdefault(by_id[r.parent].parent, []).append(r)
    for op, chs in by_op.items():
        if len({c.text for c in chs}) > 1:
            for c in chs:
                if not c.context.strip():
                    errs.append(f"{c.parent}: span '{by_id[op].text}' is read in more than one sense; each needs a stated context")
    return errs


def dumps(rows):
    return "\n".join(r.dumps() for r in rows) + "\n"


def loads(text, request=""):
    """Parse rows and validate. Raises ValueError listing every problem."""
    rows = [Row.loads(l) for l in text.splitlines() if l.strip() and not l.startswith("#")]
    errs = validate(rows, request)
    if errs:
        raise ValueError("; ".join(errs))
    return rows
