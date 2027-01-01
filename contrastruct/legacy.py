"""Legacy (p5/p6) data. Records made before prompt p7 have no `entendre` and no deferral fields in `differance`, and their
`second.undermines` was a choice. They are kept byte for byte, never rewritten or regenerated; they are marked, not changed.

  is_legacy(row)     True for a record or a container ({'record': {...}}) that is not schema p7.
  build_manifest()   the files, counts, prompt versions and sha256 of the legacy data, written to legacy.json at the repo root.
  verify()           True if every listed file still has its recorded sha256 (so 'intact' is checkable).

CLI: python -m contrastruct.legacy --write | --check
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "legacy.json"
FILES = ("accepted.jsonl", "rejected.jsonl", "attempts.jsonl", "heldout/accepted.jsonl", "heldout/rejected.jsonl", "heldout/attempts.jsonl")
NOTE = ("Produced with prompt p5/p6, before p7 (docs/differance-p7.md). Kept intact: no entendre, no deferral fields, and `undermines` was a choice "
        "(94% hierarchy, 6% reading). Not for training under the p7 schema; regenerate with p7 when approved.")


def is_legacy(row):
    rec = row["record"] if isinstance(row, dict) and "record" in row else row
    return not (isinstance(rec, dict) and rec.get("schema") == "p7")


def _sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def build_manifest(root=ROOT):
    files = {}
    for rel in FILES:
        p = Path(root) / rel
        if not p.is_file():
            continue
        rows = [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()]
        versions = sorted({str((r.get("teacher") or {}).get("prompt_version") or r.get("prompt_version") or "unrecorded") for r in rows})
        files[rel] = {"rows": len(rows), "legacy_rows": sum(is_legacy(r) for r in rows), "prompt_versions": versions, "sha256": _sha(p)}
    return {"note": NOTE, "files": files}


def verify(root=ROOT, manifest=None):
    m = manifest or json.loads(Path(root, "legacy.json").read_text(encoding="utf-8"))
    return all(_sha(Path(root) / rel) == v["sha256"] for rel, v in m["files"].items())


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--write", action="store_true", help="write legacy.json")
    g.add_argument("--check", action="store_true", help="check the files still match legacy.json")
    a = ap.parse_args(argv)
    if a.write:
        MANIFEST.write_text(json.dumps(build_manifest(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print("wrote", MANIFEST)
        return 0
    ok = verify()
    print("legacy data intact" if ok else "legacy data CHANGED")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
