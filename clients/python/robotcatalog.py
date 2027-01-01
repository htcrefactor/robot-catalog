#!/usr/bin/env python3
"""Robot Catalog — a single-file, standard-library-only Python client for the static JSON API
(issue #272).

    import robotcatalog as rc

    robots = rc.load()                                    # every record, from data/api/categories/*.json
    quad = rc.filter(category="Quadruped", min_payload_kg=10)
    spot = rc.get("boston-dynamics-spot")

The catalog is static JSON files on GitHub Pages (data/api/), so this client only fetches them:
it has no server, no key and no dependency outside the Python standard library. Values and source
URLs pass through exactly as stored in data/robots.json — nothing is derived, filled in, normalized,
scored or ranked. A record whose maker states no payload is left with `payload_kg: null` and is not
matched by `min_payload_kg`.

`base` (or the module-level API_BASE) may be the published API URL or a local copy of data/api/
(a folder path or a file:// URL), which makes offline tests possible.

There is no command line: import it as in the example on data.html.
"""
import json
import urllib.request

__all__ = ["API_BASE", "load", "get", "filter"]

API_BASE = "https://htcrefactor.github.io/robot-catalog/data/api/"
TIMEOUT = 30


def _base(base):
    base = API_BASE if base is None else base
    return base if base.endswith("/") else base + "/"


def _read_json(url):
    """Read one JSON file: a URL through urllib, or a local path through open()."""
    if "://" in url and not url.startswith("file://"):
        with urllib.request.urlopen(url, timeout=TIMEOUT) as resp:
            return json.loads(resp.read().decode("utf-8"))
    path = url[len("file://"):] if url.startswith("file://") else url
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def _endpoint(url, base):
    """The API answers absolute GitHub Pages URLs; when the caller pointed `base` at a mirror or a
    local folder, keep the path after /data/api/ and join it to `base`."""
    path = url.split("/data/api/", 1)[1] if "/data/api/" in url else url
    return base + path


def _robots_from(index, base):
    """Every record in the category endpoints. A small category is one file with `robots`; a
    category whose single file would pass 1 MB is a small index with `pages`, each page holding
    `robots` (data/api/index.json, issue #239)."""
    out = []
    cats = (index.get("endpoints") or {}).get("categories") or {}
    for item in cats.get("items") or []:
        if item.get("paged"):
            for page_url in item.get("pages") or []:
                out.extend(_read_json(_endpoint(page_url, base)).get("robots") or [])
        else:
            out.extend(_read_json(_endpoint(item.get("url"), base)).get("robots") or [])
    return out


def load(base=None):
    """Every robot record in the catalog, as a list of dicts sorted by id.

    Records are the stored JSON objects (the same shape as data/robots.json), read through the
    static JSON API: index.json -> categories/<slug>.json (or its pages)."""
    base = _base(base)
    index = _read_json(base + "index.json")
    records = _robots_from(index, base)
    records.sort(key=lambda r: r.get("id") or "")
    return records


def get(robot_id, records=None, base=None):
    """The record with this id, or None when the catalog has no such id.

    Pass `records` (from load()) to look up in an already loaded list without fetching again."""
    if records is None:
        records = load(base)
    for r in records:
        if r.get("id") == robot_id:
            return r
    return None


def filter(records=None, category=None, min_payload_kg=None, base=None):
    """The records that match every given condition (AND), in their stored order.

    category        exact stored category string: "AMR", "AGV", "Humanoid", "Quadruped",
                    "Wheel-legged", "Indoor delivery", "Outdoor delivery", "Mobile platform" or "Misc".
    min_payload_kg  keep only records whose maker-stated payload_kg is a number >= this value.
                    A record with no stated payload (null) is left out — never imputed.
    No condition returns every record. Nothing is sorted, scored, ranked or recommended."""
    if records is None:
        records = load(base)
    out = []
    for r in records:
        if category is not None and r.get("category") != category:
            continue
        if min_payload_kg is not None:
            p = r.get("payload_kg")
            if isinstance(p, bool) or not isinstance(p, (int, float)) or p < min_payload_kg:
                continue
        out.append(r)
    return out
