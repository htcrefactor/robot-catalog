#!/usr/bin/env python3
"""Tests for the official downloads field (issue #206).

1. Data: every `downloads` entry has a schema `type`, an https `url` that is also in the record's
   `sources`, a label and an optional language code; no record repeats a URL; at least 40 records
   carry the list, and the humanoid/quadruped makers named by the issue are among them.
2. The helpers the pages use (`DOWNLOAD_TYPES`, `dlTypeKey`, `dlTypeLabel`, `downloadList`,
   `hasDownloads`, `downloadTypes`) are read from assets/app.js and run through quickjs, so what
   is tested is what ships.
3. EN/KO parity: every downloads string the pages use exists in both languages, and the pages wire
   the panel, the table column and the shareable `?dl=` filter.
4. Export layers: data/robots.csv carries the three downloads columns, a filled record's Markdown,
   JSON-LD file, API maker file, llms-full.txt line and Parquet core columns carry the list.

Run: python3 scripts/test_downloads.py
"""
import csv
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROBOTS = os.path.join(ROOT, "data", "robots.json")
APP_JS = os.path.join(ROOT, "assets", "app.js")
I18N_JS = os.path.join(ROOT, "assets", "i18n.js")

DOWNLOAD_TYPES = ["datasheet", "manual", "cad", "urdf", "mjcf", "sdk", "other"]
NEW_I18N = ["dl_title", "col_downloads", "dl_filter", "dl_all", "dl_has",
            "dl_type_datasheet", "dl_type_manual", "dl_type_cad", "dl_type_urdf",
            "dl_type_mjcf", "dl_type_sdk", "dl_type_other", "dl_note"]

fails = []


def ok(cond, label, detail=""):
    print(("ok   " if cond else "FAIL ") + label + (("  — " + detail) if detail and not cond else ""))
    if not cond:
        fails.append(label)


def main():
    robots = json.load(open(ROBOTS, encoding="utf-8"))["robots"]

    # 1. data invariants
    bad = []
    filled = 0
    by_type = {k: 0 for k in DOWNLOAD_TYPES}
    makers_with = set()
    for r in robots:
        rid = r["id"]
        dls = r.get("downloads")
        if dls is None:
            continue
        if not isinstance(dls, list) or not dls:
            bad.append("%s: downloads is not a non-empty list" % rid)
            continue
        filled += 1
        makers_with.add(r.get("manufacturer"))
        seen = set()
        srcs = r.get("sources") or []
        for n, d in enumerate(dls):
            at = "%s[%d]" % (rid, n)
            if not isinstance(d, dict):
                bad.append("%s: not an object" % at)
                continue
            ty = d.get("type")
            if ty not in DOWNLOAD_TYPES:
                bad.append("%s: bad type %r" % (at, ty))
            else:
                by_type[ty] += 1
            u = d.get("url")
            if not (isinstance(u, str) and u.startswith("https://")):
                bad.append("%s: url is not https: %r" % (at, u))
            elif u in seen:
                bad.append("%s: duplicate url %s" % (at, u))
            elif u not in srcs:
                bad.append("%s: url not in sources %s" % (at, u))
            else:
                seen.add(u)
            label = d.get("label")
            if not (isinstance(label, str) and label.strip()):
                bad.append("%s: missing label" % at)
            lang = d.get("lang")
            if lang is not None and not (isinstance(lang, str) and re.fullmatch(r"[a-z]{2,3}", lang)):
                bad.append("%s: bad lang %r" % (at, lang))
            if set(d) - {"type", "url", "label", "lang"}:
                bad.append("%s: unknown keys %s" % (at, sorted(set(d) - {"type", "url", "label", "lang"})))
    ok(not bad, "data: every downloads entry has a schema type, https url in sources, label and lang",
       "; ".join(bad[:5]))
    print("     filled: %d records; " % filled + ", ".join("%s %d" % (k, v) for k, v in by_type.items()))
    ok(filled >= 40, "data: at least 40 records carry a maker download (%d)" % filled)
    for maker in ("Unitree Robotics", "ANYbotics", "Boston Dynamics", "Agility Robotics", "DEEP Robotics"):
        ok(maker in makers_with, "data: %s has records with downloads" % maker)

    # 2. shipped helpers
    app = open(APP_JS, encoding="utf-8").read()
    m = re.search(r"const DOWNLOAD_TYPES=\[[^\]]*\];\nconst dlTypeKey=[^\n]*\nconst dlTypeLabel=[^\n]*\n"
                  r"function downloadList\(r\)\{[^\n]*\}\nfunction hasDownloads\(r\)\{[^\n]*\}\n"
                  r"function downloadTypes\(r\)\{[^\n]*\}", app)
    ok(bool(m), "app.js: DOWNLOAD_TYPES, dlTypeKey, dlTypeLabel, downloadList, hasDownloads and downloadTypes are there")
    if m:
        import quickjs
        sample = [
            {"id": "a", "downloads": [{"type": "datasheet", "url": "https://a/1.pdf", "label": "A"},
                                       {"type": "urdf", "url": "https://a/1.urdf", "label": "B"}]},
            {"id": "b", "downloads": []},
            {"id": "c"},
        ]
        src = (m.group(0) + "const I18N={en:{dl_type_datasheet:'Datasheet',dl_type_urdf:'URDF'}};"
               + "let LANG='en';const t=k=>I18N.en[k]||k;"
               + "const S=%s;JSON.stringify(S.map(r=>({h:hasDownloads(r),ty:downloadTypes(r),"
                 "l:downloadTypes(r).map(dlTypeLabel)})))" % json.dumps(sample))
        out = json.loads(quickjs.Context().eval(src))
        ok(out[0] == {"h": True, "ty": ["datasheet", "urdf"], "l": ["Datasheet", "URDF"]}
           and out[1]["h"] is False and out[1]["ty"] == [] and out[2]["h"] is False,
           "helpers: hasDownloads and downloadTypes read the record and keep schema order", str(out))

    # 3. i18n parity and page wiring
    i18n = open(I18N_JS, encoding="utf-8").read()
    ko_at = i18n.find("\nko:{")
    en_text, ko_text = i18n[:ko_at], i18n[ko_at:]
    missing = [k for k in NEW_I18N
               if not re.search(r"[{,]\s*%s:\"" % re.escape(k), en_text)
               or not re.search(r"[{,]\s*%s:\"" % re.escape(k), ko_text)]
    ok(not missing, "i18n: every downloads string exists in EN and KO", ", ".join(missing))
    data_i18n = open(os.path.join(ROOT, "assets", "data-i18n.js"), encoding="utf-8").read()
    ok(data_i18n.count("data_downloads_note:") == 2,
       "data-i18n.js: data_downloads_note exists in EN and KO")
    for page, needles in (
        ("robot.html", ["downloadList", "dlPanel", "dlTypeLabel", "dl_note", "f-downloads", "downloads"]),
        ("table.html", ['id="dl"', "dl_filter", "downloadTypes(r)", "hasDownloads(r)", "_dl", "col_downloads", 'set("dl"']),
        ("data.html", ["data_downloads_note"]),
    ):
        text = open(os.path.join(ROOT, page), encoding="utf-8").read()
        miss = [n for n in needles if n not in text]
        ok(not miss, "%s: wires the downloads panel/column/filter" % page, ", ".join(miss))

    # 4. export layers
    with open(os.path.join(ROOT, "data", "robots.csv"), encoding="utf-8", newline="") as fh:
        header = next(csv.reader(fh))
    miss = [k for k in ("has_downloads", "download_types", "downloads") if k not in header]
    ok(not miss, "CSV: carries has_downloads, download_types and downloads columns", ", ".join(miss))
    with open(os.path.join(ROOT, "data", "robots.csv"), encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))
    sample = next((r for r in robots if r.get("downloads")), None)
    if sample:
        row = next(x for x in rows if x["id"] == sample["id"])
        first = sample["downloads"][0]
        ok(row["has_downloads"] == "true" and first["type"] in row["download_types"]
           and first["url"] in row["downloads"],
           "CSV: the sample record carries has_downloads=true, its types and its download entries")
        n_one = sum(1 for x in rows if x["has_downloads"] == "true")
        ok(n_one == filled, "CSV: has_downloads=true on exactly the records with downloads (%d)" % n_one)
    sample = next((r for r in robots if r.get("downloads")), None)
    if sample:
        md = open(os.path.join(ROOT, "md", sample["id"] + ".md"), encoding="utf-8").read()
        ok("## Official downloads" in md and sample["downloads"][0]["url"] in md,
           "md/<id>.md: prints the official downloads section for a filled record")
        ld = json.load(open(os.path.join(ROOT, "jsonld", sample["id"] + ".json"), encoding="utf-8"))
        names = {p.get("name") for p in ld.get("additionalProperty", [])}
        ok(any(n.startswith("download: ") for n in names),
           "jsonld/<id>.json: carries download additionalProperty values")
        full = open(os.path.join(ROOT, "llms-full.txt"), encoding="utf-8").read()
        ok(sample["id"] in full and sample["downloads"][0]["url"] in full,
           "llms-full.txt: prints the downloads of a filled record")
        api_files = []
        for sub in ("makers", "categories"):
            d = os.path.join(ROOT, "data", "api", sub)
            for name in os.listdir(d):
                raw = open(os.path.join(d, name), encoding="utf-8").read()
                if '"id":"%s"' % sample["id"] in raw:
                    api_files.append(raw)
        ok(bool(api_files) and all('"downloads"' in raw for raw in api_files),
           "data/api: the record files carry the downloads list as stored")
    try:
        sys.path.insert(0, os.path.join(ROOT, "scripts"))
        import build_parquet as bp
        foot = bp.parquet_footer(os.path.join(ROOT, "data", "export", "robots.parquet"))
        ok(all(c in foot["columns"] for c in ("has_downloads", "download_types", "downloads")),
           "robots.parquet: carries has_downloads, download_types and downloads columns")
    except Exception as e:
        ok(False, "robots.parquet: cannot read the footer", str(e))

    print("")
    if fails:
        print("downloads: %d check(s) failed" % len(fails))
        return 1
    print("downloads: all checks passed (%d records filled)" % filled)
    return 0


if __name__ == "__main__":
    sys.exit(main())
