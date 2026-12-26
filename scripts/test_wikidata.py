#!/usr/bin/env python3
"""Tests for Wikidata linkage (issue #250): wikidata_qid per robot and maker QID mapping.

1. Data: at least 100 robots/makers linked in total; every robot `wikidata_qid` matches
   ^Q[0-9]+$, is unique per robot, and exists; data/wikidata_makers.json is well formed (checked
   date, manufacturers exist, QID format, a shared QID only between spelling variants of one maker).
2. Exports: data/wikidata_links.csv equals a fresh build (header id,qid,maker_qid, one row per robot
   sorted by id); jsonld/<id>.json lists the Wikidata URL in sameAs next to official_url; the maker
   page Organization block lists the maker QID; the static JSON API passes the QID through and
   documents it in openapi.json; the dataset card, md/<id>.md, llms.txt and llms-full.txt name it.
3. The unmatched list script: scripts/wikidata_unmatched.py builds the same report as committed
   under data/reports/wikidata_unmatched.{json,md}, with no robot carrying a QID in its list.
4. validate.py and merge.py wire the build_wikidata module.

Run: python3 scripts/test_wikidata.py
"""
import csv
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import build_wikidata  # noqa: E402
import wikidata_unmatched  # noqa: E402

ROBOTS = os.path.join(ROOT, "data", "robots.json")
MAKERS = os.path.join(ROOT, "data", "wikidata_makers.json")
CSV_PATH = os.path.join(ROOT, "data", "wikidata_links.csv")
QID_RE = re.compile(r"^Q[0-9]+$")
WIKIDATA_BASE = "https://www.wikidata.org/wiki/"

fails = []


def ok(cond, label, detail=""):
    print(("ok   " if cond else "FAIL ") + label + (("  — " + detail) if detail and not cond else ""))
    if not cond:
        fails.append(label)


def sameas_list(node):
    same = node.get("sameAs")
    if same is None:
        return []
    return same if isinstance(same, list) else [same]


def main():
    robots = json.load(open(ROBOTS, encoding="utf-8"))["robots"]
    makers_doc = json.load(open(MAKERS, encoding="utf-8"))
    makers = makers_doc.get("makers") or {}

    # 1. Data invariants ---------------------------------------------------------------------
    with_qid = [r for r in robots if r.get("wikidata_qid")]
    bad_format = [r["id"] for r in with_qid
                  if not (isinstance(r["wikidata_qid"], str) and QID_RE.fullmatch(r["wikidata_qid"]))]
    ok(not bad_format, "every robot wikidata_qid matches ^Q[0-9]+$", ", ".join(bad_format[:5]))
    by_qid = {}
    for r in with_qid:
        by_qid.setdefault(r["wikidata_qid"], []).append(r["id"])
    shared = {q: ids for q, ids in by_qid.items() if len(ids) > 1}
    ok(not shared, "every robot wikidata_qid is used by one robot only", str(list(shared.items())[:3]))
    ok(isinstance(makers_doc.get("checked"), str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}", makers_doc["checked"]),
       "data/wikidata_makers.json carries a YYYY-MM-DD checked date", repr(makers_doc.get("checked")))
    manufacturers = {r.get("manufacturer") for r in robots}
    orphan = [m for m in makers if m not in manufacturers]
    ok(not orphan, "every maker mapping key is a manufacturer in data/robots.json", ", ".join(orphan[:5]))
    bad_maker = [m for m, e in makers.items()
                 if not (isinstance(e, dict) and isinstance(e.get("wikidata_qid"), str)
                         and QID_RE.fullmatch(e["wikidata_qid"])
                         and isinstance(e.get("label"), str) and e["label"].strip()
                         and not (set(e) - {"wikidata_qid", "label"}))]
    ok(not bad_maker, "every maker mapping entry has wikidata_qid and label in the right format",
       ", ".join(bad_maker[:5]))
    linked = len(with_qid) + len(makers)
    ok(linked >= 100, "at least 100 robots/makers are linked to Wikidata (%d: %d robots + %d makers)"
       % (linked, len(with_qid), len(makers)))
    # One shared maker QID only between spelling variants of one name.
    mq = {}
    for m, e in makers.items():
        mq.setdefault(e.get("wikidata_qid"), []).append(m)
    bad_share = []
    for qid, names in mq.items():
        if len(names) < 2:
            continue
        norms = sorted(build_wikidata._norm_name(n) for n in names)
        for i, a in enumerate(norms):
            for b in norms[i + 1:]:
                if not (a == b or a.startswith(b) or b.startswith(a)):
                    bad_share.append((qid, a, b))
    ok(not bad_share, "a maker QID is shared only by spelling variants of one maker", str(bad_share[:2]))

    # 2. Exports ------------------------------------------------------------------------------
    text = build_wikidata.build_csv(robots, makers_doc)
    on_disk = open(CSV_PATH, encoding="utf-8", newline="").read() if os.path.exists(CSV_PATH) else ""
    ok(on_disk == text, "data/wikidata_links.csv equals a fresh build")
    rows = list(csv.reader(on_disk.splitlines()))
    ok(rows and rows[0] == ["id", "qid", "maker_qid"], "CSV header is id,qid,maker_qid")
    ok(len(rows) - 1 == len(robots) and [r[0] for r in rows[1:]] == sorted(r["id"] for r in robots),
       "CSV has one row per robot, sorted by id")
    row_by_id = {r[0]: r for r in rows[1:]}
    ok(all(row_by_id[r["id"]][1] == (r.get("wikidata_qid") or "") for r in robots),
       "CSV qid column equals each record's wikidata_qid (blank when absent)")
    ok(all(row_by_id[r["id"]][2] == ((makers.get(r["manufacturer"]) or {}).get("wikidata_qid") or "")
           for r in robots), "CSV maker_qid column equals the maker mapping (blank when unmapped)")

    bad_sameas = []
    for r in with_qid:
        path = os.path.join(ROOT, "jsonld", r["id"] + ".json")
        node = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else {}
        urls = sameas_list(node)
        if WIKIDATA_BASE + r["wikidata_qid"] not in urls:
            bad_sameas.append(r["id"])
        if r.get("official_url") and r["official_url"] not in urls:
            bad_sameas.append(r["id"])
    ok(not bad_sameas, "jsonld/<id>.json sameAs lists the Wikidata URL next to official_url",
       ", ".join(bad_sameas[:5]))

    # Maker page Organization block carries the maker QID.
    import build_makers
    entries = {e["name"]: e for e in build_makers.maker_entries(robots) if e.get("slug")}
    no_org = []
    for name, e in entries.items():
        qid = (makers.get(name) or {}).get("wikidata_qid")
        if not qid:
            continue
        page = open(os.path.join(ROOT, "maker", e["slug"] + ".html"), encoding="utf-8").read()
        blocks = [json.loads(x) for x in re.findall(r'<script type="application/ld\+json"[^>]*>(.*?)</script>', page, re.S)]
        org = next((b for b in blocks if b.get("@type") == "Organization"), {})
        if WIKIDATA_BASE + qid not in sameas_list(org):
            no_org.append(name)
    ok(not no_org, "maker page Organization sameAs lists the maker's Wikidata URL", ", ".join(no_org[:5]))

    oa = json.load(open(os.path.join(ROOT, "data", "api", "openapi.json"), encoding="utf-8"))
    props = oa["components"]["schemas"]["RobotRecord"]["properties"]
    ok("wikidata_qid" in props and props["wikidata_qid"].get("pattern") == "^Q[0-9]+$",
       "openapi.json documents RobotRecord.wikidata_qid with the QID pattern")
    mk_props = oa["components"]["schemas"]["MakerFile"]["allOf"][1]["properties"]
    ok("wikidata_qid" in mk_props, "openapi.json documents MakerFile.wikidata_qid")
    api_maker_ok = True
    for name, e in entries.items():
        qid = (makers.get(name) or {}).get("wikidata_qid")
        doc = json.load(open(os.path.join(ROOT, "data", "api", "makers", e["slug"] + ".json"), encoding="utf-8"))
        if (qid or None) != doc.get("wikidata_qid"):
            api_maker_ok = False
        if any(r.get("wikidata_qid") != rr.get("wikidata_qid") for r, rr in zip(
                sorted(e["robots"], key=lambda x: x["id"]), doc.get("robots") or [])):
            api_maker_ok = False
    ok(api_maker_ok, "the JSON API maker files carry the maker QID and each record's wikidata_qid as stored")

    card = open(os.path.join(ROOT, "data", "export", "README.md"), encoding="utf-8").read()
    ok("wikidata_qid" in card and "maker_wikidata_qid" in card and "wikidata_links.csv" in card,
       "the dataset card documents wikidata_qid, maker_wikidata_qid and data/wikidata_links.csv")
    import build_parquet
    cols = [c for c, _ in build_parquet.CORE_COLUMNS]
    ok("wikidata_qid" in cols and "maker_wikidata_qid" in cols,
       "robots.parquet core columns include wikidata_qid and maker_wikidata_qid")
    ok("wikidata_qid" in open(os.path.join(ROOT, "llms.txt"), encoding="utf-8").read()
       and "wikidata_links.csv" in open(os.path.join(ROOT, "llms.txt"), encoding="utf-8").read(),
       "llms.txt mentions the Wikidata linkage and links data/wikidata_links.csv")
    full = open(os.path.join(ROOT, "llms-full.txt"), encoding="utf-8").read()
    ok(all(("https://www.wikidata.org/wiki/%s" % r["wikidata_qid"]) in full for r in with_qid[:5]),
       "llms-full.txt prints the Wikidata URL for linked robots")
    md_missing = [r["id"] for r in with_qid[:10]
                  if "Wikidata" not in open(os.path.join(ROOT, "md", r["id"] + ".md"), encoding="utf-8").read()]
    ok(not md_missing, "md/<id>.md prints the Wikidata QID for linked robots", ", ".join(md_missing[:3]))

    # 3. Unmatched list script ----------------------------------------------------------------
    report = wikidata_unmatched.build_report(ROOT)
    rj = os.path.join(ROOT, "data", "reports", "wikidata_unmatched.json")
    rm = os.path.join(ROOT, "data", "reports", "wikidata_unmatched.md")
    ok(os.path.exists(rj) and os.path.exists(rm), "the unmatched report files exist")
    if os.path.exists(rj):
        ok(json.load(open(rj, encoding="utf-8")) == json.loads(json.dumps(report)),
           "data/reports/wikidata_unmatched.json equals a fresh build")
        ok(open(rm, encoding="utf-8").read() == wikidata_unmatched.render_markdown(report),
           "data/reports/wikidata_unmatched.md equals a fresh build")
    listed = {r["id"] for r in report["robots"]}
    ok(not any(r.get("wikidata_qid") for r in robots if r["id"] in listed),
       "the unmatched list contains no robot that carries a wikidata_qid")
    ok(len(listed) == len(robots) - len(with_qid),
       "the unmatched list holds every robot without a QID (%d)" % len(listed))

    # 4. Wiring -------------------------------------------------------------------------------
    val = open(os.path.join(ROOT, "scripts", "validate.py"), encoding="utf-8").read()
    ok("build_wikidata.check(root)" in val, "validate.py runs build_wikidata.check(root)")
    merge = open(os.path.join(ROOT, "scripts", "merge.py"), encoding="utf-8").read()
    ok("build_wikidata.write()" in merge, "merge.py writes data/wikidata_links.csv via build_wikidata.write()")

    print()
    if fails:
        print("%d FAILED: %s" % (len(fails), "; ".join(fails)))
        sys.exit(1)
    print("all Wikidata linkage checks passed (%d robots + %d makers linked)" % (len(with_qid), len(makers)))


if __name__ == "__main__":
    main()
