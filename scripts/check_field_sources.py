#!/usr/bin/env python3
"""Warning-only CI check: a changed spec value ships with its field source (issue #222, task 6).

When a pull request changes or adds a spec value in `data/parts/*.json`, the same field should
have an entry (added or updated) in `data/field_sources/<id>.json`. Until the rule is promoted to
an error (one week after the issue lands), this check only prints `WARN:` lines and exits 0.

The comparison is record-level, not line-level: the base branch's `data/parts/*.json` and
`data/field_sources/*.json` are read with `git show <base>:<path>`, the current working tree is the
head, and every spec field in `SPEC_FIELDS` whose non-null value differs (or is newly filled) is
reported unless the field's entry in `data/field_sources/<id>.json` is present and differs from the
base entry.

CI calls it from scripts/validate.py when `GITHUB_BASE_REF` is set (the pull_request event), and
`snapshots/validate.workflow.yml` carries the same step for the workflow owner to copy.

Usage: python3 scripts/check_field_sources.py [--base origin/main]
"""
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import field_sources as fs  # noqa: E402

PARTS_DIR = ("data", "parts")
FS_DIR = ("data", "field_sources")


def _git(root, *args):
    try:
        p = subprocess.run(["git"] + list(args), cwd=root, capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.SubprocessError):
        return None
    return p.stdout if p.returncode == 0 else None


def _git_json(root, ref, path):
    out = _git(root, "show", f"{ref}:{path}")
    if out is None:
        return None
    try:
        return json.loads(out)
    except ValueError:
        return None


def _records_from(data):
    return {r["id"]: r for r in (data or []) if isinstance(r, dict) and r.get("id")}


def load_head(root=ROOT):
    """Records and field_sources docs from the working tree."""
    records = {}
    parts = os.path.join(root, *PARTS_DIR)
    if os.path.isdir(parts):
        for name in sorted(os.listdir(parts)):
            if name.endswith(".json"):
                with open(os.path.join(parts, name), encoding="utf-8") as f:
                    records.update(_records_from(json.load(f)))
    return records, fs.load_docs(root)


def load_base(root, base):
    """Records and field_sources docs of the base ref, through git; None when git cannot read it."""
    tree = _git(root, "ls-tree", "-r", "--name-only", base, "--", "data/parts", "data/field_sources")
    if tree is None:
        return None, None
    records, docs = {}, {}
    for path in tree.splitlines():
        if path.startswith("data/parts/") and path.endswith(".json"):
            records.update(_records_from(_git_json(root, base, path) or []))
        elif path.startswith("data/field_sources/") and path.endswith(".json"):
            rid = os.path.basename(path)[:-5]
            doc = _git_json(root, base, path)
            if doc is not None:
                docs[rid] = doc
    return records, docs


def compare(base_records, head_records, base_docs, head_docs):
    """Warnings for every spec value added or changed without a new/updated field source."""
    warnings = []
    for rid in sorted(set(base_records) | set(head_records)):
        old = base_records.get(rid) or {}
        new = head_records.get(rid) or {}
        for field in fs.SPEC_FIELDS:
            before, after = old.get(field), new.get(field)
            if before == after or not fs.has_value(after):
                continue
            entry = ((head_docs.get(rid) or {}).get("fields") or {}).get(field)
            if not isinstance(entry, dict) or not entry.get("url"):
                warnings.append(f"{rid}: spec value {field} changed without an entry for {field} "
                                f"in data/field_sources/{rid}.json")
                continue
            old_entry = ((base_docs.get(rid) or {}).get("fields") or {}).get(field)
            if entry == old_entry:
                warnings.append(f"{rid}: spec value {field} changed but data/field_sources/{rid}.json "
                                f"was not updated for {field}")
    return warnings


def main(argv):
    base = None
    if "--base" in argv:
        base = argv[argv.index("--base") + 1]
    if not base:
        env = os.environ.get("GITHUB_BASE_REF")
        base = ("origin/" + env) if env else "origin/main"
    head_records, head_docs = load_head(ROOT)
    base_records, base_docs = load_base(ROOT, base)
    if base_records is None:
        print(f"field_sources check: base ref {base!r} is not readable here — skipped (warning only)")
        return 0
    warnings = compare(base_records, head_records, base_docs, head_docs)
    for w in warnings[:200]:
        print("WARN:", w)
    if len(warnings) > 200:
        print(f"WARN: … and {len(warnings) - 200} more")
    print(f"field_sources check: {len(warnings)} warning(s) — a changed spec value should ship with "
          f"its field source (warning only for now)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
