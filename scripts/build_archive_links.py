#!/usr/bin/env python3
"""Build Wayback archive links for the official source URLs in a record (issue #263).

Every spec links to a maker page, and maker pages move or vanish (product pages get replaced at
each launch). For every URL a record publishes in `sources` (and its `official_url`), this script
asks the Wayback Availability API (`https://archive.org/wayback/available?url=...`) whether the
Internet Archive already holds a copy, and stores the confirmed snapshot in the sidecar file
`data/archive.json`, keyed by robot id:

    "unitree-go2-pro": {
      "sources": [{"url": "https://www.unitree.com/go2",
                   "archive_url": "https://web.archive.org/web/20261221094223/https://www.unitree.com/go2",
                   "archived_at": "2026-12-21", "snapshot_status": "200",
                   "checked": "2026-12-30", "method": "available"}],
      "documents": []
    }

`data/archive.json` is the sidecar issue #167 introduced for the same evidence (one
`url -> archive_url` entry per source URL and spec-sheet document, keyed by id). This script writes
the same sidecar — there is no second `data/source_archives.json` — so the robot page, `md/<id>.md`,
`data/robots.csv` (`archive_url_count`) and `scripts/validate.py` keep reading one file.

Rules (issue #263):
  * Availability API only — no Save Page Now call. A URL the archive has no snapshot of is left
    unlisted (never written as a broken link), and a failed lookup never overwrites or removes an
    existing entry.
  * Polite: at most one request per second to archive.org (`--rate` is clamped to >= 1.0).
  * Resumable and idempotent: `data/archive.json` is rewritten after every record, a URL that
    already has an `archive_url` is skipped (`--force` re-checks it), and a URL archived for
    another record is reused without a network call (`method: cached`).
  * Evidence only: this script writes only `data/archive.json` and never changes a record, a
    source URL or a spec value. Only the record's own source URLs are archived.

`--oldest N` (default 100) selects the records with the oldest `last_verified` date — never-dated
records first, then the oldest date, ties by id (the same order as `data/stale_queue.json`).
`archived_at` is the snapshot's day in Asia/Seoul; `checked` is the day this script looked it up.

Usage:
  python3 scripts/build_archive_links.py                    # the 100 oldest-verified records
  python3 scripts/build_archive_links.py --oldest 100 --limit 50
  python3 scripts/build_archive_links.py --id unitree-go2-pro
  python3 scripts/build_archive_links.py --all           # every record, by id
  python3 scripts/build_archive_links.py --coverage       # report coverage, no network
  python3 scripts/build_archive_links.py --dry-run
"""
import argparse
import datetime
import json
import os
import re
import sys
import time
import urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import archive_sources  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARCHIVE_PATH = archive_sources.ARCHIVE_PATH
AVAILABILITY = archive_sources.AVAILABILITY
KINDS = archive_sources.KINDS
DEFAULT_OLDEST = 100
MIN_RATE = 1.0            # issue #263: no more than one request per second to archive.org
NO_SNAPSHOT = "no snapshot (Availability API returned none)"
TOOL = "scripts/build_archive_links.py"


def load(path, default=None):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return default


def source_urls(record):
    """Every URL the record publishes as a source — `official_url` first, then `sources` — in
    record order, without repeats. Only http(s) URLs are kept."""
    out, seen = [], set()
    for u in [record.get("official_url")] + list(record.get("sources") or []):
        if isinstance(u, str) and u.startswith(("http://", "https://")) and u not in seen:
            seen.add(u)
            out.append(u)
    return out


def oldest_ids(robots, n=DEFAULT_OLDEST):
    """The n records with the oldest verification date: never-dated first, then oldest
    `last_verified`, ties by id (scripts/build_stale_queue.py order)."""
    ordered = sorted((r for r in robots if r.get("id")),
                     key=lambda r: (r.get("last_verified") or "", r["id"]))
    return [r["id"] for r in ordered[:n]] if n else [r["id"] for r in ordered]


def limit_rate(rate):
    """Requests per second may never exceed one (issue #263); a smaller --rate is raised to 1.0."""
    try:
        value = float(rate)
    except (TypeError, ValueError):
        value = MIN_RATE
    return max(MIN_RATE, value)


def snapshot_of(url, limiter, timeout, cache):
    """One source URL -> (archive entry or None, failure reason or None).

    Availability API only. A URL already archived elsewhere in the sidecar is reused from `cache`
    without a network call, and a URL that is itself a Wayback memento is its own archived copy.
    """
    m = re.match(r"https?://web\.archive\.org/web/(\d{14})/", url)
    if m:
        return archive_sources.entry(url, m.group(1), "200", "cached"), None
    if url in cache:
        e = dict(cache[url])
        e["checked"] = archive_sources.today()
        e["method"] = "cached"
        return e, None
    status, text, final = archive_sources.request(
        AVAILABILITY + urllib.parse.quote(url, safe=""), limiter, timeout)
    found = archive_sources.parse_availability(text)
    if not found:
        return None, NO_SNAPSHOT
    return archive_sources.entry(url, found[0], found[1] or "200", "available"), None


def entry_problems(rid, entry, record):
    """The issue #263 rules for one record's `data/archive.json` entry: every `sources` entry's
    URL must be a URL the record publishes (`sources`, or its `official_url`), and its snapshot
    must be an https Wayback URL. Structural checks stay in scripts/validate.py."""
    problems = []
    if not isinstance(entry, dict) or not isinstance(record, dict):
        return problems
    allowed = set(u for u in (record.get("sources") or []) if isinstance(u, str))
    off = record.get("official_url")
    if isinstance(off, str):
        allowed.add(off)
    items = entry.get("sources")
    if items is not None and not isinstance(items, list):
        return problems
    for n, e in enumerate(items or []):
        if not isinstance(e, dict):
            continue
        u = e.get("url")
        if isinstance(u, str) and u not in allowed:
            problems.append(
                f"data/archive.json: {rid}.sources[{n}]: url {u} is not in the record's sources "
                f"(issue #263: only the record's own source URLs are archived)")
        a = e.get("archive_url")
        if not (isinstance(a, str) and a.startswith("https://web.archive.org/web/")):
            problems.append(
                f"data/archive.json: {rid}.sources[{n}]: archive_url must be an https Wayback URL "
                f"(issue #263: https://web.archive.org/web/…)")
    return problems


def coverage(robots, archive, n=DEFAULT_OLDEST):
    """How many of the n oldest-verified records (and their source URLs) have a snapshot."""
    by_id = {r["id"]: r for r in robots}
    written = {k: v for k, v in (archive or {}).items() if k != "_meta"}
    ids = oldest_ids(robots, n)
    with_sources = [i for i in ids if i in by_id and source_urls(by_id[i])]
    covered, urls, archived_urls = [], 0, 0
    for rid in with_sources:
        have = {e.get("url"): e.get("archive_url")
                for e in ((written.get(rid) or {}).get("sources") or [])
                if isinstance(e, dict) and e.get("archive_url")}
        got = [u for u in source_urls(by_id[rid]) if u in have]
        urls += len(source_urls(by_id[rid]))
        archived_urls += len(got)
        if got:
            covered.append(rid)
    return {
        "scope": "oldest %d records by last_verified (never-dated first, then oldest date, ties by id)" % n,
        "records": len(ids),
        "records_with_sources": len(with_sources),
        "records_covered": len(covered),
        "records_missing": sorted(set(with_sources) - set(covered)),
        "source_urls": urls,
        "source_urls_archived": archived_urls,
    }


def meta_block(archive, ids, started, stats, failed, no_snapshot, args, complete):
    written = {k: v for k, v in archive.items() if k != "_meta"}
    entries = sum(len(v.get(kind) or []) for v in written.values() for kind in KINDS)
    robots = load(os.path.join(ROOT, "data", "robots.json"), {"robots": []}).get("robots") or []
    return {
        "generated": archive_sources.today(),
        "tool": "scripts/archive_sources.py + " + TOOL,
        "archive": "Wayback Machine (Internet Archive)",
        "apis": [AVAILABILITY],
        "rate_limit": "at most one request per second to archive.org; Availability API only",
        "records": len(written),
        "entries": entries,
        "note": ("One entry per source URL and spec-sheet document an archived snapshot was found for, "
                 "keyed by robot id. An archived copy is evidence beside the maker's own link: no record, "
                 "source URL or spec value is changed by it, and a failed lookup never removes an entry. "
                 "scripts/build_archive_links.py (issue #263) writes the source-URL snapshots through the "
                 "Availability API only; scripts/archive_sources.py (issue #167) also captures documents."),
        "last_run": {
            "tool": TOOL,
            "started": started.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "finished": None if not complete else datetime.datetime.now(
                datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "records_selected": len(ids),
            "urls_attempted": stats["urls"],
            "available": stats.get("available", 0),
            "saved": 0,
            "cached": stats.get("cached", 0),
            "skipped_existing": stats["skipped_existing"],
            "failed": stats["failed"],
            "failed_urls": failed[:200],
            "no_snapshot": stats.get("no_snapshot", 0),
            "no_snapshot_urls": no_snapshot[:200],
            "save_enabled": False,
            "coverage": coverage(robots, archive, DEFAULT_OLDEST),
        },
    }


def finish(archive, ids, started, stats, failed, no_snapshot, args, complete):
    meta = meta_block(archive, ids, started, stats, failed, no_snapshot, args, complete=complete)
    archive_sources.write_archive(archive, meta)
    print("%d record(s) in data/archive.json, %d entr(ies); this run: %d URL(s), %d available, "
          "%d cached, %d no snapshot, %d failed, %d already archived"
          % (meta["records"], meta["entries"], stats["urls"], stats.get("available", 0),
             stats.get("cached", 0), stats.get("no_snapshot", 0), stats["failed"],
             stats["skipped_existing"]))
    return 0


def main(argv):
    p = argparse.ArgumentParser(
        description="Store Wayback archive links for the source URLs in data/archive.json (issue #263).")
    p.add_argument("--oldest", type=int, default=DEFAULT_OLDEST,
                   help="work on this many records, oldest check date first (never-dated come first; "
                        "default %d; 0 = every record in id order)" % DEFAULT_OLDEST)
    p.add_argument("--all", action="store_true", help="every record, in id order (same as --oldest 0)")
    p.add_argument("--id", action="append", default=[],
                   help="a robot id (or comma-separated ids) to work on; repeatable")
    p.add_argument("--limit", type=int, default=0, help="at most this many URLs attempted in this run")
    p.add_argument("--force", action="store_true", help="re-check URLs that already have an archive_url")
    p.add_argument("--rate", type=float, default=MIN_RATE,
                   help="seconds between archive.org requests; never less than 1.0 (default 1.0)")
    p.add_argument("--timeout", type=float, default=30.0, help="HTTP timeout in seconds")
    p.add_argument("--max-seconds", type=float, default=0, help="stop cleanly after this many seconds")
    p.add_argument("--dry-run", action="store_true", help="list the URLs that would be requested")
    p.add_argument("--coverage", action="store_true", help="print coverage of the oldest records and exit")
    args = p.parse_args(argv)
    if args.all:
        args.oldest = 0
    rate = limit_rate(args.rate)
    if rate != args.rate:
        print("note: --rate %.2f raised to %.1f — at most one request per second (issue #263)"
              % (args.rate, rate), flush=True)
    args.rate = rate

    robots = load(os.path.join(ROOT, "data", "robots.json"), {"robots": []}).get("robots") or []
    archive = load(ARCHIVE_PATH, {"_meta": {}}) or {"_meta": {}}
    existing = {rid: v for rid, v in archive.items() if rid != "_meta"}
    by_id = {r["id"]: r for r in robots}

    if args.coverage:
        cov = coverage(robots, archive, args.oldest or len(robots))
        print(json.dumps(cov, ensure_ascii=False, indent=1))
        return 0

    cache = {}
    for entry_data in existing.values():
        if not isinstance(entry_data, dict):
            continue
        for kind in KINDS:
            for e in entry_data.get(kind) or []:
                if isinstance(e, dict) and e.get("url") and e.get("archive_url"):
                    cache[e["url"]] = e

    ids = archive_sources.selected_ids(robots, args)
    started = datetime.datetime.now(datetime.timezone.utc)
    stats = {"records": 0, "urls": 0, "available": 0, "cached": 0, "no_snapshot": 0,
             "failed": 0, "skipped_existing": 0}
    failed, no_snapshot = [], []
    limiter = archive_sources.Limiter(args.rate)
    stop_at = time.monotonic() + args.max_seconds if args.max_seconds else None

    print("%d record(s) selected, %d source URL(s) in scope"
          % (len(ids), sum(len(source_urls(by_id[i])) for i in ids if i in by_id)), flush=True)

    if args.dry_run:
        for rid in ids:
            have = {e.get("url"): e for e in (existing.get(rid) or {}).get("sources") or []
                    if isinstance(e, dict)}
            for url in source_urls(by_id[rid]):
                if (have.get(url) or {}).get("archive_url") and not args.force:
                    print("skip (already archived) %s %s" % (rid, url))
                elif url in cache:
                    print("would reuse (cached)    %s %s" % (rid, url))
                else:
                    print("would ask availability  %s %s" % (rid, url))
        return 0

    for rid in ids:
        record = by_id.get(rid)
        if record is None:
            continue
        urls = source_urls(record)
        if not urls:
            continue
        entry_data = {kind: list((existing.get(rid) or {}).get(kind) or []) for kind in KINDS}
        done = {e["url"]: e for e in entry_data["sources"] if isinstance(e, dict) and e.get("url")}
        changed = False
        for url in urls:
            have = done.get(url)
            if have and have.get("archive_url") and not args.force:
                stats["skipped_existing"] += 1
                continue
            if args.limit and stats["urls"] >= args.limit:
                print("stopped at --limit %d" % args.limit, flush=True)
                return finish(existing, ids, started, stats, failed, no_snapshot, args, complete=False)
            if stop_at and time.monotonic() > stop_at:
                print("stopped at --max-seconds", flush=True)
                return finish(existing, ids, started, stats, failed, no_snapshot, args, complete=False)
            stats["urls"] += 1
            try:
                e, reason = snapshot_of(url, limiter, args.timeout, cache)
            except RuntimeError as exc:
                e, reason = None, str(exc)
            if e:
                stats[e["method"]] = stats.get(e["method"], 0) + 1
                cache[url] = e
                done[url] = e
                changed = True
            elif reason == NO_SNAPSHOT:
                stats["no_snapshot"] += 1
                no_snapshot.append({"id": rid, "url": url})
                print("  - %s %s — %s" % (rid, url, reason), flush=True)
            else:
                stats["failed"] += 1
                failed.append({"id": rid, "url": url, "reason": reason})
                print("  ! %s %s — %s" % (rid, url, reason), flush=True)
        if changed:
            entry_data["sources"] = sorted(done.values(), key=lambda e: e.get("url") or "")
            if any(entry_data.values()):
                existing[rid] = entry_data
            stats["records"] += 1
            archive_sources.write_archive(
                existing, meta_block(existing, ids, started, stats, failed, no_snapshot, args, complete=False))
            print("%s: %d archived source URL(s)" % (rid, len(entry_data["sources"])), flush=True)

    return finish(existing, ids, started, stats, failed, no_snapshot, args, complete=True)


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except KeyboardInterrupt:
        print("\ninterrupted — data/archive.json keeps everything written so far", file=sys.stderr)
        sys.exit(130)
