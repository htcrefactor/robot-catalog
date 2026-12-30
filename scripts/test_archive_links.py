#!/usr/bin/env python3
"""Tests for the Wayback archive links of source URLs (issue #263; sidecar from issue #167).

1. Data: data/archive.json is valid, every archived source URL is one the record itself publishes
   in `sources` or `official_url`, every snapshot is an https web.archive.org URL with a date, and
   no record lists a URL twice.
2. Coverage: every one of the 100 oldest-verified records that publishes a source URL has at least
   one confirmed snapshot (the issue #263 batch criterion), with exact counts printed.
3. Helpers the script ships (`source_urls`, `oldest_ids`, `limit_rate`, `entry_problems`,
   `snapshot_of`): ordering, one-request-per-second clamp, the validation rule on synthetic bad
   entries, and the Availability API call path — the network is replaced by a stub.
4. Stale queue priority: synthetic link_health + archive data — a 404/410 dead source with a
   snapshot is placed at the front of the queue with its snapshot URL; a dead source without a
   snapshot, or a non-404/410 answer, is not promoted.
5. Wiring: robot.html shows the archived-copy link only when a snapshot exists, GTM snippet and
   meta description stay, the EN/KO strings exist, and SCHEMA.md / AGENTS.md document the script.

Run: python3 scripts/test_archive_links.py
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import archive_sources  # noqa: E402
import build_archive_links  # noqa: E402
import build_stale_queue  # noqa: E402

fails = []
QUIET = False  # scripts/validate.py may set this


def ok(cond, label, detail=""):
    if not QUIET:
        print(("ok   " if cond else "FAIL ") + label + (("  — " + detail) if detail and not cond else ""))
    if not cond:
        fails.append(label)


def check(root):
    """Return (errors, info)."""
    errors, info = [], {}
    del fails[:]
    # the global ok() collects a failing label into `fails`; main() reports both lists
    run_ok = ok
    robots_path = os.path.join(root, "data", "robots.json")
    robots = json.load(open(robots_path, encoding="utf-8"))["robots"]
    records = {r["id"]: r for r in robots}
    archive_path = os.path.join(root, "data", "archive.json")
    if not os.path.exists(archive_path):
        return ["data/archive.json is missing: run python3 scripts/build_archive_links.py"], info
    archive = json.load(open(archive_path, encoding="utf-8"))
    if not isinstance(archive.get("_meta"), dict):
        errors.append("data/archive.json: no _meta block")
    written = {k: v for k, v in archive.items() if k != "_meta"}
    entries = 0
    for rid, entry in written.items():
        if rid not in records:
            errors.append("data/archive.json: unknown robot id %s" % rid)
            continue
        if not isinstance(entry, dict):
            errors.append("data/archive.json: %s must be an object" % rid)
            continue
        for k in set(entry) - {"sources", "documents"}:
            errors.append("data/archive.json: %s has unknown key %s" % (rid, k))
        for kind in ("sources", "documents"):
            items = entry.get(kind)
            if items is None:
                continue
            if not isinstance(items, list):
                errors.append("data/archive.json: %s.%s must be a list" % (rid, kind))
                continue
            seen = set()
            for n, e in enumerate(items):
                entries += 1
                at = "data/archive.json: %s.%s[%d]" % (rid, kind, n)
                if not isinstance(e, dict):
                    errors.append(at + " is not an object")
                    continue
                u = e.get("url")
                if not (isinstance(u, str) and u.startswith(("http://", "https://"))):
                    errors.append(at + ": url must be an http(s) URL")
                elif u in seen:
                    errors.append(at + ": duplicate url " + u)
                else:
                    seen.add(u)
                a = e.get("archive_url")
                if not (isinstance(a, str) and a.startswith("https://web.archive.org/web/")):
                    errors.append(at + ": archive_url must be an https Wayback URL")
                if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(e.get("archived_at") or "")):
                    errors.append(at + ": archived_at must be YYYY-MM-DD")
                if e.get("method") not in (None, "available", "saved", "cached"):
                    errors.append(at + ": bad method %r" % e.get("method"))
        errors += build_archive_links.entry_problems(rid, entry, records[rid])
    ok(not errors, "data/archive.json: structure, snapshot URLs and source-URL membership (%d record(s), %d entr(ies))"
       % (len(written), entries), "; ".join(errors[:5]))

    # 2. coverage of the 100 oldest-verified records (issue #263 batch criterion). One record's only
    # source URL has no usable Wayback snapshot: the archive holds only 403 error captures of the PDF
    # and Save Page Now answers HTTP 520 (checked 2026-12-30) — documented, not silently skipped.
    KNOWN_NO_SNAPSHOT = {"akinrobotics-mini-ada"}
    cov = build_archive_links.coverage(robots, archive, build_archive_links.DEFAULT_OLDEST)
    info.update({k: cov[k] for k in ("records", "records_with_sources", "records_covered",
                                     "source_urls", "source_urls_archived")})
    infos = ["%d/%d covered" % (cov["records_covered"], cov["records_with_sources"]),
             "urls %d/%d" % (cov["source_urls_archived"], cov["source_urls"])]
    uncovered = [r for r in cov["records_missing"] if r not in KNOWN_NO_SNAPSHOT]
    ok(not uncovered and cov["records_covered"] >= cov["records_with_sources"] - len(KNOWN_NO_SNAPSHOT),
       "100 oldest-verified records with a source URL: all covered except the documented Wayback-blocked record (%s)"
       % ", ".join(infos), "missing: " + ", ".join(uncovered[:10]))

    # 3. helpers
    rec = {"id": "x", "official_url": "https://m.example/a", "sources": ["https://m.example/a", "https://m.example/b", "ftp://no"]}
    ok(build_archive_links.source_urls(rec) == ["https://m.example/a", "https://m.example/b"],
       "source_urls(): official_url first, sources kept, duplicates and non-http dropped")
    ok(build_archive_links.limit_rate(0.1) == 1.0 and build_archive_links.limit_rate(2.5) == 2.5,
       "limit_rate(): never below one request per second, larger values kept")
    ordered = build_archive_links.oldest_ids(robots, 100)
    want_order = [r["id"] for r in sorted(robots, key=lambda r: (r.get("last_verified") or "", r["id"]))][:100]
    ok(ordered == want_order, "oldest_ids(): never-dated first, then oldest last_verified, ties by id")

    bad_snap = {"sources": [{"url": "https://m.example/a", "archive_url": "http://web.archive.org/web/20260101000000/https://m.example/a"}]}
    ok(any("archive_url" in p for p in build_archive_links.entry_problems("x", bad_snap, rec)),
       "entry_problems(): rejects a snapshot that is not an https web.archive.org URL")
    bad_url = {"sources": [{"url": "https://other.example/z", "archive_url": "https://web.archive.org/web/20260101000000/https://other.example/z"}]}
    ok(any("not in the record's sources" in p for p in build_archive_links.entry_problems("x", bad_url, rec)),
       "entry_problems(): rejects a source URL the record does not publish")
    good = {"sources": [{"url": "https://m.example/b", "archive_url": "https://web.archive.org/web/20260101000000/https://m.example/b"}]}
    ok(build_archive_links.entry_problems("x", good, rec) == [],
       "entry_problems(): accepts a published source URL with an https Wayback snapshot")

    # snapshot_of(): cached reuse without a network call, and the Availability API path via a stub
    snap = {"url": "https://m.example/b", "archive_url": "https://web.archive.org/web/20260101000000/https://m.example/b",
            "archived_at": "2026-01-01", "snapshot_status": "200", "checked": "2026-01-01", "method": "available"}
    e, why = build_archive_links.snapshot_of("https://m.example/b", None, 1, {"https://m.example/b": snap})
    ok(e and e["method"] == "cached" and e["archive_url"] == snap["archive_url"] and why is None,
       "snapshot_of(): a URL archived for another record is reused without a request (method cached)")
    calls = []
    real_request = archive_sources.request

    def stub_request(url, limiter, timeout, retries=2):
        calls.append(url)
        if "found.example" in url:
            return 200, json.dumps({"archived_snapshots": {"closest": {
                "available": True, "status": "200", "timestamp": "20261230123456"}}}), url
        return 200, json.dumps({"archived_snapshots": {}}), url

    try:
        archive_sources.request = stub_request
        e, why = build_archive_links.snapshot_of("https://found.example/p", None, 1, {})
        ok(e and e["method"] == "available" and e["archive_url"].startswith("https://web.archive.org/web/20261230"),
           "snapshot_of(): asks the Wayback Availability API and stores the confirmed snapshot")
        ok(calls and calls[0].startswith(archive_sources.AVAILABILITY + "https%3A%2F%2Ffound.example%2Fp"),
           "snapshot_of(): the request is the Wayback Availability API URL for the source URL")
        e, why = build_archive_links.snapshot_of("https://missing.example/p", None, 1, {})
        ok(e is None and why == build_archive_links.NO_SNAPSHOT,
           "snapshot_of(): no snapshot is left unlisted (never a broken archive link)")
    finally:
        archive_sources.request = real_request

    # 4. stale queue priority (synthetic records, dead links and snapshots)
    syn = {"meta": {"updated": "2026-12-30"}, "robots": [
        {"id": "aaa", "name": "A", "category": "AMR", "last_verified": "2026-12-29"},
        {"id": "bbb", "name": "B", "category": "AMR", "last_verified": None},
        {"id": "ccc", "name": "C", "category": "AMR", "last_verified": "2026-01-01"},
        {"id": "ddd", "name": "D", "category": "AMR", "last_verified": None},
    ]}
    dead = {
        "aaa": [{"url": "https://a.example/x", "field": "sources", "status": "dead", "http_status": 404,
                 "checked": "2026-12-29", "consecutive_failures": 2}],
        "ccc": [{"url": "https://c.example/y", "field": "sources", "status": "dead", "http_status": 410,
                 "checked": "2026-12-29", "consecutive_failures": 2}],
    }
    archived = {"aaa": {"https://a.example/x": "https://web.archive.org/web/20261201000000/https://a.example/x"}}
    q = build_stale_queue.build(syn, dead=dead, archived=archived)
    ids = [e["id"] for e in q["queue"]]
    ok(ids and ids[0] == "aaa", "stale queue: a 404 dead source with a snapshot is placed first", str(ids))
    front = q["queue"][0]
    ok(front.get("archived_snapshot") == archived["aaa"]["https://a.example/x"]
       and front["dead_links"][0].get("archive_url") == archived["aaa"]["https://a.example/x"]
       and front.get("reason") == "dead_source",
       "stale queue: the promoted record keeps reason dead_source and carries archived_snapshot + archive_url")
    c = next(e for e in q["queue"] if e["id"] == "ccc")
    ok(c.get("reason") == "dead_source" and not c.get("archived_snapshot"),
       "stale queue: a 404/410 dead source without a snapshot is tagged but not promoted")
    ok(ids.index("bbb") < ids.index("ccc") and ids.index("ddd") < ids.index("ccc"),
       "stale queue: never-dated records still come before dated ones after the promoted records", str(ids))
    ok(q["meta"].get("dead_source_archived") == 1, "stale queue: meta.dead_source_archived counts promoted records")
    q2 = build_stale_queue.build(syn, dead={"aaa": [{"url": "https://a.example/x", "field": "sources",
                                                      "status": "dead", "http_status": 500,
                                                      "checked": "2026-12-29", "consecutive_failures": 2}]},
                                   archived=archived)
    ok(q2["queue"][0]["id"] != "aaa" or not q2["queue"][0].get("archived_snapshot"),
       "stale queue: only 404/410 answers get the snapshot priority (500 is not promoted)")
    ok(q2["meta"].get("dead_source_archived") == 0, "stale queue: a non-404/410 answer is not counted as archived-dead")

    # 5. wiring and docs
    robot_html = open(os.path.join(root, "robot.html"), encoding="utf-8").read()
    for needle, why in (('data/archive.json', "reads data/archive.json"),
                        ('t("archived_copy")', "the archived-copy label"),
                        ('ARE[u]?', "shows the link only for a URL with a snapshot"),
                        ("GTM-N5QZLXVX", "the GTM snippet"),
                        ('<meta name="description"', "the meta description")):
        if needle not in robot_html:
            errors.append("robot.html has no %s (issue #263)" % why)
    i18n = open(os.path.join(root, "assets", "i18n.js"), encoding="utf-8").read()
    ko_at = i18n.find("\nko:{")
    en_part, ko_part = (i18n[:ko_at], i18n[ko_at:]) if ko_at > 0 else (i18n, "")
    for k in ("archived_copy", "archived_copy_tip", "archived_note",
              "fresh_archived_badge", "fresh_archived_tip", "fresh_archived_note",
              "fresh_stats_dead_archived"):
        for lang, part in (("EN", en_part), ("KO", ko_part)):
            if not re.search(r'(?<![A-Za-z0-9_])' + re.escape(k) + r'\s*:', part):
                errors.append("assets/i18n.js: no %s string for %r (issue #263)" % (lang, k))
    fresh = open(os.path.join(root, "freshness.html"), encoding="utf-8").read()
    for needle, why in (("archived_snapshot", "the stale-queue snapshot field"),
                        ("fresh_archived_badge", "the archived-copy badge")):
        if needle not in fresh:
            errors.append("freshness.html has no %s (issue #263)" % why)
    for name in ("data/SCHEMA.md", "AGENTS.md"):
        text = open(os.path.join(root, name), encoding="utf-8").read()
        for needle in ("build_archive_links.py", "archive.json"):
            if needle not in text:
                errors.append("%s does not mention %s (issue #263)" % (name, needle))
    ok(not errors, "robot.html / freshness.html / i18n / docs wiring for archive links",
       "; ".join(errors[:5]))
    errors += fails
    return errors, info


def main():
    errors, info = check(ROOT)
    print("\n%s  (%s)" % ("all checks passed" if not errors else "%d problem(s)" % len(errors),
                          ", ".join("%s=%s" % kv for kv in sorted(info.items()))))
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
