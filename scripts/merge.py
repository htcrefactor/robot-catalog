"""Merge data/parts/*.json into data/robots.json (what the site reads), data/robots.csv (the open-data
download: the same records, one row per robot) and record per-robot history.

Every merge compares each record with the previous data/robots.json and appends field-level
events (old -> new, date, source) to data/history/<id>.json, then rebuilds feed.xml and the
per-maker and per-category Atom feeds under feeds/ (issue #203) through build_feed.write(), and
the weekly digest pages changes.html / changes.ko.html (issue #213) through build_changes.write().
History is additive: a robot's file keeps its past events (newest last, capped at 100) and is
never rewritten from scratch, so a rename, a filled-in spec or a removal stays on record.

Usage: python3 scripts/merge.py [--notes "<what changed>"] [--date YYYY-MM-DD]
--date only exists to make a run reproducible (tests); it defaults to today.
"""
import csv, datetime, glob, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HISTORY_DIR = os.path.join(ROOT, "data", "history")
HISTORY_LIMIT = 100

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from catalog_data import CSV_COLUMNS, csv_row, archive_url_count  # noqa: E402
import id_aliases  # noqa: E402


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def merge():
    robots = {}
    for path in sorted(glob.glob(os.path.join(ROOT, "data", "parts", "*.json"))):
        for r in load(path):
            robots[r["id"]] = r

    built = os.path.join(ROOT, "data", "robots.json")
    previous = {}
    if os.path.exists(built):
        previous = {r["id"]: r for r in load(built).get("robots", [])}
    return robots, previous


def field_changes(old, new):
    """Field-level diff of one record: what a reader would want to see change."""
    changes = []
    for key in sorted(set(old) | set(new)):
        before, after = old.get(key), new.get(key)
        if before == after:
            continue
        changes.append({"field": key, "from": before, "to": after})
    return changes


def source_of(record):
    if record.get("official_url"):
        return record["official_url"]
    sources = record.get("sources") or []
    return sources[0] if sources else None


def record_event(rid, record, event, date):
    """Append one event to data/history/<id>.json, folding a same-day update into the last one."""
    os.makedirs(HISTORY_DIR, exist_ok=True)
    path = os.path.join(HISTORY_DIR, f"{rid}.json")
    data = {}
    if os.path.exists(path):
        data = load(path)
    data["id"] = rid
    if record:
        data["name"] = record.get("name")
        data["manufacturer"] = record.get("manufacturer")
    data["updated"] = date
    events = data.setdefault("events", [])
    last = events[-1] if events else None
    if last and last.get("date") == date and last.get("type") == event["type"] == "updated":
        merged = {c["field"]: c for c in last.get("changes") or []}
        for c in event["changes"]:
            if c["field"] in merged:
                merged[c["field"]]["to"] = c["to"]
                if merged[c["field"]]["from"] == merged[c["field"]]["to"]:
                    del merged[c["field"]]
            else:
                merged[c["field"]] = c
        last["changes"] = list(merged.values())
        if not last["changes"]:
            events.pop()
        if event.get("source"):
            last["source"] = event["source"]
    else:
        events.append(event)
    data["events"] = events[-HISTORY_LIMIT:]
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
        f.write("\n")


def record_changes(robots, previous, date):
    changed = []
    for rid, record in robots.items():
        old = previous.get(rid)
        if old is None:
            event = {"date": date, "type": "added", "source": source_of(record), "changes": []}
        else:
            changes = field_changes(old, record)
            if not changes:
                continue
            event = {"date": date, "type": "updated", "source": source_of(record), "changes": changes}
        record_event(rid, record, event, date)
        changed.append(rid)
    for rid in previous:
        if rid not in robots:
            record_event(rid, None, {"date": date, "type": "removed", "source": None, "changes": []}, date)
            changed.append(rid)
    return changed


def main(argv):
    date = datetime.date.today().isoformat()
    if "--date" in argv:
        date = argv[argv.index("--date") + 1]
        datetime.date.fromisoformat(date)  # fail loudly on a bad date
    robots, previous = merge()
    out = {
        "meta": {
            "version": date.replace("-", "."),
            "updated": date,
            "count": len(robots),
            "license": "CC BY 4.0",
            "license_url": "https://creativecommons.org/licenses/by/4.0/",
            "homepage": "https://htcrefactor.github.io/robot-catalog/data.html",
        },
        "robots": sorted(robots.values(), key=lambda r: (r["category"], r["manufacturer"], r["name"])),
    }
    # history first: it diffs against the previous data/robots.json
    changed = record_changes(robots, previous, date)
    # ID aliases (issue #276): when a record id disappears between snapshots and a record keeps it
    # in its `variants` list, carry the alias old_id -> current_id in data/aliases.json. An
    # existing alias is kept; a removed id with no variant target is reported, never guessed.
    _aliases_old = id_aliases.load(ROOT)
    _aliases, _alias_added, _alias_unresolved = id_aliases.from_merge(
        list(previous.keys()), list(robots.values()), _aliases_old)
    if _aliases != _aliases_old:
        id_aliases.write(ROOT, _aliases)
    for _old, _new in _alias_added:
        print(f"data/aliases.json: {_old} -> {_new}")
    for _old in _alias_unresolved:
        print(f"WARNING: record id {_old} disappeared with no variant target: add an alias to data/aliases.json", file=sys.stderr)
    with open(os.path.join(ROOT, "data", "robots.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    # CSV: UTF-8, comma separated, header row, one row per robot, sorted by id so a
    # rebuild shows only the records that actually changed. The last column counts the
    # archived copies in data/archive.json (issue #167), the sidecar scripts/archive_sources.py writes.
    archive_path = os.path.join(ROOT, "data", "archive.json")
    archive = load(archive_path) if os.path.exists(archive_path) else {}
    with open(os.path.join(ROOT, "data", "robots.csv"), "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(CSV_COLUMNS)
        for r in sorted(robots.values(), key=lambda r: r["id"]):
            w.writerow(csv_row(r, archive_url_count(archive.get(r["id"]))))
    sys.path.insert(0, os.path.join(ROOT, "scripts"))
    import build_feed
    import build_changes
    import build_stale_queue
    import build_api
    import build_parquet
    import build_wikidata
    import build_oembed
    import build_launches
    import build_maker_gaps
    import build_schema
    feed = build_feed.write()
    # the weekly digest pages (issue #213) read the history and robots.json just written
    chg = build_changes.write()
    # the re-verification queue is read from the file just written above
    build_stale_queue.write()
    # the static JSON API (issue #197) is rebuilt from the robots.json just written
    api = build_api.write_all()
    # the Wikidata linkage CSV (issue #250) joins the records with data/wikidata_makers.json
    wd = build_wikidata.write()
    # the static oEmbed responses (issue #254) read the robots.json just written
    ob = build_oembed.write_all(ROOT)
    # the launch calendar pages, ICS feeds and Atom feed (issue #259) read the robots.json just written
    ln = build_launches.write_all(ROOT)
    # the maker spec-gap report (issue #260) reads the robots.json just written
    mg = build_maker_gaps.write_all(ROOT)
    # the published JSON Schema for a robot record (issue #272) reads the robots.json just written
    sch = build_schema.write_all(ROOT)
    print(f"{len(robots)} robots -> data/robots.json, data/robots.csv ({len(CSV_COLUMNS)} columns); {len(changed)} changed, history and feeds updated")
    print(f"data/wikidata_links.csv: {wd['robots']} rows, {wd['qids']} robot QIDs, {wd['maker_qids']} rows with a maker QID ({wd['makers_linked']} makers mapped)")
    print(f"data/api/: {api['files']} files, largest {api['largest']} ({api['largest_bytes']} bytes)")
    print(f"data/oembed/: {ob['files']} files")
    print(f"launches.html + launches.ko.html: {ln['model']['stats']['records']} robots, {ln['model']['stats']['dated']} dated milestone(s) in {ln['model']['stats']['months']} month(s), {ln['model']['stats']['windows']} ship window(s); data/launches.ics + {ln['per_record']} per-robot .ics; launches.xml")
    print(f"data/api/maker-gaps/: {mg['files']} files ({mg['makers']} makers, {mg['gap_fields']} gap field entries), "
          f"makers-gaps.html + makers-gaps.ko.html ({mg['page_bytes']} bytes)")
    print(f"{sch['path']}: {sch['record_fields']} record fields, {sch['spec_fields']} full-spec keys ({sch['bytes']} bytes)")
    # the Parquet export (issue #202) is rebuilt from the same robots.json and data/specs/*.json.
    # PyArrow is a build-only dependency (scripts/requirements.txt); without it the merge still
    # finishes and scripts/validate.py reports the stale export until scripts/build_parquet.py runs.
    try:
        pq = build_parquet.write_all()
        print(f"data/export/: robots.parquet {pq['robots_rows']} rows ({pq['robots_bytes']} bytes), "
              f"robot_specs.parquet {pq['specs_rows']} rows ({pq['specs_bytes']} bytes)")
    except RuntimeError as e:
        print(f"WARNING: data/export/*.parquet not rebuilt: {e}", file=sys.stderr)
    print(f"feeds/: feed.xml + {feed['scoped']} scoped feeds ({feed['makers']} maker, {feed['categories']} category) + feeds/index.json, largest {feed['largest']} ({feed['largest_bytes']} bytes)")
    print(f"changes.html + changes.ko.html: {chg['weeks']} week(s) with changes, {chg['added']} added, {chg['fields']} field changes, {chg['status']} status changes, {chg['moved']} removed or moved")
    print(f"data/aliases.json: {len(_aliases)} alias(es)" + (f", +{len(_alias_added)} added" if _alias_added else ""))


if __name__ == "__main__":
    main(sys.argv[1:])
