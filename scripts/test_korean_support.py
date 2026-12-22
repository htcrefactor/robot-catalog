#!/usr/bin/env python3
"""Tests for the Korean documentation and local support fields (issue #207).

1. Data: every record carries the schema's types — ISO 639-1 docs_languages sorted with a source in
   `sources`, an optional kr_distributor object (name + https url + https source, both in `sources`)
   and an optional https kr_support_contact_url in `sources`. At least 30 records are filled (South
   Korean makers plus global makers with an official Korean distributor), and unconfirmed records
   stay unconfirmed.
2. The helpers the pages use (`hasKoreanDocs`, `hasKoreanDistributor`, `hasKoreanSupport`,
   `krSupportMatch`, `krSupportBadges`) are read from assets/app.js and run through quickjs, so what
   is tested is what ships: the "Korean support" filter (any / docs / distributor / contact) and the
   badge set.
3. UI wiring and EN/KO parity: every new string exists in both languages, table.html has the filter
   and badge column, korea.html the section and chip, robot.html the panel and glossary links, and
   the glossary pages define the three record fields.
4. Export layers: data/robots.csv, data/export/robots.parquet, data/api/ (maker file + openapi),
   md/<id>.md, jsonld/<id>.json and llms.txt carry the new fields.

Run: python3 scripts/test_korean_support.py
"""
import csv
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))

ROBOTS = os.path.join(ROOT, "data", "robots.json")
APP_JS = os.path.join(ROOT, "assets", "app.js")
I18N_JS = os.path.join(ROOT, "assets", "i18n.js")

KR_FIELDS = ["docs_languages", "docs_source", "docs_sources", "kr_distributor", "kr_support_contact_url"]
NEW_I18N = ["docs_languages", "docs_source", "kr_distributor_label", "kr_support_contact_label",
            "kr_support_title", "kr_support_note", "kr_support_filter", "kr_support_all",
            "kr_support_any", "kr_support_docs", "kr_support_distributor", "kr_support_contact",
            "kr_support_badge_docs", "kr_support_badge_dist", "kr_support_badge_contact",
            "kr_support_see", "col_kr_support", "korea_f_support", "kr_support_h", "kr_support_sub",
            "kr_support_stat_docs", "kr_support_stat_dist", "kr_support_stat_contact",
            "kr_support_stat_any"]

fails = []


def ok(cond, label, detail=""):
    print(("ok   " if cond else "FAIL ") + label + (("  — " + detail) if detail and not cond else ""))
    if not cond:
        fails.append(label)


def main():
    robots = json.load(open(ROBOTS, encoding="utf-8"))["robots"]

    # 1. data invariants -------------------------------------------------------------------------
    bad = []
    filled = {k: 0 for k in KR_FIELDS}
    any_filled = 0
    kr_makers = 0
    global_dist = 0
    dist_names = set()
    for r in robots:
        rid = r["id"]
        present = [k for k in KR_FIELDS if k in r and r.get(k) is not None]
        if not present:
            continue
        any_filled += 1
        for k in present:
            filled[k] += 1
        srcs = r.get("sources") or []
        if not srcs:
            bad.append("%s: Korean support fields without sources" % rid)
        dl = r.get("docs_languages")
        if dl is not None:
            if not isinstance(dl, list) or not dl or any(not isinstance(x, str) or not re.fullmatch(r"[a-z]{2}", x) for x in dl):
                bad.append("%s: docs_languages %r" % (rid, dl))
            elif dl != sorted(set(dl)):
                bad.append("%s: docs_languages not sorted/unique %r" % (rid, dl))
            ds = [r["docs_source"]] if r.get("docs_source") else list(r.get("docs_sources") or [])
            if not ds:
                bad.append("%s: docs_languages without docs_source/docs_sources" % rid)
            for u in ds:
                if not (isinstance(u, str) and u.startswith(("http://", "https://"))):
                    bad.append("%s: bad docs source %r" % (rid, u))
                elif u not in srcs:
                    bad.append("%s: docs source %s not in sources" % (rid, u))
        if r.get("docs_source") and r.get("docs_sources"):
            bad.append("%s: both docs_source and docs_sources" % rid)
        kd = r.get("kr_distributor")
        if kd is not None:
            if not isinstance(kd, dict) or set(kd) != {"name", "url", "source"}:
                bad.append("%s: kr_distributor keys %r" % (rid, kd))
            else:
                if not (isinstance(kd["name"], str) and kd["name"].strip()):
                    bad.append("%s: kr_distributor name" % rid)
                if not (isinstance(kd["url"], str) and kd["url"].startswith("https://")):
                    bad.append("%s: kr_distributor url %r" % (rid, kd["url"]))
                elif kd["url"] not in srcs:
                    bad.append("%s: kr_distributor url not in sources" % rid)
                if not (isinstance(kd["source"], str) and kd["source"].startswith("https://")):
                    bad.append("%s: kr_distributor source %r" % (rid, kd["source"]))
                elif kd["source"] not in srcs:
                    bad.append("%s: kr_distributor source not in sources" % rid)
                dist_names.add(kd.get("name"))
        kc = r.get("kr_support_contact_url")
        if kc is not None:
            if not (isinstance(kc, str) and kc.startswith("https://")):
                bad.append("%s: kr_support_contact_url %r" % (rid, kc))
            elif kc not in srcs:
                bad.append("%s: kr_support_contact_url not in sources" % rid)
        if r.get("country") == "South Korea":
            kr_makers += 1
        elif kd is not None:
            global_dist += 1
    ok(not bad, "data: Korean support fields have the schema's types and sources", "; ".join(bad[:5]))
    print("     filled: " + ", ".join("%s %d" % (k, v) for k, v in filled.items()))
    print("     records: %d total (%d South Korean makers, %d global makers with a KR distributor); %d distributors"
          % (any_filled, kr_makers, global_dist, len(dist_names)))
    ok(any_filled >= 30, "data: at least 30 records carry a Korean support field (%d)" % any_filled)
    ok(kr_makers >= 15 and global_dist >= 5,
       "data: South Korean makers and global makers with a KR distributor are both filled",
       "KR makers %d, global distributor %d" % (kr_makers, global_dist))
    ok(filled["kr_distributor"] == global_dist and filled["kr_distributor"] > 0,
       "data: kr_distributor is filled only for global makers with an official Korean distributor")
    ok(all(r.get("verification") == "unconfirmed"
           for r in robots if r["id"] in ("woowa-dilly-tower", "woowa-dilly-x3") and r.get("docs_languages")),
       "data: unconfirmed records keep verification unconfirmed")
    # every kr_distributor source is a maker or official distributor page (https), never a marketplace
    ok(all(kd.get("url", "").startswith("https://") and kd.get("source", "").startswith("https://")
           for r in robots for kd in [r.get("kr_distributor")] if kd),
       "data: distributor urls and sources are https")

    # 2. shipped helpers through quickjs ---------------------------------------------------------
    app = open(APP_JS, encoding="utf-8").read()
    m = re.search(r"const NK_KR_SUPPORT=.*?function krSupportMatch.*?return false;\}\n", app, re.S)
    ok(bool(m), "app.js: the Korean support helpers are there")
    if m:
        import quickjs
        sample = [
            {"id": "a", "docs_languages": ["en", "ko"], "docs_source": "https://x",
             "kr_support_contact_url": "https://x"},
            {"id": "b", "docs_languages": ["en", "zh"],
             "kr_distributor": {"name": "D", "url": "https://d", "source": "https://s"}},
            {"id": "c", "docs_languages": ["ja"]},
            {"id": "d"},
        ]
        src = (m.group(0) + "const S=%s;JSON.stringify(S.map(r=>({any:krSupportMatch(r,'any'),"
               "docs:krSupportMatch(r,'docs'),dist:krSupportMatch(r,'distributor'),"
               "contact:krSupportMatch(r,'contact'),docsKo:hasKoreanDocs(r),"
               "distOk:hasKoreanDistributor(r),badges:krSupportBadges(r)})))"
               % json.dumps(sample))
        out = json.loads(quickjs.Context().eval(src))
        ok(out[0]["any"] and out[0]["docs"] and not out[0]["dist"] and out[0]["contact"]
           and out[0]["docsKo"] and out[0]["badges"] == ["docs", "contact"],
           "helpers: a record with Korean docs and a contact matches any/docs/contact", str(out[0]))
        ok(out[1]["any"] and not out[1]["docs"] and out[1]["dist"] and out[1]["distOk"]
           and out[1]["badges"] == ["distributor"],
           "helpers: a record with only a KR distributor matches distributor, not docs", str(out[1]))
        ok(not out[2]["any"] and out[2]["badges"] == [],
           "helpers: a record without Korean docs or support matches nothing", str(out[2]))
        ok(not out[3]["any"] and not out[3]["docs"] and not out[3]["dist"] and not out[3]["contact"],
           "helpers: an empty record matches no Korean support filter", str(out[3]))

    # real data: filter counts agree between Python and the shipped rule
    counts = {
        "any": sum(1 for r in robots if r.get("docs_languages") or r.get("kr_distributor") or r.get("kr_support_contact_url")),
        "docs": sum(1 for r in robots if "ko" in (r.get("docs_languages") or [])),
        "distributor": sum(1 for r in robots if r.get("kr_distributor")),
        "contact": sum(1 for r in robots if r.get("kr_support_contact_url")),
    }
    print("     filter counts: " + ", ".join("%s %d" % kv for kv in counts.items()))
    ok(counts["docs"] >= 20 and counts["distributor"] >= 5 and counts["contact"] >= 20,
       "data: the Korean support filter has matches in every mode")

    # 3. i18n parity and page wiring -------------------------------------------------------------
    import build_usecases
    strings, _ = build_usecases.load_strings()
    ok(set(strings["en"]) == set(strings["ko"]), "i18n: EN and KO carry the same key set",
       str(sorted(set(strings["en"]) ^ set(strings["ko"]))[:5]))
    missing = [k for k in NEW_I18N if k not in strings["en"] or k not in strings["ko"]]
    ok(not missing, "i18n: every Korean support string exists in EN and KO", ", ".join(missing))
    pages = {
        "table.html": ["id=\"krsupport\"", "data-i18n-aria=\"kr_support_filter\"", "krSupportMatch(r,krs)",
                       "krSupportBadges(r)", "\"_krsup\"", "col_kr_support", "set(\"krsupport\"",
                       "P0.get(\"krsupport\")", "?krsupport="],
        "korea.html": ["krsupPanel", "korea_f_support", "kr_support_h", "hasKoreanSupport",
                       "kr_support_badge_docs", "table.html?krsupport=any"],
        "robot.html": ["krSupPanel", "\"docs_languages\"", "\"kr_distributor\"", "\"kr_support_contact_url\"",
                       "kr_support_title", "kr_distributor_label", "kr_support_contact_label"],
    }
    for page, needles in pages.items():
        text = open(os.path.join(ROOT, page), encoding="utf-8").read()
        miss = [n for n in needles if n not in text]
        ok(not miss, "%s: wires the Korean support helpers, filter and strings" % page, ", ".join(miss))
    for page in ("glossary.html", "glossary.ko.html"):
        text = open(os.path.join(ROOT, page), encoding="utf-8").read()
        miss = [a for a in ("f-docs_languages", "f-kr_distributor", "f-kr_support_contact_url") if a not in text]
        ok(not miss, "%s: defines the three Korean support record fields" % page, ", ".join(miss))

    # 4. export layers ---------------------------------------------------------------------------
    with open(os.path.join(ROOT, "data", "robots.csv"), encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))
    csv_cols = ["docs_languages", "docs_source", "kr_distributor", "kr_distributor_url",
                "kr_distributor_source", "kr_support_contact_url"]
    ok(all(c in rows[0] for c in csv_cols), "data/robots.csv: carries the Korean support columns",
       ", ".join(c for c in csv_cols if c not in rows[0]))
    byid = {r["id"]: r for r in rows}
    g1 = byid.get("unitree-g1", {})
    ok("en" in g1.get("docs_languages", "") and "zh" in g1.get("docs_languages", "")
       and g1.get("kr_distributor", "").startswith("영인모빌리티")
       and g1.get("kr_distributor_url") == "https://www.younginmobility.com/"
       and g1.get("kr_support_contact_url"),
       "data/robots.csv: a filled record prints languages, distributor and support contact", str(g1)[:200])
    ok(byid.get("holiday-robotics-friday", {}).get("docs_languages") == "en; ko",
       "data/robots.csv: a record without a distributor leaves those cells empty")
    ok(byid.get("holiday-robotics-friday", {}).get("kr_distributor") == "",
       "data/robots.csv: no placeholder for an absent distributor")

    import build_parquet
    foot = build_parquet.parquet_footer(os.path.join(ROOT, "data", "export", "robots.parquet"))
    ok(all(c in foot["columns"] for c in csv_cols),
       "data/export/robots.parquet: carries the Korean support columns",
       ", ".join(c for c in csv_cols if c not in foot["columns"]))
    ok(foot["num_rows"] == len(robots), "data/export/robots.parquet: one row per robot")
    try:
        import pyarrow.parquet as pq
        t = pq.read_table(os.path.join(ROOT, "data", "export", "robots.parquet")).to_pylist()
        t1 = next(x for x in t if x["id"] == "unitree-g1")
        ok(t1["docs_languages"] == ["en", "zh"] and t1["kr_distributor"] == "영인모빌리티(주) (Youngin Mobility)"
           and t1["kr_distributor_url"] == "https://www.younginmobility.com/",
           "data/export/robots.parquet: the stored values are in the row")
    except ImportError:
        print("skip data/export/robots.parquet row values (PyArrow not installed; footer checked)")

    maker = json.load(open(os.path.join(ROOT, "data", "api", "makers", "unitree-robotics.json"), encoding="utf-8"))
    api_g1 = next(x for x in maker["robots"] if x["id"] == "unitree-g1")
    ok(api_g1.get("docs_languages") == ["en", "zh"] and api_g1.get("kr_distributor", {}).get("url") == "https://www.younginmobility.com/"
       and api_g1.get("kr_support_contact_url"),
       "data/api maker file: records carry the Korean support fields as stored")
    oa = json.load(open(os.path.join(ROOT, "data", "api", "openapi.json"), encoding="utf-8"))
    props = oa["components"]["schemas"]["RobotRecord"]["properties"]
    ok(all(k in props for k in ("docs_languages", "kr_distributor", "kr_support_contact_url")),
       "data/api/openapi.json: RobotRecord describes the Korean support fields")

    md = open(os.path.join(ROOT, "md", "unitree-g1.md"), encoding="utf-8").read()
    ok("## Korean documentation and support" in md and "영인모빌리티" in md,
       "md/unitree-g1.md: prints the Korean documentation and support section")
    jl = json.load(open(os.path.join(ROOT, "jsonld", "unitree-g1.json"), encoding="utf-8"))
    names = [p.get("name") for p in jl.get("additionalProperty", [])]
    ok("documentation languages" in names and "Korean distributor" in names and "Korean support contact" in names,
       "jsonld/unitree-g1.json: carries the Korean support additionalProperty entries", str(names))
    llms = open(os.path.join(ROOT, "llms.txt"), encoding="utf-8").read()
    ok("Korean documentation and local support" in llms and "?krsupport=" in llms,
       "llms.txt: describes the Korean support fields and filter")

    print("")
    if fails:
        print("korean support: %d check(s) failed" % len(fails))
        return 1
    print("korean support: all checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
