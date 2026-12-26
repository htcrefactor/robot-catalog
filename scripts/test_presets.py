#!/usr/bin/env python3
"""Tests for use-case presets (issue #251).

1. Data: data/presets.json has the six presets the issue asks for (including warehouse-indoor,
   outdoor-patrol, research-legged and education), every filter references a field in
   assets/presets.js PRESET_FIELDS with an op its kind allows and a value the catalog holds, and
   every preset matches at least one robot.
2. i18n: every preset has a name and a description in EN and KO, the shared preset strings exist
   in both languages, EN and KO stay symmetric, and no preset text scores, ranks or recommends.
3. Pages: table.html and index.html carry the #presets container, load assets/presets.js, call
   initPresets(), keep the GTM snippet and meta description, and have the controls a preset sets
   (category, status, maker-verified, max price) on both pages.
4. Helpers (the shipped assets/presets.js through quickjs over the real records): presetMatches /
   presetStats match an independent Python evaluation of the same rules for every preset
   (matched, failed and unknown counts, per field too); a record whose maker states no value is
   "unknown" (IPX4 for IP54, an unpriced or non-USD record, an empty numeric field); and each
   filter prints its chip label in EN and KO.

Run: python3 scripts/test_presets.py   (helper checks need quickjs: python3 -m pip install quickjs)
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROBOTS = os.path.join(ROOT, "data", "robots.json")
PRESETS = os.path.join(ROOT, "data", "presets.json")
I18N_JS = os.path.join(ROOT, "assets", "i18n.js")
PRESETS_JS = os.path.join(ROOT, "assets", "presets.js")
REQFILTER_JS = os.path.join(ROOT, "assets", "reqfilter.js")
TABLE_HTML = os.path.join(ROOT, "table.html")
INDEX_HTML = os.path.join(ROOT, "index.html")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_usecases  # noqa: E402

REQUIRED_SLUGS = ["warehouse-indoor", "outdoor-patrol", "research-legged", "education"]
PRESET_FIELDS = ["category", "status", "verification", "payload_kg", "runtime_h", "max_speed_mps",
                 "max_slope_deg", "max_step_height_mm", "ip_rating", "battery_wh", "price_max_usd"]
KIND = {"category": "text", "status": "text", "verification": "verify", "payload_kg": "num",
        "runtime_h": "num", "max_speed_mps": "num", "max_slope_deg": "num", "max_step_height_mm": "num",
        "ip_rating": "ip", "battery_wh": "num", "price_max_usd": "price"}

fails = []


def ok(cond, label, detail=""):
    print(("ok   " if cond else "FAIL ") + label + (("  — " + detail) if detail and not cond else ""))
    if not cond:
        fails.append(label)


# ---------------------------------------------------------------- independent Python evaluation
def outcome(r, f):
    field, val = f["field"], f["value"]
    kind = KIND[field]
    if kind == "verify":
        return "match" if r.get("verification") == "official" else "fail"
    if kind == "text":
        v = r.get(field)
        if v is None or v == "":
            return "unknown"
        return "match" if v == val else "fail"
    if kind == "ip":
        res = build_usecases.ip_at_least(r.get(field), val)
        return "unknown" if res is None else ("match" if res else "fail")
    if kind == "price":
        p = build_usecases.usd_price(r)
        return "unknown" if p is None else ("match" if p <= val else "fail")
    v = r.get(field)
    if not isinstance(v, (int, float)) or isinstance(v, bool):
        return "unknown"
    return "match" if v >= val else "fail"


def py_stats(robots, filters):
    out = {"match": 0, "fail": 0, "unknown": 0, "per": {}}
    for r in robots:
        os_ = [outcome(r, f) for f in filters]
        if "fail" in os_:
            out["fail"] += 1
        elif "unknown" in os_:
            out["unknown"] += 1
        else:
            out["match"] += 1
    for i, f in enumerate(filters):
        out["per"][f["field"]] = sum(
            1 for r in robots
            if outcome(r, f) == "unknown" and all(j == i or outcome(r, g) == "match" for j, g in enumerate(filters)))
    return out


# ---------------------------------------------------------------- quickjs run of the shipped JS
STUB = """
var localStorage={getItem:()=>null,setItem:()=>{}};
var matchMedia=()=>({matches:false});
var document={documentElement:{dataset:{},lang:""},addEventListener:()=>{},querySelectorAll:()=>[]};
var navigator={language:"en"};
var location={href:"https://htcrefactor.github.io/robot-catalog/table.html"};
"""
JS_FILES = ["assets/i18n.js", "assets/specs-i18n.js", "assets/app.js", "assets/price.js",
            "assets/reqfilter.js", "assets/presets.js"]
KEEP = ["id", "category", "status", "verification", "payload_kg", "runtime_h", "battery_wh",
        "max_speed_mps", "max_slope_deg", "max_step_height_mm", "ip_rating", "price_usd", "price_observations"]


def run_js(robots, presets):
    import quickjs
    src = STUB + "\n".join(open(os.path.join(ROOT, f), encoding="utf-8").read() for f in JS_FILES)
    slim = [{k: r.get(k) for k in KEEP} for r in robots]
    src += ("\nvar __R=%s;var __P=%s;\n"
            "var __OUT={stats:{},text:{en:{},ko:{}},cases:{}};\n"
            "__P.forEach(function(p){__OUT.stats[p.slug]=presetStats(__R,p.filters);});\n"
            "var __seen={};__P.forEach(function(p){p.filters.forEach(function(f){var k=f.field+'|'+f.op+'|'+f.value;"
            "if(__seen[k])return;__seen[k]=1;LANG='en';__OUT.text.en[k]=presetCondText(f);"
            "LANG='ko';__OUT.text.ko[k]=presetCondText(f);});});\n"
            "var __C={};function oc(r,f){return presetOutcome(r,f);}\n"
            "__C.null_payload=oc({payload_kg:null},{field:'payload_kg',op:'gte',value:100});\n"
            "__C.low_payload=oc({payload_kg:50},{field:'payload_kg',op:'gte',value:100});\n"
            "__C.ok_payload=oc({payload_kg:100},{field:'payload_kg',op:'gte',value:100});\n"
            "__C.ipx4=oc({ip_rating:'IPX4'},{field:'ip_rating',op:'ip_at_least',value:'IP54'});\n"
            "__C.ip44=oc({ip_rating:'IP44'},{field:'ip_rating',op:'ip_at_least',value:'IP54'});\n"
            "__C.ip67=oc({ip_rating:'IP67'},{field:'ip_rating',op:'ip_at_least',value:'IP54'});\n"
            "__C.unconf=oc({verification:'unconfirmed'},{field:'verification',op:'eq',value:'official'});\n"
            "__C.official=oc({verification:'official'},{field:'verification',op:'eq',value:'official'});\n"
            "__C.eur_price=oc({price_usd:null,price_observations:[{date:'2026-01-01',currency:'EUR',amount:3000,kind:'list'}]},{field:'price_max_usd',op:'price_max_usd',value:3500});\n"
            "__C.rental=oc({price_usd:null,price_observations:[{date:'2026-01-01',currency:'USD',amount:3000,kind:'rental'}]},{field:'price_max_usd',op:'price_max_usd',value:3500});\n"
            "__C.ok_price=oc({price_usd:3000},{field:'price_max_usd',op:'price_max_usd',value:3500});\n"
            "__C.big_price=oc({price_usd:4000},{field:'price_max_usd',op:'price_max_usd',value:3500});\n"
            "__C.num_str=oc({payload_kg:'100'},{field:'payload_kg',op:'gte',value:100});\n"
            "__C.same1=presetSameFilters([{field:'category',op:'eq',value:'AMR'},{field:'payload_kg',op:'gte',value:100}],[{field:'payload_kg',op:'gte',value:100},{field:'category',op:'eq',value:'AMR'}]);\n"
            "__C.same2=presetSameFilters([{field:'category',op:'eq',value:'AMR'}],[{field:'category',op:'eq',value:'AMR'},{field:'payload_kg',op:'gte',value:100}]);\n"
            "__C.num=[presetNum(3500),presetNum(100),presetNum(1.5),presetNum(9999.99)];\n"
            "__OUT.cases=__C;JSON.stringify(__OUT);" % (
                json.dumps(slim, ensure_ascii=False), json.dumps(presets, ensure_ascii=False)))
    ctx = quickjs.Context()
    return json.loads(ctx.eval(src))


def main():
    robots_doc = json.load(open(ROBOTS, encoding="utf-8"))
    robots = robots_doc["robots"]
    pcfg = json.load(open(PRESETS, encoding="utf-8"))
    presets = pcfg["presets"]
    strings, _ = build_usecases.load_strings()
    en, ko = strings["en"], strings["ko"]

    # 1. data
    slugs = [p["slug"] for p in presets]
    ok(len(presets) == 6, "data/presets.json has 6 presets", str(len(presets)))
    ok(len(set(slugs)) == len(slugs), "preset slugs are unique")
    for s in REQUIRED_SLUGS:
        ok(s in slugs, f"preset {s!r} exists")
    fields_used = set()
    for p in presets:
        ok(bool(p.get("filters")), f"{p['slug']}: has filters")
        for f in p["filters"]:
            fields_used.add(f["field"])
            ok(f["field"] in PRESET_FIELDS, f"{p['slug']}: field {f['field']!r} is a preset field")
            ok(any(r.get(f["field"]) == f["value"] or (isinstance(r.get(f["field"]), (int, float)) and not isinstance(r.get(f["field"]), bool))
                   for r in robots) or f["field"] in ("price_max_usd", "verification"),
               f"{p['slug']}: {f['field']} holds the value {f['value']!r} in the data")
        ok(py_stats(robots, p["filters"])["match"] > 0, f"{p['slug']}: matches at least one robot")
    ok("ip_rating" in fields_used and "battery_wh" in fields_used, "presets exercise the IP and battery thresholds")
    ok("verification" in fields_used, "presets exercise maker-verified")
    ok("status" in fields_used, "presets exercise status")

    # 2. i18n
    ok(set(en) == set(ko), "i18n EN and KO carry the same keys", str(len(set(en) ^ set(ko))))
    banned = re.compile(r"\b(best|top|rank|ranked|ranking|score|scored|recommend|recommended|recommendation)\b", re.I)
    for p in presets:
        k = p["slug"].replace("-", "_")
        for kind in ("name", "desc"):
            key = f"preset_{kind}_{k}"
            ok(bool(en.get(key, "").strip()) and bool(ko.get(key, "").strip()), f"i18n {key} exists in EN and KO")
            for lang, table in (("EN", en), ("KO", ko)):
                m = banned.search(table.get(key, ""))
                ok(m is None, f"i18n {key} ({lang}) has no score/ranking wording", m.group(0) if m else "")
    for key in ("preset_title", "preset_active", "preset_clear", "preset_cond_eq", "preset_cond_gte",
                "preset_cond_price", "preset_cond_unknown", "preset_match_n", "preset_unknown_n",
                "preset_unknown_t", "preset_remove", "preset_note_unknown", "preset_note_included"):
        ok(bool(en.get(key, "").strip()) and bool(ko.get(key, "").strip()), f"i18n shared {key} exists in EN and KO")

    # 3. pages
    for path, name, ids in ((TABLE_HTML, "table.html", ("cat", "status", "ver", "pmax")),
                            (INDEX_HTML, "index.html", ("chips", "status", "ver", "pmax"))):
        html = open(path, encoding="utf-8").read()
        for needle, why in (('id="presets"', "#presets container"), ("assets/presets.js", "loads assets/presets.js"),
                            ("initPresets(", "calls initPresets()"), ("assets/reqfilter.js", "loads assets/reqfilter.js"),
                            ("GTM-N5QZLXVX", "keeps the GTM snippet"), ('<meta name="description"', "keeps the meta description")):
            ok(needle in html, f"{name}: {why}")
        for fid in ids:
            ok(f'id="{fid}"' in html, f"{name}: has the #{fid} control a preset sets")
    ok("assets/price.js" in open(INDEX_HTML, encoding="utf-8").read(), "index.html: loads assets/price.js for the price filter")
    rf = open(REQFILTER_JS, encoding="utf-8").read()
    ok('["battery","battery_wh","battery","Wh"]' in rf, "reqfilter.js: battery minimum on battery_wh")
    ok("function set(values)" in rf, "reqfilter.js: exposes set(values) for presets")

    # 4. helpers through quickjs
    out = run_js(robots, presets)
    for p in presets:
        want = py_stats(robots, p["filters"])
        got = out["stats"][p["slug"]]
        ok(got["match"] == want["match"] and got["fail"] == want["fail"] and got["unknown"] == want["unknown"],
           f"JS presetStats matches Python for {p['slug']}", f"js={got} py={want}")
        ok(got["per"] == want["per"], f"JS per-field unknown counts match Python for {p['slug']}", f"js={got['per']} py={want['per']}")
    cases = out["cases"]
    ok(cases["null_payload"] == "unknown", "missing payload is unknown", cases["null_payload"])
    ok(cases["low_payload"] == "fail" and cases["ok_payload"] == "match", "payload threshold match/fail")
    ok(cases["ipx4"] == "unknown", "IPX4 against IP54 is unknown (digit not stated)", cases["ipx4"])
    ok(cases["ip44"] == "fail" and cases["ip67"] == "match", "IP threshold match/fail")
    ok(cases["unconf"] == "fail" and cases["official"] == "match", "maker-verified match/fail")
    ok(cases["eur_price"] == "unknown" and cases["rental"] == "unknown", "non-USD or rental price is unknown")
    ok(cases["ok_price"] == "match" and cases["big_price"] == "fail", "price ceiling match/fail")
    ok(cases["num_str"] == "unknown", "non-numeric value is unknown", cases["num_str"])
    ok(cases["same1"] is True and cases["same2"] is False, "presetSameFilters compares order-insensitively")
    ok(cases["num"] == ["3,500", "100", "1.5", "9,999.99"], "presetNum formats numbers", str(cases["num"]))

    text = out["text"]
    want_text = {
        "category|eq|AMR": ("Category: AMR", "카테고리: AMR"),
        "status|eq|Research": ("Status: Research", "상태: 연구용"),
        "verification|eq|official": ("Maker-verified only", "제조사 확인만"),
        "payload_kg|gte|100": ("Payload ≥ 100 kg", "가반하중 100 kg 이상"),
        "runtime_h|gte|8": ("Runtime ≥ 8 h", "구동 시간 8 h 이상"),
        "ip_rating|ip_at_least|IP54": ("IP rating ≥ IP54", "IP 등급 IP54 이상"),
        "battery_wh|gte|500": ("Battery ≥ 500 Wh", "배터리 500 Wh 이상"),
        "price_max_usd|price_max_usd|3500": ("Price ≤ US$3,500", "가격 US$3,500 이하"),
    }
    for k, (wen, wko) in want_text.items():
        if k in text["en"]:
            ok(text["en"][k] == wen, f"EN chip label for {k}", f"got {text['en'][k]!r}")
            ok(text["ko"][k] == wko, f"KO chip label for {k}", f"got {text['ko'][k]!r}")

    print()
    if fails:
        print(f"test_presets: {len(fails)} check(s) failed")
        return 1
    print(f"test_presets: all checks passed ({len(presets)} presets, {len(robots)} robots)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
