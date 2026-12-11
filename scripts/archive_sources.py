#!/usr/bin/env python3
"""Archive the catalog's source pages in the Wayback Machine (issue #167).

Source links rot: when a maker removes or moves a datasheet page, the spec value that page
supported loses its evidence. For every record's `sources` URLs and every document of its full
spec sheet (`data/specs/<id>.json` → `documents`), this script stores a Wayback Machine snapshot
in the sidecar file `data/archive.json`, keyed by robot id:

    "unitree-go2-pro": {
      "sources":   [{"url": "https://www.unitree.com/go2",
                     "archive_url": "https://web.archive.org/web/20261208052050/https://www.unitree.com/go2",
                     "archived_at": "2026-12-08", "snapshot_status": "200",
                     "checked": "2026-12-12", "method": "available"}],
      "documents": []
    }

The archived copy is evidence beside the maker's own link, never a replacement for it: this script
writes only `data/archive.json` and never changes a record, a source URL or a spec value.

How it works, and why it is safe to re-run:
  * The Wayback availability API (https://archive.org/wayback/available) is asked first: it answers
    in well under a second and says whether a snapshot already exists. Only a URL with no snapshot
    gets a Save Page Now request (https://web.archive.org/save/<url>), which is slow and rate
    limited. `--save` turns that on; without it the run only records what is already archived.
  * One request per second to archive.org (`--rate`), retried twice on 429/5xx.
  * Idempotent: a URL that already has an `archive_url` is skipped unless `--force` is given, and a
    failure never overwrites or removes an existing entry — the previous snapshot stays.
  * Resumable: `data/archive.json` is rewritten after every record, so a run that stops (Ctrl-C,
    `--max-seconds`, a lost connection) can be continued by the same command; `--limit` caps how
    many URLs one run attempts.
  * A URL already archived for another record is reused without a network call (`method: cached`).

`archived_at` is the day the snapshot was taken — the Wayback timestamp converted from UTC to the
catalog's own dates (Asia/Seoul); `checked` is the day this script looked the URL up.

Usage:
  python3 scripts/archive_sources.py --oldest 200 --save     # 200 record(s) with the oldest check date
  python3 scripts/archive_sources.py --oldest 200 --save --max-seconds 240
  python3 scripts/archive_sources.py --id unitree-go2-pro --save
  python3 scripts/archive_sources.py --oldest 200 --dry-run  # what would be requested
"""
import argparse
import datetime
import glob
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARCHIVE_PATH = os.path.join(ROOT, "data", "archive.json")
USER_AGENT = ("RobotCatalogArchiver/1.0 (+https://github.com/htcrefactor/robot-catalog; "
              "source archive for issue #167; one request per second)")
AVAILABILITY = "https://archive.org/wayback/available?url="
SAVE = "https://web.archive.org/save/"
KINDS = ("sources", "documents")
# Snapshot timestamps are UTC; the repo's dates are Korean dates, so an archive date is converted.
LOCAL_TZ = datetime.timezone(datetime.timedelta(hours=9))


def load(path, default):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return default


def today():
    """The catalog's own date (Asia/Seoul, as every other date in the repo)."""
    return datetime.date.today().isoformat()


def stamp_to_date(ts):
    """A Wayback timestamp (YYYYMMDDhhmmss, UTC) as the catalog's local date."""
    utc = datetime.datetime.strptime(ts, "%Y%m%d%H%M%S").replace(tzinfo=datetime.timezone.utc)
    return utc.astimezone(LOCAL_TZ).date().isoformat()


class Limiter:
    """At least `interval` seconds between two archive.org requests."""

    def __init__(self, interval):
        self.interval = max(0.0, interval)
        self.last = 0.0

    def wait(self):
        gap = time.monotonic() - self.last
        if gap < self.interval:
            time.sleep(self.interval - gap)
        self.last = time.monotonic()


def request(url, limiter, timeout, retries=2):
    """GET a URL politely. Returns (status, body_text, final_url); raises on a hard failure."""
    last_error = None
    for attempt in range(retries + 1):
        limiter.wait()
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as res:
                body = res.read()
                charset = res.headers.get_content_charset() or "utf-8"
                return res.status, body.decode(charset, "replace"), res.geturl()
        except urllib.error.HTTPError as e:
            last_error = "HTTP %s" % e.code
            if e.code in (429, 500, 502, 503, 504) and attempt < retries:
                time.sleep(10 * (attempt + 1))
                continue
            raise RuntimeError(last_error)
        except Exception as e:  # noqa: BLE001 — network, DNS, timeout
            last_error = "%s: %s" % (type(e).__name__, str(e)[:120])
            if attempt < retries:
                time.sleep(5 * (attempt + 1))
                continue
            raise RuntimeError(last_error)
    raise RuntimeError(last_error or "request failed")


def parse_availability(text):
    """A snapshot from the availability API, as (timestamp, status) or None."""
    data = json.loads(text)
    closest = (data.get("archived_snapshots") or {}).get("closest") or {}
    ts = str(closest.get("timestamp") or "")
    if closest.get("available") and re.fullmatch(r"\d{14}", ts):
        return ts, str(closest.get("status") or "")
    return None


def snapshot_url(timestamp, url):
    return "https://web.archive.org/web/%s/%s" % (timestamp, url)


def entry(url, timestamp, snapshot_status, method):
    return {"url": url,
            "archive_url": snapshot_url(timestamp, url),
            "archived_at": stamp_to_date(timestamp),
            "snapshot_status": str(snapshot_status or ""),
            "checked": today(),
            "method": method}


def selected_ids(robots, args):
    """The records this run works on, in the order data/stale_queue.json uses: never-dated
    records first, then the oldest check date, ties by id (issue #158's queue)."""
    ids = [r["id"] for r in robots]
    by_id = {r["id"]: r for r in robots}
    if args.id:
        wanted = []
        for chunk in args.id:
            wanted += [x.strip() for x in chunk.split(",") if x.strip()]
        unknown = [x for x in wanted if x not in by_id]
        if unknown:
            sys.exit("unknown robot id(s): %s" % ", ".join(unknown))
        return wanted
    if args.oldest:
        ordered = sorted(ids, key=lambda i: (by_id[i].get("last_verified") or "", i))
        return ordered[:args.oldest]
    return sorted(ids)


def record_urls(record, spec):
    """(kind, url) for every source URL and every document of the record, in record order."""
    out, seen = [], set()

    def add(kind, url):
        if isinstance(url, str) and url.startswith(("http://", "https://")) and (kind, url) not in seen:
            seen.add((kind, url))
            out.append((kind, url))

    add("sources", record.get("official_url"))
    for url in record.get("sources") or []:
        add("sources", url)
    for doc in (spec or {}).get("documents") or []:
        if isinstance(doc, dict):
            add("documents", doc.get("url"))
    return out


def archive_for(url, args, limiter, cache):
    """One URL → (entry or None, failure reason or None). Never a network call for a cached URL."""
    m = re.match(r"https?://web\.archive\.org/web/(\d{14})/", url)
    if m:
        # The record already cites a Wayback memento as its source: it is its own archived copy.
        return entry(url, m.group(1), "200", "cached"), None
    if url in cache:
        e = dict(cache[url])
        e["checked"] = today()
        e["method"] = "cached"
        return e, None
    timeout = args.timeout
    status, text, final = request(AVAILABILITY + urllib.parse.quote(url, safe=""), limiter, timeout)
    found = parse_availability(text)
    if found:
        return entry(url, found[0], found[1] or "200", "available"), None
    if not args.save:
        return None, "no snapshot (run with --save to capture one)"
    # Save Page Now is the slow, throttled call: one capture at a time, then a pause, because
    # archive.org refuses connections when captures arrive back to back.
    try:
        status, text, final = request(SAVE + url, limiter, max(timeout, 120))
        m = re.search(r"/web/(\d{14})/", final or "")
        if m:
            return entry(url, m.group(1), status, "saved"), None
        # Save Page Now answered without a memento address; ask availability once more.
        status, text, final = request(AVAILABILITY + urllib.parse.quote(url, safe=""), limiter, timeout)
        found = parse_availability(text)
        if found:
            return entry(url, found[0], found[1] or "200", "saved"), None
        return None, "save returned no snapshot (HTTP %s)" % status
    finally:
        if args.spn_cooldown:
            time.sleep(args.spn_cooldown)


def write_archive(archive, meta):
    tmp = ARCHIVE_PATH + ".tmp"
    ordered = {"_meta": meta}
    for rid in sorted(k for k in archive if k != "_meta"):
        entry_data = archive[rid]
        clean = {}
        for kind in KINDS:
            items = entry_data.get(kind) or []
            if items:
                clean[kind] = sorted(items, key=lambda e: e["url"])
        if clean:
            ordered[rid] = clean
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        json.dump(ordered, f, ensure_ascii=False, indent=1)
        f.write("\n")
    os.replace(tmp, ARCHIVE_PATH)


def main(argv):
    p = argparse.ArgumentParser(description="Archive the catalog's source pages in the Wayback Machine.")
    p.add_argument("--oldest", type=int, default=0,
                   help="work on this many records, oldest check date first (never-dated come first)")
    p.add_argument("--id", action="append", default=[],
                   help="a robot id (or comma-separated ids) to work on; repeatable")
    p.add_argument("--limit", type=int, default=0, help="at most this many URLs attempted in this run")
    p.add_argument("--save", action="store_true", help="call Save Page Now for a URL with no snapshot")
    p.add_argument("--force", action="store_true", help="re-check URLs that already have an archive_url")
    p.add_argument("--rate", type=float, default=1.0, help="seconds between archive.org requests (default 1)")
    p.add_argument("--spn-cooldown", type=float, default=8.0,
                   help="seconds to pause after each Save Page Now attempt (default 8; archive.org refuses back-to-back captures)")
    p.add_argument("--timeout", type=float, default=30.0, help="HTTP timeout in seconds (SPN uses at least 120)")
    p.add_argument("--max-seconds", type=float, default=0, help="stop cleanly after this many seconds")
    p.add_argument("--one-per-record", action="store_true",
                   help="stop at one archived URL per record (fills coverage record by record)")
    p.add_argument("--dry-run", action="store_true", help="list the URLs that would be requested")
    args = p.parse_args(argv)

    robots = load(os.path.join(ROOT, "data", "robots.json"), {"robots": []})["robots"]
    specs = {}
    for path in glob.glob(os.path.join(ROOT, "data", "specs", "*.json")):
        spec = load(path, {})
        if spec.get("id"):
            specs[spec["id"]] = spec

    archive = load(ARCHIVE_PATH, {"_meta": {}})
    existing = {rid: v for rid, v in archive.items() if rid != "_meta"}
    cache = {}
    for entry_data in existing.values():
        for kind in KINDS:
            for e in entry_data.get(kind) or []:
                if e.get("url") and e.get("archive_url"):
                    cache[e["url"]] = e

    ids = selected_ids(robots, args)
    by_id = {r["id"]: r for r in robots}
    started = datetime.datetime.now(datetime.timezone.utc)
    stats = {"records": 0, "urls": 0, "available": 0, "saved": 0, "cached": 0,
             "failed": 0, "skipped_existing": 0}
    failed = []
    limiter = Limiter(args.rate)
    stop_at = time.monotonic() + args.max_seconds if args.max_seconds else None

    print("%d record(s) selected, %d URL(s) in scope" % (len(ids), sum(
        len(record_urls(by_id[i], specs.get(i))) for i in ids)), flush=True)

    if args.dry_run:
        for rid in ids:
            pairs = record_urls(by_id[rid], specs.get(rid))
            have = {e["url"] for kind in KINDS for e in (existing.get(rid, {}).get(kind) or []) if e.get("archive_url")}
            for kind, url in pairs:
                if url in have and not args.force:
                    print("skip (already archived) %s" % url)
                else:
                    print("would archive %-9s %s %s" % (kind, rid, url))
        return 0

    for rid in ids:
        record = by_id[rid]
        pairs = record_urls(record, specs.get(rid))
        if not pairs:
            continue
        entry_data = {kind: list(existing.get(rid, {}).get(kind) or []) for kind in KINDS}
        done = {kind: {e["url"]: e for e in entry_data[kind]} for kind in KINDS}
        changed = False
        for kind, url in pairs:
            if args.one_per_record and any(e.get("archive_url") for k in KINDS for e in done[k].values()):
                break
            have = done[kind].get(url)
            if have and have.get("archive_url") and not args.force:
                stats["skipped_existing"] += 1
                continue
            if args.limit and stats["urls"] >= args.limit:
                print("stopped at --limit %d" % args.limit, flush=True)
                return finish(existing, ids, started, stats, failed, args, complete=False)
            if stop_at and time.monotonic() > stop_at:
                print("stopped at --max-seconds", flush=True)
                return finish(existing, ids, started, stats, failed, args, complete=False)
            stats["urls"] += 1
            try:
                e, reason = archive_for(url, args, limiter, cache)
            except RuntimeError as exc:
                e, reason = None, str(exc)
            if e:
                stats[e["method"]] = stats.get(e["method"], 0) + 1
                cache[url] = e
                done[kind][url] = e
                changed = True
            else:
                stats["failed"] += 1
                failed.append({"id": rid, "url": url, "reason": reason})
                print("  ! %s %s — %s" % (rid, url, reason), flush=True)
        if changed:
            entry_data = {kind: list(done[kind].values()) for kind in KINDS}
            if any(entry_data.values()):
                existing[rid] = entry_data
            stats["records"] += 1
            write_archive(existing, meta_block(existing, ids, started, stats, failed, args, complete=False))
            print("%s: %d archived URL(s)" % (rid, sum(len(v) for v in entry_data.values())), flush=True)

    return finish(existing, ids, started, stats, failed, args, complete=True)


def meta_block(archive, ids, started, stats, failed, args, complete):
    written = {k: v for k, v in archive.items() if k != "_meta"}
    entries = sum(len(v.get(kind) or []) for v in written.values() for kind in KINDS)
    return {
        "generated": today(),
        "tool": "scripts/archive_sources.py",
        "archive": "Wayback Machine (Internet Archive)",
        "apis": ["https://archive.org/wayback/available", "https://web.archive.org/save/"],
        "rate_limit": "one request per second to archive.org; Save Page Now only for a URL with no snapshot",
        "records": len(written),
        "entries": entries,
        "note": ("One entry per source URL and spec-sheet document an archived snapshot was found for, "
                 "keyed by robot id. An archived copy is evidence beside the maker's own link: no record, "
                 "source URL or spec value is changed by it, and a failed lookup never removes an entry."),
        "last_run": {
            "started": started.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "finished": None if not complete else datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "records_selected": len(ids),
            "urls_attempted": stats["urls"],
            "available": stats.get("available", 0),
            "saved": stats.get("saved", 0),
            "cached": stats.get("cached", 0),
            "skipped_existing": stats["skipped_existing"],
            "failed": stats["failed"],
            "failed_urls": failed[:200],
            "save_enabled": bool(args.save),
        },
    }


def finish(archive, ids, started, stats, failed, args, complete):
    meta = meta_block(archive, ids, started, stats, failed, args, complete=complete)
    write_archive(archive, meta)
    written = meta["records"]
    print("%d record(s) in data/archive.json, %d entr(ies); this run: %d URL(s), %d available, "
          "%d saved, %d cached, %d failed, %d already archived"
          % (written, meta["entries"], stats["urls"], stats.get("available", 0), stats.get("saved", 0),
             stats.get("cached", 0), stats["failed"], stats["skipped_existing"]))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except KeyboardInterrupt:
        print("\ninterrupted — data/archive.json keeps everything written so far", file=sys.stderr)
        sys.exit(130)
