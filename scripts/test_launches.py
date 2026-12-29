#!/usr/bin/env python3
"""Checks for the launch calendar (issue #259) beyond scripts/validate.py.

  - data invariants: every launch value has its own https maker source that is also in the
    record's sources; dates are real ISO dates; ship_window is one short line; no source without
    a value; no launch value on a non-mobile record
  - the built artifacts: pages, data/launches.ics, data/launches/<id>.ics, launches.xml equal a
    fresh build and pass build_launches.check()
  - the shipped ICS parses as RFC 5545, every VEVENT sits in the window, UIDs are unique and a
    sample event's DTSTART is the milestone date
  - synthetic records: only dated milestones inside the window become events; a ship_window in
    words never becomes one; months are ordered by date; a record whose date has dropped out of
    the window has no per-robot file
  - i18n parity: every launches_* key (and the four field labels) exists in EN and KO

Usage: python3 scripts/test_launches.py
"""
import datetime
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_launches as bl  # noqa: E402
import build_usecases as uc  # noqa: E402

ROOT = bl.ROOT
ok_n = fail = 0


def ok(cond, msg, detail=""):
    global ok_n, fail
    if cond:
        ok_n += 1
        print("ok  ", msg)
    else:
        fail += 1
        print("FAIL", msg, ("— " + str(detail)) if detail else "")


def main():
    robots, meta = bl.load_catalog(ROOT)
    strings, value_ko = uc.load_strings()
    recs = {r["id"]: r for r in robots}

    # ---- data invariants
    with_any = [r for r in robots if any(r.get(f) for f in bl.LAUNCH_FIELDS)]
    ok(len(with_any) > 0, "records carry launch fields (%d records)" % len(with_any))
    bad_fmt, bad_src, orphan = [], [], []
    for r in robots:
        rid = r["id"]
        srcs = r.get("sources") or []
        for f in bl.LAUNCH_DATE_FIELDS:
            v = r.get(f)
            s = r.get(f + "_source")
            if v is not None:
                try:
                    datetime.date.fromisoformat(v)
                    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", v):
                        bad_fmt.append((rid, f, v))
                except Exception:
                    bad_fmt.append((rid, f, v))
                if not (isinstance(s, str) and s.startswith("https://") and s in srcs):
                    bad_src.append((rid, f, s))
            elif s is not None:
                orphan.append((rid, f))
        sw = r.get("ship_window")
        sws = r.get("ship_window_source")
        if sw is not None:
            if not isinstance(sw, str) or not sw.strip() or len(sw) > 80 or "\n" in sw:
                bad_fmt.append((rid, "ship_window", sw))
            if not (isinstance(sws, str) and sws.startswith("https://") and sws in srcs):
                bad_src.append((rid, "ship_window", sws))
        elif sws is not None:
            orphan.append((rid, "ship_window"))
    ok(not bad_fmt, "every launch date is a real YYYY-MM-DD date and every ship_window one short line", bad_fmt[:3])
    ok(not bad_src, "every launch value has an https maker source also listed in the record's sources", bad_src[:3])
    ok(not orphan, "no *_source without its launch value", orphan[:3])

    # ---- built artifacts equal a fresh build and pass check()
    files, model, fresh = bl.build_all(ROOT, robots, meta, strings, value_ko)
    errs = bl.check(ROOT)
    ok(not errs, "build_launches.check() reports no problem", errs[:3])
    for rel in files:
        p = os.path.join(ROOT, rel)
        ok(os.path.exists(p) and open(p, encoding="utf-8", newline="").read() == files[rel],
           "%s equals a fresh build" % rel) if rel in ("launches.html", "launches.ko.html", bl.ICS_FILE,
                                                        bl.ATOM_FILE) else None
    ok(os.path.exists(os.path.join(ROOT, bl.ICS_FILE)), "data/launches.ics exists")

    # ---- ICS checks through the shipped parser
    text = open(os.path.join(ROOT, bl.ICS_FILE), encoding="utf-8", newline="").read()
    cal, problems = bl.parse_ics(text, bl.ICS_FILE)
    ok(not problems, "data/launches.ics parses as RFC 5545 (CRLF, folding, properties)", problems[:3])
    evs = cal["events"]
    ok(len(evs) == model["stats"]["dated"], "one VEVENT per dated milestone in the window (%d)" % len(evs))
    uids = [e.get("UID") for e in evs]
    ok(len(uids) == len(set(uids)), "VEVENT UIDs are unique")
    start = model["start"]
    out_of_window = []
    for e in evs:
        ds = e.get("DTSTART", "")
        d = datetime.date(int(ds[:4]), int(ds[4:6]), int(ds[6:8]))
        if d < start:
            out_of_window.append(e.get("UID"))
    ok(not out_of_window, "every VEVENT date is inside the launch window (>= %s)" % start.isoformat(), out_of_window[:3])
    ok(all("http" in (e.get("DESCRIPTION") or "") for e in evs),
       "every VEVENT description carries its maker source URL")
    # a sample: the OMRON LD-150 announced milestone
    sample = next((e for e in evs if e.get("UID", "").startswith("omron-ld-150-announced_date@")), None)
    ok(sample is not None and sample.get("DTSTART") == "20261118" and sample.get("DTEND") == "20261119",
       "sample VEVENT DTSTART/DTEND is the milestone day and the next day (all-day)",
       sample and (sample.get("DTSTART"), sample.get("DTEND")))
    ok(all("ship_window" not in e.get("UID", "") for e in evs),
       "a ship_window in words has no calendar event")

    # ---- per-robot files
    per = {k for k in files if k.startswith(bl.ICS_DIR + "/")}
    on_disk = {bl.ICS_DIR + "/" + n for n in os.listdir(os.path.join(ROOT, bl.ICS_DIR)) if n.endswith(".ics")}
    ok(per == on_disk, "data/launches/ holds exactly the per-robot files of the current window (%d)" % len(per))
    ok(all(("data/launches/%s.ics" % rid) in per for rid in
           {m["id"] for _, ms in model["months"] for m in ms}),
       "each record with a dated milestone in the window has its own .ics")
    ok(not any(("data/launches/%s.ics" % r["id"]) in per for r in model["windows"]),
       "a record with only a ship_window text has no .ics")
    one = next(iter(sorted(per)))
    c2, p2 = bl.parse_ics(open(os.path.join(ROOT, one), encoding="utf-8", newline="").read(), one)
    ok(not p2 and len(c2["events"]) >= 1, "%s parses and holds its event(s)" % one, p2[:2])

    # ---- pages
    page_en = open(os.path.join(ROOT, "launches.html"), encoding="utf-8").read()
    page_ko = open(os.path.join(ROOT, "launches.ko.html"), encoding="utf-8").read()
    ok(page_en.count(">Add to calendar<") == sum(len(ms) for _, ms in model["months"]),
       "launches.html has one Add to calendar link per dated milestone")
    ok(page_ko.count(">캘린더에 추가<") == sum(len(ms) for _, ms in model["months"]),
       "launches.ko.html has the Korean Add to calendar links")
    for ym, _ in model["months"]:
        ok(('id="m-%s"' % ym) in page_en, "launches.html has the month group %s" % ym)
        ok(bl.month_label(ym, "ko") in page_ko, "launches.ko.html names %s in Korean" % ym)
    ok("data/launches.ics" in page_en and "launches.xml" in page_en,
       "launches.html links the calendar feed and the Atom feed")
    ok("no score" in page_en.lower() or "no ranking" in page_en.lower() or "not ranked" in page_en.lower()
       or "no recommendation" in page_en.lower(), "launches.html says records are not scored or ranked")

    # ---- Atom
    from xml.etree import ElementTree as ET
    feed = ET.fromstring(open(os.path.join(ROOT, bl.ATOM_FILE), encoding="utf-8").read())
    entries = feed.findall(bl.ATOM + "entry")
    ok(len(entries) == model["stats"]["records"], "launches.xml has one entry per listed robot (%d)" % len(entries))
    ok(all((e.findtext(bl.ATOM + "link") or "") or e.find(bl.ATOM + "link") is not None for e in entries),
       "every Atom entry links its robot page")
    ok(all((e.findtext(bl.ATOM + "updated") or "") for e in entries), "every Atom entry has an updated date")

    # ---- synthetic records
    ref = datetime.date(2026, 12, 29)
    smeta = {"updated": ref.isoformat(), "version": "test"}
    synth = [
        {"id": "a", "name": "A", "manufacturer": "M", "category": "AMR", "verification": "official",
         "announced_date": "2026-12-01", "announced_date_source": "https://x.example/a",
         "ship_window": "Q1 2027", "ship_window_source": "https://x.example/a"},
        {"id": "b", "name": "B", "manufacturer": "M", "category": "AMR", "verification": "official",
         "ship_window": "Q2 2027", "ship_window_source": "https://x.example/b"},
        {"id": "c", "name": "C", "manufacturer": "M", "category": "AMR", "verification": "official",
         "announced_date": "2026-01-01", "announced_date_source": "https://x.example/c",
         "preorder_open_date": "2027-02-01", "preorder_open_date_source": "https://x.example/c"},
        {"id": "d", "name": "D", "manufacturer": "M", "category": "AMR", "verification": "official",
         "first_delivery_date": "2027-03-15", "first_delivery_date_source": "https://x.example/d"},
    ]
    m2 = bl.collect(synth, smeta)
    ok([ym for ym, _ in m2["months"]] == ["2026-12", "2027-02", "2027-03"],
       "synthetic: months are ordered by date and an old date is left out", [ym for ym, _ in m2["months"]])
    ok([r["id"] for r in m2["windows"]] == ["b"], "synthetic: a ship_window-only record is listed apart")
    ok(sorted(e["id"] for e in bl.all_events(m2)) == ["a", "c", "d"],
       "synthetic: only dated milestones inside the window become events")
    ok(m2["stats"]["dated"] == 3 and m2["stats"]["records"] == 4, "synthetic: stats count records and milestones",
       m2["stats"])
    ok(all("2027" not in e["start"] for e in bl.all_events(m2) if e["id"] == "a"),
       "synthetic: a ship_window text never becomes an event date")

    # ---- i18n parity
    need = list(bl.REQUIRED_I18N) + ["f_announced_date", "f_preorder_open_date",
                                     "f_first_delivery_date", "f_ship_window"]
    miss = [k for k in need if k not in strings["en"] or k not in strings["ko"]]
    ok(not miss, "every launch string exists in EN and KO", miss[:5])
    en_l = {k for k in strings["en"] if k.startswith("launches_") or k == "nav_launches"}
    ko_l = {k for k in strings["ko"] if k.startswith("launches_") or k == "nav_launches"}
    ok(en_l == ko_l, "launches_* keys match between EN and KO", sorted(en_l ^ ko_l)[:5])

    print("\ntest_launches: %s (%d checks passed, %d failed)" % ("all checks passed" if not fail else "FAILED",
                                                                 ok_n, fail))
    sys.exit(1 if fail else 0)


if __name__ == "__main__":
    main()
