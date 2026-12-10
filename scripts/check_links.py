#!/usr/bin/env python3
"""Check the catalog's links: maker sources, card images and demo videos (issue #162).

Every record points at maker pages (`sources`), a card image (`image_url`) and demo videos
(`videos`). Makers reorganise their sites, so those links rot without anyone noticing: a dead
source breaks the "official source" promise and a dead image breaks the card. This script walks
every URL, records what the host answered in `data/link_health.json`, and leaves the records
alone — no URL is replaced or deleted here. Replacing one is a data edit with a rule of its own
(AGENTS.md 3: official maker sources only; if no replacement exists the record stays,
unconfirmed), so a human or an agent decides it.

The check is polite: at most one request per second per host, a 10 s timeout, one retry, and
robots.txt is read first and honoured. A check that cannot reach a host is recorded as `error`,
not `dead`: only a 404 or 410 counts as dead, and only two checks in a row make it a dead link,
so a flaky network or a bot-blocking CDN never marks a record.

  data/link_health.json
    _meta   when it ran, which records were checked, and the status counts
    <id>    one entry per URL: {url, field, status, http_status, checked, consecutive_failures}

`status` is one of:
  ok       the host answered 2xx/3xx
  dead     the host answered 404 or 410 (confirmed a second time when HEAD refused)
  blocked  401/403/407/429/451: the host answers, but refuses a non-browser client
  error    no usable answer: DNS, TLS, timeout, 5xx, another 4xx
  skipped  robots.txt disallows the path for this checker

`consecutive_failures` counts back-to-back `dead` confirmations across runs and is written only
when above zero. A record whose link has been dead on `DEAD_AFTER` checks in a row is marked
`reason: dead_source` in data/stale_queue.json, which freshness.html shows as a badge.

Usage:
  python3 scripts/check_links.py                     # the whole catalog
  python3 scripts/check_links.py --limit 50          # first 50 records by id
  python3 scripts/check_links.py --only geekplus-p800r,unitree-go2
  python3 scripts/check_links.py --report dead.md    # also write a markdown report
  python3 scripts/check_links.py --no-write          # look, write nothing into the repo
"""
import argparse
import datetime
import json
import os
import socket
import ssl
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import urllib.robotparser
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROBOTS = os.path.join(ROOT, "data", "robots.json")
OUT = os.path.join(ROOT, "data", "link_health.json")

UA = ("RobotCatalogLinkChecker/1.0 (+https://github.com/htcrefactor/robot-catalog; "
      "weekly link health check; one request per second per host)")
DEAD_AFTER = 2          # consecutive dead checks before a link is reported as dead
OK, DEAD, BLOCKED, ERROR, SKIPPED = "ok", "dead", "blocked", "error", "skipped"
DEAD_CODES = (404, 410)
BLOCKED_CODES = (401, 403, 407, 429, 451)


def is_url(v):
    return isinstance(v, str) and v.startswith(("http://", "https://"))


def host_of(url):
    return urllib.parse.urlsplit(url).hostname or ""


def request_url(url):
    """The URL as the wire wants it: spaces and non-ASCII escaped, the fragment dropped."""
    parts = urllib.parse.urlsplit(url)
    safe = "/%:@!$&'()*+,;=~-._"
    path = urllib.parse.quote(parts.path, safe=safe)
    query = urllib.parse.quote(parts.query, safe=safe + "?")
    return urllib.parse.urlunsplit((parts.scheme, parts.netloc, path, query, ""))


def load_robots():
    with open(ROBOTS, encoding="utf-8") as f:
        return json.load(f)


def targets(record):
    """Every URL a record publishes, as (url, field), in field order and without repeats."""
    found = []
    for u in record.get("sources") or []:
        if is_url(u):
            found.append((u, "sources"))
    if is_url(record.get("image_url")):
        found.append((record["image_url"], "image_url"))
    for v in record.get("videos") or []:
        u = v.get("url") if isinstance(v, dict) else v
        if is_url(u):
            found.append((u, "videos"))
    seen, out = set(), []
    for u, field in found:
        if u not in seen:
            seen.add(u)
            out.append((u, field))
    return out


class Host:
    """One host's turn: keeps the one-request-per-second gap and that host's robots.txt."""

    def __init__(self, client, scheme, host):
        self.client = client
        self.scheme = scheme or "https"
        self.host = host
        self.last = 0.0
        self.robots = None

    def _tick(self):
        gap = self.client.rate - (time.monotonic() - self.last)
        if gap > 0:
            time.sleep(gap)
        self.last = time.monotonic()

    def _read(self, url, method, limit=None):
        """One request: (http status or None, reason for no answer, body when asked for)."""
        self._tick()
        req = urllib.request.Request(request_url(url), method=method,
                                     headers={"User-Agent": UA, "Accept": "*/*"})
        try:
            with urllib.request.urlopen(req, timeout=self.client.timeout) as r:
                body = r.read(limit) if limit else b""
                return r.status, None, body
        except urllib.error.HTTPError as e:
            e.close()
            return e.code, None, b""
        except (urllib.error.URLError, socket.timeout, TimeoutError, ssl.SSLError, OSError) as e:
            return None, str(getattr(e, "reason", e))[:160], b""
        except ValueError as e:            # a URL the standard library refuses
            return None, str(e)[:160], b""

    def _open(self, url, method):
        code, err, _body = self._read(url, method)
        return code, err

    def allows(self, url):
        if self.robots is None:
            rp = urllib.robotparser.RobotFileParser()
            rp.set_url(f"{self.scheme}://{self.host}/robots.txt")
            code, _err, body = self._read(f"{self.scheme}://{self.host}/robots.txt", "GET",
                                          limit=512 * 1024)
            if code == 200:
                rp.parse(body.decode("utf-8", "replace").splitlines())
            else:
                rp.parse([])               # no robots.txt we can read: nothing is disallowed
            self.robots = rp
        try:
            return self.robots.can_fetch(UA, url)
        except Exception:
            return True

    def check(self, url):
        """(status, http_status, note) for one URL: HEAD first, GET when HEAD is refused."""
        code, err = self._open(url, "HEAD")
        if code is not None and 200 <= code < 400:
            return OK, code, None
        if code is not None and code not in DEAD_CODES and code not in (403, 405, 501):
            # an answer GET would give too: a refusal (401/429) or a server error
            if code in BLOCKED_CODES:
                return BLOCKED, code, "the host refuses this client"
            return ERROR, code, None
        # HEAD said 404/410, refused the method, or said nothing: ask with GET once.
        code, err = self._open(url, "GET")
        if code is None:
            retry_code, retry_err = self._open(url, "GET")
            if retry_code is None:
                return ERROR, None, retry_err or err or "no answer"
            code = retry_code
        if 200 <= code < 400:
            return OK, code, None
        if code in DEAD_CODES:
            return DEAD, code, None
        if code in BLOCKED_CODES:
            return BLOCKED, code, "the host refuses this client"
        return ERROR, code, None


class Client:
    def __init__(self, timeout, rate):
        self.timeout = timeout
        self.rate = rate
        self.lock = threading.Lock()
        self.done = 0

    def host(self, host, scheme):
        return Host(self, scheme, host)

    def progress(self, total):
        with self.lock:
            self.done += 1
            n = self.done
        if sys.stderr.isatty() and total:
            print(f"\r  checked {n}/{total} URLs", end="", file=sys.stderr, flush=True)


def previous_entries(path):
    try:
        with open(path, encoding="utf-8") as f:
            doc = json.load(f)
    except (OSError, ValueError):
        return {}
    return {k: v for k, v in doc.items() if k != "_meta" and isinstance(v, list)}


def count_statuses(records):
    counts = {OK: 0, DEAD: 0, BLOCKED: 0, ERROR: 0, SKIPPED: 0}
    urls = 0
    for entries in records.values():
        for e in entries:
            urls += 1
            counts[e.get("status", ERROR)] = counts.get(e.get("status", ERROR), 0) + 1
    return counts, urls


def dead_records(records, threshold=DEAD_AFTER):
    """Records whose link has been dead on `threshold` checks in a row, with those entries."""
    out = {}
    for rid, entries in records.items():
        links = [e for e in entries if e.get("status") == DEAD
                 and (e.get("consecutive_failures") or 0) >= threshold]
        if links:
            out[rid] = links
    return out


def report_markdown(doc, robots_by_id, generated):
    meta = doc["_meta"]
    dead = dead_records({k: v for k, v in doc.items() if k != "_meta"})
    lines = ["<!-- link-health-report -->",
             f"## Link health — {generated}", ""]
    c = meta["status"]
    lines.append(f"Checked **{meta['urls_checked']} links on {meta['records_checked']} of "
                 f"{meta['records_total']} records**: {c[OK]} ok, {c[DEAD]} dead, "
                 f"{c[BLOCKED]} blocked, {c[ERROR]} unreachable, {c[SKIPPED]} skipped by robots.txt.")
    lines.append("")
    lines.append(f"A link counts as dead after {DEAD_AFTER} failed checks in a row. Nothing is "
                 "replaced or deleted by the checker: a dead source is replaced only with the "
                 "maker's own new page, and a record with no replacement stays, unconfirmed.")
    lines.append("")
    if not dead:
        lines.append("No dead source, image or video link right now.")
    else:
        lines.append(f"### Dead links on {len(dead)} record(s)")
        lines.append("")
        lines.append("| Robot | Field | URL | Fails | Host answer |")
        lines.append("|---|---|---|---|---|")
        for rid in sorted(dead):
            name = (robots_by_id.get(rid) or {}).get("name") or rid
            for e in dead[rid]:
                answer = e.get("http_status")
                lines.append(f"| {name} (`{rid}`) | {e.get('field')} | {e.get('url')} | "
                             f"{e.get('consecutive_failures')} | {answer if answer else 'no answer'} |")
    lines.append("")
    if meta.get("partial"):
        lines.append(f"This run was partial (`--limit`/`--only`): {meta['records_checked']} "
                     f"records were checked, so the rest keep the result of their last check.")
        lines.append("")
    lines.append(f"Machine-readable result: `data/link_health.json` "
                 f"(robot count unchanged: {meta['records_total']}).")
    lines.append("")
    return "\n".join(lines)


def run(args):
    data = load_robots()
    robots = sorted(data.get("robots") or [], key=lambda r: r.get("id") or "")
    total_records = len(robots)
    if args.only:
        wanted = {x.strip() for x in args.only.split(",") if x.strip()}
        robots = [r for r in robots if r.get("id") in wanted]
    if args.limit is not None:
        robots = robots[:args.limit]
    checked = [r for r in robots if r.get("id")]

    targets_by_id = {r["id"]: targets(r) for r in checked}
    by_host = defaultdict(set)
    for ts in targets_by_id.values():
        for url, _field in ts:
            by_host[host_of(url)].add(url)

    client = Client(args.timeout, args.rate)
    results = {}                                    # url -> (status, http_status, note)
    total_urls = sum(len(v) for v in by_host.values())
    lock = threading.Lock()

    def work(host, urls):
        h = client.host(host, urllib.parse.urlsplit(sorted(urls)[0]).scheme)
        for url in sorted(urls):
            try:
                if not h.allows(url):
                    res = (SKIPPED, None, "robots.txt disallows this path")
                else:
                    res = h.check(url)
            except Exception as e:                  # a bug in one URL must not stop the run
                res = (ERROR, None, f"{type(e).__name__}: {e}"[:160])
            with lock:
                results[url] = res
            client.progress(total_urls)

    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures = [pool.submit(work, host, urls) for host, urls in by_host.items() if host]
        for f in futures:
            f.result()
    if sys.stderr.isatty() and total_urls:
        print("", file=sys.stderr)

    generated = datetime.date.today().isoformat()
    prev = previous_entries(args.out or OUT)
    prev_by_id = {rid: {(e.get("url"), e.get("field")): e for e in entries if isinstance(e, dict)}
                  for rid, entries in prev.items()}

    records = {}
    for rid, ts in targets_by_id.items():
        entries = []
        old = prev_by_id.get(rid, {})
        for url, field in ts:
            status, code, note = results.get(url, (ERROR, None, "not checked"))
            before = old.get((url, field)) or {}
            fails = 0
            if status == DEAD:
                fails = (before.get("consecutive_failures") or 0) + 1 \
                    if before.get("status") == DEAD else 1
            elif status == OK:
                fails = 0
            else:                                   # blocked/error/skipped: keep what was known
                fails = before.get("consecutive_failures") or 0 \
                    if before.get("status") == DEAD else 0
            entry = {"url": url, "field": field, "status": status, "checked": generated}
            if code is not None:
                entry["http_status"] = code
            if note:
                entry["note"] = note
            if fails:
                entry["consecutive_failures"] = fails
            entries.append(entry)
        records[rid] = entries

    # Entries for records outside a partial run stay as they were, so a --limit run never
    # wipes the full result. Records no longer in the catalogue are dropped.
    live = {r.get("id") for r in data.get("robots") or []}
    for rid, entries in prev.items():
        if rid in records or rid not in live:
            continue
        records[rid] = entries
    records = {rid: records[rid] for rid in sorted(records)}

    counts, urls_checked = count_statuses(records)
    dead = dead_records(records)
    doc = {"_meta": {
        "generated": generated,
        "checked_at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "records_total": total_records,
        "records_checked": len(checked),
        "partial": bool(args.only or args.limit is not None),
        "urls_checked": urls_checked,
        "status": counts,
        "dead_after": DEAD_AFTER,
        "dead_records": len(dead),
        "rate_limit": f"{args.rate:g} request(s) per second per host",
        "timeout_s": args.timeout,
        "user_agent": UA,
        "note": ("Link health only: no record, source or image is changed by this check. A link is "
                 "dead after two 404/410 checks in a row; a host that refuses the checker "
                 "(blocked) or does not answer (error) is never counted as dead."),
    }}
    doc.update(records)

    markdown = report_markdown(doc, {r.get("id"): r for r in data.get("robots") or []}, generated)
    if args.report:
        with open(args.report, "w", encoding="utf-8", newline="\n") as f:
            f.write(markdown)
    if args.no_write:
        print(markdown)
        return 0

    out = args.out or OUT
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        json.dump(doc, f, ensure_ascii=False, indent=1)
        f.write("\n")
    label = os.path.relpath(out, ROOT) if out.startswith(ROOT) else out
    print(f"{label}: {urls_checked} links on {len(checked)} of {total_records} records "
          f"-> {counts[OK]} ok, {counts[DEAD]} dead, {counts[BLOCKED]} blocked, "
          f"{counts[ERROR]} unreachable, {counts[SKIPPED]} skipped; {len(dead)} record(s) with a "
          f"dead link", file=sys.stderr if args.report else sys.stdout)

    if out == OUT:
        # the re-check queue carries the dead-source records (issue #162 point 3)
        sys.path.insert(0, os.path.join(ROOT, "scripts"))
        import build_stale_queue
        build_stale_queue.write()
    return 0


def main(argv):
    p = argparse.ArgumentParser(description="Check the catalog's source, image and video links.")
    p.add_argument("--limit", type=int, help="check only the first N records (by id)")
    p.add_argument("--only", help="check only these record ids (comma separated)")
    p.add_argument("--out", help="write the JSON here instead of data/link_health.json")
    p.add_argument("--report", help="also write a markdown report to this path")
    p.add_argument("--no-write", action="store_true", help="print the report, write nothing")
    p.add_argument("--timeout", type=float, default=10.0, help="per-request timeout in seconds (10)")
    p.add_argument("--rate", type=float, default=1.0, help="seconds between requests to one host (1)")
    p.add_argument("--workers", type=int, default=12, help="hosts checked in parallel (12)")
    args = p.parse_args(argv)
    if args.limit is not None and args.limit < 0:
        p.error("--limit must be zero or more")
    return run(args)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
