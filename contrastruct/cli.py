"""contrastruct "<text>": run the procedure on a request and print the revised answer.

Exit codes: 0 ok (or gate skip), 1 mechanical checks failed, 2 a skill failure was logged (FAIL_*), 3 backend or
configuration error, 4 usage error. The answer is printed in every case except 3 and 4: there is no decline outcome.
"""
import argparse
import json
import sys

from . import __version__
from .backends import BackendError, make_backend
from .otherwise import Otherwise, find_dir
from .pipeline import Pipeline


def build_parser():
    p = argparse.ArgumentParser(prog="contrastruct", description=__doc__.split("\n\n")[0])
    p.add_argument("text", nargs="?", help="the request; omit or '-' to read stdin")
    p.add_argument("--backend", default="anthropic", choices=["anthropic", "openai", "replay"])
    p.add_argument("--script", help="replay backend: JSON file of canned replies")
    p.add_argument("--otherwise-dir", help="checkout or unpacked skill of HereLiesAz/otherwise (default: $OTHERWISE_DIR)")
    p.add_argument("--no-otherwise", action="store_true", help="ignore Otherwise even if configured")
    p.add_argument("--frames", action="store_true", help="when widening, add Otherwise context frames (experimental, unproven)")
    p.add_argument("--two-pass", action="store_true", help="long input: read the whole text first, then passage by passage, and test C4 over the whole text")
    p.add_argument("--deconstruct-only", action="store_true", help="Stage 1: run the deconstruction steps on the text as given and print the record (JSON); no draft, own text or contrastruction")
    p.add_argument("--party", help="another party is involved: describe them; enables step 14 (honest engagement)")
    p.add_argument("--retries", type=int, default=2, help="re-asks per step after a rejected reply (default 2)")
    p.add_argument("--max-assignments", type=int, default=3, help="agreeable-reading attempts before FAIL_NO_READING (default 3)")
    p.add_argument("--failure-log", default="contrastruct-failures.jsonl", help="JSONL file for logged skill failures")
    p.add_argument("--record", help="write the reasoning record (JSON) here")
    p.add_argument("--trace", help="write the full step trace (prompts, raw replies, rejections) here")
    p.add_argument("--json", action="store_true", help="print {answer, record, status, failure, checker_fails} as JSON")
    p.add_argument("--visible", action="store_true", help="print the two readings and open points before the answer")
    p.add_argument("--version", action="version", version=f"contrastruct {__version__}")
    return p


def main(argv=None, out=None, err=None, stdin=None):
    out, err, stdin = out or sys.stdout, err or sys.stderr, stdin or sys.stdin
    try:
        args = build_parser().parse_args(argv)
    except SystemExit as e:
        return 4 if e.code else 0
    text = args.text if args.text not in (None, "-") else stdin.read()
    if not text.strip():
        print("contrastruct: no input", file=err)
        return 4
    ow = None
    if not args.no_otherwise:
        d = find_dir(args.otherwise_dir)
        if d:
            ow = Otherwise(d)
        elif args.otherwise_dir:
            print(f"contrastruct: no Otherwise data under {args.otherwise_dir} (need data/swow/edges.tsv); continuing without", file=err)
    if args.frames and ow is None:
        print("contrastruct: --frames needs Otherwise; continuing without frames", file=err)
    try:
        backend = make_backend(args.backend, args.script)
        pipe = Pipeline(backend, ow, max_retries=args.retries, max_assignments=args.max_assignments, use_frames=args.frames,
                       party=args.party, failure_log=args.failure_log, two_pass=args.two_pass)
        res = pipe.deconstruct(text) if args.deconstruct_only else pipe.run(text)
    except BackendError as e:
        print(f"contrastruct: {e}", file=err)
        return 3
    if args.record:
        with open(args.record, "w", encoding="utf-8") as f:
            json.dump(res.record, f, indent=2, ensure_ascii=False)
    if args.trace:
        with open(args.trace, "w", encoding="utf-8") as f:
            json.dump(res.trace, f, indent=2, ensure_ascii=False)
    if args.json:
        json.dump({"answer": res.answer, "status": res.status, "failure": res.failure, "checker_fails": res.checker_fails,
                   "record": res.record}, out, indent=2, ensure_ascii=False)
        out.write("\n")
    else:
        if args.visible and res.record.get("second_reading"):
            r = res.record
            out.write(f"FIRST READING: {r.get('reading', '')}\nSECOND READING: {r['second_reading']['text']}\n"
                      f"RESIDUE: {r.get('residue', '')}\n")
            for p in r.get("open_points", []):
                out.write(f"OPEN: \"{p['span']}\" = " + " / ".join(p["senses"]) + "\n")
            out.write(f"AGREEABLE READING: {r.get('assignment', '')}\n\n")
        out.write(res.answer + "\n")
    for m in res.checker_fails:
        print("FAIL:", m, file=err)
    if res.failure:
        print(f"SKILL-FAILURE: {res.failure} (logged to {args.failure_log})", file=err)
    return res.exit_code
