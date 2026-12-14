#!/usr/bin/env python3
"""Unit test for the pipeline view (issue #175).

The page runs assets/pipeline.js, and this test runs the very same file through a JavaScript engine
(quickjs) instead of re-implementing the grouping in Python, so what is tested is what ships.

It checks four things:
1. Grouping: every record whose status is Announced, Prototype or Pre-order lands in exactly one
   group, every record with no stated release year lands in "unspecified" (never in a guessed year),
   the years run newest first with "unspecified" last, and the names inside a group are alphabetical.
2. Filters and the shareable URL: category, country and status narrow the list, together they narrow
   further, and the filter state survives a query-string round trip unchanged.
3. The price is read as recorded — the undated price_usd as such, a dated observation in its own
   currency with the newest date and a "from" figure ahead of a rental rate — and a record with no
   price yields none.
4. "Recently added" reads feed.xml: only "added" events inside the window count, the day comes from
   the feed, and a record's own history gives its added date and later change count.

5. EN/KO parity in assets/i18n.js, and that every string pipeline.html uses exists in both languages.

Run: python3 scripts/test_pipeline.py   (needs the quickjs module: python3 -m pip install quickjs)
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PIPELINE_JS = os.path.join(ROOT, "assets", "pipeline.js")
I18N_JS = os.path.join(ROOT, "assets", "i18n.js")
PAGE = os.path.join(ROOT, "pipeline.html")
ROBOTS = os.path.join(ROOT, "data", "robots.json")

fails = []


def ok(cond, label, detail=""):
    if cond:
        print(f"ok   {label}")
    else:
        fails.append(f"{label}{(' — ' + detail) if detail else ''}")
        print(f"FAIL {label}{(' — ' + detail) if detail else ''}")


def eq(got, want, label):
    ok(got == want, label, f"got {got!r}, want {want!r}")


def main():
    try:
        import quickjs
    except ImportError:
        sys.exit("test_pipeline: quickjs is required — python3 -m pip install quickjs")

    ctx = quickjs.Context()
    ctx.eval(open(PIPELINE_JS, encoding="utf-8").read())
    robots = json.load(open(ROBOTS, encoding="utf-8"))["robots"]

    def js(expr, *args):
        return json.loads(ctx.eval("JSON.stringify(%s)" % (expr % tuple(json.dumps(a, ensure_ascii=False) for a in args))))

    # The records this view is about, by the rule in the issue: the schema's three stages, plus the
    # one record that still spells Pre-order without the hyphen.
    canon = {"Announced", "Prototype", "Pre-order"}
    pipeline = [r for r in robots if r.get("status") in canon or r.get("status") == "Preorder"]
    ok(len(pipeline) > 0, f"the catalog has {len(pipeline)} records in the pipeline stages")

    # 1. Grouping -------------------------------------------------------------------------------
    groups = js("plGroups(%s, %s)", pipeline, {})
    seen = {}
    for g in groups:
        for r in g["rows"]:
            seen.setdefault(r["id"], []).append(g["key"])
    eq(sorted(seen), sorted(r["id"] for r in pipeline), "every pipeline record is grouped")
    eq([k for ids in seen.values() for k in ids if len(ids) > 1], [], "no record is listed in two groups")

    def is_year(v):
        return isinstance(v, int) and not isinstance(v, bool) and 1990 <= v <= 2100

    want_unspecified = sorted(r["id"] for r in pipeline if not is_year(r.get("release_year")))
    got_unspecified = sorted(r["id"] for g in groups if g["year"] is None for r in g["rows"])
    eq(got_unspecified, want_unspecified, "a record with no stated year is in the unspecified group, and only those")

    year_keys = [g["year"] for g in groups if g["year"] is not None]
    eq(year_keys, sorted(year_keys, reverse=True), "year groups run newest first")
    eq(groups[-1]["year"] if groups else None, None, "the unspecified group is last")
    for g in groups:
        if g["year"] is not None:
            eq(sorted({r["release_year"] for r in g["rows"]}), [g["year"]], f"group {g['year']} holds only records stating that year")
        names = [r["name"] for r in g["rows"]]
        eq(names, sorted(names), f"group {g['key']} is alphabetical by name")

    # A record whose status is outside the three stages is never pulled in, and a year outside a
    # believable range is treated as no year rather than grouped on it.
    synth = [
        {"id": "t-pipe", "name": "Pipe", "status": "Announced", "release_year": 2027},
        {"id": "t-noyear", "name": "NoYear", "status": "Prototype", "release_year": None},
        {"id": "t-text", "name": "TextYear", "status": "Pre-order", "release_year": "2027"},
        {"id": "t-old", "name": "OldYear", "status": "Pre-order", "release_year": 1899},
        {"id": "t-com", "name": "Commercial", "status": "Commercial", "release_year": 2026},
        {"id": "t-pilot", "name": "Pilot", "status": "Pilot", "release_year": 2026},
    ]
    sg = {g["key"]: [r["id"] for r in g["rows"]] for g in js("plGroups(%s, %s)", synth, {})}
    eq(sg.get("2027"), ["t-pipe"], "a stated year 2027 is its own group")
    eq(sorted(sg.get("unspecified") or []), ["t-noyear", "t-old", "t-text"],
       "no year, a text year and an impossible year all go to unspecified")
    ok("t-com" not in str(sg) and "t-pilot" not in str(sg), "Commercial and Pilot records stay out of the pipeline")

    # 2. Filters and the shareable URL ----------------------------------------------------------
    eq(len(js("plFilter(%s, %s)", pipeline, {})), len(pipeline), "an empty filter keeps every pipeline record")
    some = pipeline[0]
    only = js("plFilter(%s, %s)", pipeline, {"cat": some["category"]})
    eq(sorted({r["category"] for r in only}), [some["category"]], "the category filter keeps one category")
    ok(len(only) < len(pipeline), "the category filter actually narrows the list", f"{len(only)} of {len(pipeline)}")
    combo = js("plFilter(%s, %s)", pipeline, {"cat": some["category"], "country": some["country"], "status": "Pre-order"})
    ok(all(r["category"] == some["category"] and r["country"] == some["country"] and r["status"] in ("Pre-order", "Preorder") for r in combo),
       "category, country and status apply together")
    eq(js("plFilter(%s, %s)", pipeline, {"country": "Nowhere"}), [], "a country no record has matches nothing")
    f = {"cat": "Humanoid", "country": "China", "status": "Prototype"}
    params = ctx.eval("plParams(%s)" % json.dumps(f))
    pairs = dict(kv.split("=", 1) for kv in params.split("&") if kv)
    back = js("plRead(function(k){var p=%s;return p[k]===undefined?null:p[k];})" % json.dumps(pairs))
    eq(back, f, "the filter state survives a query-string round trip")
    eq(ctx.eval("plParams({cat:'',country:'',status:''})"), "", "an empty filter writes no query string")

    # 3. Price as recorded ---------------------------------------------------------------------
    eq(js("plPrice(%s)", {"price_usd": 2490})["legacy"], True, "an undated price_usd is shown as the recorded price")
    eq(js("plPrice(%s)", {"price_usd": 2490})["amount"], 2490, "price_usd keeps its amount")
    obs = {"price_usd": None, "price_observations": [
        {"date": "2026-01-05", "amount": 1000, "currency": "USD", "kind": "list"},
        {"date": "2026-11-17", "amount": 500, "currency": "USD", "kind": "rental"},
        {"date": "2026-11-17", "amount": 2490, "currency": "USD", "kind": "from"},
    ]}
    p = js("plPrice(%s)", obs)
    eq((p["amount"], p["kind"], p["date"], p["currency"]), (2490, "from", "2026-11-17", "USD"),
       "the newest observation date wins, and 'from' comes before a rental rate on that date")
    eq(js("plPrice(%s)", {"price_usd": None, "price_observations": None}), None, "a record with no price yields none")
    eq(js("plPrice(%s)", {"price_usd": None, "price_observations": []}), None, "an empty observation list yields none")
    eq(js("plPrice(%s)", {"price_usd": None, "price_observations": [
        {"date": "2026-03-01", "amount": 3000, "currency": "CNY", "kind": "list"}]})["currency"], "CNY",
       "a price stays in the currency the maker states (nothing is converted)")

    # 4. Recently added from feed.xml ----------------------------------------------------------
    feed = """<?xml version="1.0" encoding="utf-8"?>
<feed xmlns="http://www.w3.org/2005/Atom">
  <entry>
    <id>tag:x/added/2026-12-01</id><title>New robot: Test One</title><updated>2026-12-01T00:00:00Z</updated>
    <link rel="alternate" type="text/html" href="https://example.org/robot.html?id=test-one"/>
    <category term="added"/>
    <summary type="html">&lt;p&gt;x &amp; y&lt;/p&gt;</summary>
  </entry>
  <entry>
    <id>tag:x/updated/2026-12-10</id><title>Test Two: 2 fields changed</title><updated>2026-12-10T00:00:00Z</updated>
    <link rel="alternate" type="text/html" href="https://example.org/robot.html?id=test-two"/>
    <category term="updated"/>
  </entry>
  <entry>
    <id>tag:x/added/2026-10-01</id><title>New robot: Test Old</title><updated>2026-10-01T00:00:00Z</updated>
    <link rel="alternate" type="text/html" href="https://example.org/robot.html?id=test-old"/>
    <category term="added"/>
  </entry>
</feed>"""
    entries = js("plFeedEntries(%s)", feed)
    eq([e["id"] for e in entries], ["test-two", "test-one", "test-old"], "feed entries are read newest first, with the record id from the link")
    eq(entries[1]["title"], "New robot: Test One", "the entry title is decoded from the feed")
    recent = js("plRecentAdded(%s)", entries)
    eq([e["id"] for e in recent], ["test-one"], "only 'added' events inside 30 days of the newest event count")
    ok(len(recent) == 1, "the window is measured from the feed's newest event, not the clock")
    hist = {"id": "test-one", "events": [
        {"date": "2026-12-01", "type": "added", "changes": []},
        {"date": "2026-12-05", "type": "updated", "changes": [{"field": "payload_kg", "from": None, "to": 100}]},
        {"date": "2026-12-09", "type": "updated", "changes": [{"field": "weight_kg", "from": None, "to": 90}]},
    ]}
    info = js("plHistoryInfo(%s)", hist)
    eq((info["added"], info["updates"], info["last"]), ("2026-12-01", 2, "2026-12-09"),
       "a record's history gives its added date, later change count and last change")
    eq(js("plHistoryInfo(null)"), {"added": None, "updates": 0, "last": None}, "no history file reads as no information")

    # The real feed, if it is there: every id it names for an "added" event is a record we can link.
    feed_path = os.path.join(ROOT, "feed.xml")
    if os.path.exists(feed_path):
        real = js("plFeedEntries(%s)", open(feed_path, encoding="utf-8").read())
        ids = {r["id"] for r in robots}
        unknown = sorted({e["id"] for e in real if e["kind"] == "added" and e["id"] and e["id"] not in ids})
        eq(unknown, [], "every robot the feed reports as added is a record in data/robots.json")

    # 5. EN/KO parity --------------------------------------------------------------------------
    i18n = quickjs.Context()
    i18n.eval(open(I18N_JS, encoding="utf-8").read())
    en = set(json.loads(i18n.eval("JSON.stringify(Object.keys(I18N.en))")))
    ko = set(json.loads(i18n.eval("JSON.stringify(Object.keys(I18N.ko))")))
    eq(sorted(en - ko), [], "every EN string has a KO string")
    eq(sorted(ko - en), [], "every KO string has an EN string")
    page = open(PAGE, encoding="utf-8").read()
    used = set(re.findall(r'data-i18n="([A-Za-z0-9_]+)"', page)) | set(re.findall(r't\("([A-Za-z0-9_]+)"', page))
    used |= set(re.findall(r'"((?:pl|kind)_[a-z0-9_]+)"', page)) | {"nav_pipeline"}
    eq(sorted(k for k in used if k not in en), [], "every string pipeline.html uses exists in EN")
    eq(sorted(k for k in used if k not in ko), [], "every string pipeline.html uses exists in KO")
    value_ko = json.loads(i18n.eval("JSON.stringify(VALUE_KO)"))
    for s in ("Announced", "Prototype", "Pre-order"):
        ok(s in value_ko, f"the status {s} has a Korean label in VALUE_KO")

    print()
    if fails:
        print(f"{len(fails)} failure(s):")
        for f in fails:
            print(" -", f)
        return 1
    print("pipeline: all checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
