#!/usr/bin/env python3
"""Tests for the Recent changes pages (issue #213).

1. Files and determinism: changes.html and changes.ko.html equal a fresh build from data/history
   and data/robots.json, and building twice gives identical bytes.
2. Window: twelve Monday-Sunday week sections, newest first, ending with the week that contains the
   data version date; the last week is five weeks before the start of the last twelve; a week
   with no recorded event says so and lists nothing.
3. Facts only: the counts on the page (added robots, changed spec fields, status changes, removed
   or moved) equal what data/history records for events inside the window; every entry is inside
   the window; every added/updated robot link points at a record that exists; bookkeeping fields
   (sources, note ...) are not listed as changed spec fields.
4. Head and links: GTM-N5QZLXVX, meta description, canonical, EN/KO/x-default alternates,
   data-version and window meta equal data/robots.json; the shared footer links the page; sitemap.xml
   and llms.txt list both pages.
5. EN/KO parity: both pages have the same week sections, robot links and entry counts, and every
   chg_* / nav_changes key exists in both languages.

Run: python3 scripts/test_changes.py
"""
import datetime
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import build_changes  # noqa: E402
import build_usecases as uc  # noqa: E402

fails = []


def ok(cond, label, detail=""):
    print(("ok   " if cond else "FAIL ") + label + ((" — " + detail) if detail and not cond else ""))
    if not cond:
        fails.append(label)


def eq(got, want, label):
    ok(got == want, label, "got %r, want %r" % (got, want))


def main():
    robots, meta = build_changes.load_catalog()
    strings, _ = uc.load_strings()
    pages, model, fresh = build_changes.build_all(robots=robots, meta=meta, strings=strings)
    pages2, _, _ = build_changes.build_all(robots=robots, meta=meta, strings=strings)
    ok(pages == pages2, "building twice gives identical pages")
    for name in ("changes.html", "changes.ko.html"):
        path = os.path.join(ROOT, name)
        ok(os.path.exists(path), name + " exists")
        if os.path.exists(path):
            eq(open(path, encoding="utf-8").read(), pages[name], name + " equals a fresh build")

    en, ko = pages["changes.html"], pages["changes.ko.html"]

    # 2. Window ---------------------------------------------------------------------------------
    weeks = model["weeks"]
    eq(len(weeks), 12, "twelve week sections")
    ok(all(w["start"].weekday() == 0 for w in weeks), "every week starts on a Monday")
    starts = [w["start"] for w in weeks]
    eq(starts, sorted(starts, reverse=True), "weeks are newest first")
    ref = datetime.date.fromisoformat(meta["updated"])
    eq(weeks[0]["start"], build_changes.week_start(ref), "first week contains the data version date")
    eq((weeks[0]["start"] - weeks[-1]["start"]).days, 7 * 11, "twelve weeks span eleven week gaps")
    sec_ids = re.findall(r'<section class="panel" id="w-(\d{4}-\d{2}-\d{2})">', en)
    eq(sec_ids, [w["start"].isoformat() for w in weeks], "all twelve week sections in the English page")
    eq(re.findall(r'<section class="panel" id="w-(\d{4}-\d{2}-\d{2})">', ko), sec_ids,
       "the Korean page has the same week sections")

    # 3. Facts only -----------------------------------------------------------------------------
    events = build_changes.load_events(robots)
    start, end = build_changes.window(meta)
    in_win = [e for e in events if start <= e["week"] <= end]
    added = [e for e in in_win if e["type"] == "added"]
    removed = [e for e in in_win if e["type"] == "removed"]
    folds = build_changes.variant_folds(events)
    removed_ids = {e["id"] for e in removed}
    spec_n = status_n = 0
    variants_extra = 0
    for e in in_win:
        if e["type"] != "updated":
            continue
        for c in e["changes"]:
            f = c.get("field")
            if f == "status":
                status_n += 1
            elif f == "variants":
                before = {v.get("id") for v in (c.get("from") or []) if isinstance(v, dict)}
                for v in c.get("to") or []:
                    if isinstance(v, dict) and v.get("id") and v.get("id") not in before \
                            and v["id"] not in removed_ids:
                        variants_extra += 1
            elif f not in build_changes.BOOKKEEPING:
                spec_n += 1
    st = model["stats"]
    eq(st["added"], len(added), "added count equals data/history added events in the window")
    eq(st["fields"], spec_n, "field-change count equals data/history spec changes in the window")
    eq(st["status"], status_n, "status-change count equals data/history status changes in the window")
    eq(st["moved"], len(removed) + variants_extra,
       "removed/moved count equals removed events plus unfolded variant moves")
    eq(st["weeks"], sum(1 for w in weeks if w["added"] or w["fields"] or w["status"] or w["moved"]),
       "weeks-with-changes count")
    ids = {r["id"] for r in robots}
    q = lambda s: s.replace('&amp;', '&')
    linked = {q(x) for x in re.findall(r'robot\.html\?id=([^"&]+)', en)}
    ok(all(i in ids or i in removed_ids for i in linked), "every robot link points at a catalog record")
    ok(all(('id=' + e["id"]) in en for e in added), "every added robot in the window is listed")
    ok(all(e["id"] in en for e in removed), "every removed record in the window is listed")
    # An event before the window must not show up: its robot id and date pair is absent.
    old = [e for e in events if e["week"] < start]
    ok(all(("#w-" + e["week"].isoformat()) not in en for e in old), "no week before the window is shown")
    # Bookkeeping fields are not listed as spec changes (the words can still occur inside a value).
    ok(all(('<li>%s: <span class="muted">' % f) not in en for f in
           ("sources", "note", "notes", "summary", "verification", "official_url", "terrain_source")),
       "bookkeeping fields are not listed as a changed spec field")
    # Newest first inside a week: the date on the first added/updated row is not older than the last.
    for w in weeks:
        d_added = [e["date"] for e in w["added"]]
        ok(d_added == sorted(d_added, reverse=True), "added robots inside a week are newest first")

    # 4. Head and links -------------------------------------------------------------------------
    for name, text, lang in (("changes.html", en, "en"), ("changes.ko.html", ko, "ko")):
        ok(('<html lang="%s">' % lang) in text, name + " declares its language")
        for needle, why in (("GTM-N5QZLXVX", "GTM snippet"), ('<meta name="description" content="',
                           "meta description"), ('rel="canonical"', "canonical link"),
                           ('hreflang="en"', "en alternate"), ('hreflang="ko"', "ko alternate"),
                           ('hreflang="x-default"', "x-default alternate")):
            ok(needle in text, name + " has " + why)
        ok('content="%s"' % meta["version"] in text, name + " carries the data version")
        ok('content="%s"' % fresh["changes-window-start"] in text, name + " carries the window start")
        ok('content="%s"' % fresh["changes-window-end"] in text, name + " carries the window end")
        ok('content="%s"' % fresh["changes-latest-event"] in text, name + " carries the latest event")
        ok("changes.ko.html" in text and "changes.html" in text, name + " links its twin")
    app_js = open(os.path.join(ROOT, "assets", "app.js"), encoding="utf-8").read()
    foot = re.search(r"function footer\(meta\)\{.*?\n", app_js)
    ok(bool(foot) and 'changes${ko?".ko":""}.html' in foot.group(0) and "nav_changes" in foot.group(0),
       "the shared footer links changes.html (Korean: changes.ko.html)")
    sitemap = open(os.path.join(ROOT, "sitemap.xml"), encoding="utf-8").read()
    llms = open(os.path.join(ROOT, "llms.txt"), encoding="utf-8").read()
    for name in ("changes.html", "changes.ko.html"):
        ok(name in sitemap, "sitemap.xml lists " + name)
        ok(name in llms, "llms.txt lists " + name)

    # 5. EN/KO parity and strings ---------------------------------------------------------------
    eq(len(re.findall(r"<li>", en)), len(re.findall(r"<li>", ko)), "EN and KO have the same number of rows")
    eq(len(re.findall(r"robot\.html\?id=", en)), len(re.findall(r"robot\.html\?id=", ko)),
       "EN and KO link the same number of robot pages")
    eq(re.findall(r'<b>(\d+)</b>', en), re.findall(r'<b>(\d+)</b>', ko), "EN and KO show the same stats")
    for k in build_changes.REQUIRED_I18N:
        ok(k in strings["en"] and k in strings["ko"], "i18n key %s exists in EN and KO" % k)
    ok(set(strings["en"]) == set(strings["ko"]), "assets/i18n.js keys are symmetric across languages")
    ok("no recorded changes this week" in en.lower(), "an empty week says so")
    ok("No scoring" in en or "scored or ranked" in en, "the page states that nothing is scored or ranked")

    print()
    print("test_changes: %s" % ("all checks passed" if not fails else "%d failed" % len(fails)))
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
