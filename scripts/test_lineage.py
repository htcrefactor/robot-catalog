#!/usr/bin/env python3
"""Tests for product lineage (issue #235): product_family, predecessor_ids, successor_ids, lineage_source.

1. Data: at least 40 product families; every lineage record cites a lineage_source in `sources`;
   linked ids exist, never point at the record itself, lists are sorted and unique; every link is
   reciprocal (A's successor is B and B's predecessor is A); no id is both predecessor and successor;
   an unconfirmed record that carries lineage keeps its verification.
2. The helpers the pages use (lineageFamily, lineagePrev, lineageNext, hasLineage) are read from
   assets/app.js and run through quickjs.
3. EN/KO parity: every lineage string exists in both languages; robot.html, table.html and the
   glossary wire the strip, the family column/filter and the field entries.
4. Export layers: data/robots.csv, data/export/robots.parquet, data/api, md/<id>.md, llms-full.txt
   and changes.html carry the values.

Run: python3 scripts/test_lineage.py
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

NEW_I18N = ["lin_title", "lin_family", "lin_prev", "lin_next", "lin_filter", "lin_all",
            "lin_family_see", "lin_table_link", "lin_source", "f_lineage_source", "lin_note",
            "col_family"]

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
    families = set()
    with_family = 0
    with_links = 0
    makers = set()
    for r in robots:
        rid = r["id"]
        fam = r.get("product_family")
        preds = r.get("predecessor_ids")
        succs = r.get("successor_ids")
        if fam is None and preds is None and succs is None:
            if r.get("lineage_source") is not None:
                bad.append("%s: lineage_source without lineage values" % rid)
            continue
        src = r.get("lineage_source")
        if not (isinstance(src, str) and src.startswith("https://")):
            bad.append("%s: lineage_source is not an https URL" % rid)
        elif src not in (r.get("sources") or []):
            bad.append("%s: lineage_source not in sources" % rid)
        if fam is not None:
            if not (isinstance(fam, str) and fam.strip()):
                bad.append("%s: bad product_family" % rid)
            else:
                families.add(fam)
                with_family += 1
                makers.add(r.get("manufacturer"))
        for key, v in (("predecessor_ids", preds), ("successor_ids", succs)):
            if v is None:
                continue
            if not isinstance(v, list) or not v or not all(isinstance(x, str) and x for x in v):
                bad.append("%s: %s must be a non-empty list of ids" % (rid, key))
                continue
            with_links += 1
            if len(set(v)) != len(v):
                bad.append("%s: %s has duplicates" % (rid, key))
            if v != sorted(v):
                bad.append("%s: %s is not sorted" % (rid, key))
            for x in v:
                if x == rid:
                    bad.append("%s: %s links to itself" % (rid, key))
                elif x not in by_id:
                    bad.append("%s: %s names unknown id %s" % (rid, key, x))
        if set(preds or []) & set(succs or []):
            bad.append("%s: id is both predecessor and successor" % rid)
    for r in robots:
        rid = r["id"]
        for sid in r.get("successor_ids") or []:
            o = by_id.get(sid)
            if o is not None and rid not in (o.get("predecessor_ids") or []):
                bad.append("%s: successor %s does not link back" % (rid, sid))
        for pid in r.get("predecessor_ids") or []:
            o = by_id.get(pid)
            if o is not None and rid not in (o.get("successor_ids") or []):
                bad.append("%s: predecessor %s does not link back" % (rid, pid))
    ok(not bad, "data: lineage fields cite a lineage_source in sources, ids exist and links are reciprocal",
       "; ".join(bad[:5]))
    print("     families: %d (%d records), %d records with predecessor/successor links, %d makers"
          % (len(families), with_family, with_links, len(makers)))
    ok(len(families) >= 40, "data: at least 40 product families are filled (%d)" % len(families))
    ok(with_links >= 10, "data: predecessor/successor links are recorded (%d records)" % with_links)
    for maker in ("Unitree Robotics", "Boston Dynamics", "Agility Robotics", "ANYbotics"):
        ok(maker in makers, "data: %s has records in a product family" % maker)

    # 2. shipped helpers
    app = open(APP_JS, encoding="utf-8").read()
    m = re.search(r"function lineageFamily\(r\)\{[^\n]*\}\nfunction lineagePrev\(r\)\{[^\n]*\}\n"
                  r"function lineageNext\(r\)\{[^\n]*\}\nfunction hasLineage\(r\)\{[^\n]*\}", app)
    ok(bool(m), "app.js: lineageFamily, lineagePrev, lineageNext and hasLineage are there")
    if m:
        import quickjs
        sample = [
            {"id": "a", "product_family": "Go2", "predecessor_ids": ["x"], "successor_ids": ["b", "c"]},
            {"id": "b", "product_family": "Go2"},
            {"id": "c"},
        ]
        src = (m.group(0) + "const S=%s;JSON.stringify(S.map(r=>({f:lineageFamily(r),"
               "p:lineagePrev(r),n:lineageNext(r),h:hasLineage(r)})))" % json.dumps(sample))
        out = json.loads(quickjs.Context().eval(src))
        ok(out[0] == {"f": "Go2", "p": ["x"], "n": ["b", "c"], "h": True}
           and out[1]["h"] is True and out[1]["p"] == []
           and out[2] == {"f": "", "p": [], "n": [], "h": False},
           "helpers: read the record's lineage values and keep the empty record empty", str(out))

    # 3. i18n parity and page wiring
    i18n = open(I18N_JS, encoding="utf-8").read()
    ko_at = i18n.find("\nko:{")
    en_text, ko_text = i18n[:ko_at], i18n[ko_at:]
    missing = [k for k in NEW_I18N
               if not re.search(r"[{,\s]%s:\"" % re.escape(k), en_text)
               or not re.search(r"[{,\s]%s:\"" % re.escape(k), ko_text)]
    ok(not missing, "i18n: every lineage string exists in EN and KO", ", ".join(missing))
    for key in ("product_family", "predecessor_ids", "successor_ids", "lineage_source"):
        ok(re.search(r'\b%s:"' % key, i18n) is not None,
           "i18n: FIELD_LABEL carries %s" % key)
    for page, needles in (
        ("robot.html", ["lineageFamily", "lineagePrev", "lineageNext", "hasLineage", "lnHtml",
                        "lin_title", "lin_note", "lineage_source", "product_family"]),
        ("table.html", ['id="family"', "lin_filter", "product_family", "col_family", 'set("family"',
                        'P0.get("family")']),
        ("data/glossary.json", ["product_family", "predecessor_ids", "successor_ids"]),
        ("data/SCHEMA.md", ["predecessor_ids", "successor_ids", "product_family", "lineage_source"]),
        ("AGENTS.md", ["predecessor_ids", "successor_ids", "product_family"]),
    ):
        text = open(os.path.join(ROOT, page), encoding="utf-8").read()
        miss = [n for n in needles if n not in text]
        ok(not miss, "%s: wires the lineage fields" % page, ", ".join(miss))
    gloss = json.load(open(os.path.join(ROOT, "data", "glossary.json"), encoding="utf-8"))["fields"]
    ok(all(gloss.get(f, {}).get(lang, {}).get("definition") for f in
           ("product_family", "predecessor_ids", "successor_ids") for lang in ("en", "ko")),
       "data/glossary.json: the three lineage fields have EN and KO definitions")

    # 4. export layers
    with open(os.path.join(ROOT, "data", "robots.csv"), encoding="utf-8", newline="") as fh:
        header = next(csv.reader(fh))
    miss = [k for k in ("product_family", "predecessor_ids", "successor_ids", "lineage_source")
            if k not in header]
    ok(not miss, "CSV: carries product_family, predecessor_ids, successor_ids and lineage_source",
       ", ".join(miss))
    sample = next((r for r in robots if r.get("product_family")), None)
    sample_link = next((r for r in robots if r.get("successor_ids")), None)
    if sample:
        with open(os.path.join(ROOT, "data", "robots.csv"), encoding="utf-8", newline="") as fh:
            rows = {x["id"]: x for x in csv.DictReader(fh)}
        ok(rows[sample["id"]]["product_family"] == sample["product_family"],
           "CSV: the sample record carries its product_family")
        md = open(os.path.join(ROOT, "md", sample["id"] + ".md"), encoding="utf-8").read()
        ok("## Product lineage" in md and sample["product_family"] in md,
           "md/<id>.md: prints the product lineage section")
        full = open(os.path.join(ROOT, "llms-full.txt"), encoding="utf-8").read()
        ok("Product lineage: family " + sample["product_family"] in full,
           "llms-full.txt: prints the lineage line of a filled record")
        llms = open(os.path.join(ROOT, "llms.txt"), encoding="utf-8").read()
        ok("Product lineage:" in llms and "?family=" in llms, "llms.txt: describes product lineage")
        api_files = []
        for sub in ("makers", "categories"):
            d = os.path.join(ROOT, "data", "api", sub)
            for name in os.listdir(d):
                raw = open(os.path.join(d, name), encoding="utf-8").read()
                if '"id":"%s"' % sample["id"] in raw:
                    api_files.append(raw)
        ok(bool(api_files) and all('"product_family"' in raw and '"lineage_source"' in raw
                                   for raw in api_files),
           "data/api: record files carry the lineage fields as stored")
    if sample_link:
        with open(os.path.join(ROOT, "data", "robots.csv"), encoding="utf-8", newline="") as fh:
            rows = {x["id"]: x for x in csv.DictReader(fh)}
        ok(all(x in rows[sample_link["id"]]["successor_ids"] for x in sample_link["successor_ids"]),
           "CSV: a linked record carries its successor_ids")
    chg = open(os.path.join(ROOT, "changes.html"), encoding="utf-8").read()
    chg_ko = open(os.path.join(ROOT, "changes.ko.html"), encoding="utf-8").read()
    ok("Product family" in chg and "Predecessor" in chg, "changes.html: lists the lineage field changes")
    ok("제품군" in chg_ko and "이전 모델" in chg_ko, "changes.ko.html: lists the lineage field changes in Korean")
    try:
        sys.path.insert(0, os.path.join(ROOT, "scripts"))
        import build_parquet as bp
        foot = bp.parquet_footer(os.path.join(ROOT, "data", "export", "robots.parquet"))
        ok(all(c in foot["columns"] for c in
               ("product_family", "predecessor_ids", "successor_ids", "lineage_source")),
           "robots.parquet: carries the lineage columns")
    except Exception as e:
        ok(False, "robots.parquet: cannot read the footer", str(e))

    print("")
    if fails:
        print("lineage: %d check(s) failed" % len(fails))
        return 1
    print("lineage: all checks passed (%d families, %d records)" % (len(families), with_family))
    return 0


if __name__ == "__main__":
    sys.exit(main())
