#!/usr/bin/env python3
"""Wikidata linkage export (issue #250).

The catalog joins to Wikidata by identifier only: a robot record may carry an optional
`wikidata_qid` (a Wikidata item id such as Q57334737) and `data/wikidata_makers.json` maps a
manufacturer name to the Wikidata item of the maker. No spec value is ever copied from Wikidata —
specs come from official maker sources only — and nothing is scored or ranked. A record or maker
whose match is not verified is left out rather than guessed.

This script reads `data/robots.json` and `data/wikidata_makers.json` and writes:

  data/wikidata_links.csv   one row per robot, sorted by id:
                            id,qid,maker_qid  (qid / maker_qid empty when no match)

It also serves as the validation module for scripts/validate.py: `check(root)` verifies the QID
format (`^Q[0-9]+$`), uniqueness per robot, the maker mapping, that the CSV equals a fresh build,
that every robot with a QID carries the Wikidata URL in its JSON-LD `sameAs`, and that the static
JSON API describes the field.

Run after scripts/merge.py (merge.py calls write() itself) whenever the records or the maker
mapping change.
"""
import csv
import io
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV_FILE = os.path.join("data", "wikidata_links.csv")
MAKERS_FILE = os.path.join("data", "wikidata_makers.json")
CSV_COLUMNS = ["id", "qid", "maker_qid"]
WIKIDATA_BASE = "https://www.wikidata.org/wiki/"
QID_RE = re.compile(r"^Q[0-9]+$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def load_robots(root=ROOT):
    return load_json(os.path.join(root, "data", "robots.json")).get("robots") or []


def load_makers(root=ROOT):
    """The maker mapping document, or {} when the file is missing (check() reports that)."""
    path = os.path.join(root, MAKERS_FILE)
    if not os.path.exists(path):
        return {}
    return load_json(path)


def maker_qid_map(doc):
    """manufacturer name -> Wikidata QID, from the maker mapping document."""
    out = {}
    for name, entry in sorted((doc.get("makers") or {}).items()):
        if isinstance(entry, dict) and isinstance(entry.get("wikidata_qid"), str):
            out[name] = entry["wikidata_qid"]
    return out


def qid_url(qid):
    return WIKIDATA_BASE + qid


def _norm_name(name):
    return re.sub(r"[^a-z0-9]+", " ", str(name or "").lower()).strip()


def build_rows(robots, doc):
    """One (id, qid, maker_qid) row per robot, sorted by id. Empty strings mean no match."""
    makers = maker_qid_map(doc)
    rows = []
    for r in sorted(robots, key=lambda x: x.get("id") or ""):
        qid = r.get("wikidata_qid") or ""
        maker_qid = makers.get(r.get("manufacturer") or "", "")
        rows.append((r.get("id") or "", qid, maker_qid))
    return rows


def build_csv(robots, doc):
    """The CSV text: header id,qid,maker_qid then one row per robot, sorted by id."""
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(CSV_COLUMNS)
    for row in build_rows(robots, doc):
        w.writerow(row)
    return buf.getvalue()


def write(root=ROOT):
    """Write data/wikidata_links.csv from data/robots.json and data/wikidata_makers.json."""
    robots = load_robots(root)
    doc = load_makers(root)
    text = build_csv(robots, doc)
    path = os.path.join(root, CSV_FILE)
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(text)
    rows = build_rows(robots, doc)
    return {
        "robots": len(rows),
        "qids": sum(1 for _, q, _ in rows if q),
        "maker_qids": sum(1 for _, _, m in rows if m),
        "makers_linked": len(maker_qid_map(doc)),
        "path": CSV_FILE,
    }


def _sameas_has(node, url):
    same = node.get("sameAs")
    if isinstance(same, str):
        return same == url
    if isinstance(same, list):
        return url in same
    return False


def check(root=ROOT):
    """Validation for scripts/validate.py (issue #250). Returns a list of error messages."""
    err = []
    robots_path = os.path.join(root, "data", "robots.json")
    if not os.path.exists(robots_path):
        return ["data/robots.json is missing"]
    try:
        robots = load_robots(root)
    except Exception as e:
        return ["data/robots.json is not valid JSON (%s)" % e]
    ids = {r.get("id") for r in robots}
    manufacturers = {r.get("manufacturer") for r in robots}

    # The maker mapping: data/wikidata_makers.json -------------------------------------------
    doc = {}
    mpath = os.path.join(root, MAKERS_FILE)
    if not os.path.exists(mpath):
        err.append("data/wikidata_makers.json is missing (issue #250)")
    else:
        try:
            doc = load_json(mpath)
        except Exception as e:
            err.append("data/wikidata_makers.json: invalid JSON (%s)" % e)
            doc = {}
        if not isinstance(doc, dict):
            err.append("data/wikidata_makers.json: must be an object with `checked` and `makers`")
            doc = {}
        extra_keys = sorted(set(doc) - {"checked", "makers"})
        if extra_keys:
            err.append("data/wikidata_makers.json: unknown top-level key(s) %s" % ", ".join(extra_keys))
        if not DATE_RE.fullmatch(str(doc.get("checked") or "")):
            err.append("data/wikidata_makers.json: `checked` must be a YYYY-MM-DD date")
        makers = doc.get("makers")
        if not isinstance(makers, dict) or not makers:
            err.append("data/wikidata_makers.json: `makers` must be a non-empty object")
            makers = {}
        by_qid = {}
        for name, entry in sorted(makers.items()):
            at = "data/wikidata_makers.json: maker %r" % name
            if name not in manufacturers:
                err.append("%s is not a manufacturer in data/robots.json (orphan maker mapping)" % at)
            if not isinstance(entry, dict):
                err.append("%s must be an object with wikidata_qid and label" % at)
                continue
            unknown = sorted(set(entry) - {"wikidata_qid", "label"})
            if unknown:
                err.append("%s has unknown key(s) %s" % (at, ", ".join(unknown)))
            qid = entry.get("wikidata_qid")
            if not isinstance(qid, str) or not QID_RE.fullmatch(qid):
                err.append("%s: wikidata_qid must match ^Q[0-9]+$, got %r" % (at, qid))
                continue
            if not (isinstance(entry.get("label"), str) and entry["label"].strip()):
                err.append("%s: label must be a non-empty string (the Wikidata item's label)" % at)
            by_qid.setdefault(qid, []).append(name)
        # One maker item may be shared only by spelling variants of one maker name (for example
        # "ROBOTIS" and "Robotis"), never by two different companies.
        for qid, names in sorted(by_qid.items()):
            if len(names) < 2:
                continue
            norms = sorted(_norm_name(n) for n in names)
            for i, a in enumerate(norms):
                for b in norms[i + 1:]:
                    if not (a == b or a.startswith(b) or b.startswith(a)):
                        err.append("data/wikidata_makers.json: %s is shared by unrelated makers %r and %r"
                                   % (qid, a, b))

    # Robot QIDs: format ^Q[0-9]+$ and uniqueness per robot -----------------------------------
    seen = {}
    for r in sorted(robots, key=lambda x: x.get("id") or ""):
        rid = r.get("id")
        qid = r.get("wikidata_qid")
        if qid is None:
            continue
        if not isinstance(qid, str) or not QID_RE.fullmatch(qid):
            err.append("%s: wikidata_qid must match ^Q[0-9]+$, got %r" % (rid, qid))
            continue
        seen.setdefault(qid, []).append(rid)
    for qid, rids in sorted(seen.items()):
        if len(rids) > 1:
            err.append("wikidata_qid %s is shared by %d robots (%s): one Wikidata item maps to one robot"
                       % (qid, len(rids), ", ".join(sorted(rids))))

    # data/wikidata_links.csv: header id,qid,maker_qid, one row per robot, equals a fresh build --
    cpath = os.path.join(root, CSV_FILE)
    if not os.path.exists(cpath):
        err.append("data/wikidata_links.csv is missing: run python3 scripts/merge.py (or scripts/build_wikidata.py)")
    else:
        want = build_csv(robots, doc if isinstance(doc, dict) else {})
        have = open(cpath, encoding="utf-8", newline="").read()
        if have != want:
            err.append("data/wikidata_links.csv does not match data/robots.json and data/wikidata_makers.json: "
                       "run python3 scripts/merge.py (or scripts/build_wikidata.py)")
        rows = list(csv.reader(io.StringIO(have)))
        if not rows or rows[0] != CSV_COLUMNS:
            err.append("data/wikidata_links.csv header must be %s" % ",".join(CSV_COLUMNS))
        elif len(rows) - 1 != len(robots):
            err.append("data/wikidata_links.csv has %d rows but data/robots.json holds %d robots"
                       % (len(rows) - 1, len(robots)))
        elif [r[0] for r in rows[1:]] != sorted(ids):
            err.append("data/wikidata_links.csv ids must be the catalog ids sorted by id")

    # JSON-LD sameAs on every robot page that carries a QID ------------------------------------
    for r in robots:
        qid = r.get("wikidata_qid")
        if not (isinstance(qid, str) and QID_RE.fullmatch(qid)):
            continue
        path = os.path.join(root, "jsonld", (r.get("id") or "") + ".json")
        if not os.path.exists(path):
            err.append("jsonld/%s.json is missing (it must carry the Wikidata sameAs): run python3 scripts/build_jsonld.py"
                       % r.get("id"))
            continue
        try:
            node = load_json(path)
        except Exception as e:
            err.append("jsonld/%s.json is not valid JSON (%s)" % (r.get("id"), e))
            continue
        if not _sameas_has(node, qid_url(qid)):
            err.append("jsonld/%s.json: sameAs does not include %s — run python3 scripts/build_jsonld.py"
                       % (r.get("id"), qid_url(qid)))

    # The static JSON API documents the field --------------------------------------------------
    oa_path = os.path.join(root, "data", "api", "openapi.json")
    if not os.path.exists(oa_path):
        err.append("data/api/openapi.json is missing: run python3 scripts/build_api.py")
    else:
        try:
            oa = load_json(oa_path)
            props = (oa.get("components", {}).get("schemas", {}).get("RobotRecord", {})
                     .get("properties", {}))
            if "wikidata_qid" not in props:
                err.append("data/api/openapi.json: RobotRecord has no wikidata_qid property — run python3 scripts/build_api.py")
            mk_props = (oa.get("components", {}).get("schemas", {}).get("MakerFile", {})
                        .get("allOf", [{}, {}])[1].get("properties", {}))
            if "wikidata_qid" not in mk_props:
                err.append("data/api/openapi.json: MakerFile has no wikidata_qid property — run python3 scripts/build_api.py")
        except Exception as e:
            err.append("data/api/openapi.json could not be read (%s)" % e)

    # The Hugging Face dataset card documents the QID columns and the CSV ----------------------
    card_path = os.path.join(root, "data", "export", "README.md")
    if os.path.exists(card_path):
        card = open(card_path, encoding="utf-8").read()
        for needle, why in (("wikidata_qid", "the wikidata_qid column"),
                            ("wikidata_links.csv", "the data/wikidata_links.csv export")):
            if needle not in card:
                err.append("data/export/README.md (dataset card) has no %s" % why)
    return err


def main():
    import sys
    if "--check" in sys.argv:
        errors = check(ROOT)
        for e in errors:
            print("ERROR:", e)
        sys.exit(1 if errors else 0)
    stats = write(ROOT)
    print("data/wikidata_links.csv: %d robots, %d robot QIDs, %d robots with a maker QID (%d makers mapped)"
          % (stats["robots"], stats["qids"], stats["maker_qids"], stats["makers_linked"]))


if __name__ == "__main__":
    main()
