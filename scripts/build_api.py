#!/usr/bin/env python3
"""Build the static JSON API (issue #197).

GitHub Pages has no server, so the catalog publishes small read-only JSON files beside
data/robots.json that a developer can fetch and filter without downloading the whole catalog:

  data/api/index.json                the endpoint list: every maker, category and spec-field file
  data/api/makers/<slug>.json        every record of one manufacturer, exactly as stored
  data/api/categories/<slug>.json    every record of one category, exactly as stored — or, when the
                                     file would pass ~1 MB, a small index with `pages`
  data/api/categories/<slug>-p<N>.json  one page of a split category (issue #239)
  data/api/fields/<spec_key>.json    one row per stored spec value: id, value, unit, source
  data/api/aliases.json              old_id -> current_id for ids that were renamed or merged (issue #276)
  data/api/openapi.json              OpenAPI 3.0.3 description of every file and field

Every file carries `schema_version` (the API format), `version` (a content hash of the endpoint's
own payload, so it changes only when that endpoint's data changes — a cache key), `generated_date`
(the catalog's merge date) and `data_version` (the catalog snapshot version). Values and source URLs
are passed through exactly as stored: nothing is derived, normalised, scored or ranked, and only the
catalog's mobile-robot records in data/robots.json are published. A field file lists only the
robots whose spec sheet stores that key; a field value row keeps the unit and source URL exactly as
the spec sheet has them.

The output is deterministic — it is built from data/robots.json and data/specs/*.json and takes no
clock of its own (the dates come from robots.json's meta) — so re-running on unchanged input
produces byte-identical files, which is what scripts/validate.py compares against.

Run after scripts/merge.py (merge.py calls it itself), or on its own after a spec rebuild.
"""
import glob
import hashlib
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://htcrefactor.github.io/robot-catalog/"
API_BASE = BASE + "data/api/"
OUT_DIR = os.path.join(ROOT, "data", "api")
SCHEMA_VERSION = "1.0"
# "Each file under ~1 MB" (issue #197). A category whose file would pass this limit is written as
# a small index plus page files (issue #239), each page at most PAGE_BYTES (~600 KB).
MAX_BYTES = 1000000
PAGE_BYTES = 600000
PAGE_FILE_RE = re.compile(r"^(?:.*/)?(.+)-p([0-9]+)\.json$")

# Category order used by the site (assets/app.js CATS).
CATS = ["AMR", "AGV", "Humanoid", "Quadruped", "Wheel-legged",
        "Indoor delivery", "Outdoor delivery", "Mobile platform", "Misc"]

# Every string data.html needs for the API panel, in both languages (assets/i18n.js).
REQUIRED_I18N = ["data_api_h", "data_api_sub", "data_api_index", "data_api_openapi",
                 "data_api_makers", "data_api_cat", "data_api_cat_page", "data_api_field", "data_api_aliases", "data_api_curl",
                 "data_api_py", "data_api_note"]


def _dump(obj):
    """Compact, UTF-8 JSON — the API files are data, not prose, and the category files must stay
    under 1 MB."""
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":"))


def _hash(content):
    """Content hash of an endpoint's payload (without the dates), so a client can use `version`
    as a cache key: it changes only when the data for that endpoint changes."""
    return hashlib.sha256(
        json.dumps(content, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()[:12]


def _file(meta, content, hash_of=None):
    """One API file: metadata first, then the endpoint payload. `version` is the content hash."""
    doc = {
        "schema_version": SCHEMA_VERSION,
        "version": _hash(content if hash_of is None else hash_of),
        "generated_date": meta["updated"],
        "data_version": meta["version"],
    }
    doc.update(content)
    return _dump(doc) + "\n"


def _slug(text):
    """The maker-page slug rule (scripts/build_makers.py `maker_slug`): lowercased, every run of
    other characters turned into one hyphen."""
    return re.sub(r"^-+|-+$", "", re.sub(r"[^a-z0-9]+", "-", str(text or "").lower()))


def wikidata_maker_qids(root=ROOT):
    """manufacturer name -> Wikidata QID from data/wikidata_makers.json (issue #250)."""
    import build_wikidata  # noqa: E402
    return build_wikidata.maker_qid_map(build_wikidata.load_makers(root))


def category_slug(text):
    """The category slug: the category lowercased with hyphens (`indoor-delivery`). The same rule
    names data/api/categories/<slug>.json and the per-category Atom feed feeds/category/<slug>.xml
    (issue #203)."""
    return _slug(text)


def maker_entries(robots):
    """One entry per manufacturer name, alphabetical, each with a unique slug.

    Every maker gets a file (not only the makers with a profile page). Two names that slugify the
    same (a spelling difference such as "UBTECH Robotics" / "UBTech Robotics") keep their own
    file: the name that sorts later gets a "-2" suffix.
    """
    groups = {}
    for r in robots:
        name = r.get("manufacturer")
        if not name:
            continue
        groups.setdefault(name, []).append(r)
    used = set()
    entries = []
    for name in sorted(groups):
        rows = sorted(groups[name], key=lambda r: r.get("id") or "")
        slug = _slug(name)
        if slug in used:
            n = 2
            while "%s-%d" % (slug, n) in used:
                n += 1
            slug = "%s-%d" % (slug, n)
        used.add(slug)
        ko = next((r["manufacturer_ko"] for r in rows if r.get("manufacturer_ko")), None)
        entries.append({"manufacturer": name, "manufacturer_ko": ko, "slug": slug,
                        "robots": rows, "count": len(rows)})
    return entries


def split_category(meta, entry):
    """Split one oversize category's records (already sorted by id) into pages, each page file at
    most PAGE_BYTES (~600 KB) wherever a single record fits. Deterministic: greedy fill in id order."""
    pages = []
    cur = []
    for r in entry["robots"]:
        trial = cur + [r]
        n = len(pages) + 1
        probe = {"slug": entry["slug"], "category": entry["category"], "paged": True,
                 "page": n, "page_count": 0, "count": len(trial),
                 "endpoint": API_BASE + "categories/%s-p%d.json" % (entry["slug"], n),
                 "index": API_BASE + "categories/%s.json" % entry["slug"], "robots": trial}
        if cur and len(_file(meta, probe).encode("utf-8")) > PAGE_BYTES:
            pages.append(cur)
            cur = [r]
        else:
            cur = trial
    if cur:
        pages.append(cur)
    return pages


def category_entries(robots):
    """One entry per category, in the site's category order, plus any category not in CATS."""
    groups = {}
    for r in robots:
        cat = r.get("category")
        if not cat:
            continue
        groups.setdefault(cat, []).append(r)
    order = [c for c in CATS if c in groups] + sorted(c for c in groups if c not in CATS)
    entries = []
    for cat in order:
        rows = sorted(groups[cat], key=lambda r: r.get("id") or "")
        entries.append({"category": cat, "slug": _slug(cat), "robots": rows, "count": len(rows)})
    return entries


def field_entries(specs, spec_keys, aliases):
    """One entry per spec key that at least one robot's spec sheet stores.

    Rows are read from data/specs/*.json with the alias table folded in (the same rule
    scripts/build_specs.py uses for data/spec_keys.json). Each row keeps the stored value, unit and
    source unchanged. A robot whose spec sheet holds two values for the same key (a maker value
    and a conflicting one, say) keeps both rows: nothing is dropped or chosen.
    """
    meta_by_key = {k["key"]: k for k in (spec_keys.get("keys") or [])}
    rows = {}
    robot_ids = set(specs)
    for rid in sorted(robot_ids):
        for s in specs[rid].get("specs") or []:
            key = aliases.get(s.get("key"), s.get("key"))
            if not key:
                continue
            rows.setdefault(key, []).append({
                "id": rid,
                "value": s.get("value"),
                "unit": s.get("unit", ""),
                "source": s.get("source", ""),
            })
    entries = []
    for key in sorted(rows):
        values = rows[key]
        km = meta_by_key.get(key) or {}
        entries.append({
            "key": key,
            "group": km.get("group", ""),
            "label": km.get("label", key),
            "unit": km.get("unit", ""),
            "count": len(values),
            "robot_count": len({v["id"] for v in values}),
            "values": values,
        })
    return entries


def load_specs(root=ROOT):
    """data/specs/<id>.json by robot id."""
    out = {}
    for path in sorted(glob.glob(os.path.join(root, "data", "specs", "*.json"))):
        d = json.load(open(path, encoding="utf-8"))
        out[d["id"]] = d
    return out


def load_inputs(root=ROOT):
    robots_data = json.load(open(os.path.join(root, "data", "robots.json"), encoding="utf-8"))
    specs = load_specs(root)
    # Only the robots that are still in the catalog: a stale spec file for a removed robot is
    # never published.
    ids = {r["id"] for r in robots_data["robots"]}
    specs = {rid: d for rid, d in specs.items() if rid in ids}
    sk_path = os.path.join(root, "data", "spec_keys.json")
    spec_keys = json.load(open(sk_path, encoding="utf-8")) if os.path.exists(sk_path) else {"keys": []}
    al_path = os.path.join(root, "data", "spec_key_aliases.json")
    aliases = json.load(open(al_path, encoding="utf-8")) if os.path.exists(al_path) else {}
    return robots_data, specs, spec_keys, aliases


def load_id_aliases(root=ROOT):
    """data/aliases.json (issue #276): old record id -> current record id, from the catalog root."""
    p = os.path.join(root, "data", "aliases.json")
    if not os.path.exists(p):
        return {}
    try:
        d = json.load(open(p, encoding="utf-8"))
    except Exception:
        return {}
    return d if isinstance(d, dict) else {}


def _openapi(meta, robots, makers, cats, fields, robots_data, id_aliases=None):
    """The OpenAPI 3.0.3 description of the static files. The schema is a description only: the
    endpoints are plain files on GitHub Pages with no query parameters, so each path documents the
    file it names and the client filters after fetching it."""
    meta_fields = {"schema_version": {"type": "string", "description": "API format version."},
                   "version": {"type": "string", "description": "Content hash of this file's payload (excluding the dates): stable while the data is unchanged, so it works as a cache key."},
                   "generated_date": {"type": "string", "format": "date", "description": "Date the catalog data was last merged (robots.json meta.updated)."},
                   "data_version": {"type": "string", "description": "Catalog snapshot version (robots.json meta.version)."}}
    robot_schema = {
        "type": "object",
        "description": "One robot record exactly as stored in data/robots.json (fields are described in data/SCHEMA.md). Nothing is transformed or derived.",
        "required": ["id", "name", "manufacturer", "category"],
        "properties": {
            "id": {"type": "string"},
            "name": {"type": "string"},
            "manufacturer": {"type": "string"},
            "category": {"type": "string", "enum": [c["category"] for c in cats]},
            "product_family": {"type": "string", "description": "Maker's own product family name (issue #235); absent when the maker's page gives none."},
            "predecessor_ids": {"type": "array", "items": {"type": "string"}, "description": "Catalog ids the maker states as the previous model(s); reciprocal with that record's successor_ids."},
            "successor_ids": {"type": "array", "items": {"type": "string"}, "description": "Catalog ids the maker states as the next model(s); reciprocal with that record's predecessor_ids."},
            "lineage_source": {"type": "string", "format": "uri", "description": "Maker page behind the lineage values; also listed in the record's sources."},
            "wikidata_qid": {"type": "string", "pattern": "^Q[0-9]+$", "description": "Wikidata item of this robot (issue #250), present only when a Wikidata item verifiably matches the same product (label, maker, release year); absent when unverified. An identifier only — no spec value comes from Wikidata."},
            "announced_date": {"type": "string", "format": "date", "description": "The day the maker announced or unveiled the robot (YYYY-MM-DD, issue #259); absent when the maker states no date. Its source URL is announced_date_source."},
            "preorder_open_date": {"type": "string", "format": "date", "description": "The day the maker opened orders or reservations (YYYY-MM-DD, issue #259); absent when the maker states no date. Its source URL is preorder_open_date_source."},
            "first_delivery_date": {"type": "string", "format": "date", "description": "The day the maker states first customer deliveries (YYYY-MM-DD, issue #259); absent when the maker states no date. Its source URL is first_delivery_date_source."},
            "ship_window": {"type": "string", "description": "The maker's own words for the shipping period when only a window is stated (e.g. Q1 2027, issue #259); absent otherwise. Its source URL is ship_window_source."},
            "announced_date_source": {"type": "string", "format": "uri", "description": "Maker page or press release that states announced_date; also listed in the record's sources."},
            "preorder_open_date_source": {"type": "string", "format": "uri", "description": "Maker page or press release that states preorder_open_date; also listed in the record's sources."},
            "first_delivery_date_source": {"type": "string", "format": "uri", "description": "Maker page or press release that states first_delivery_date; also listed in the record's sources."},
            "ship_window_source": {"type": "string", "format": "uri", "description": "Maker page or press release that states ship_window; also listed in the record's sources."},
        },
        "additionalProperties": True,
    }
    value_schema = {
        "type": "object",
        "required": ["id", "value", "unit", "source"],
        "properties": {
            "id": {"type": "string", "description": "Robot id, as in data/robots.json."},
            "value": {"description": "The value exactly as stored in the robot's spec sheet (string, number or boolean).",
                      "oneOf": [{"type": "string"}, {"type": "number"}, {"type": "boolean"}]},
            "unit": {"type": "string", "description": "The unit exactly as stored on the row; an empty string when the maker states none."},
            "source": {"type": "string", "description": "The maker source URL stored on the row."},
        },
    }
    page_ref_schema = {
        "type": "object",
        "required": ["page", "url", "count", "ids"],
        "properties": {
            "page": {"type": "integer", "description": "Page number, starting at 1."},
            "url": {"type": "string", "format": "uri", "description": "URL of the page file (<slug>-p<page>.json)."},
            "count": {"type": "integer", "description": "Number of records in the page."},
            "ids": {"type": "array", "items": {"type": "string"}, "description": "Robot ids in the page, sorted by id."},
        },
    }
    schemas = {
        "Meta": {"type": "object", "required": list(meta_fields), "properties": meta_fields},
        "RobotRecord": robot_schema,
        "MakerFile": {"allOf": [{"$ref": "#/components/schemas/Meta"}, {
            "type": "object", "required": ["slug", "manufacturer", "count", "endpoint", "robots"],
            "properties": {
                "slug": {"type": "string", "description": "File name without .json; one of the maker slugs in index.json."},
                "manufacturer": {"type": "string"},
                "manufacturer_ko": {"type": "string", "description": "Korean maker name, only when a record stores one."},
                "wikidata_qid": {"type": "string", "pattern": "^Q[0-9]+$", "description": "Wikidata item of the maker (issue #250), only when data/wikidata_makers.json maps this manufacturer; absent otherwise."},
                "count": {"type": "integer", "description": "Number of records in `robots`."},
                "endpoint": {"type": "string", "format": "uri"},
                "robots": {"type": "array", "items": {"$ref": "#/components/schemas/RobotRecord"}, "description": "Records sorted by id."},
            }}]},
        "CategoryFile": {"allOf": [{"$ref": "#/components/schemas/Meta"}, {
            "type": "object", "required": ["slug", "category", "count", "endpoint", "robots"],
            "description": "An unpaged category: every record is in `robots`. Small categories keep this format.",
            "properties": {
                "slug": {"type": "string", "description": "File name without .json; one of the category slugs in index.json."},
                "category": {"type": "string", "enum": [c["category"] for c in cats]},
                "count": {"type": "integer", "description": "Number of records in `robots`."},
                "endpoint": {"type": "string", "format": "uri"},
                "robots": {"type": "array", "items": {"$ref": "#/components/schemas/RobotRecord"}, "description": "Records sorted by id."},
            }}]},
        "CategoryIndexFile": {"allOf": [{"$ref": "#/components/schemas/Meta"}, {
            "type": "object", "description": "An oversize category (its single file would pass ~1 MB) stays as this small index: no `robots`; the records are in the page files named in `pages`, each ~600 KB or less.",
            "required": ["slug", "category", "count", "endpoint", "paged", "page_count", "pages"],
            "properties": {
                "slug": {"type": "string", "description": "File name without .json; one of the category slugs in index.json."},
                "category": {"type": "string", "enum": [c["category"] for c in cats]},
                "count": {"type": "integer", "description": "Number of records in the category, equal to the sum of the page counts."},
                "endpoint": {"type": "string", "format": "uri"},
                "paged": {"type": "boolean", "enum": [True]},
                "page_count": {"type": "integer", "description": "Number of page files."},
                "pages": {"type": "array", "items": {"$ref": "#/components/schemas/CategoryPageRef"}, "description": "One entry per page, in page order; the ids across the pages are the category's robots."},
            }}]},
        "CategoryPageRef": page_ref_schema,
        "CategoryPageFile": {"allOf": [{"$ref": "#/components/schemas/Meta"}, {
            "type": "object", "description": "One page of a split category: its records in `robots`, sorted by id.",
            "required": ["slug", "category", "paged", "page", "page_count", "count", "endpoint", "index", "robots"],
            "properties": {
                "slug": {"type": "string", "description": "Category slug, the same as the index."},
                "category": {"type": "string", "enum": [c["category"] for c in cats]},
                "paged": {"type": "boolean", "enum": [True]},
                "page": {"type": "integer", "description": "Page number, starting at 1."},
                "page_count": {"type": "integer", "description": "Number of page files of the category."},
                "count": {"type": "integer", "description": "Number of records in `robots`."},
                "endpoint": {"type": "string", "format": "uri", "description": "URL of this page file."},
                "index": {"type": "string", "format": "uri", "description": "URL of the category index file (<slug>.json)."},
                "robots": {"type": "array", "items": {"$ref": "#/components/schemas/RobotRecord"}, "description": "Records of this page, sorted by id."},
            }}]},
        "FieldFile": {"allOf": [{"$ref": "#/components/schemas/Meta"}, {
            "type": "object", "required": ["key", "group", "label", "unit", "count", "robot_count", "endpoint", "values"],
            "properties": {
                "key": {"type": "string", "description": "Spec key (data/spec_keys.json), the file name without .json."},
                "group": {"type": "string", "description": "Spec group of the key."},
                "label": {"type": "string", "description": "Display label of the key."},
                "unit": {"type": "string", "description": "The key's display unit in the catalog; each value row keeps its own stored unit."},
                "count": {"type": "integer", "description": "Number of value rows."},
                "robot_count": {"type": "integer", "description": "Number of distinct robots with at least one row for the key."},
                "endpoint": {"type": "string", "format": "uri"},
                "values": {"type": "array", "items": {"$ref": "#/components/schemas/FieldValue"}, "description": "Only robots whose spec sheet stores the key, sorted by id; both rows are kept when a robot stores two values for the key."},
            }}]},
        "FieldValue": value_schema,
        "AliasesFile": {"allOf": [{"$ref": "#/components/schemas/Meta"}, {
            "type": "object",
            "description": "Old record id -> current record id (issue #276), for ids that were renamed or merged into another record. The robot, shortlist, worksheet and scatter pages resolve an old id through this map and show a moved-from notice; an id in neither data/robots.json nor this map is still not found.",
            "required": ["count", "aliases"],
            "properties": {
                "count": {"type": "integer", "description": "Number of aliases."},
                "aliases": {"type": "object", "additionalProperties": {"type": "string"},
                            "description": "old_id -> current_id; every current_id is a record id in data/robots.json."},
            }}]},
        "IndexFile": {"allOf": [{"$ref": "#/components/schemas/Meta"}, {
            "type": "object",
            "required": ["name", "description", "license", "count", "counts", "endpoints"],
            "properties": {
                "name": {"type": "string"},
                "description": {"type": "string"},
                "license": {"type": "string"},
                "license_url": {"type": "string", "format": "uri"},
                "homepage": {"type": "string", "format": "uri"},
                "base_url": {"type": "string", "format": "uri"},
                "count": {"type": "integer", "description": "Number of robot records, equal to data/robots.json meta.count."},
                "counts": {"type": "object", "properties": {
                    "makers": {"type": "integer"}, "categories": {"type": "integer"}, "fields": {"type": "integer"},
                    "aliases": {"type": "integer"}}},
                "endpoints": {"type": "object", "description": "Every maker, category, spec-field and alias endpoint with its count and URL."},
            }}]},
    }
    ok_resp = lambda ref: {"description": "The file, as generated.",
                           "content": {"application/json": {"schema": {"$ref": "#/components/schemas/" + ref}}}}
    paths = {
        "/data/api/index.json": {"get": {
            "operationId": "getIndex", "summary": "Endpoint list",
            "description": "Lists every endpoint with its count and URL (maker slugs, category slugs, spec keys).",
            "responses": {"200": ok_resp("IndexFile")}}},
        "/data/api/makers/{slug}.json": {"get": {
            "operationId": "getMaker", "summary": "One manufacturer's records",
            "parameters": [{"name": "slug", "in": "path", "required": True, "schema": {"type": "string"},
                            "description": "Maker slug, from index.json endpoints.makers.items[].slug."}],
            "responses": {"200": ok_resp("MakerFile")}}},
        "/data/api/categories/{slug}.json": {"get": {
            "operationId": "getCategory", "summary": "One category's records, or its page index when split",
            "description": "A small category is one CategoryFile with `robots`. When the category would pass ~1 MB, this file is a CategoryIndexFile (`paged: true`, `pages`) and the records are in the page files.",
            "parameters": [{"name": "slug", "in": "path", "required": True, "schema": {"type": "string"},
                            "description": "Category slug, from index.json endpoints.categories.items[].slug."}],
            "responses": {"200": {"description": "The file, as generated, unpaged or paged.",
                                "content": {"application/json": {"schema": {"oneOf": [
                                    {"$ref": "#/components/schemas/CategoryFile"},
                                    {"$ref": "#/components/schemas/CategoryIndexFile"}]}}}}}}},
        "/data/api/categories/{slug}-p{page}.json": {"get": {
            "operationId": "getCategoryPage", "summary": "One page of a split category",
            "parameters": [{"name": "slug", "in": "path", "required": True, "schema": {"type": "string"},
                            "description": "Category slug."},
                            {"name": "page", "in": "path", "required": True, "schema": {"type": "integer"},
                             "description": "Page number (1-based), from the index file's pages[].url."}],
            "responses": {"200": ok_resp("CategoryPageFile")}}},
        "/data/api/fields/{key}.json": {"get": {
            "operationId": "getField", "summary": "One spec field's values",
            "parameters": [{"name": "key", "in": "path", "required": True, "schema": {"type": "string"},
                            "description": "Spec key, from index.json endpoints.fields.items[].key."}],
            "responses": {"200": ok_resp("FieldFile")}}},
        "/data/api/aliases.json": {"get": {
            "operationId": "getAliases", "summary": "Old id -> current id for renamed or merged records",
            "description": "Maps an old record id to the current record that absorbed or replaced it (issue #276).",
            "responses": {"200": ok_resp("AliasesFile")}}},
        "/data/api/openapi.json": {"get": {
            "operationId": "getOpenApi", "summary": "This schema description",
            "responses": {"200": {"description": "This OpenAPI 3.0.3 document."}}}},
    }
    body = {
        "openapi": "3.0.3",
        "info": {
            "title": "Robot Catalog static JSON API",
            "version": SCHEMA_VERSION,
            "description": ("Read-only static JSON files generated from the Robot Catalog's data (data/robots.json "
                            "and data/specs/*.json). GitHub Pages has no server, so there are no query parameters: "
                            "fetch the file you need (index.json lists every maker, category and spec-field file) "
                            "and filter it yourself. A small category is one file with `robots`; a category whose "
                            "single file would pass ~1 MB stays a small index (`paged: true`, `pages: [{page, url, "
                            "count, ids}]`) and its records are in `<slug>-p1.json`, `<slug>-p2.json`, … each ~600 KB "
                            "or less. Values and source URLs are passed through exactly as stored: "
                            "no derived scores, no rankings, mobile robots only. A field file lists only the robots "
                            "whose spec sheet stores that key."),
            "license": {"name": robots_data["meta"].get("license", "CC BY 4.0"),
                        "url": robots_data["meta"].get("license_url", "https://creativecommons.org/licenses/by/4.0/")},
        },
        "servers": [{"url": BASE.rstrip("/")}],
        "paths": paths,
        "components": {"schemas": schemas},
    }
    extensions = {
        "x-schema-version": SCHEMA_VERSION,
        "x-generated-date": meta["updated"],
        "x-data-version": meta["version"],
        "x-count": len(robots),
        "x-counts": {"makers": len(makers), "categories": len(cats), "fields": len(fields),
                     "aliases": len(id_aliases or {})},
        "x-base-url": API_BASE,
    }
    # The OpenAPI document's own content hash covers the definitions only, not the dates.
    content_hash = _hash({"paths": paths, "schemas": schemas, "info": body["info"]})
    doc = {"openapi": "3.0.3", "info": body["info"], "servers": body["servers"]}
    doc["x-schema-version"] = SCHEMA_VERSION
    doc["x-version"] = content_hash
    doc["x-generated-date"] = meta["updated"]
    doc["x-data-version"] = meta["version"]
    doc["x-count"] = len(robots)
    doc["x-counts"] = extensions["x-counts"]
    doc["x-base-url"] = API_BASE
    doc["paths"] = paths
    doc["components"] = body["components"]
    return doc


def build_all(robots_data, specs, spec_keys, aliases, id_aliases=None):
    """Every API file as {path relative to data/api/: text}.

    `aliases` is the spec-key alias table (data/spec_key_aliases.json); `id_aliases` is the record
    id alias map (data/aliases.json, issue #276), read from ROOT when not given.
    """
    if id_aliases is None:
        id_aliases = load_id_aliases(ROOT)
    id_aliases = {k: id_aliases[k] for k in sorted(id_aliases) if isinstance(k, str) and isinstance(id_aliases[k], str)}
    robots = robots_data["robots"]
    meta = robots_data["meta"]
    makers = maker_entries(robots)
    cats = category_entries(robots)
    fields = field_entries(specs, spec_keys, aliases)
    out = {}

    maker_items = []
    maker_wd = wikidata_maker_qids(ROOT)
    for e in makers:
        url = API_BASE + "makers/" + e["slug"] + ".json"
        content = {"slug": e["slug"], "manufacturer": e["manufacturer"]}
        if e.get("manufacturer_ko"):
            content["manufacturer_ko"] = e["manufacturer_ko"]
        if maker_wd.get(e["manufacturer"]):
            content["wikidata_qid"] = maker_wd[e["manufacturer"]]
        content.update({"count": e["count"], "endpoint": url, "robots": e["robots"]})
        out["makers/" + e["slug"] + ".json"] = _file(meta, content)
        item = {"slug": e["slug"], "manufacturer": e["manufacturer"], "count": e["count"], "url": url}
        if maker_wd.get(e["manufacturer"]):
            item["wikidata_qid"] = maker_wd[e["manufacturer"]]
        maker_items.append(item)

    cat_items = []
    for e in cats:
        url = API_BASE + "categories/" + e["slug"] + ".json"
        content = {"slug": e["slug"], "category": e["category"], "count": e["count"],
                   "endpoint": url, "robots": e["robots"]}
        unpaged = _file(meta, content)
        if len(unpaged.encode("utf-8")) <= MAX_BYTES:
            out["categories/" + e["slug"] + ".json"] = unpaged
            cat_items.append({"slug": e["slug"], "category": e["category"], "count": e["count"],
                              "url": url})
            continue
        # Oversize category (issue #239): a small index in <slug>.json and records in pages.
        pages = split_category(meta, e)
        page_items = []
        for n, page in enumerate(pages, 1):
            page_url = API_BASE + "categories/%s-p%d.json" % (e["slug"], n)
            page_content = {"slug": e["slug"], "category": e["category"], "paged": True,
                            "page": n, "page_count": len(pages), "count": len(page),
                            "endpoint": page_url, "index": url, "robots": page}
            out["categories/%s-p%d.json" % (e["slug"], n)] = _file(meta, page_content)
            page_items.append({"page": n, "url": page_url, "count": len(page),
                               "ids": [r["id"] for r in page]})
        index_content = {"slug": e["slug"], "category": e["category"], "count": e["count"],
                         "endpoint": url, "paged": True, "page_count": len(pages),
                         "pages": page_items}
        out["categories/" + e["slug"] + ".json"] = _file(meta, index_content)
        cat_items.append({"slug": e["slug"], "category": e["category"], "count": e["count"],
                          "url": url, "paged": True, "page_count": len(pages),
                          "pages": [p["url"] for p in page_items]})

    field_items = []
    for e in fields:
        url = API_BASE + "fields/" + e["key"] + ".json"
        content = {"key": e["key"], "group": e["group"], "label": e["label"], "unit": e["unit"],
                   "count": e["count"], "robot_count": e["robot_count"], "endpoint": url,
                   "values": e["values"]}
        out["fields/" + e["key"] + ".json"] = _file(meta, content)
        field_items.append({"key": e["key"], "group": e["group"], "label": e["label"],
                            "unit": e["unit"], "count": e["count"], "robot_count": e["robot_count"],
                            "url": url})

    index_content = {
        "name": "Robot Catalog static JSON API",
        "description": ("Read-only static JSON files generated from the Robot Catalog: one file per manufacturer, "
                        "one per category and one per spec field, plus this endpoint list and an OpenAPI "
                        "description. Values and source URLs pass through exactly as stored; no derived scores, "
                        "no rankings; mobile robots only. `version` is a content hash of the endpoint's payload "
                        "and works as a cache key; `generated_date` and `data_version` name the snapshot."),
        "license": meta.get("license", "CC BY 4.0"),
        "license_url": meta.get("license_url", "https://creativecommons.org/licenses/by/4.0/"),
        "homepage": meta.get("homepage", BASE + "data.html"),
        "base_url": API_BASE,
        "count": len(robots),
        "counts": {"makers": len(makers), "categories": len(cats), "fields": len(fields),
                   "aliases": len(id_aliases)},
        "endpoints": {
            "openapi": {"url": API_BASE + "openapi.json", "file": "openapi.json"},
            "makers": {"pattern": API_BASE + "makers/{slug}.json", "count": len(makers), "items": maker_items},
            "categories": {"pattern": API_BASE + "categories/{slug}.json", "count": len(cats), "items": cat_items},
            "fields": {"pattern": API_BASE + "fields/{key}.json", "count": len(fields), "items": field_items},
            "aliases": {"url": API_BASE + "aliases.json", "file": "aliases.json", "count": len(id_aliases),
                        "items": [{"old_id": k, "current_id": id_aliases[k]} for k in sorted(id_aliases)]},
        },
    }
    out["index.json"] = _file(meta, index_content)

    alias_content = {"count": len(id_aliases), "aliases": id_aliases}
    out["aliases.json"] = _file(meta, alias_content)

    oa = _openapi(meta, robots, makers, cats, fields, robots_data, id_aliases)
    out["openapi.json"] = _dump(oa) + "\n"
    return out


def _disk_files(api_dir):
    found = set()
    for dirpath, _dirs, names in os.walk(api_dir):
        for n in names:
            rel = os.path.relpath(os.path.join(dirpath, n), api_dir).replace(os.sep, "/")
            found.add(rel)
    return found


# data/api/maker-gaps/ is written by scripts/build_maker_gaps.py (issue #260) and checked by
# build_maker_gaps.check(): this module neither builds nor prunes it, and its own file-set checks
# (here and in scripts/test_api.py) skip that folder.
def owned_files(api_dir):
    """The files under data/api/ this module produces (everything outside maker-gaps/)."""
    return {rel for rel in _disk_files(api_dir) if not rel.startswith("maker-gaps/")}


def write_all(root=ROOT):
    """Write every API file and remove files the data no longer produces. Returns stats."""
    robots_data, specs, spec_keys, aliases = load_inputs(root)
    files = build_all(robots_data, specs, spec_keys, aliases, load_id_aliases(root))
    api_dir = os.path.join(root, "data", "api")
    os.makedirs(api_dir, exist_ok=True)
    removed = 0
    for rel in sorted(owned_files(api_dir) - set(files)):
        os.remove(os.path.join(api_dir, rel))
        removed += 1
    for rel, text in files.items():
        path = os.path.join(api_dir, *rel.split("/"))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
    # Remove now-empty directories left behind after pruning.
    for dirpath, dirs, names in os.walk(api_dir, topdown=False):
        if dirpath != api_dir and not os.listdir(dirpath):
            os.rmdir(dirpath)
    sizes = sorted(((len(t.encode("utf-8")), rel) for rel, t in files.items()), reverse=True)
    return {"files": len(files), "removed": removed, "largest_bytes": sizes[0][0], "largest": sizes[0][1],
            "robots": len(robots_data["robots"])}


def check(root=ROOT):
    """Validation for scripts/validate.py (issue #197, #239): every API file equals a fresh build, the
    file set matches the data (no missing, stale or orphan maker / category / page / field file),
    counts and ids agree with data/robots.json, a paged category's pages add up to its index count
    and ids, files stay under ~1 MB (pages ~600 KB or less), and data.html and llms.txt link the
    endpoints with EN/KO strings."""
    err = []
    api_dir = os.path.join(root, "data", "api")
    if not os.path.isdir(api_dir):
        return ["data/api/ is missing: run python3 scripts/build_api.py"]
    try:
        robots_data, specs, spec_keys, aliases = load_inputs(root)
    except Exception as e:
        return ["data/api: could not read the inputs (%s)" % e]
    robots = robots_data["robots"]
    meta = robots_data["meta"]
    ids = {r["id"] for r in robots}
    id_aliases = load_id_aliases(root)
    expected = build_all(robots_data, specs, spec_keys, aliases, id_aliases)
    disk = owned_files(api_dir)
    for rel in sorted(set(expected) - disk):
        err.append("data/api/%s is missing: run python3 scripts/build_api.py" % rel)
    for rel in sorted(disk - set(expected)):
        err.append("data/api/%s is not produced by the data: run python3 scripts/build_api.py" % rel)
    for rel in sorted(disk & set(expected)):
        path = os.path.join(api_dir, *rel.split("/"))
        raw = open(path, encoding="utf-8").read()
        if raw != expected[rel]:
            err.append("data/api/%s does not match data/robots.json and data/specs: run python3 scripts/build_api.py" % rel)
        size = len(raw.encode("utf-8"))
        if size > MAX_BYTES:
            err.append("data/api/%s is %d bytes, over the ~1 MB limit" % (rel, size))
        elif PAGE_FILE_RE.match(rel) and size > PAGE_BYTES:
            err.append("data/api/%s is %d bytes, over the ~600 KB page target" % (rel, size))

    # Counts and ids against robots.json: makers and categories partition the catalog, field rows
    # only name real records.
    def load_rel(rel):
        path = os.path.join(api_dir, *rel.split("/"))
        if not os.path.exists(path):
            return None
        try:
            return json.load(open(path, encoding="utf-8"))
        except Exception as e:
            err.append("data/api/%s is not valid JSON (%s)" % (rel, e))
            return None

    def partition(kind, rel_prefix, label_key):
        seen = {}
        dups = []
        orphan = []
        for rel in sorted(disk):
            if not rel.startswith(rel_prefix) or not rel.endswith(".json"):
                continue
            doc = load_rel(rel)
            if not isinstance(doc, dict):
                continue
            rows = doc.get("robots") if isinstance(doc.get("robots"), list) else []
            if doc.get("count") != len(rows):
                err.append("data/api/%s: count %r does not match its %d records" % (rel, doc.get("count"), len(rows)))
            for r in rows:
                rid = r.get("id") if isinstance(r, dict) else None
                if rid not in ids:
                    orphan.append("%s in %s" % (rid, rel))
                elif rid in seen:
                    dups.append("%s in %s and %s" % (rid, seen[rid], rel))
                else:
                    seen[rid] = rel
        missing = sorted(ids - set(seen))
        if missing:
            err.append("%s files have no entry for %d robot(s): %s — run python3 scripts/build_api.py"
                       % (kind, len(missing), ", ".join(missing[:5])))
        if orphan:
            err.append("%s files list %d robot id(s) that are not in data/robots.json: %s — run python3 scripts/build_api.py"
                       % (kind, len(orphan), ", ".join(orphan[:5])))
        if dups:
            err.append("%s files list %d robot id(s) more than once: %s — run python3 scripts/build_api.py"
                       % (kind, len(dups), ", ".join(dups[:5])))
        return seen

    makers_seen = partition("makers/", "makers/", "manufacturer")

    # Categories (issue #197, #239): a small category is one file with `robots`; a category whose
    # single file would pass ~1 MB is a small index (`paged: true`, `page_count`, `pages` with
    # url/count/ids) and the records are in <slug>-p<N>.json page files. The pages must add up to
    # the index's count and ids and to the category's robots, with no duplicate or orphan id.
    cat_seen = {}
    cat_dups = []
    cat_orphan = []
    referenced_pages = set()
    for rel in sorted(disk):
        if not rel.startswith("categories/") or not rel.endswith(".json"):
            continue
        if PAGE_FILE_RE.match(rel):
            continue  # checked through the index that names it
        doc = load_rel(rel)
        if not isinstance(doc, dict):
            continue
        slug = doc.get("slug")
        if doc.get("paged"):
            pages = doc.get("pages")
            if not isinstance(pages, list) or not pages:
                err.append("data/api/%s: paged category index has no pages" % rel)
                continue
            if "robots" in doc:
                err.append("data/api/%s: a paged category index must not carry records in `robots`" % rel)
            if doc.get("page_count") != len(pages):
                err.append("data/api/%s: page_count %r does not match its %d pages"
                           % (rel, doc.get("page_count"), len(pages)))
            page_ids_all = []
            page_counts = 0
            for n, p in enumerate(pages, 1):
                if not isinstance(p, dict):
                    err.append("data/api/%s: page entry %d is not an object" % (rel, n))
                    continue
                want_url = API_BASE + "categories/%s-p%d.json" % (slug, n)
                if p.get("page") != n or p.get("url") != want_url:
                    err.append("data/api/%s: page entry %d must name page %d at %s"
                               % (rel, n, n, want_url))
                    continue
                prel = "categories/%s-p%d.json" % (slug, n)
                referenced_pages.add(prel)
                pdoc = load_rel(prel)
                if not isinstance(pdoc, dict):
                    continue
                prow = pdoc.get("robots") if isinstance(pdoc.get("robots"), list) else []
                if pdoc.get("count") != len(prow):
                    err.append("data/api/%s: count %r does not match its %d records"
                               % (prel, pdoc.get("count"), len(prow)))
                if (not pdoc.get("paged") or pdoc.get("page") != n
                        or pdoc.get("page_count") != len(pages)):
                    err.append("data/api/%s: page/page_count/paged do not match the index %s" % (prel, rel))
                if pdoc.get("slug") != slug or pdoc.get("category") != doc.get("category"):
                    err.append("data/api/%s: slug/category do not match the index %s" % (prel, rel))
                pids = [r.get("id") if isinstance(r, dict) else None for r in prow]
                if p.get("count") != len(prow) or p.get("ids") != pids:
                    err.append("data/api/%s: pages[%d] count/ids do not match page file %s"
                               % (rel, n - 1, prel))
                page_counts += len(prow)
                page_ids_all.extend(p.get("ids") or [])
                for rid in pids:
                    if rid not in ids:
                        cat_orphan.append("%s in %s" % (rid, prel))
                    elif rid in cat_seen:
                        cat_dups.append("%s in %s and %s" % (rid, cat_seen[rid], prel))
                    else:
                        cat_seen[rid] = prel
            if doc.get("count") != page_counts:
                err.append("data/api/%s: count %r does not match the %d records across its pages"
                           % (rel, doc.get("count"), page_counts))
            if doc.get("count") != len(page_ids_all) or len(set(page_ids_all)) != len(page_ids_all):
                err.append("data/api/%s: the ids across its pages are duplicated or disagree with count" % rel)
        else:
            rows = doc.get("robots") if isinstance(doc.get("robots"), list) else []
            if doc.get("count") != len(rows):
                err.append("data/api/%s: count %r does not match its %d records" % (rel, doc.get("count"), len(rows)))
            for r in rows:
                rid = r.get("id") if isinstance(r, dict) else None
                if rid not in ids:
                    cat_orphan.append("%s in %s" % (rid, rel))
                elif rid in cat_seen:
                    cat_dups.append("%s in %s and %s" % (rid, cat_seen[rid], rel))
                else:
                    cat_seen[rid] = rel
    for rel in sorted(disk):
        if rel.startswith("categories/") and PAGE_FILE_RE.match(rel) and rel not in referenced_pages:
            err.append("data/api/%s is a category page file no index names" % rel)
    missing = sorted(ids - set(cat_seen))
    if missing:
        err.append("category files have no entry for %d robot(s): %s — run python3 scripts/build_api.py"
                   % (len(missing), ", ".join(missing[:5])))
    if cat_orphan:
        err.append("category files list %d robot id(s) that are not in data/robots.json: %s — run python3 scripts/build_api.py"
                   % (len(cat_orphan), ", ".join(cat_orphan[:5])))
    if cat_dups:
        err.append("category files list %d robot id(s) more than once: %s — run python3 scripts/build_api.py"
                   % (len(cat_dups), ", ".join(cat_dups[:5])))

    field_rows = 0
    f_bad_ids = []
    f_bad_shape = []
    for rel in sorted(disk):
        if not rel.startswith("fields/") or not rel.endswith(".json"):
            continue
        doc = load_rel(rel)
        if not isinstance(doc, dict):
            continue
        vals = doc.get("values") if isinstance(doc.get("values"), list) else []
        if doc.get("count") != len(vals):
            err.append("data/api/%s: count %r does not match its %d value rows" % (rel, doc.get("count"), len(vals)))
        if doc.get("robot_count") != len({v.get("id") for v in vals if isinstance(v, dict)}):
            err.append("data/api/%s: robot_count does not match its value rows" % rel)
        for v in vals:
            if not isinstance(v, dict) or set(v) != {"id", "value", "unit", "source"}:
                f_bad_shape.append(rel)
                continue
            if v["id"] not in ids:
                f_bad_ids.append("%s in %s" % (v["id"], rel))
        field_rows += len(vals)
    if f_bad_ids:
        err.append("fields/ files list %d robot id(s) that are not in data/robots.json: %s"
                   % (len(f_bad_ids), ", ".join(f_bad_ids[:5])))
    if f_bad_shape:
        err.append("fields/ files have value rows without exactly id, value, unit and source: %s"
                   % ", ".join(sorted(set(f_bad_shape))[:5]))

    index = load_rel("index.json")
    if isinstance(index, dict):
        if index.get("count") != len(robots) or index.get("count") != meta.get("count"):
            err.append("data/api/index.json: count %r does not match robots.json (%d records, meta.count %r)"
                       % (index.get("count"), len(robots), meta.get("count")))
        counts = index.get("counts") or {}
        exp_makers = len({r.get("manufacturer") for r in robots if r.get("manufacturer")})
        exp_cats = len({r.get("category") for r in robots if r.get("category")})
        exp_fields = sum(1 for rel in expected if rel.startswith("fields/"))
        exp_aliases = len(id_aliases)
        for k, want in (("makers", exp_makers), ("categories", exp_cats), ("fields", exp_fields),
                        ("aliases", exp_aliases)):
            if counts.get(k) != want:
                err.append("data/api/index.json: counts.%s %r does not match %d" % (k, counts.get(k), want))
        for key in ("schema_version", "version", "generated_date", "data_version"):
            if not index.get(key):
                err.append("data/api/index.json has no %s" % key)
        if index.get("generated_date") != meta.get("updated"):
            err.append("data/api/index.json: generated_date %r is not the merge date %r"
                       % (index.get("generated_date"), meta.get("updated")))
        cat_eps = (index.get("endpoints") or {}).get("categories") or {}
        for item in cat_eps.get("items") or []:
            if not isinstance(item, dict) or not item.get("paged"):
                continue
            urls = item.get("pages")
            if not isinstance(urls, list) or item.get("page_count") != len(urls) or not urls:
                err.append("data/api/index.json: paged category %r must list page_count page URLs"
                           % item.get("slug"))
                continue
            for u in urls:
                prel = "categories/" + str(u).rsplit("/", 1)[-1]
                if str(u) != API_BASE + prel or prel not in expected or not PAGE_FILE_RE.match(prel):
                    err.append("data/api/index.json: category %r names page URL %r that is not a built page file"
                               % (item.get("slug"), u))
    for rel in sorted(disk):
        if rel in ("openapi.json",) or not rel.endswith(".json"):
            continue
        doc = load_rel(rel)
        if isinstance(doc, dict):
            for key in ("schema_version", "version", "generated_date", "data_version"):
                if not doc.get(key):
                    err.append("data/api/%s has no %s" % (rel, key))
                    break
    oa = load_rel("openapi.json")
    if isinstance(oa, dict):
        if not str(oa.get("openapi", "")).startswith("3."):
            err.append("data/api/openapi.json: openapi version is %r" % oa.get("openapi"))
        for key in ("x-schema-version", "x-version", "x-generated-date", "x-data-version"):
            if not oa.get(key):
                err.append("data/api/openapi.json has no %s" % key)
        if oa.get("x-count") != len(robots):
            err.append("data/api/openapi.json: x-count %r does not match robots.json (%d)" % (oa.get("x-count"), len(robots)))
        paths = oa.get("paths") or {}
        for p in ("/data/api/index.json", "/data/api/makers/{slug}.json", "/data/api/categories/{slug}.json",
                  "/data/api/fields/{key}.json", "/data/api/aliases.json", "/data/api/openapi.json"):
            if p not in paths:
                err.append("data/api/openapi.json does not describe %s" % p)
        if not (oa.get("components") or {}).get("schemas"):
            err.append("data/api/openapi.json has no component schemas")

    # data.html documents the endpoints, and llms.txt links them.
    page_path = os.path.join(root, "data.html")
    page_text = open(page_path, encoding="utf-8").read() if os.path.exists(page_path) else ""
    for needle, why in (("data/api/index.json", "the API index link"),
                        ("data/api/openapi.json", "the OpenAPI link"),
                        ("data-i18n=\"data_api_h\"", "the static API section"),
                        ("data-i18n=\"data_api_curl\"", "the curl example label"),
                        ("data-i18n=\"data_api_py\"", "the Python example label")):
        if needle not in page_text:
            err.append("data.html has no %s" % why)
    llms_path = os.path.join(root, "llms.txt")
    llms_text = open(llms_path, encoding="utf-8").read() if os.path.exists(llms_path) else ""
    for needle in ("data/api/index.json", "data/api/openapi.json", "data/api/makers/",
                   "data/api/categories/", "data/api/fields/", "data/api/aliases.json"):
        if needle not in llms_text:
            err.append("llms.txt does not link %s: run python3 scripts/build_llms.py" % needle)
    # Aliases (issue #276): every target is a current record id and no old id is still a record.
    import id_aliases as _id_aliases
    err += _id_aliases.check_structure(id_aliases, ids)
    alias_doc = load_rel("aliases.json")
    if isinstance(alias_doc, dict):
        if alias_doc.get("count") != len(id_aliases) or alias_doc.get("aliases") != id_aliases:
            err.append("data/api/aliases.json: count/aliases do not match data/aliases.json: run python3 scripts/build_api.py")
    try:
        import build_usecases
        strings, _ = build_usecases.load_strings()
        for lang in ("en", "ko"):
            missing = [k for k in REQUIRED_I18N if k not in strings[lang]]
            if missing:
                err.append("assets/i18n.js: %s is missing %s" % (lang, ", ".join(missing)))
        extra = set(strings["en"]) ^ set(strings["ko"])
        if extra:
            err.append("assets/i18n.js: keys that are not in both languages: %s" % ", ".join(sorted(extra)))
    except Exception as e:
        err.append("assets/i18n.js: could not read the API strings (%s)" % e)
    return err


def main():
    stats = write_all()
    print("data/api/: %d files (%d robots), largest %s (%d bytes)%s"
          % (stats["files"], stats["robots"], stats["largest"], stats["largest_bytes"],
             ", %d removed" % stats["removed"] if stats["removed"] else ""))


if __name__ == "__main__":
    main()
