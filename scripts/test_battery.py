#!/usr/bin/env python3
"""Tests for the battery and charging fields (issue #192).

1. Data: every battery field has the schema's type, unit and vocabulary; every record with any of
   them lists a source; at least 40 records carry at least one maker-stated battery/charging value.
2. The helpers the pages use (`DOCK_TYPES`, `dockKey`, `dockLabel`, `hasBatteryInfo`) are read from
   assets/app.js and run through quickjs, so what is tested is what ships.
3. EN/KO parity: every battery string the pages use exists in both languages, and the pages wire
   the fields and the shareable filters.
4. Export layers: data/robots.csv carries the battery columns and a sample Markdown / JSON-LD file
   prints the battery values the record holds.

Run: python3 scripts/test_battery.py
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

DOCK_TYPES = {"charging dock", "battery swap station", "wireless charging", "cable", "contact plate"}
BATTERY_CERTS = ["UN 38.3", "IEC 62133", "IEC 62619", "UL 2271", "UL 2054", "GB 31241-2014"]
BATTERY_FIELDS = ["battery_capacity_wh", "battery_chemistry", "battery_swappable", "charge_time_full_min",
                  "auto_dock", "dock_type", "opportunity_charging", "battery_certs"]
NEW_I18N = ["batt_capacity", "batt_chemistry", "batt_swappable", "batt_charge_time", "batt_auto_dock",
            "batt_dock_type", "batt_opp_charging", "batt_certs", "col_batt_cap", "col_batt_chem",
            "col_batt_swap", "col_charge_time", "col_auto_dock", "col_dock_type", "col_opp_charge",
            "col_batt_certs", "dock_charging_dock", "dock_battery_swap_station", "dock_wireless_charging",
            "dock_cable", "dock_contact_plate", "batt_swappable_filter", "batt_auto_dock_filter",
            "batt_all", "batt_yes", "batt_no", "batt_note", "batt_swappable_yes", "batt_auto_dock_yes",
            "batt_swappable_see", "batt_auto_dock_see"]

fails = []


def ok(cond, label, detail=""):
    print(("ok   " if cond else "FAIL ") + label + (("  — " + detail) if detail and not cond else ""))
    if not cond:
        fails.append(label)


def main():
    robots = json.load(open(ROBOTS, encoding="utf-8"))["robots"]

    # 1. data invariants
    bad = []
    filled = {k: 0 for k in BATTERY_FIELDS}
    any_filled = 0
    for r in robots:
        rid = r["id"]
        present = [k for k in BATTERY_FIELDS if k in r and r[k] is not None]
        if not present:
            continue
        any_filled += 1
        for k in present:
            filled[k] += 1
        if not (r.get("sources") or []):
            bad.append("%s: battery fields without sources" % rid)
        cap = r.get("battery_capacity_wh")
        if cap is not None and (isinstance(cap, bool) or not isinstance(cap, (int, float)) or not (0 < cap <= 1000000)):
            bad.append("%s: battery_capacity_wh %r" % (rid, cap))
        chem = r.get("battery_chemistry")
        if chem is not None and (not isinstance(chem, str) or not chem.strip()):
            bad.append("%s: battery_chemistry %r" % (rid, chem))
        for k in ("battery_swappable", "auto_dock", "opportunity_charging"):
            if k in r and r[k] is not None and not isinstance(r[k], bool):
                bad.append("%s: %s %r" % (rid, k, r[k]))
        ct = r.get("charge_time_full_min")
        if ct is not None and (isinstance(ct, bool) or not isinstance(ct, (int, float)) or not (0 < ct <= 10000)):
            bad.append("%s: charge_time_full_min %r" % (rid, ct))
        dt = r.get("dock_type")
        if dt is not None and dt not in DOCK_TYPES:
            bad.append("%s: dock_type %r" % (rid, dt))
        certs = r.get("battery_certs")
        if certs is not None:
            if not isinstance(certs, list) or not certs or any(x not in BATTERY_CERTS for x in certs):
                bad.append("%s: battery_certs %r" % (rid, certs))
            elif certs != [x for x in BATTERY_CERTS if x in certs] or len(set(certs)) != len(certs):
                bad.append("%s: battery_certs order/dupes %r" % (rid, certs))
    ok(not bad, "data: battery fields have the schema's types, units and vocabularies", "; ".join(bad[:5]))
    print("     filled: " + ", ".join("%s %d" % (k, v) for k, v in filled.items()))
    ok(any_filled >= 40, "data: at least 40 records carry a maker-stated battery/charging value (%d)" % any_filled)

    # 2. shipped helpers
    app = open(APP_JS, encoding="utf-8").read()
    m = re.search(r"const DOCK_TYPES=\[[^\]]*\];\nconst dockKey=[^\n]*\nconst dockLabel=[^\n]*\nconst hasBatteryInfo=[^\n]*\n", app)
    ok(bool(m), "app.js: DOCK_TYPES, dockKey, dockLabel and hasBatteryInfo are there")
    if m:
        import quickjs
        sample = [
            {"id": "a", "battery_chemistry": "LiFePO4", "dock_type": "battery swap station", "auto_dock": True},
            {"id": "b", "battery_swappable": False},
            {"id": "c"},
        ]
        src = (m.group(0) + "const hasVal=v=>v!==null&&v!==undefined&&!(Array.isArray(v)&&!v.length)&&!(typeof v==='string'&&!v.trim());"
               + "const I18N={en:{dock_charging_dock:'Charging dock',dock_battery_swap_station:'Battery swap station',dock_wireless_charging:'Wireless charging',dock_cable:'Charging cable',dock_contact_plate:'Charging contact plate'}};"
               + "let LANG='en';const t=k=>I18N.en[k]||k;"
               + "const S=%s;JSON.stringify(S.map(r=>({l:dockLabel(r.dock_type||''),b:hasBatteryInfo(r)})))" % json.dumps(sample))
        out = json.loads(quickjs.Context().eval(src))
        ok(out[0]["l"] == "Battery swap station" and out[0]["b"] is True and out[1]["b"] is True and out[2]["b"] is False,
           "helpers: dock labels and hasBatteryInfo read the record", str(out))

    # 3. i18n parity and page wiring
    i18n = open(I18N_JS, encoding="utf-8").read()
    ko_at = i18n.find("\nko:{")
    en_text, ko_text = i18n[:ko_at], i18n[ko_at:]
    missing = [k for k in NEW_I18N
               if not re.search(r"[{,]\s*%s:\"" % re.escape(k), en_text)
               or not re.search(r"[{,]\s*%s:\"" % re.escape(k), ko_text)]
    ok(not missing, "i18n: every battery string exists in EN and KO", ", ".join(missing))
    data_i18n = open(os.path.join(ROOT, "assets", "data-i18n.js"), encoding="utf-8").read()
    ok(data_i18n.count("data_battery_note:") == 2,
       "data-i18n.js: data_battery_note exists in EN and KO")
    for page, needles in (
        ("table.html", ["battery_capacity_wh", "battery_chemistry", "battery_swappable", "charge_time_full_min",
                        "auto_dock", "dock_type", "opportunity_charging", "battery_certs", "swappable", "auto-dock",
                        "batt_swappable_filter", "batt_auto_dock_filter"]),
        ("index.html", ["battchips", "battSwap", "battDock", 'set("swappable"', 'set("auto-dock"', "renderBatt"]),
        ("robot.html", ["battery_capacity_wh", "battery_chemistry", "battery_swappable", "charge_time_full_min",
                        "auto_dock", "dock_type", "opportunity_charging", "battery_certs", "battExtra"]),
        ("data.html", ["data_battery_note"]),
    ):
        text = open(os.path.join(ROOT, page), encoding="utf-8").read()
        miss = [n for n in needles if n not in text]
        ok(not miss, "%s: wires the battery fields and shareable filters" % page, ", ".join(miss))

    # 4. export layers
    with open(os.path.join(ROOT, "data", "robots.csv"), encoding="utf-8", newline="") as fh:
        header = next(csv.reader(fh))
    miss = [k for k in BATTERY_FIELDS if k not in header]
    ok(not miss, "CSV: carries the eight battery columns", ", ".join(miss))
    sample = next((r for r in robots if r.get("battery_certs") and r.get("dock_type")), None)
    if sample:
        md = open(os.path.join(ROOT, "md", sample["id"] + ".md"), encoding="utf-8").read()
        ok("## Battery and charging" in md and "Battery certifications:" in md,
           "md/<id>.md: prints the battery section for a filled record")
        ld = json.load(open(os.path.join(ROOT, "jsonld", sample["id"] + ".json"), encoding="utf-8"))
        names = {p.get("name") for p in ld.get("additionalProperty", [])}
        ok("battery certifications" in names and "dock type" in names,
           "jsonld/<id>.json: carries the battery additionalProperty values")

    print("")
    if fails:
        print("battery: %d check(s) failed" % len(fails))
        return 1
    print("battery: all checks passed (%d records filled)" % any_filled)
    return 0


if __name__ == "__main__":
    sys.exit(main())
