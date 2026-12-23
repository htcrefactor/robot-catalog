#!/usr/bin/env python3
"""Per-spec field sources (issue #222).

Every spec value on a robot record can link to the official maker page or document that states
it. The data lives in one file per robot, `data/field_sources/<id>.json`, so the data batches
(#223-#229) that fill them never edit `data/parts/` and never conflict on a shared file:

    {"id": "1x-neo",
     "fields": {
       "height_mm": {"url": "https://www.1x.tech/neo", "locator": "Specs section",
                     "quote": "Height 5'6\\"", "checked": "2026-12-23"},
       "weight_kg": {"url": "https://www.1x.tech/neo", "locator": "Specs section",
                     "quote": "66 lbs", "checked": "2026-12-23"}
     }}

This module is the single definition shared by scripts/validate.py (the checks), scripts/merge.py
(merging the files into data/robots.json as `field_sources` plus the coverage counts
`sourced_fields`, `filled_fields` and `field_source_ratio`), scripts/build_stale_queue.py (the
coverage block freshness.html prints), scripts/migrate_field_sources.py and
scripts/check_field_sources.py (the warning-only CI check).

Coverage is a count of how many stored spec values carry a source link. It is never a score and
never an ordering: the catalog does not sort or rank by it.

Run nothing here directly; it is imported by the scripts above.
"""
import glob
import json
import os
import re
from urllib.parse import urlsplit

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIR = ("data", "field_sources")
SCHEMA_DOC = "SCHEMA.md"

# The record spec fields a field_sources entry may name, in the order the robot page shows them.
# Every key must be a real spec field that is non-null on the record; a metadata field (name,
# summary, sources, notes, verification ...) is rejected.
SPEC_FIELDS = [
    "length_mm", "width_mm", "height_mm", "weight_kg",
    "payload_kg", "max_speed_mps", "min_speed_mps", "wheel_diameter_mm", "wheel_count", "dof",
    "runtime_h", "battery_wh", "battery_capacity_wh", "battery_chemistry", "battery_swappable",
    "charge_time_full_min", "auto_dock", "dock_type", "opportunity_charging", "battery_certs",
    "ip_rating", "release_year",
    "max_slope_deg", "max_step_height_mm", "stairs", "stairs_max_riser_mm",
    "min_turning_radius_mm", "ground_clearance_mm", "min_door_width_mm",
    "certifications", "safety_standards", "safety_pl",
    "api_support", "api_access", "sdk_available", "sdk_name",
    "ros_support", "ros2_support", "ros_distros",
    "onboard_compute", "compute_detail", "compute_soc", "compute_tops",
    "compute_tops_precision", "compute_memory_gb",
    "sensors", "image_url", "price_usd",
]
SPEC_FIELD_SET = set(SPEC_FIELDS)

# Keys of one field entry. `url`, `checked` are required; `locator` and `quote` are required by
# the data-batch instructions for new entries and carry the wording that catches unit mistakes;
# `derived` is required when the record's note says the value was computed or converted; `archive`
# is a Wayback copy when one exists; `migrated` marks a copy of an older group-level source.
ENTRY_KEYS = {"url", "locator", "quote", "checked", "derived", "archive", "migrated"}

# Keys merge.py adds to a record in data/robots.json. They are generated and never written to
# data/parts/*.json, and scripts/merge.py leaves them out of the per-robot history diff so adding a
# source link does not read as a spec value change.
GENERATED_KEYS = ("field_sources", "sourced_fields", "filled_fields", "field_source_ratio")

# Group-level source fields that already existed on records (issues #166, #186, #192) and the spec
# fields each one states. scripts/migrate_field_sources.py copies the URL onto every non-null
# field of its group. `data_source` is an attribution text (never a URL) and is not migrated; a
# record's single `sources` URL is never auto-attributed to a field.
GROUP_FIELDS = {
    "compute_source": ["onboard_compute", "compute_detail", "compute_soc", "compute_tops",
                       "compute_tops_precision", "compute_memory_gb"],
    "safety_source": ["certifications", "safety_standards", "safety_pl"],
    "terrain_source": ["max_slope_deg", "max_step_height_mm", "stairs", "stairs_max_riser_mm",
                       "min_turning_radius_mm", "ground_clearance_mm", "min_door_width_mm"],
    "ros_source": ["ros_support", "ros2_support", "ros_distros"],
    "api_source": ["api_support", "api_access", "sdk_available", "sdk_name"],
    "image_source": ["image_url"],
}

# Aggregators, marketplaces, open wikis and ranking sites that are never an official source for a
# spec value. The competitor catalogs a record lists in `seen_on` are added from the data itself
# (`seen_on_hosts`), so the existing "a competitor is never a source" rule is enforced directly.
DENY_HOSTS = {
    # aggregator catalogs / open datasets
    "humanoidstore.co", "robotshop.com", "robotsguide.com", "roboticsrankings.com",
    "embodied.guide", "humanoid.guide", "humanoidversus.com", "droid.monster",
    "botupyourlife.com", "data.robo2u.com",
    # marketplaces
    "amazon.com", "alibaba.com", "made-in-china.com", "aliexpress.com", "ebay.com",
    "walmart.com", "taobao.com", "1688.com", "dhgate.com",
    # open wikis
    "wikipedia.org", "wikidata.org", "huggingface.co",
}
# Every host listed above is matched by its site domain, so a subdomain (shop.amazon.com) is
# denied too. A host equal to or ending in ".<domain>" is denied.
DENY_DOMAINS = set(DENY_HOSTS)

_TWO_LEVEL_SUFFIXES = {
    "co.kr", "or.kr", "go.kr", "re.kr", "ne.kr", "ms.kr", "es.kr", "sc.kr", "ac.kr",
    "co.jp", "ne.jp", "or.jp", "ac.jp", "go.jp",
    "com.cn", "net.cn", "org.cn", "gov.cn", "edu.cn", "ac.cn",
    "com.tw", "org.tw", "edu.tw", "com.hk", "org.hk", "edu.hk",
    "com.au", "net.au", "org.au", "edu.au", "co.uk", "org.uk", "ac.uk", "gov.uk",
    "co.in", "org.in", "net.in", "com.sg", "com.my", "co.id", "co.th", "com.vn", "com.ph",
    "com.br", "com.mx", "com.ar", "com.co", "com.pe", "com.tr", "com.ua", "com.pl", "com.ru",
    "co.il", "com.sa", "com.eg", "com.ng", "com.pk", "com.bd", "co.za", "com.nz",
}


def has_value(v):
    """A value the record carries: false is a stated value, null and empty lists/strings are not."""
    if v is None:
        return False
    if isinstance(v, list) and not v:
        return False
    if isinstance(v, str) and not v.strip():
        return False
    return True


def filled_fields(record):
    """How many spec fields the record fills (the coverage denominator)."""
    return sum(1 for f in SPEC_FIELDS if has_value(record.get(f)))


def site_domain(host):
    host = (host or "").lower().strip(".")
    parts = [p for p in host.split(".") if p]
    if len(parts) >= 3 and ".".join(parts[-2:]) in _TWO_LEVEL_SUFFIXES:
        return ".".join(parts[-3:])
    return ".".join(parts[-2:]) if len(parts) >= 2 else host


def seen_on_hosts(records):
    """Hosts (and their site domains) of the competitor catalog pages the records list in seen_on."""
    hosts = set()
    for r in records.values():
        for u in r.get("seen_on") or []:
            try:
                h = (urlsplit(u).hostname or "").lower()
            except ValueError:
                continue
            if h:
                hosts.add(h)
                hosts.add(site_domain(h))
    return hosts


def host_denied(host, extra_domains=None):
    """True when the host is on the aggregator/competitor denylist (or a subdomain of one)."""
    h = (host or "").lower().strip(".")
    if not h:
        return True
    domains = set(DENY_DOMAINS)
    if extra_domains:
        domains |= {d.lower() for d in extra_domains}
    for d in domains:
        if h == d or h.endswith("." + d):
            return True
    return False


_DERIVED_WORD = r"(?:computed|derived|calculated)"


def notes_say_derived(record, field):
    """The sentence of the record's note/notes that says `field` was computed or derived, or None.

    Same rule as `derivedNote()` in assets/app.js (the provenance badge): only explicit wording
    counts, so a note that merely bounds a value stays out and no false positive fires.
    """
    text = " ".join(x for x in (record.get("note"), record.get("notes")) if isinstance(x, str))
    if not text or not has_value(record.get(field)):
        return None
    a = re.compile(r"\b" + re.escape(field) + r"\b[^.;]{0,24}" + _DERIVED_WORD, re.I)
    b = re.compile(_DERIVED_WORD + r"[^.;]{0,24}\b" + re.escape(field) + r"\b", re.I)
    for sent in re.split(r"[.;]\s+", text):
        if a.search(sent) or b.search(sent):
            return sent.strip()
    if field == "battery_wh":
        m = re.search(r"[^.;]{0,60}[\d.,]+\s*Wh\s*" + _DERIVED_WORD, text, re.I)
        if m:
            return m.group(0).strip().lstrip(",; ")
    return None


def load_docs(root=ROOT, read_errors=None):
    """data/field_sources/<id>.json as {id: doc}. Missing directory is fine (zero files)."""
    out = {}
    d = os.path.join(root, *DIR)
    if not os.path.isdir(d):
        return out
    for path in sorted(glob.glob(os.path.join(d, "*.json"))):
        name = os.path.basename(path)
        try:
            with open(path, encoding="utf-8") as f:
                doc = json.load(f)
        except Exception as e:  # noqa: BLE001 - reported to the caller
            if read_errors is not None:
                read_errors.append(f"data/field_sources/{name}: is not valid JSON ({e})")
            continue
        rid = name[:-5]
        out[rid] = doc
    return out


def merged_fields(record, doc):
    """The field_sources object for a record: its file's entries that name a filled spec field,
    in SPEC_FIELDS order. An entry the validation rejects is still passed through as stored —
    validate.py reports it separately rather than merge.py silently dropping data."""
    if not isinstance(doc, dict) or not isinstance(doc.get("fields"), dict):
        return {}
    fields = doc["fields"]
    return {f: fields[f] for f in SPEC_FIELDS if f in fields and has_value(record.get(f))}


def with_field_sources(record, doc):
    """A record as merge.py writes it to data/robots.json: the stored record plus `field_sources`
    (only when it has entries) and the coverage counts `sourced_fields`, `filled_fields` and
    `field_source_ratio` (0..1, three decimals; strictly coverage, never a score)."""
    src = merged_fields(record, doc)
    out = {k: v for k, v in record.items() if k not in GENERATED_KEYS}
    if src:
        out["field_sources"] = src
    filled = filled_fields(record)
    out["sourced_fields"] = len(src)
    out["filled_fields"] = filled
    out["field_source_ratio"] = round(len(src) / filled, 3) if filled else 0
    return out


def coverage(robots):
    """Per-category source coverage counts for freshness.html (a count, never a ranking).

    Returns {"total": {"filled_fields", "sourced_fields", "records", "records_with_source"},
             "by_category": {category: {same four keys}}}.
    """
    def blank():
        return {"filled_fields": 0, "sourced_fields": 0, "records": 0, "records_with_source": 0}

    total = blank()
    by_cat = {}
    for r in robots:
        cat = r.get("category") or "Misc"
        c = by_cat.setdefault(cat, blank())
        filled = filled_fields(r)
        sourced = len(merged_fields(r, {"fields": r.get("field_sources") or {}}))
        for box in (total, c):
            box["filled_fields"] += filled
            box["sourced_fields"] += sourced
            box["records"] += 1
            if sourced:
                box["records_with_source"] += 1
    return {"total": total, "by_category": {k: by_cat[k] for k in sorted(by_cat)}}


# ---------------------------------------------------------------------------------------------
# Validation (called by scripts/validate.py and scripts/test_field_sources.py)
# ---------------------------------------------------------------------------------------------
def validate_doc(rid, rec, doc, extra_domains=None):
    """(errors, warnings) for one data/field_sources/<id>.json document against its record."""
    err, warn = [], []
    at_file = f"data/field_sources/{rid}.json"
    if not isinstance(doc, dict):
        return [f"{at_file}: must be a JSON object with id and fields"], warn
    extra = sorted(set(doc) - {"id", "fields"})
    if extra:
        err.append(f"{at_file}: unknown top-level keys {extra}")
    if doc.get("id") != rid:
        err.append(f"{at_file}: id {doc.get('id')!r} does not match the file name ({rid})")
    fields = doc.get("fields")
    if not isinstance(fields, dict):
        err.append(f"{at_file}: fields must be an object of <spec field> -> source entry")
        return err, warn
    if not fields:
        warn.append(f"{at_file}: fields is empty (a file without entries links nothing)")
    for field, e in fields.items():
        at = f"{at_file}: {field}"
        if field not in SPEC_FIELD_SET:
            err.append(f"{at}: is not a spec field (see scripts/field_sources.py SPEC_FIELDS)")
        elif not has_value(rec.get(field)):
            err.append(f"{at}: the field is null on record {rid} — only a filled spec value can carry a source")
        if not isinstance(e, dict):
            err.append(f"{at}: entry must be an object")
            continue
        unknown = sorted(set(e) - ENTRY_KEYS)
        if unknown:
            err.append(f"{at}: unknown keys {unknown}")
        u = e.get("url")
        if not (isinstance(u, str) and u.startswith("https://")):
            err.append(f"{at}: url must be an https URL, got {u!r}")
        else:
            try:
                host = (urlsplit(u).hostname or "").lower()
            except ValueError:
                host = ""
            if not host:
                err.append(f"{at}: url has no host ({u!r})")
            elif host_denied(host, extra_domains):
                err.append(f"{at}: {host} is on the aggregator/competitor denylist — an official maker source is required")
        loc = e.get("locator")
        if loc is not None and (not isinstance(loc, str) or len(loc) > 200):
            err.append(f"{at}: locator must be text of at most 200 characters")
        q = e.get("quote")
        if q is not None:
            if not isinstance(q, str):
                err.append(f"{at}: quote must be text or null")
            elif len(q) > 120:
                err.append(f"{at}: quote is {len(q)} characters — keep the short original wording (max ~80)")
            elif len(q) > 80:
                warn.append(f"{at}: quote is {len(q)} characters (the schema asks for max ~80)")
        chk = e.get("checked")
        if chk is None:
            warn.append(f"{at}: no checked date (YYYY-MM-DD)")
        elif not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(chk)):
            err.append(f"{at}: checked must be YYYY-MM-DD, got {chk!r}")
        dv = e.get("derived")
        if dv is not None and (not isinstance(dv, str) or not dv.strip()):
            err.append(f"{at}: derived must be a non-empty string when present")
        if field in SPEC_FIELD_SET and has_value(rec.get(field)):
            why = notes_say_derived(rec, field)
            if why and not (isinstance(dv, str) and dv.strip()):
                err.append(f"{at}: the record's note says this value is derived ({why[:80]!r}) — add `derived`")
        ar = e.get("archive")
        if ar is not None and not (isinstance(ar, str) and ar.startswith("https://web.archive.org/web/")):
            err.append(f"{at}: archive must be an https Wayback URL (https://web.archive.org/web/…)")
        mg = e.get("migrated")
        if mg is not None and not isinstance(mg, bool):
            err.append(f"{at}: migrated must be true/false")
    return err, warn


def validate_dir(records, root=ROOT):
    """(errors, warnings) for every data/field_sources/*.json against the parts records."""
    err, warn = [], []
    d = os.path.join(root, *DIR)
    if not os.path.isdir(d):
        return err, warn  # zero files is valid: the data batches land on their own
    extra_domains = seen_on_hosts(records)
    ds_items = os.listdir(d)
    schema_path = os.path.join(d, SCHEMA_DOC)
    for name in sorted(ds_items):
        if name == SCHEMA_DOC:
            continue
        if not name.endswith(".json"):
            err.append(f"data/field_sources/{name}: only <id>.json files and {SCHEMA_DOC} belong here")
            continue
        rid = name[:-5]
        path = os.path.join(d, name)
        try:
            with open(path, encoding="utf-8") as f:
                doc = json.load(f)
        except Exception as e:  # noqa: BLE001
            err.append(f"data/field_sources/{name}: is not valid JSON ({e})")
            continue
        if rid not in records:
            err.append(f"data/field_sources/{name}: unknown robot id {rid} (not in data/parts/)")
            continue
        e, w = validate_doc(rid, records[rid], doc, extra_domains)
        err += e
        warn += w
    if not os.path.exists(schema_path):
        err.append(f"data/field_sources/{SCHEMA_DOC} is missing")
    return err, warn


def check_merged(records, built, root=ROOT):
    """errors when data/robots.json does not carry the field_sources merge of the parts records."""
    err = []
    read_errors = []
    docs = load_docs(root, read_errors)
    err += read_errors
    by_id = {}
    for b in built:
        rid = b.get("id")
        if rid:
            by_id[rid] = b
    for rid, rec in records.items():
        want = with_field_sources(rec, docs.get(rid))
        got = by_id.get(rid)
        if got is None:
            continue
        for k in GENERATED_KEYS:
            if got.get(k) != want.get(k):
                err.append(f"data/robots.json: {rid}.{k} does not match data/field_sources and data/parts: run scripts/merge.py")
                break
    for rid, b in by_id.items():
        if rid in records or not any(k in b for k in GENERATED_KEYS):
            continue
        err.append(f"data/robots.json: {rid} carries generated field-source keys but is not in data/parts: run scripts/merge.py")
    return err
