#!/usr/bin/env python3
"""Tests for environment and compliance fields (issue #246): cleanroom_class, esd_safe,
washdown_food_grade, operating_noise_db, export_control_note, env_source, env_note.

1. Data: at least 30 records carry a maker-stated environment value; every one cites an https
   env_source in `sources`; the cleanroom class is "ISO 14644-1 Class N"; the booleans are true/false;
   the noise figure is a number in (0, 140]; all five value fields are filled somewhere; a record
   without any value has none of the env keys (empty elsewhere); verification is unchanged.
2. The helpers the pages use (cleanroomClass, esdSafe, washdownFoodGrade, operatingNoiseDb,
   exportControlNote, hasEnvironment) are read from assets/app.js and run through quickjs.
3. EN/KO parity: every environment string exists in both languages; robot.html, table.html,
   index.html and the glossary wire the panel, the columns/filters and the field entries.
4. Export layers: data/robots.csv, data/export/robots.parquet, data/api, jsonld/<id>.json,
   md/<id>.md, llms.txt, llms-full.txt and changes.html / changes.ko.html carry the values.

Run: python3 scripts/test_environment.py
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

VALUE_FIELDS = ("cleanroom_class", "esd_safe", "washdown_food_grade", "operating_noise_db",
                "export_control_note")
ENV_KEYS = VALUE_FIELDS + ("env_source", "env_note")
CLASS_RE = re.compile(r"^ISO 14644-1 Class [1-9]$")

NEW_I18N = [
    "env_title", "env_cleanroom", "env_esd", "env_washdown", "env_noise", "env_export",
    "env_qualifier", "env_note", "f_env_source", "env_filter_see", "env_cleanroom_all",
    "env_esd_filter", "env_washdown_filter", "env_noise_filter", "env_expctl_filter", "env_any",
    "env_yes", "env_no", "env_noise_has", "env_noise_60", "env_noise_70", "env_expctl_has",
    "flt_env", "envchip_cleanroom", "envchip_esd", "envchip_washdown", "envchip_quiet",
    "envchip_expctl", "col_cleanroom", "col_esd", "col_washdown", "col_noise", "col_expctl",
]

fails = []


def ok(cond, label, detail=""):
    print(("ok   " if cond else "FAIL ") + label + (("  — " + detail) if detail and not cond else ""))
    if not cond:
        fails.append(label)


def main():
    robots = json.load(open(ROBOTS, encoding="utf-8"))["robots"]
    by_id = {r["id"]: r for r in robots}

    # 1. data invariants
    bad = []
    filled = []
    per_field = {k: 0 for k in VALUE_FIELDS}
    makers = set()
    for r in robots:
        rid = r["id"]
        present = [k for k in VALUE_FIELDS if r.get(k) is not None]
        if not present:
            for k in ENV_KEYS:
                if k in r and r[k] is not None:
                    bad.append("%s: %s set without any environment value" % (rid, k))
            continue
        filled.append(rid)
        makers.add(r.get("manufacturer"))
        for k in present:
            per_field[k] += 1
        src = r.get("env_source")
        if not (isinstance(src, str) and src.startswith("https://")):
            bad.append("%s: env_source is not an https URL" % rid)
        elif src not in (r.get("sources") or []):
            bad.append("%s: env_source not in sources" % rid)
        cc = r.get("cleanroom_class")
        if cc is not None and not (isinstance(cc, str) and CLASS_RE.match(cc)):
            bad.append("%s: cleanroom_class %r is not ISO 14644-1 Class N" % (rid, cc))
        for k in ("esd_safe", "washdown_food_grade"):
            if r.get(k) is not None and not isinstance(r[k], bool):
                bad.append("%s: %s is not a boolean" % (rid, k))
        nz = r.get("operating_noise_db")
        if nz is not None and (isinstance(nz, bool) or not isinstance(nz, (int, float))
                               or not (0 < nz <= 140)):
            bad.append("%s: operating_noise_db %r out of range" % (rid, nz))
        ec = r.get("export_control_note")
        if ec is not None and not (isinstance(ec, str) and ec.strip() and len(ec) <= 300):
            bad.append("%s: export_control_note is empty or too long" % rid)
        note = r.get("env_note")
        if note is not None and (not isinstance(note, str) or not note.strip() or len(note) > 400):
            bad.append("%s: env_note is empty or too long" % rid)
    ok(not bad, "data: every env record cites an https env_source in sources and the values are valid",
       "; ".join(bad[:5]))
    ok(len(filled) >= 30, "data: at least 30 records carry a maker-stated environment value (%d)" % len(filled))
    ok(len(robots) == 1045, "data: robot count is unchanged (1045)", str(len(robots)))
    for k in VALUE_FIELDS:
        ok(per_field[k] > 0, "data: %s is filled (%d records)" % (k, per_field[k]))
    print("     filled: %d records from %d makers — %s"
          % (len(filled), len(makers), ", ".join("%s %d" % (k, per_field[k]) for k in VALUE_FIELDS)))
    for maker in ("OMRON", "KUKA", "MiR", "AGILOX", "STILL", "Booster Robotics", "Bear Robotics"):
        ok(any(r.get("manufacturer") == maker or maker in (r.get("manufacturer") or "")
               for r in robots if r["id"] in filled),
           "data: %s has an environment record" % maker)

    # 2. shipped helpers
    app = open(APP_JS, encoding="utf-8").read()
    m = re.search(
        r"function cleanroomClass\(r\)\{[^\n]*\}\n"
        r"function esdSafe\(r\)\{[^\n]*\}\n"
        r"function washdownFoodGrade\(r\)\{[^\n]*\}\n"
        r"function operatingNoiseDb\(r\)\{[^\n]*\}\n"
        r"function exportControlNote\(r\)\{[^\n]*\}\n"
        r"function hasEnvironment\(r\)\{[^\n]*\}", app)
    ok(bool(m), "app.js: cleanroomClass, esdSafe, washdownFoodGrade, operatingNoiseDb, "
                "exportControlNote and hasEnvironment are there")
    ok("const ENV_FILTERS=" in app, "app.js: ENV_FILTERS filter chips are there")
    if m:
        import quickjs
        sample = [
            {"id": "a", "cleanroom_class": "ISO 14644-1 Class 5", "esd_safe": True,
             "washdown_food_grade": False, "operating_noise_db": 62,
             "export_control_note": "US ECCN: EAR-99"},
            {"id": "b", "operating_noise_db": 22},
            {"id": "c"},
        ]
        src = (m.group(0) + "const S=%s;JSON.stringify(S.map(r=>({c:cleanroomClass(r),e:esdSafe(r),"
               "w:washdownFoodGrade(r),n:operatingNoiseDb(r),x:exportControlNote(r),h:hasEnvironment(r)})))"
               % json.dumps(sample))
        out = json.loads(quickjs.Context().eval(src))
        ok(out[0] == {"c": "ISO 14644-1 Class 5", "e": True, "w": False, "n": 62,
                      "x": "US ECCN: EAR-99", "h": True}
           and out[1] == {"c": "", "e": None, "w": None, "n": 22, "x": "", "h": True}
           and out[2] == {"c": "", "e": None, "w": None, "n": None, "x": "", "h": False},
           "helpers: read the record's environment values and keep the empty record empty", str(out))

    # 3. i18n parity and page wiring
    i18n = open(I18N_JS, encoding="utf-8").read()
    ko_at = i18n.find("\nko:{")
    en_text, ko_text = i18n[:ko_at], i18n[ko_at:]
    missing = [k for k in NEW_I18N
               if not re.search(r"[{,\s]%s:\"" % re.escape(k), en_text)
               or not re.search(r"[{,\s]%s:\"" % re.escape(k), ko_text)]
    ok(not missing, "i18n: every environment string exists in EN and KO", ", ".join(missing))
    for key in ENV_KEYS:
        ok(re.search(r"\b%s:\"" % key, i18n) is not None, "i18n: FIELD_LABEL carries %s" % key)
    ok(re.search(r"operating_noise_db:\"dB\"", i18n) is not None, "i18n: FIELD_UNIT carries dB")
    for page, needles in (
        ("robot.html", ["cleanroomClass", "esdSafe", "washdownFoodGrade", "operatingNoiseDb",
                        "exportControlNote", "hasEnvironment", "envPanel", "env_title", "env_note",
                        "env_source", "env_note", "cleanroom_class", "operating_noise_db"]),
        ("table.html", ['id="cleanroom"', 'id="esd"', 'id="washdown"', 'id="noise"', 'id="expctl"',
                        'set("cleanroom"', 'set("esd"', 'set("washdown"', 'set("noise"',
                        'set("expctl"', 'P0.get("cleanroom")', "col_cleanroom", "col_esd",
                        "col_washdown", "col_noise", "col_expctl"]),
        ("index.html", ['id="envchips"', "ENV_FILTERS", "envPass", 'set("env"', 'P0.get("env")',
                        "renderEnv", "envchip_"]),
        ("data/glossary.json", ["cleanroom_class", "esd_safe", "washdown_food_grade",
                                "operating_noise_db", "export_control_note", "ISO 14644-1"]),
        ("data/SCHEMA.md", ["cleanroom_class", "esd_safe", "washdown_food_grade",
                            "operating_noise_db", "export_control_note", "env_source", "env_note"]),
        ("AGENTS.md", ["cleanroom_class", "esd_safe", "washdown_food_grade",
                       "operating_noise_db", "export_control_note"]),
    ):
        text = open(os.path.join(ROOT, page), encoding="utf-8").read()
        miss = [n for n in needles if n not in text]
        ok(not miss, "%s: wires the environment fields" % page, ", ".join(miss))
    gloss = json.load(open(os.path.join(ROOT, "data", "glossary.json"), encoding="utf-8"))
    ok(all(gloss.get("fields", {}).get(f, {}).get(lang, {}).get("definition")
           for f in VALUE_FIELDS for lang in ("en", "ko")),
       "data/glossary.json: the five environment fields have EN and KO definitions")
    ok(any(s.get("name") == "ISO 14644-1" for s in gloss.get("standards") or []),
       "data/glossary.json: cites the ISO 14644-1 standard")

    # 4. export layers
    with open(os.path.join(ROOT, "data", "robots.csv"), encoding="utf-8", newline="") as fh:
        header = next(csv.reader(fh))
    miss = [k for k in ENV_KEYS if k not in header]
    ok(not miss, "CSV: carries cleanroom_class, esd_safe, washdown_food_grade, operating_noise_db, "
                 "export_control_note, env_source and env_note", ", ".join(miss))
    with open(os.path.join(ROOT, "data", "robots.csv"), encoding="utf-8", newline="") as fh:
        csv_rows = {x["id"]: x for x in csv.DictReader(fh)}
    sample = next((r for r in robots if r.get("cleanroom_class")), None)
    sample_noise = next((r for r in robots if r.get("operating_noise_db") is not None), None)
    sample_food = next((r for r in robots if r.get("washdown_food_grade") is True), None)
    sample_ec = next((r for r in robots if r.get("export_control_note")), None)
    if sample:
        ok(csv_rows[sample["id"]]["cleanroom_class"] == sample["cleanroom_class"]
           and csv_rows[sample["id"]]["env_source"] == sample["env_source"],
           "CSV: the sample record carries its cleanroom_class and env_source")
        md = open(os.path.join(ROOT, "md", sample["id"] + ".md"), encoding="utf-8").read()
        ok("## Environment & compliance" in md and sample["cleanroom_class"] in md,
           "md/<id>.md: prints the environment section")
        full = open(os.path.join(ROOT, "llms-full.txt"), encoding="utf-8").read()
        ok("Environment & compliance: cleanroom " + sample["cleanroom_class"] in full,
           "llms-full.txt: prints the environment line of a filled record")
        llms = open(os.path.join(ROOT, "llms.txt"), encoding="utf-8").read()
        ok("Environment and compliance:" in llms and "?cleanroom=" in llms,
           "llms.txt: describes environment and compliance")
        api_hit = False
        for sub in ("makers", "categories"):
            d = os.path.join(ROOT, "data", "api", sub)
            for name in os.listdir(d):
                raw = open(os.path.join(d, name), encoding="utf-8").read()
                if '"id":"%s"' % sample["id"] in raw:
                    api_hit = api_hit or ('"cleanroom_class"' in raw and '"env_source"' in raw)
        ok(api_hit, "data/api: record files carry the environment fields as stored")
        jl = json.load(open(os.path.join(ROOT, "jsonld", sample["id"] + ".json"), encoding="utf-8"))
        props = {p.get("name"): p for p in jl.get("additionalProperty") or []
                 if isinstance(p, dict)}
        ok(props.get("cleanroom class", {}).get("value") == sample["cleanroom_class"],
           "jsonld/<id>.json: adds the cleanroom class property")
    if sample_noise:
        jl = json.load(open(os.path.join(ROOT, "jsonld", sample_noise["id"] + ".json"),
                            encoding="utf-8"))
        props = {p.get("name"): p for p in jl.get("additionalProperty") or [] if isinstance(p, dict)}
        ok(props.get("operating noise", {}).get("unitText") == "dB",
           "jsonld/<id>.json: adds the noise property in dB")
        ok(csv_rows[sample_noise["id"]]["operating_noise_db"] != "",
           "CSV: a noise record carries operating_noise_db")
    if sample_food:
        ok(csv_rows[sample_food["id"]]["washdown_food_grade"] == "true",
           "CSV: a food-grade record carries washdown_food_grade true")
    if sample_ec:
        ok(sample_ec["export_control_note"] in csv_rows[sample_ec["id"]]["export_control_note"],
           "CSV: an export-control record carries its note")
    chg = open(os.path.join(ROOT, "changes.html"), encoding="utf-8").read()
    chg_ko = open(os.path.join(ROOT, "changes.ko.html"), encoding="utf-8").read()
    ok("Cleanroom class" in chg and "Operating noise" in chg,
       "changes.html: lists the environment field changes")
    ok("클린룸 등급" in chg_ko and "운전 소음" in chg_ko,
       "changes.ko.html: lists the environment field changes in Korean")
    try:
        sys.path.insert(0, os.path.join(ROOT, "scripts"))
        import build_parquet as bp
        foot = bp.parquet_footer(os.path.join(ROOT, "data", "export", "robots.parquet"))
        ok(all(c in foot["columns"] for c in ENV_KEYS),
           "robots.parquet: carries the environment columns")
    except Exception as e:
        ok(False, "robots.parquet: cannot read the footer", str(e))

    print("")
    if fails:
        print("environment: %d check(s) failed" % len(fails))
        return 1
    print("environment: all checks passed (%d records filled)" % len(filled))
    return 0


if __name__ == "__main__":
    sys.exit(main())
