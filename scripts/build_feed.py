"""Build the Atom 1.0 feeds: feed.xml plus the per-maker and per-category feeds (issue #203).

Two sources, newest first:
  data/history/<id>.json  events scripts/merge.py recorded for one robot (added / updated /
                          removed, with old -> new values and the record's source URL)
  data/CHANGELOG.json     catalog-level imports; a robot listed under "added" gets an "added"
                          entry on that entry's date (those robots predate the history files)

feed.xml is the global firehose (latest 100 events). The same entries are also filtered into:
  feeds/maker/<slug>.xml     one maker with a profile page (the maker page slug), latest 50 events
  feeds/category/<slug>.xml  one category (the data/api category slug), latest 50 events
  feeds/index.json           the feed list: every feed with its URL, page, latest date and count

An entry whose record is unconfirmed in data/robots.json is labelled unconfirmed in its summary.
Entries restate recorded changes only: no value is derived, scored or ranked. Output is
deterministic (no build timestamp, stable order), which scripts/validate.py checks.

merge.py runs write() at the end of every merge, so every feed stays in step with data/robots.json.
Usage: python3 scripts/build_feed.py [--limit N]
"""
import glob, json, os, sys
from urllib.parse import quote, unquote
from xml.sax.saxutils import escape
from xml.etree import ElementTree

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://htcrefactor.github.io/robot-catalog/"
FEED_URL = SITE + "feed.xml"
CHANGELOG_URL = SITE + "changelog.html"
FEEDS_DIR = os.path.join(ROOT, "feeds")
LIMIT = 100
SCOPED_LIMIT = 50
SCHEMA_VERSION = "1.0"
ATOM_NS = "{http://www.w3.org/2005/Atom}"

UNITS = {"length_mm": "mm", "width_mm": "mm", "height_mm": "mm", "wheel_diameter_mm": "mm",
         "weight_kg": "kg", "payload_kg": "kg", "max_speed_mps": "m/s", "min_speed_mps": "m/s",
         "runtime_h": "h", "battery_wh": "Wh", "price_usd": "USD"}
MAX_CHANGES_PER_ENTRY = 12


def _load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def load_catalog():
    """(robots, meta) from data/robots.json, or ([], {}) when it is not built yet."""
    try:
        data = _load(os.path.join(ROOT, "data", "robots.json"))
    except (FileNotFoundError, ValueError):
        return [], {}
    return data.get("robots") or [], data.get("meta") or {}


def robot_info(robots=None):
    """id -> what the feeds read from the record: title, manufacturer, category, verification."""
    if robots is None:
        robots, _ = load_catalog()
    out = {}
    for r in robots:
        out[r["id"]] = {
            "title": " ".join(x for x in (r.get("manufacturer"), r.get("name")) if x) or r["id"],
            "manufacturer": r.get("manufacturer") or "",
            "category": r.get("category") or "",
            "verification": r.get("verification"),
        }
    return out


def robots_index():
    """id -> 'Maker Name', from the generated catalog."""
    return {rid: v["title"] for rid, v in robot_info().items()}


def history_events(index):
    events = []
    for path in sorted(glob.glob(os.path.join(ROOT, "data", "history", "*.json"))):
        try:
            h = _load(path)
        except ValueError:
            continue
        rid = h.get("id") or os.path.basename(path)[:-5]
        title = index.get(rid) or " ".join(x for x in (h.get("manufacturer"), h.get("name")) if x) or rid
        for e in h.get("events") or []:
            events.append({"id": rid, "title": title, "date": str(e.get("date") or ""),
                           "type": e.get("type") or "", "source": e.get("source"),
                           "changes": e.get("changes") or []})
    return events


def changelog_events(index):
    """Robots first imported before per-robot history existed (data/CHANGELOG.json)."""
    path = os.path.join(ROOT, "data", "CHANGELOG.json")
    if not os.path.exists(path):
        return []
    try:
        log = _load(path)
    except ValueError:
        return []
    out = []
    for entry in log:
        date = str(entry.get("date") or "")
        for rid in entry.get("added") or []:
            if rid in index:
                out.append({"id": rid, "title": index[rid], "date": date, "type": "added",
                            "source": None, "changes": []})
    return out


def all_events(info=None):
    """Every recorded event, newest first, with the record's maker, category and verification."""
    if info is None:
        info = robot_info()
    index = {rid: v["title"] for rid, v in info.items()}
    events = history_events(index)
    seen = {(e["id"], e["type"], e["date"]) for e in events}
    for e in changelog_events(index):
        if (e["id"], e["type"], e["date"]) not in seen:
            events.append(e)
            seen.add((e["id"], e["type"], e["date"]))
    for e in events:
        rec = info.get(e["id"])
        e["manufacturer"] = rec["manufacturer"] if rec else ""
        e["category"] = rec["category"] if rec else ""
        e["verification"] = rec["verification"] if rec else None
    # newest first, then a stable alphabetical order inside one day
    events.sort(key=lambda e: (e["date"], e["title"].lower(), e["type"], e["id"]), reverse=True)
    return events


def collect(limit=LIMIT):
    return all_events()[:limit]


def _val(v, field):
    if v is None or v == "":
        return "<em>—</em>"
    if isinstance(v, bool):
        return "YES" if v else "NO"
    if isinstance(v, (list, dict)):
        text = "; ".join(str(x) for x in v) if isinstance(v, list) else json.dumps(v, ensure_ascii=False)
        if len(text) > 120:
            text = text[:117] + "…"
        return escape(text)
    s = escape(str(v))
    unit = UNITS.get(field)
    return f"{s} {unit}" if unit else s


def _entry(ev):
    rid, date = ev["id"], ev["date"]
    stamp = f"{date}T00:00:00Z"
    url = f"{SITE}robot.html?id={quote(rid)}"
    if ev["type"] == "added":
        title = f"New robot: {ev['title']}"
    elif ev["type"] == "removed":
        title = f"Removed from the catalog: {ev['title']}"
    else:
        n = len(ev["changes"])
        title = f"{ev['title']}: {n} field{'s' if n != 1 else ''} changed"
    body = []
    changes = ev["changes"][:MAX_CHANGES_PER_ENTRY]
    if changes:
        body.append("<ul>" + "".join(
            f"<li>{escape(str(c.get('field')))}: {_val(c.get('from'), c.get('field'))} → "
            f"{_val(c.get('to'), c.get('field'))}</li>" for c in changes) + "</ul>")
        if len(ev["changes"]) > len(changes):
            body.append(f"<p>{len(ev['changes']) - len(changes)} more field(s) changed.</p>")
    # An unconfirmed record has no maker source behind its values yet, so the entry says so.
    if ev.get("verification") == "unconfirmed":
        body.append("<p><b>Unconfirmed record</b> — no maker source has been found for this record "
                    "yet; its values are reported as unconfirmed.</p>")
    body.append(f'<p><a href="{escape(url)}">{escape(ev["title"])} — robot page</a></p>')
    if date:
        body.append(f'<p><a href="{escape(CHANGELOG_URL)}#d-{escape(date)}">Changelog — {escape(date)}</a></p>')
    if ev.get("source"):
        body.append(f'<p>Source: <a href="{escape(ev["source"])}">{escape(ev["source"])}</a></p>')
    return (
        "  <entry>\n"
        f"    <id>tag:htcrefactor.github.io,{escape(date[:4])}:robot-catalog/{escape(rid)}/{escape(ev['type'])}/{escape(date)}</id>\n"
        f"    <title>{escape(title)}</title>\n"
        f"    <updated>{stamp}</updated>\n"
        f'    <link rel="alternate" type="text/html" href="{escape(url)}"/>\n'
        f'    <category term="{escape(ev["type"])}"/>\n'
        f'    <summary type="html">{escape("".join(body))}</summary>\n'
        "  </entry>\n"
    )


def _feed_head(title, subtitle, self_url, alternate_url, feed_id, updated):
    return (
        '<?xml version="1.0" encoding="utf-8"?>\n'
        '<feed xmlns="http://www.w3.org/2005/Atom">\n'
        f"  <title>{escape(title)}</title>\n"
        f"  <subtitle>{escape(subtitle)}</subtitle>\n"
        f'  <link rel="self" type="application/atom+xml" href="{escape(self_url)}"/>\n'
        f'  <link rel="alternate" type="text/html" href="{escape(alternate_url)}"/>\n'
        f"  <id>{escape(feed_id)}</id>\n"
        f"  <updated>{updated}</updated>\n"
        "  <author><name>Robot Catalog</name><uri>https://github.com/htcrefactor/robot-catalog</uri></author>\n"
    )


def _updated(events, meta):
    dates = [e["date"] for e in events if e["date"]]
    if dates:
        return max(dates) + "T00:00:00Z"
    return str(meta.get("updated") or "1970-01-01") + "T00:00:00Z"


def build(limit=LIMIT):
    """feed.xml: the global firehose."""
    robots, meta = load_catalog()
    events = all_events(robot_info(robots))[:limit]
    head = _feed_head(
        "Robot Catalog — new robots and spec changes",
        "Field-level changes to mobile robot records: every old value, new value and source.",
        FEED_URL, SITE, "tag:htcrefactor.github.io,2026:robot-catalog/feed", _updated(events, meta))
    return head + "".join(_entry(e) for e in events) + "</feed>\n"


def build_scoped(kind, slug, name, events, alternate_url, meta):
    """One per-maker or per-category feed: the same entries as feed.xml, filtered, latest 50."""
    if kind == "maker":
        title = f"Robot Catalog — {name} robots: new models and spec changes"
        subtitle = (f"New models and field-level spec changes the Robot Catalog records for {name}: "
                    "every old value, new value and source.")
    else:
        title = f"Robot Catalog — {name}: new robots and spec changes"
        subtitle = (f"New robots and field-level spec changes the Robot Catalog records in {name}: "
                    "every old value, new value and source.")
    head = _feed_head(
        title, subtitle, f"{SITE}feeds/{kind}/{slug}.xml", alternate_url,
        f"tag:htcrefactor.github.io,2026:robot-catalog/feed/{kind}/{slug}", _updated(events, meta))
    return head + "".join(_entry(e) for e in events) + "</feed>\n"


def _latest(events, meta):
    dates = [e["date"] for e in events if e["date"]]
    return max(dates) if dates else (meta.get("updated") or None)


def build_all():
    """Every feed file as {path relative to the repo root: text}: feed.xml, feeds/maker/*.xml,
    feeds/category/*.xml and feeds/index.json. Deterministic: no clock of its own."""
    import build_api
    import build_makers
    robots, meta = load_catalog()
    info = robot_info(robots)
    events = all_events(info)
    # the global feed uses the latest LIMIT events
    g_events = events[:LIMIT]
    head = _feed_head(
        "Robot Catalog — new robots and spec changes",
        "Field-level changes to mobile robot records: every old value, new value and source.",
        FEED_URL, SITE, "tag:htcrefactor.github.io,2026:robot-catalog/feed", _updated(g_events, meta))
    out = {"feed.xml": head + "".join(_entry(e) for e in g_events) + "</feed>\n"}

    feeds = [{
        "type": "global", "name": "Robot Catalog", "slug": "feed",
        "title": "Robot Catalog — new robots and spec changes",
        "url": FEED_URL, "page": SITE,
        "latest": _latest(g_events, meta), "entries": len(g_events),
    }]
    makers = [e for e in build_makers.maker_entries(robots) if e["slug"]]
    for mk in makers:
        ev = [e for e in events if e.get("manufacturer") == mk["name"]][:SCOPED_LIMIT]
        rel = "feeds/maker/%s.xml" % mk["slug"]
        page = build_makers.page_url(mk["slug"], "en")
        out[rel] = build_scoped("maker", mk["slug"], mk["name"], ev, page, meta)
        feeds.append({
            "type": "maker", "name": mk["name"], "slug": mk["slug"],
            "title": f"Robot Catalog — {mk['name']} robots: new models and spec changes",
            "url": f"{SITE}{rel}", "page": page, "models": mk["count"],
            "latest": _latest(ev, meta), "entries": len(ev),
        })
    cats = build_api.category_entries(robots)
    for cat in cats:
        ev = [e for e in events if e.get("category") == cat["category"]][:SCOPED_LIMIT]
        rel = "feeds/category/%s.xml" % cat["slug"]
        page = f"{SITE}table.html?cat={quote(cat['category'], safe='')}"
        out[rel] = build_scoped("category", cat["slug"], cat["category"], ev, page, meta)
        feeds.append({
            "type": "category", "name": cat["category"], "slug": cat["slug"],
            "title": f"Robot Catalog — {cat['category']}: new robots and spec changes",
            "url": f"{SITE}{rel}", "page": page, "robots": cat["count"],
            "latest": _latest(ev, meta), "entries": len(ev),
        })
    index = {
        "schema_version": SCHEMA_VERSION,
        "name": "Robot Catalog Atom feeds",
        "description": ("Atom 1.0 feeds of the changes the Robot Catalog records: the global feed.xml, "
                        "one feed per maker with a profile page and one per category. Every entry restates "
                        "a recorded change with its date, old and new values, the robot page, the changelog "
                        "entry and the source; a record whose verification is unconfirmed is labelled "
                        "unconfirmed. A maker or category feed keeps the latest 50 entries (feed.xml the "
                        "latest 100). Alphabetical, no score, no ranking."),
        "generated_date": meta.get("updated"),
        "data_version": meta.get("version"),
        "base_url": SITE + "feeds/",
        "count": len(feeds),
        "counts": {"makers": len(makers), "categories": len(cats)},
        "feeds": feeds,
    }
    out["feeds/index.json"] = json.dumps(index, ensure_ascii=False, indent=1) + "\n"
    return out


def _disk_files():
    """Files under feeds/, relative to the repo root."""
    found = []
    if os.path.isdir(FEEDS_DIR):
        for dirpath, _, names in os.walk(FEEDS_DIR):
            for n in names:
                p = os.path.join(dirpath, n)
                found.append(os.path.relpath(p, ROOT).replace(os.sep, "/"))
    return found


def write(limit=LIMIT):
    """Write feed.xml, feeds/maker/*.xml, feeds/category/*.xml and feeds/index.json, removing
    any stale file under feeds/. Returns a summary dict."""
    out = build_all()
    if limit != LIMIT:
        raise ValueError("build_feed.write only writes the standard feed set (limit %d)" % LIMIT)
    os.makedirs(FEEDS_DIR, exist_ok=True)
    written = set()
    for rel, text in out.items():
        path = os.path.join(ROOT, *rel.split("/"))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        written.add(rel)
    for rel in _disk_files():
        if rel not in written:
            os.remove(os.path.join(ROOT, *rel.split("/")))
            print("removed stale feed %s" % rel)
    sizes = [(rel, len(text.encode("utf-8"))) for rel, text in out.items()]
    largest_rel, largest_bytes = max(sizes, key=lambda x: x[1])
    scoped = [r for r in out if r.startswith("feeds/") and r.endswith(".xml")]
    return {"files": len(out), "scoped": len(scoped),
            "makers": sum(1 for r in scoped if r.startswith("feeds/maker/")),
            "categories": sum(1 for r in scoped if r.startswith("feeds/category/")),
            "largest": largest_rel, "largest_bytes": largest_bytes,
            "bytes": sum(b for _, b in sizes)}


def _parse_entries(xml_text):
    """(root updated, [{id, title, updated, link, category, summary}]) from one feed."""
    root = ElementTree.fromstring(xml_text)
    entries = []
    for e in root.findall(ATOM_NS + "entry"):
        link = e.find(ATOM_NS + "link")
        cat = e.find(ATOM_NS + "category")
        entries.append({
            "id": e.findtext(ATOM_NS + "id") or "",
            "title": e.findtext(ATOM_NS + "title") or "",
            "updated": e.findtext(ATOM_NS + "updated") or "",
            "link": link.get("href") if link is not None else "",
            "category": cat.get("term") if cat is not None else "",
            "summary": e.findtext(ATOM_NS + "summary") or "",
        })
    return root.findtext(ATOM_NS + "updated") or "", entries


def check(root=None):
    """Everything wrong with the scoped Atom feeds (issue #203), as a list of messages. Used by
    scripts/validate.py so CI fails on a stale, missing, orphan or malformed feed, on a maker with a
    page that has no feed, on a page whose atom link is missing, or on a feeds/index.json that does
    not match the feeds on disk."""
    import build_api
    import build_makers
    import build_usecases
    err = []
    out = build_all()
    robots, meta = load_catalog()
    info = robot_info(robots)
    expected_feeds = {rel: text for rel, text in out.items() if rel != "feed.xml"}
    disk = set(_disk_files())

    # 1. file set: every maker with a page and every category has a feed; nothing missing or stale
    for rel in sorted(set(expected_feeds) - disk):
        err.append("%s is missing: run scripts/merge.py (or scripts/build_feed.py)" % rel)
    for rel in sorted(disk - set(expected_feeds)):
        err.append("feeds/ holds stale or unexpected file %s: run scripts/build_feed.py" % rel)
    for rel in sorted(set(expected_feeds) & disk):
        path = os.path.join(ROOT, *rel.split("/"))
        if open(path, encoding="utf-8").read() != expected_feeds[rel]:
            err.append("%s is out of date: run scripts/merge.py (or scripts/build_feed.py)" % rel)

    # 2. every feed parses as Atom, stays inside its limit, marks unconfirmed records and keeps its
    #    own latest date (freshness: the feed's <updated> equals the newest entry it carries)
    for rel in sorted(r for r in expected_feeds if r.endswith(".xml")):
        path = os.path.join(ROOT, *rel.split("/"))
        if not os.path.exists(path):
            continue
        raw = open(path, encoding="utf-8").read()
        try:
            updated, entries = _parse_entries(raw)
        except Exception as e:
            err.append("%s is not valid XML (%s)" % (rel, e))
            continue
        limit = SCOPED_LIMIT
        if len(entries) > limit:
            err.append("%s carries %d entries, over the limit of %d" % (rel, len(entries), limit))
        newest = max((e["updated"] for e in entries if e["updated"]), default="")
        if newest and updated != newest:
            err.append("%s: <updated> %r does not match its newest entry %r" % (rel, updated, newest))
        for e in entries:
            if not (e["id"] and e["title"] and e["updated"] and e["link"] and e["category"]):
                err.append("%s: an entry is missing id, title, updated, link or category" % rel)
                continue
            m = e["link"].split("robot.html?id=", 1)
            rid = unquote(m[1]).split("&", 1)[0] if len(m) == 2 else ""
            rec = info.get(rid)
            if rel.startswith("feeds/maker/") and rec and rec["manufacturer"]:
                pass
            if rec and rec["verification"] == "unconfirmed" and "Unconfirmed" not in e["summary"]:
                err.append("%s: entry for unconfirmed record %s is not labelled unconfirmed" % (rel, rid))
            if "changelog.html#d-" not in e["summary"]:
                err.append("%s: entry for %s does not link its changelog entry" % (rel, rid))
        # the scope of the feed: every entry belongs to the maker / category the feed names
        slug = rel.split("/")[-1][:-4]
        if rel.startswith("feeds/maker/"):
            names = {e["name"] for e in build_makers.maker_entries(robots) if e["slug"] == slug}
            for e in entries:
                m = e["link"].split("robot.html?id=", 1)
                rid = unquote(m[1]).split("&", 1)[0] if len(m) == 2 else ""
                rec = info.get(rid)
                if names and rec and rec["manufacturer"] not in names:
                    err.append("%s: entry %s belongs to another maker (%s)" % (rel, rid, rec["manufacturer"]))
        if rel.startswith("feeds/category/"):
            cats = {c["category"] for c in build_api.category_entries(robots) if c["slug"] == slug}
            for e in entries:
                m = e["link"].split("robot.html?id=", 1)
                rid = unquote(m[1]).split("&", 1)[0] if len(m) == 2 else ""
                rec = info.get(rid)
                if cats and rec and rec["category"] not in cats:
                    err.append("%s: entry %s belongs to another category (%s)" % (rel, rid, rec["category"]))

    # 3. every maker with a page has a feed and links it; every use page links an atom feed
    makers = [e for e in build_makers.maker_entries(robots) if e["slug"]]
    for mk in makers:
        rel = "feeds/maker/%s.xml" % mk["slug"]
        if rel not in out:
            err.append("maker %r has a page but no feed %s" % (mk["name"], rel))
        for lang in ("en", "ko"):
            name = build_makers.page_file(mk["slug"], lang)
            path = os.path.join(ROOT, "maker", name)
            if not os.path.exists(path):
                continue
            text = open(path, encoding="utf-8").read()
            needle = '<link rel="alternate" type="application/atom+xml"'
            if needle not in text or ('href="feeds/maker/%s.xml"' % mk["slug"]) not in text:
                err.append("maker/%s does not declare its Atom feed feeds/maker/%s.xml" % (name, mk["slug"]))
    cfg = build_usecases.load_config()
    for uc in cfg.get("usecases") or []:
        cat = build_usecases.category_filter(uc)
        for lang in ("en", "ko"):
            name = build_usecases.page_file(uc["slug"], lang)
            path = os.path.join(ROOT, "use", name)
            if not os.path.exists(path):
                continue
            text = open(path, encoding="utf-8").read()
            needle = '<link rel="alternate" type="application/atom+xml"'
            if needle not in text:
                err.append("use/%s declares no Atom feed link" % name)
            elif cat:
                want = 'href="feeds/category/%s.xml"' % build_api.category_slug(cat)
                if want not in text:
                    err.append("use/%s does not point at its category feed feeds/category/%s.xml"
                               % (name, build_api.category_slug(cat)))
    robot_page = os.path.join(ROOT, "robot.html")
    if os.path.exists(robot_page) and "feeds/maker/" not in open(robot_page, encoding="utf-8").read():
        err.append("robot.html does not point a robot at its maker feed (feeds/maker/<slug>.xml)")

    # 4. feeds/index.json lists every feed, and only feeds the build writes
    idx_path = os.path.join(ROOT, "feeds", "index.json")
    if not os.path.exists(idx_path):
        err.append("feeds/index.json is missing: run scripts/merge.py (or scripts/build_feed.py)")
    else:
        try:
            idx = json.load(open(idx_path, encoding="utf-8"))
        except ValueError as e:
            err.append("feeds/index.json is not valid JSON (%s)" % e)
            idx = None
        if idx is not None:
            want_urls = {FEED_URL} | {f"{SITE}{r}" for r in expected_feeds if r.endswith(".xml")}
            got_urls = {f.get("url") for f in idx.get("feeds") or [] if isinstance(f, dict)}
            if got_urls != want_urls:
                err.append("feeds/index.json lists %d feeds, the build has %d: run scripts/build_feed.py"
                           % (len(got_urls), len(want_urls)))
            if (idx.get("generated_date") != meta.get("updated")
                    or idx.get("data_version") != meta.get("version")):
                err.append("feeds/index.json is stale (generated_date/data_version): run scripts/build_feed.py")
            if idx.get("count") != len(want_urls):
                err.append("feeds/index.json count does not match its feed list")
            counts = idx.get("counts") or {}
            if (counts.get("makers") != len(makers)
                    or counts.get("categories") != len(build_api.category_entries(robots))):
                err.append("feeds/index.json counts do not match the makers and categories in the data")

    # 5. llms.txt lists the feed index and the feed paths
    llms_path = os.path.join(ROOT, "llms.txt")
    if os.path.exists(llms_path):
        llms = open(llms_path, encoding="utf-8").read()
        for needle, why in (("## Atom feeds", "an Atom feeds section"),
                            ("feeds/index.json", "the feed index"),
                            ("feeds/maker/", "the maker feed path"),
                            ("feeds/category/", "the category feed path")):
            if needle not in llms:
                err.append("llms.txt has no %s (%s): run scripts/build_llms.py" % (why, needle))
    return err


if __name__ == "__main__":
    args = sys.argv[1:]
    limit = int(args[args.index("--limit") + 1]) if "--limit" in args else LIMIT
    if limit != LIMIT:
        xml = build(limit)
        with open(os.path.join(ROOT, "feed.xml"), "w", encoding="utf-8", newline="\n") as f:
            f.write(xml)
        print(f"feed.xml: {len(collect(limit))} entries")
    else:
        summary = write()
        print("feed.xml: %d entries; feeds: %d files (%d maker, %d category, feeds/index.json), "
              "largest %s (%d bytes), total %d bytes"
              % (len(collect(LIMIT)), summary["files"], summary["makers"], summary["categories"],
                 summary["largest"], summary["largest_bytes"], summary["bytes"]))
