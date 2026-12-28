"""Wayback crawler: fetch archived pages as text, then propose quotable candidate passages.

Run where archive.org is reachable (desktop, or a GitHub Action). The cloud container cannot reach it.
Stdlib only. Nothing here decides fit: candidates are `candidate_unreviewed` until a person reads them.

  python3 -m tools.wayback_crawl.crawl fetch  --seeds tools/wayback_crawl/seeds.json --out wayback_out
  python3 -m tools.wayback_crawl.crawl scan   --out wayback_out
  python3 -m tools.wayback_crawl.crawl report --out wayback_out
"""
import argparse, html, json, os, re, sys, time, urllib.parse, urllib.request, urllib.error
from html.parser import HTMLParser

CDX = "https://web.archive.org/cdx/search/cdx"
RAW = "https://web.archive.org/web/{ts}id_/{url}"
MAX_QUOTE_WORDS = 40
UA = "contrastruction-wayback-crawler/0.1 (research; low rate)"

# Cue patterns: where a text tends to name a trusted/assumed meaning or to turn against its own claim.
# They only nominate passages. SIGNIFIED = trust in a meaning that depends on its sign; BETRAYAL = text undercuts that trust.
CUES = {
    "SIGNIFIED": [r"\btaken for granted\b", r"\bgoes without saying\b", r"\bpresuppos\w+", r"\bself-evident\b",
                  r"\bthe (?:very )?(?:word|term) \w+ (?:already|itself)\b", r"\btranscendental signified\b",
                  r"\bpresence of (?:the )?(?:meaning|sense)\b", r"\bwe (?:all )?know what (?:\w+ ){1,3}means\b"],
    "BETRAYAL": [r"\bdespite itself\b", r"\bunwittingly\b", r"\binadvertently\b", r"\bbetray\w*\b",
                 r"\bat odds with (?:itself|its own)\b", r"\bundermin\w+ (?:itself|its own)\b",
                 r"\bsupplement\b", r"\bdiff[eé]rance\b", r"\bthe very (?:thing|term|word) it (?:denies|excludes|rejects)\b"],
}
_CUE_RE = {k: [re.compile(p, re.I) for p in v] for k, v in CUES.items()}


class _Text(HTMLParser):
    SKIP = {"script", "style", "noscript", "head"}
    BLOCK = {"p", "div", "br", "li", "tr", "h1", "h2", "h3", "h4", "h5", "h6", "blockquote", "pre", "table"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out, self.skip = [], 0

    def handle_starttag(self, t, a):
        if t in self.SKIP: self.skip += 1
        if t in self.BLOCK: self.out.append("\n")

    def handle_endtag(self, t):
        if t in self.SKIP and self.skip: self.skip -= 1
        if t in self.BLOCK: self.out.append("\n")

    def handle_data(self, d):
        if not self.skip: self.out.append(d)


def html_to_text(src):
    p = _Text(); p.feed(src)
    t = html.unescape("".join(p.out))
    t = re.sub(r"[ \t\r\f\v\u00a0]+", " ", t)
    return re.sub(r"\n\s*\n+", "\n\n", t).strip()


def _load(p):
    with open(p, encoding="utf-8") as f: return json.load(f)


def _dump(o, p):
    with open(p, "w", encoding="utf-8") as f: json.dump(o, f, indent=1, ensure_ascii=False)


def _get(url, tries=5, pause=4.0):
    """GET with backoff on 429/5xx (archive.org answers 503 'Temporarily Offline' when it is down)."""
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            last = e
            if e.code not in (429, 500, 502, 503, 504): raise
        except urllib.error.URLError as e:
            last = e
        time.sleep(pause * (2 ** i))
    raise RuntimeError(f"gave up on {url}: {last}")


def latest_capture(url, prefix=False, getter=_get):
    """Newest 200 text/html capture per distinct original URL (one for exact seeds, many for prefix seeds)."""
    q = {"url": url + ("*" if prefix else ""), "output": "json", "filter": ["statuscode:200", "mimetype:text/html"],
         "collapse": "urlkey", "fl": "timestamp,original,digest"}
    if not prefix: q["limit"] = "-1"
    qs = urllib.parse.urlencode(q, doseq=True)
    rows = json.loads(getter(f"{CDX}?{qs}") or "[]")
    return [{"timestamp": r[0], "url": r[1], "digest": r[2]} for r in rows[1:]]


def fetch(seeds_path, out, delay=2.0, max_pages=40, getter=_get):
    os.makedirs(os.path.join(out, "pages"), exist_ok=True)
    mpath = os.path.join(out, "manifest.json")
    man = _load(mpath) if os.path.exists(mpath) else {}
    for seed in _load(seeds_path)["seeds"]:
        try:
            caps = latest_capture(seed["url"], seed.get("prefix", False), getter)[:max_pages]
        except Exception as e:
            man[seed["id"]] = {"seed": seed, "error": str(e), "pages": []}; continue
        pages = []
        for i, c in enumerate(caps):
            pid = f"{seed['id']}_{i:03d}"
            fp = os.path.join(out, "pages", pid + ".txt")
            if not os.path.exists(fp):
                time.sleep(delay)
                try:
                    body = getter(RAW.format(ts=c["timestamp"], url=c["url"]))
                except Exception as e:
                    pages.append({"id": pid, **c, "error": str(e)}); continue
                with open(fp, "w", encoding="utf-8") as f: f.write(html_to_text(body))
            pages.append({"id": pid, **c, "file": fp})
        man[seed["id"]] = {"seed": seed, "pages": pages}
    _dump(man, mpath)
    return man


def _sentences(text):
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+(?=[A-Z\"'(\[])|\n\n+", text) if s.strip()]


def candidates(text, max_words=MAX_QUOTE_WORDS):
    """Yield (row, cue, quote). Quote = the cue sentence, or sentence plus the one before, if within max_words."""
    sents = _sentences(text)
    for i, s in enumerate(sents):
        for row, pats in _CUE_RE.items():
            hit = next((p.pattern for p in pats if p.search(s)), None)
            if not hit: continue
            for q in (s, (sents[i - 1] + " " + s) if i else None):
                if q and 6 <= len(q.split()) <= max_words:
                    yield row, hit, q; break


def scan(out):
    man = _load(os.path.join(out, "manifest.json"))
    res, seen = [], set()
    for sid, m in man.items():
        for p in m["pages"]:
            if "file" not in p: continue
            with open(p["file"], encoding="utf-8") as f: text = f.read()
            for row, cue, q in candidates(text):
                if (row, q) in seen: continue
                seen.add((row, q))
                assert q in text  # string-check against fetched text
                res.append({"id": f"W{len(res)+1:04d}", "status": "candidate_unreviewed", "row": row, "cue": cue,
                            "source": sid, "source_type": m["seed"].get("source_type", "unannounced"),
                            "author": m["seed"].get("author", ""), "work": m["seed"].get("work", ""),
                            "locator": f"https://web.archive.org/web/{p['timestamp']}/{p['url']}", "quote": q,
                            "fit": None, "note": "needs human fit call against Derrida's sense; not dissection or reduction"})
    _dump({"_note": "Unreviewed. Quotes <= 40 words, substring-checked against saved page text.", "candidates": res},
          os.path.join(out, "candidates.json"))
    return res


def report(out):
    man = _load(os.path.join(out, "manifest.json"))
    cand = _load(os.path.join(out, "candidates.json"))["candidates"] if os.path.exists(os.path.join(out, "candidates.json")) else []
    lines = ["seed | pages ok | pages failed | seed error"]
    for sid, m in man.items():
        ok = sum("file" in p for p in m["pages"]); bad = len(m["pages"]) - ok
        lines.append(f"{sid} | {ok} | {bad} | {m.get('error','')}")
    for r in ("SIGNIFIED", "BETRAYAL"):
        lines.append(f"candidates {r}: {sum(c['row']==r for c in cand)}")
    print("\n".join(lines)); return lines


def main(argv=None):
    ap = argparse.ArgumentParser(); ap.add_argument("cmd", choices=["fetch", "scan", "report"])
    ap.add_argument("--seeds", default="tools/wayback_crawl/seeds.json"); ap.add_argument("--out", default="wayback_out")
    ap.add_argument("--delay", type=float, default=2.0); ap.add_argument("--max-pages", type=int, default=40)
    a = ap.parse_args(argv)
    {"fetch": lambda: fetch(a.seeds, a.out, a.delay, a.max_pages), "scan": lambda: scan(a.out), "report": lambda: report(a.out)}[a.cmd]()


if __name__ == "__main__":
    sys.exit(main())
