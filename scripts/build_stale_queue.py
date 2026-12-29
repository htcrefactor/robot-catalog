#!/usr/bin/env python3
"""Build data/stale_queue.json: the records that need re-checking, oldest first (issue #158).

A record's `last_verified` is the ISO date it was last checked against a maker source. The queue is
a work list, not a ranking: a record with no date has never been dated, so it comes before every
dated record, and the dated ones follow oldest first. Nothing is scored, and a record is never given
a date it was not checked on.

The date the ages are measured from is the merge date already in data/robots.json (meta.updated), so
re-running on unchanged data produces the same file.

A record whose source, image or video link has been dead on two checks in a row (issue #162, from
data/link_health.json) is tagged `reason: dead_source` with the dead links in `dead_links`. A dead
link (404/410) that already has a Wayback snapshot in data/archive.json (issues #167, #263) also
carries its `archive_url`, and the record is placed at the front of the queue: its evidence is kept
and the dead link needs fixing first. The tag changes nothing else: the link is never removed or
replaced here. freshness.html shows the tag as a badge.

  data/stale_queue.json
    meta   reference date, bucket counts overall and per category, the ordering rule, dead count
    queue  every record in queue order: id, name, manufacturer, category, last_verified, age_days,
           and the maker source a checker should open (plus reason/dead_links when a link is dead,
           and archived_snapshot when a 404/410 dead link has an archived copy)

Usage: python3 scripts/build_stale_queue.py
"""
import datetime
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data", "stale_queue.json")
LINK_HEALTH = os.path.join(ROOT, "data", "link_health.json")
ARCHIVE = os.path.join(ROOT, "data", "archive.json")
DEAD_AFTER = 2          # matches scripts/check_links.py: dead on two checks in a row
DEAD_CODES = (404, 410)  # the answers that make a live source dead (scripts/check_links.py)

# Age buckets the site shows. <30 days is recent, 30-90 is due, >90 is overdue; a record with no
# date has never been checked against a maker source and is counted separately.
BUCKETS = [("lt30", "under 30 days"), ("d30_90", "30 to 90 days"), ("gt90", "over 90 days"),
           ("never", "never checked")]
ORDER_RULE = ("Work queue, not a ranking: records whose live source answered 404/410 and already "
              "have a Wayback snapshot come first (issue #263: the evidence is kept and the dead link "
              "needs fixing), then records with no last_verified date (they have never been dated), "
              "then the oldest check date; ties are broken by id so the file is stable. No score and "
              "no rating.")


def load():
    with open(os.path.join(ROOT, "data", "robots.json"), encoding="utf-8") as f:
        return json.load(f)


def load_dead():
    """Records with a link dead on the last DEAD_AFTER checks, from data/link_health.json."""
    try:
        with open(LINK_HEALTH, encoding="utf-8") as f:
            doc = json.load(f)
    except (OSError, ValueError):
        return {}
    threshold = (doc.get("_meta") or {}).get("dead_after") or DEAD_AFTER
    dead = {}
    for rid, entries in doc.items():
        if rid == "_meta" or not isinstance(entries, list):
            continue
        links = [e for e in entries
                 if isinstance(e, dict) and e.get("status") == "dead"
                 and (e.get("consecutive_failures") or 0) >= threshold]
        if links:
            dead[rid] = links
    return dead


def load_archived():
    """Robot id -> {URL: Wayback archive_url} from data/archive.json (issues #167, #263). Only URLs
    that carry a confirmed snapshot are returned, so a missing key means no archived copy."""
    try:
        with open(ARCHIVE, encoding="utf-8") as f:
            doc = json.load(f)
    except (OSError, ValueError):
        return {}
    out = {}
    for rid, entry in doc.items():
        if rid == "_meta" or not isinstance(entry, dict):
            continue
        urls = {}
        for kind in ("sources", "documents"):
            for e in entry.get(kind) or []:
                if isinstance(e, dict) and e.get("url") and e.get("archive_url"):
                    urls[e["url"]] = e["archive_url"]
        if urls:
            out[rid] = urls
    return out


def bucket(age_days):
    if age_days is None:
        return "never"
    if age_days < 30:
        return "lt30"
    if age_days <= 90:
        return "d30_90"
    return "gt90"


def age_on(reference, last_verified):
    """Days between the reference date and a record's check date; None when it has no date."""
    if not last_verified:
        return None
    try:
        days = (datetime.date.fromisoformat(reference) - datetime.date.fromisoformat(last_verified)).days
    except (TypeError, ValueError):
        return None
    return max(days, 0)


def maker_source(record):
    """The maker link a verifier should open: the record's own page, else its first source."""
    if record.get("official_url"):
        return record["official_url"]
    sources = record.get("sources") or []
    return sources[0] if sources else None


def build(data, dead=None, archived=None):
    """The whole stale_queue.json document for a data/robots.json payload. `dead` (link_health
    dead links) and `archived` (archive.json snapshots) default to the files on disk; tests pass
    synthetic maps."""
    robots = data.get("robots") or []
    reference = (data.get("meta") or {}).get("updated") or datetime.date.today().isoformat()
    dead = load_dead() if dead is None else dead
    archived = load_archived() if archived is None else archived

    queue = []
    totals = {k: 0 for k, _ in BUCKETS}
    by_category = {}
    for r in robots:
        days = age_on(reference, r.get("last_verified"))
        b = bucket(days)
        totals[b] += 1
        cat = r.get("category") or "Misc"
        c = by_category.setdefault(cat, dict({k: 0 for k, _ in BUCKETS}, total=0))
        c[b] += 1
        c["total"] += 1
        entry = {
            "id": r.get("id"),
            "name": r.get("name"),
            "manufacturer": r.get("manufacturer"),
            "category": cat,
            "last_verified": r.get("last_verified"),
            "age_days": days,
            "source": maker_source(r),
        }
        links = dead.get(r.get("id"))
        if links:
            snaps = archived.get(r.get("id")) or {}
            dead_links, snapshot = [], None
            for e in links:
                answer = e.get("http_status")
                item = {"url": e.get("url"), "field": e.get("field"),
                        "consecutive_failures": e.get("consecutive_failures")}
                if answer is not None:
                    item["http_status"] = answer
                snap = snaps.get(e.get("url"))
                if snap and (answer in DEAD_CODES or answer is None):
                    item["archive_url"] = snap
                    snapshot = snapshot or snap
                dead_links.append(item)
            entry["reason"] = "dead_source"
            entry["dead_links"] = dead_links
            if snapshot:
                entry["archived_snapshot"] = snapshot
        queue.append(entry)

    # issue #263: a 404/410 dead source that already has a Wayback snapshot comes first (its
    # evidence is kept and the link needs fixing); then never-dated (oldest by definition), then
    # oldest check date; id keeps the order stable.
    queue.sort(key=lambda e: (0 if e.get("archived_snapshot") else 1,
                              0 if e["age_days"] is None else 1,
                              e["age_days"] if e["age_days"] is not None else 0,
                              e["id"] or ""))

    dated = [e["last_verified"] for e in queue if e["last_verified"]]
    return {
        "meta": {
            "generated": reference,
            "reference_date": reference,
            "total": len(queue),
            "buckets": totals,
            "never_checked": totals["never"],
            "dated": len(dated),
            "oldest_verified": min(dated) if dated else None,
            "newest_verified": max(dated) if dated else None,
            "by_category": {k: by_category[k] for k in sorted(by_category)},
            "queue_length": len(queue),
            "dead_source": len(dead),
            "dead_source_archived": sum(1 for e in queue if e.get("archived_snapshot")),
            "dead_after": DEAD_AFTER,
            "order": ORDER_RULE,
            "note": ("last_verified records the date a record was checked against a maker source. "
                     "It is never backfilled: a record without a date has simply not been dated yet. "
                     "dead_source marks a record whose own link has been dead on two checks in a "
                     "row (data/link_health.json); the link is shown, never replaced here. A 404/410 "
                     "dead link with a Wayback snapshot in data/archive.json is listed first with "
                     "archived_snapshot and the snapshot URL."),
        },
        "queue": queue,
    }


def write():
    doc = build(load())
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        json.dump(doc, f, ensure_ascii=False, indent=1)
        f.write("\n")
    m = doc["meta"]
    print(f"data/stale_queue.json: {m['total']} records ({m['dated']} dated, "
          f"{m['never_checked']} never checked, {m['dead_source']} with a dead link) -> {m['buckets']}")
    return doc


if __name__ == "__main__":
    sys.exit(0 if write() else 0)
