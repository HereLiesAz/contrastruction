"""Fetch fresh Stage 1 targets for a generation run. Standard library only; needs internet (Kaggle: Settings, Internet on).

    python -m contrastruct.targets --out targets.jsonl --hn 200 --gutenberg 340

Hacker News comments come from the HN Algolia API, steered by topic (docs/balance-quotas.md: the thin topics get more
queries). Gutenberg paragraphs come from a short list of public-domain works. Anything that duplicates a seed, a smoke
record or an earlier target is dropped. Third-party licensing is deferred (Az, 2026-12-28); each row records where it came from.
"""
import argparse
import html
import http.client
import json
import random
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

from .util import norm

REPO = Path(__file__).resolve().parent.parent
KNOWN_FILES = ["evals/seeds/stage1_seeds.json", "evals/seeds/enacted_denial.json", "evals/smoke/smoke_001.json", "evals/smoke/smoke_002.json"]
TODAY = time.strftime("%Y-%m-%d")

# topic -> queries. Thin topics (language_meaning, health_environment, work, technology_media) get the most.
HN_QUERIES = {
    "language_meaning": ["what the word means", "that depends on how you define", "technically the definition", "semantics of the word", "literally means", "by definition", "is not a real word", "redefine the term"],
    "health_environment": ["doctors say", "clinical evidence", "climate change argument", "diet claim", "mental health", "vaccine argument", "pollution regulation", "natural is better"],
    "work": ["remote work argument", "productivity claim", "company culture", "hiring bias", "burnout is", "meritocracy", "layoffs are"],
    "technology_media": ["social media is", "privacy is dead", "algorithm decides", "free speech platform", "AI will replace", "open source means"],
    "society_culture": ["culture war", "tradition versus", "art is", "education system", "morality is"],
    "money_markets": ["free market argument", "inflation is", "landlords", "taxes are theft", "capitalism versus"],
    "government_power": ["the government should", "rights versus security", "democracy is", "regulation kills"],
    "character_morals": ["people are inherently", "free will", "good person", "blame the victim"],
}
# (gutenberg id, author, title, topic)
WORKS = [
    (34901, "John Stuart Mill", "On Liberty", "society_culture"), (3300, "Adam Smith", "The Wealth of Nations", "money_markets"),
    (205, "Henry David Thoreau", "Walden, and On The Duty Of Civil Disobedience", "government_power"),
    (833, "Thorstein Veblen", "The Theory of the Leisure Class", "society_culture"), (7370, "John Locke", "Second Treatise of Government", "government_power"),
    (3207, "Thomas Hobbes", "Leviathan", "government_power"), (1228, "Charles Darwin", "On the Origin of Species", "health_environment"),
    (4239, "T. R. Malthus", "An Essay on the Principle of Population", "money_markets"), (5827, "Bertrand Russell", "The Problems of Philosophy", "language_meaning"),
    # added for p6: the p5 run drew 30-33 paragraphs from each of the nine works above, so six authors sat at 5-6% of accepted rows (cap 5%)
    (2944, "Ralph Waldo Emerson", "Essays, First Series", "character_morals"), (4363, "Friedrich Nietzsche", "Beyond Good and Evil", "character_morals"),
    (1232, "Niccol\u00f2 Machiavelli", "The Prince", "government_power"), (3600, "Michel de Montaigne", "Essays of Michel de Montaigne", "character_morals"),
    (815, "Alexis de Tocqueville", "Democracy in America, Volume 1", "society_culture"), (10615, "John Locke", "An Essay Concerning Humane Understanding, Volume 1", "language_meaning"),
    (37090, "Bertrand Russell", "Our Knowledge of the External World", "language_meaning"), (2130, "Thomas More", "Utopia", "society_culture"),
]
MAX_PER_AUTHOR = 24     # paragraphs from any one author; the balance cap is 5% of accepted rows (docs/balance-quotas.md)


def known_texts(files=KNOWN_FILES):
    """Normalised prefixes of every target already in the repo, so a fresh run never repeats one."""
    out = set()
    for f in files:
        p = REPO / f
        if p.exists():
            out |= {norm(r["target"])[:80] for r in json.loads(p.read_text(encoding="utf-8"))["records"]}
    return out


def _get(url, timeout=30):
    req = urllib.request.Request(url, headers={"User-Agent": "contrastruct-targets/0.1"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", "replace")


def clean_hn(raw):
    t = re.sub(r"<p>", "\n\n", html.unescape(raw or ""))
    return " ".join(re.sub(r"<[^>]+>", " ", t).split())


def hn_ok(t, lo=200, hi=1400):
    return lo <= len(t) <= hi and "http" not in t and not t.startswith(">") and len(re.findall(r"[.!?]", t)) >= 2


def paragraphs(book):
    """Body paragraphs of a Gutenberg text: between the START and END markers, prose-like, 250-1300 characters."""
    book = book.replace("\r", "")
    a = re.search(r"\*\*\* ?START OF (THE|THIS) PROJECT GUTENBERG EBOOK[^\n]*\n", book)
    b = re.search(r"\*\*\* ?END OF (THE|THIS) PROJECT GUTENBERG EBOOK", book)
    body = book[a.end():b.start() if b else len(book)] if a else book
    out = []
    for p in re.split(r"\n\s*\n", body):
        t = " ".join(p.split())
        if not 250 <= len(t) <= 1300 or not re.search(r"[.!?\"\u201d]$", t):
            continue
        letters = [c for c in t if c.isalpha()]
        if not letters or sum(c.isupper() for c in letters) / len(letters) > 0.15 or sum(c.isdigit() for c in t) / len(t) > 0.02:
            continue
        if len(re.findall(r"[.!?]", t)) < 2 or re.match(r"(?i)(chapter|book|part|section|\[)", t):
            continue
        out.append(t)
    return out


def hn_targets(n, known, rng, get=_get, per_page=40):
    rows, seen = [], set(known)
    topics = list(HN_QUERIES)
    weights = [3 if t in ("language_meaning", "health_environment") else 2 if t in ("work", "technology_media") else 1 for t in topics]
    attempts = 0
    while len(rows) < n and attempts < n * 6:
        attempts += 1
        topic = rng.choices(topics, weights)[0]
        q = rng.choice(HN_QUERIES[topic])
        url = "https://hn.algolia.com/api/v1/search?" + urllib.parse.urlencode({"query": q, "tags": "comment", "hitsPerPage": per_page, "page": rng.randrange(0, 4)})
        try:
            hits = json.loads(get(url))["hits"]
        except (OSError, ValueError, KeyError, http.client.HTTPException):
            continue
        taken = 0
        for h in hits:
            if taken >= 3:
                break
            t = clean_hn(h.get("comment_text"))
            key = norm(t)[:80]
            if not hn_ok(t) or key in seen:
                continue
            seen.add(key)
            rows.append({"id": "HN%s" % h["objectID"], "kind": "forum_claim", "text": t, "topic": topic,
                         "source": {"author": h.get("author") or "Hacker News commenter", "work": "comment " + h["objectID"],
                                    "url": "https://news.ycombinator.com/item?id=" + h["objectID"], "via": "HN Algolia API",
                                    "license": "commenter copyright; short quotation", "retrieved": TODAY, "query": q}})
            taken += 1
        time.sleep(0.2)
    return rows[:n]


def gutenberg_targets(n, known, rng, get=_get, works=WORKS, max_per_author=MAX_PER_AUTHOR):
    """Up to n paragraphs, spread evenly over the works and never more than `max_per_author` from one author (two works by
    one author share the allowance). Asking for more than the allowance can hold returns fewer than n."""
    per = max(1, min(-(-n // len(works)), max_per_author))
    rows, seen, by_author = [], set(known), {}
    for gid, author, title, topic in works:
        try:
            ps = paragraphs(get("https://www.gutenberg.org/cache/epub/%d/pg%d.txt" % (gid, gid), timeout=60))
        except (OSError, http.client.HTTPException):
            continue
        rng.shuffle(ps)
        k = 0
        for t in ps:
            key = norm(t)[:80]
            if key in seen or by_author.get(author, 0) >= max_per_author:
                continue
            seen.add(key)
            by_author[author] = by_author.get(author, 0) + 1
            rows.append({"id": "G%d-%d" % (gid, k), "kind": "pd_paragraph", "text": t, "topic": topic,
                         "source": {"author": author, "work": title, "url": "https://www.gutenberg.org/ebooks/%d" % gid,
                                    "via": "Project Gutenberg", "license": "public domain", "retrieved": TODAY}})
            k += 1
            if k >= per:
                break
    rng.shuffle(rows)
    return rows[:n]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", required=True)
    ap.add_argument("--hn", type=int, default=200, help="Hacker News comments; keep under 40%% of the run (balance cap on one source pool)")
    ap.add_argument("--gutenberg", type=int, default=340)
    ap.add_argument("--max-per-author", type=int, default=MAX_PER_AUTHOR)
    ap.add_argument("--seed", type=int, default=1)
    a = ap.parse_args(argv)
    rng, known = random.Random(a.seed), known_texts()
    rows = gutenberg_targets(a.gutenberg, known, rng, max_per_author=a.max_per_author)
    known |= {norm(r["text"])[:80] for r in rows}
    rows += hn_targets(a.hn, known, rng)
    rng.shuffle(rows)
    if not rows:
        print("no targets fetched: check that internet is on (Kaggle: Settings, Internet) and that hn.algolia.com and gutenberg.org are reachable", file=sys.stderr)
        return 1
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    print("wrote %d targets to %s" % (len(rows), a.out))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
