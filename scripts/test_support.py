#!/usr/bin/env python3
"""Tests for the support & warranty fields (issue #245).

1. Data: every `warranty_period`, `warranty_scope`, `service_model`, `software_support_policy` and
   `spare_parts_availability` value is a non-empty maker-stated string, with a `support_source` URL
   that is also in the record's `sources`; at least 40 records state a warranty period; the record
   count is unchanged and a record without any of the values carries no key.
2. Spec sheets: every Support & warranty row sits in that group, carries its own maker source URL
   and equals the record field; data/spec_keys.json lists the five keys in the group.
3. The helpers the pages use (`SUPPORT_FIELDS`, `hasWarranty`, `hasSupportInfo`, `SUPPORT_FILTERS`)
   are read from assets/app.js and run through quickjs, so what is tested is what ships.
4. EN/KO parity and wiring: every support string exists in both languages; robot.html, table.html,
   index.html, the glossary and the group label carry the panel, the column, the filter chip and the
   glossary entries.
5. Export layers: data/robots.csv columns, data/export/robots.parquet columns, data/api/fields/<key>.json,
   md/<id>.md, jsonld/<id>.json and llms-full.txt carry the values.

Run: python3 scripts/test_support.py
"""
import csv
import glob
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROBOTS = os.path.join(ROOT, "data", "robots.json")
APP_JS = os.path.join(ROOT, "assets", "app.js")
I18N_JS = os.path.join(ROOT, "assets", "i18n.js")

KEYS = ["warranty_period", "warranty_scope", "service_model", "software_support_policy",
        "spare_parts_availability"]
GROUP = "Support & warranty"
NEW_I18N = ["sup_title", "sup_warranty_period", "sup_warranty_scope", "sup_service_model",
            "sup_software_support", "sup_spare_parts", "sup_note", "sup_source", "sup_filter",
            "sup_all", "sup_has", "sup_chip", "flt_support", "col_warranty", "sup_table_see"]

fails = []


def ok(cond, label, detail=""):
    print(("ok   " if cond else "FAIL ") + label + (("  — " + detail) if detail and not cond else ""))
    if not cond:
        fails.append(label)


def main():
    data = json.load(open(ROBOTS, encoding="utf-8"))
    robots = data["robots"]
    by_id = {r["id"]: r for r in robots}

    # 1. data invariants
    bad = []
    filled = 0
    with_warranty = 0
    by_key = {k: 0 for k in KEYS}
    makers = set()
    for r in robots:
        rid = r["id"]
        present = [k for k in KEYS if r.get(k) is not None]
        if not present:
            if r.get("support_source") is not None:
                bad.append("%s: support_source without support values" % rid)
            continue
        filled += 1
        makers.add(r.get("manufacturer"))
        for k in present:
            by_key[k] += 1
            v = r[k]
            if not (isinstance(v, str) and v.strip() and len(v) <= 400 and v == v.strip()):
                bad.append("%s: %s is not a trimmed string of 1-400 characters" % (rid, k))
        if r.get("warranty_period"):
            with_warranty += 1
        src = r.get("support_source")
        if not (isinstance(src, str) and re.match(r"^https?://", src)):
            bad.append("%s: support_source is not an http(s) URL" % rid)
        elif src not in (r.get("sources") or []):
            bad.append("%s: support_source not in sources" % rid)
    ok(not bad, "data: every support & warranty value is text with a support_source URL in sources",
       "; ".join(bad[:5]))
    print("     filled: %d records; " % filled + ", ".join("%s %d" % (k, by_key[k]) for k in KEYS))
    ok(with_warranty >= 40, "data: at least 40 records state a warranty period (%d)" % with_warranty)
    for maker in ("Unitree Robotics", "Boston Dynamics", "OMRON", "ANYbotics"):
        ok(maker in makers, "data: %s has records with support & warranty values" % maker)
    ok(len(robots) == (data.get("meta") or {}).get("count"),
       "data: record count matches meta.count (%d)" % len(robots))

    # 2. spec sheets and spec_keys
    sk = json.load(open(os.path.join(ROOT, "data", "spec_keys.json"), encoding="utf-8"))
    sk_by = {k["key"]: k for k in sk["keys"]}
    missing = [k for k in KEYS if k not in sk_by]
    ok(not missing, "spec_keys.json: carries the five support & warranty keys", ", ".join(missing))
    wrong_group = [k for k in KEYS if k in sk_by and sk_by[k].get("group") != GROUP]
    ok(not wrong_group, "spec_keys.json: the five keys sit in the %r group" % GROUP, ", ".join(wrong_group))
    spec_bad = []
    spec_rows = 0
    spec_robots = set()
    for path in sorted(glob.glob(os.path.join(ROOT, "data", "specs", "*.json"))):
        sp = json.load(open(path, encoding="utf-8"))
        rid = sp.get("id")
        rec = by_id.get(rid) or {}
        for s in sp.get("specs") or []:
            if s.get("key") not in KEYS:
                continue
            spec_rows += 1
            spec_robots.add(rid)
            if s.get("group") != GROUP:
                spec_bad.append("%s: %s row wrong group %r" % (rid, s["key"], s.get("group")))
            if not (isinstance(s.get("source"), str) and re.match(r"^https?://", s["source"])):
                spec_bad.append("%s: %s row has no source URL" % (rid, s["key"]))
            if rec.get(s["key"]) != s.get("value"):
                spec_bad.append("%s: %s row differs from the record" % (rid, s["key"]))
    ok(not spec_bad, "data/specs: Support & warranty rows carry their own source URL and match the record",
       "; ".join(spec_bad[:5]))
    print("     spec rows: %d across %d robots" % (spec_rows, len(spec_robots)))
    ok(len(spec_robots) >= 40, "data/specs: at least 40 robots carry a Support & warranty spec row (%d)" % len(spec_robots))

    # 3. shipped helpers
    app = open(APP_JS, encoding="utf-8").read()
    ok('const SUPPORT_FIELDS=["warranty_period","warranty_scope","service_model","software_support_policy","spare_parts_availability"];' in app,
       "app.js: SUPPORT_FIELDS lists the five fields")
    m = re.search(r"const SUPPORT_FIELDS=\[[^\]]*\];\nfunction hasWarranty\(r\)\{[^\n]*\}\n"
                  r"function hasSupportInfo\(r\)\{[^\n]*\}\nconst SUPPORT_FILTERS=\[\[\"warranty\",r=>hasWarranty\(r\)\]\];", app)
    ok(bool(m), "app.js: hasWarranty, hasSupportInfo and SUPPORT_FILTERS are there")
    if m:
        import quickjs
        sample = [
            {"id": "a", "warranty_period": "12 months", "service_model": "ship-in"},
            {"id": "b", "warranty_scope": "defects only"},
            {"id": "c", "warranty_period": "  "},
            {"id": "d"},
        ]
        src = ("const hasVal=v=>v!==null&&v!==undefined&&!(Array.isArray(v)&&!v.length)&&!(typeof v===\"string\"&&!v.trim());"
               + m.group(0)
               + "const S=%s;JSON.stringify(S.map(r=>({w:hasWarranty(r),s:hasSupportInfo(r)})))" % json.dumps(sample))
        out = json.loads(quickjs.Context().eval(src))
        ok(out[0] == {"w": True, "s": True} and out[1] == {"w": False, "s": True}
           and out[2] == {"w": False, "s": False} and out[3] == {"w": False, "s": False},
           "helpers: hasWarranty reads warranty_period; hasSupportInfo reads any of the five", str(out))

    # 4. i18n parity and page wiring
    i18n = open(I18N_JS, encoding="utf-8").read()
    ko_at = i18n.find("\nko:{")
    en_text, ko_text = i18n[:ko_at], i18n[ko_at:]
    miss = [k for k in NEW_I18N
            if not re.search(r"[,{]\s*%s:\"" % re.escape(k), en_text)
            or not re.search(r"[,{]\s*%s:\"" % re.escape(k), ko_text)]
    ok(not miss, "i18n: every support & warranty string exists in EN and KO", ", ".join(miss))
    specs_i18n = open(os.path.join(ROOT, "assets", "specs-i18n.js"), encoding="utf-8").read()
    ok('"Support & warranty":"지원 및 보증"' in specs_i18n,
       "specs-i18n.js: GROUP_KO carries the Korean group name '지원 및 보증'")
    gl = json.load(open(os.path.join(ROOT, "data", "glossary.json"), encoding="utf-8"))
    ok(GROUP in gl.get("groups", {}), "glossary.json: the Support & warranty group has EN/KO caveats")
    ok(all(k in gl.get("keys", {}) for k in KEYS), "glossary.json: every support key has a glossary entry")
    ok(all(k in gl.get("fields", {}) for k in KEYS), "glossary.json: every support record field has an entry")
    for page, needles in (
        ("robot.html", ["supPanel", "sup_title", "sup_warranty_period", "warranty_period", "support_source",
                        "sup_source", '"warranty_period"', '"spare_parts_availability"']),
        ("table.html", ['id="warranty"', "sup_filter", "hasWarranty(r)", "col_warranty", "warranty_period", 'set("warranty"']),
        ("index.html", ["supchips", "renderSup", "SUPPORT_FILTERS", "sup_chip", 'set("warranty"', "supPass(r)"]),
    ):
        text = open(os.path.join(ROOT, page), encoding="utf-8").read()
        miss = [n for n in needles if n not in text]
        ok(not miss, "%s: wires the support panel / column / filter chip" % page, ", ".join(miss))

    # 5. export layers
    with open(os.path.join(ROOT, "data", "robots.csv"), encoding="utf-8", newline="") as fh:
        header = next(csv.reader(fh))
    miss = [k for k in KEYS + ["support_source"] if k not in header]
    ok(not miss, "CSV: carries the five support columns and support_source", ", ".join(miss))
    with open(os.path.join(ROOT, "data", "robots.csv"), encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))
    n_csv = sum(1 for x in rows if x.get("support_source"))
    ok(n_csv == filled, "CSV: support_source is filled on exactly the %d supported records (%d)" % (filled, n_csv))
    sample = next(r for r in robots if r.get("warranty_period"))
    row = next(x for x in rows if x["id"] == sample["id"])
    ok(row["warranty_period"] == sample["warranty_period"], "CSV: the sample record carries its warranty_period")
    md = open(os.path.join(ROOT, "md", sample["id"] + ".md"), encoding="utf-8").read()
    ok("## Support & warranty" in md and sample["warranty_period"] in md,
       "md/<id>.md: prints the Support & warranty section for a filled record")
    ld = json.load(open(os.path.join(ROOT, "jsonld", sample["id"] + ".json"), encoding="utf-8"))
    names = {p.get("name") for p in ld.get("additionalProperty", [])}
    ok("warranty period" in names, "jsonld/<id>.json: carries the warranty period additionalProperty")
    full = open(os.path.join(ROOT, "llms-full.txt"), encoding="utf-8").read()
    ok("Support & warranty:" in full, "llms-full.txt: prints the Support & warranty line of a filled record")
    api_ok = True
    for k in KEYS:
        p = os.path.join(ROOT, "data", "api", "fields", k + ".json")
        if not os.path.exists(p):
            api_ok = False
            break
        d = json.load(open(p, encoding="utf-8"))
        rows_k = d.get("values") or d.get("rows") or []
        if not rows_k:
            api_ok = False
            break
        if not all(isinstance(x.get("source"), str) and x.get("source") for x in rows_k):
            api_ok = False
            break
    ok(api_ok, "data/api/fields/<key>.json: one file per support key, every row with its maker source URL")
    api_raw = []
    for sub in ("makers", "categories"):
        for name in os.listdir(os.path.join(ROOT, "data", "api", sub)):
            raw = open(os.path.join(ROOT, "data", "api", sub, name), encoding="utf-8").read()
            if '"id":"%s"' % sample["id"] in raw:
                api_raw.append(raw)
    ok(bool(api_raw) and all('"warranty_period"' in raw and '"support_source"' in raw for raw in api_raw),
       "data/api: the record files carry the support fields as stored")
    try:
        sys.path.insert(0, os.path.join(ROOT, "scripts"))
        import build_parquet as bp
        foot = bp.parquet_footer(os.path.join(ROOT, "data", "export", "robots.parquet"))
        cols = KEYS + ["support_source"]
        ok(all(c in foot["columns"] for c in cols),
           "robots.parquet: carries the five support columns and support_source")
    except Exception as e:
        ok(False, "robots.parquet: cannot read the footer", str(e))

    print("")
    if fails:
        print("support: %d check(s) failed" % len(fails))
        return 1
    print("support: all checks passed (%d records filled, %d with a warranty period)" % (filled, with_warranty))
    return 0


if __name__ == "__main__":
    sys.exit(main())
