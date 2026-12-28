# Wayback crawler

Fetches archived pages as text and nominates quotable passages for the catalog rows SIGNIFIED (an unquestioned, weight-trusted signified that depends on its sign) and BETRAYAL (where the author betrays that trust).

~~~
python3 -m tools.wayback_crawl.crawl fetch  --seeds tools/wayback_crawl/seeds.json --out wayback_out
python3 -m tools.wayback_crawl.crawl scan   --out wayback_out
python3 -m tools.wayback_crawl.crawl report --out wayback_out
~~~

- Run where archive.org is reachable. The cloud container is blocked; the desktop works for the CDX index. On 2026-12-28 page bodies returned 503 "Temporarily Offline"; `fetch` backs off and retries, and records per-page errors in `manifest.json`.
- Stdlib only. Offline test: `tests/test_wayback_crawl.py`.
- `scan` only nominates. Cue patterns (`CUES`) are lexical, so most candidates will be misses. Every row is `candidate_unreviewed` with `fit: null`; a person or reviewing session makes the fit call against Derrida's sense (deconstruction is not dissection, reduction or destruction) and sets source type before anything enters `evals/pairs/catalog.json`.
- Quotes are at most 40 words and substring-checked against the saved page text. Archive content is not stored in the repo; `wayback_out/` is not committed.
- `seeds.json` entries are unverified starting points; replace placeholders after checking the CDX index.
