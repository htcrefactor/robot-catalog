#!/usr/bin/env python3
"""Migrate existing group-level source URLs onto per-spec field sources (issue #222, task 3).

Records already carry a few single URLs for a whole group of spec values: `compute_source`,
`safety_source`, `terrain_source`, `ros_source`, `api_source` and `image_source` (issues #166,
#186, #192). This script copies each such URL onto every non-null spec field in its group in
`data/field_sources/<id>.json`, marked `"migrated": true` and with the locator saying it is a
group-level URL rather than a field-level confirmation.

What it deliberately does NOT do:
- A record's single record-level `sources` URL is never attributed to any field: a single URL
  covering a whole record is not evidence for one value. Those are left to the data batches.
- `data_source` is an attribution text (the record's third-party open-data note), never a URL,
  so there is nothing to copy.
- An existing field entry is never overwritten: a batch that already linked the field keeps its
  entry, and the script is idempotent (a second run adds nothing).

Usage: python3 scripts/migrate_field_sources.py [--date YYYY-MM-DD]
"""
import datetime
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import field_sources as fs  # noqa: E402


def load_parts(root=ROOT):
    robots = {}
    for name in sorted(os.listdir(os.path.join(root, "data", "parts"))):
        if not name.endswith(".json"):
            continue
        with open(os.path.join(root, "data", "parts", name), encoding="utf-8") as f:
            for r in json.load(f):
                robots[r["id"]] = r
    return robots


def load_archive(root=ROOT):
    path = os.path.join(root, "data", "archive.json")
    if not os.path.exists(path):
        return {}
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def archive_of(archive, rid, url):
    """The Wayback copy of `url` when data/archive.json already holds one for this robot."""
    entry = archive.get(rid) or {}
    for kind in ("sources", "documents"):
        for item in entry.get(kind) or []:
            if isinstance(item, dict) and item.get("url") == url and item.get("archive_url"):
                return item["archive_url"]
    return None


def migrate(date=None, root=ROOT, dry_run=False):
    """Write the migrated entries under data/field_sources/. Returns a stats dict."""
    date = date or datetime.date.today().isoformat()
    datetime.date.fromisoformat(date)
    robots = load_parts(root)
    archive = load_archive(root)
    out_dir = os.path.join(root, *fs.DIR)
    stats = {"files_written": 0, "fields_added": 0, "fields_kept": 0, "by_group": {},
             "records_with_fields": 0}

    for rid in sorted(robots):
        rec = robots[rid]
        path = os.path.join(out_dir, f"{rid}.json")
        doc = {}
        if os.path.exists(path):
            with open(path, encoding="utf-8") as f:
                doc = json.load(f)
        fields = dict(doc.get("fields") or {})
        before = len(fields)
        added_for_record = 0
        for src_field, group in fs.GROUP_FIELDS.items():
            url = rec.get(src_field)
            # Only an https URL can be a field source (schema rule); an older http group URL is
            # left for a data batch to re-confirm on an https maker page rather than rewritten here.
            if not (isinstance(url, str) and url.startswith("https://")):
                continue
            for field in group:
                if not fs.has_value(rec.get(field)) or field not in fs.SPEC_FIELD_SET:
                    continue
                if field in fields:
                    stats["fields_kept"] += 1
                    continue
                entry = {"url": url,
                         "locator": f"Group-level source ({src_field}); field-level locator not verified",
                         "checked": date,
                         "migrated": True}
                arch = archive_of(archive, rid, url)
                if arch:
                    entry["archive"] = arch
                fields[field] = entry
                stats["fields_added"] += 1
                added_for_record += 1
                stats["by_group"][src_field] = stats["by_group"].get(src_field, 0) + 1
        if added_for_record:
            ordered = {f: fields[f] for f in fs.SPEC_FIELDS if f in fields}
            doc = {"id": rid, "fields": ordered}
            if not dry_run:
                os.makedirs(out_dir, exist_ok=True)
                with open(path, "w", encoding="utf-8", newline="\n") as f:
                    json.dump(doc, f, ensure_ascii=False, indent=1)
                    f.write("\n")
            stats["files_written"] += 1
        if len(fields) > 0:
            stats["records_with_fields"] += 1
    return stats


def main(argv):
    date = None
    dry = "--dry-run" in argv
    if "--date" in argv:
        date = argv[argv.index("--date") + 1]
    s = migrate(date, dry_run=dry)
    print(f"field_sources migration: {s['files_written']} file(s) written, {s['fields_added']} field(s) added, "
          f"{s['fields_kept']} existing kept, {s['records_with_fields']} record(s) with field sources; "
          f"by group {s['by_group']}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
