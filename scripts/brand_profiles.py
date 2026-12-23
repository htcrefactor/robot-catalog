#!/usr/bin/env python3
"""Brand & company profiles: data/makers/<slug>.json (issue #215).

One file per company, named with the same slug as data/api/makers/<slug>.json, so a batch of
profile files never conflicts with another batch and the file set mirrors the static API.

The profile is what the maker itself states about the company: an overview in English and Korean,
and the products and services it offers, grouped by kind. Out-of-scope products (arms, cobots,
drones, vacuums and so on) may be listed here with `in_catalog_id: null`; they never enter
data/parts/. A catalog product names the robot record it is in the catalog as in `in_catalog_id`,
and that id must exist in data/parts/.

The rules are documented in data/makers/SCHEMA.md. Every check here is used by
scripts/validate.py (so CI fails on a broken profile) and by scripts/test_brand_profiles.py.
The build works with zero profiles: an absent directory or an empty one is valid, and the site
shows "Profile not written yet" until a batch lands.

No field is scored or ranked. Unknown fields are rejected, so a scoring field cannot slip in.
"""
import datetime
import glob
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROFILES_SUBDIR = os.path.join("data", "makers")

# The product/service kinds, in the order the page groups them (a fixed vocabulary order, never a
# ranking).
KINDS = ["robot", "software", "service", "component", "other"]

# Required and optional top-level fields (data/makers/SCHEMA.md). The optional ones may be omitted
# or null when the company does not state them.
REQUIRED_KEYS = {"slug", "name", "overview", "products_services", "sources", "checked"}
OPTIONAL_KEYS = {"name_ko", "legal_name", "parent", "founded", "hq_city", "hq_country", "website"}
ALL_KEYS = REQUIRED_KEYS | OPTIONAL_KEYS
PRODUCT_KEYS = {"name", "kind", "in_catalog_id", "summary", "url"}
PRODUCT_REQUIRED = {"name", "kind", "summary"}

DATE_RX = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def profiles_dir(root=ROOT):
    return os.path.join(root, PROFILES_SUBDIR)


def load_profiles(root=ROOT):
    """{slug: profile object} for every data/makers/<slug>.json. A file that is not valid JSON
    maps to None so a build still renders (validate.py reports the broken file). SCHEMA.md and
    any other non-JSON file are ignored."""
    out = {}
    folder = profiles_dir(root)
    if not os.path.isdir(folder):
        return out
    for name in sorted(os.listdir(folder)):
        if not name.endswith(".json"):
            continue
        slug = name[:-5]
        try:
            with open(os.path.join(folder, name), encoding="utf-8") as f:
                out[slug] = json.load(f)
        except ValueError:
            out[slug] = None
    return out


def is_https(url):
    return isinstance(url, str) and url.startswith("https://") and len(url) > len("https://")


def _text(v):
    return isinstance(v, str) and bool(v.strip())


def validate_profile(slug, doc, known_slugs, catalog_ids):
    """Every problem with one profile, as a list of messages. `known_slugs` is the maker-slug set
    (data/api/makers/<slug>.json) and `catalog_ids` every robot id in data/parts/."""
    at = "%s/%s.json" % (PROFILES_SUBDIR.replace(os.sep, "/"), slug)
    if not isinstance(doc, dict):
        return ["%s: must be a JSON object" % at]
    err = []
    keys = set(doc)
    for k in sorted(keys - ALL_KEYS):
        err.append("%s: unknown field %r — see data/makers/SCHEMA.md" % (at, k))
    for k in sorted(REQUIRED_KEYS - keys):
        err.append("%s: missing required field %r" % (at, k))
    if "slug" in doc:
        if not isinstance(doc["slug"], str) or doc["slug"] != slug:
            err.append("%s: slug %r does not match the file name %r" % (at, doc.get("slug"), slug))
        elif slug not in known_slugs:
            err.append("%s: slug %r is not a known maker in data/api/makers/" % (at, slug))
    if "name" in doc and not _text(doc["name"]):
        err.append("%s: name must be a non-empty string" % at)
    for k in ("name_ko", "legal_name", "parent", "hq_city", "hq_country"):
        if k in doc and doc[k] is not None and not _text(doc[k]):
            err.append("%s: %s must be a non-empty string or null" % (at, k))
    if "founded" in doc and doc["founded"] is not None:
        f = doc["founded"]
        if isinstance(f, bool) or not isinstance(f, int) or not (1800 <= f <= 2100):
            err.append("%s: founded must be a four-digit year (1800-2100) or null" % at)
    if "website" in doc and doc["website"] is not None and not is_https(doc["website"]):
        err.append("%s: website must be an https:// URL" % at)
    if "overview" in doc:
        ov = doc["overview"]
        if not isinstance(ov, dict):
            err.append("%s: overview must be an object {en, ko}" % at)
        else:
            for k in sorted(set(ov) - {"en", "ko"}):
                err.append("%s: overview has unknown field %r" % (at, k))
            for lang in ("en", "ko"):
                if not _text(ov.get(lang)):
                    err.append("%s: overview.%s is missing or empty (both languages are required)" % (at, lang))
    if "products_services" in doc:
        ps = doc["products_services"]
        if not isinstance(ps, list):
            err.append("%s: products_services must be a list" % at)
        else:
            for i, p in enumerate(ps):
                w = "%s: products_services[%d]" % (at, i)
                if not isinstance(p, dict):
                    err.append("%s: must be an object" % w)
                    continue
                for k in sorted(set(p) - PRODUCT_KEYS):
                    err.append("%s: unknown field %r" % (w, k))
                for k in sorted(PRODUCT_REQUIRED - set(p)):
                    err.append("%s: missing field %r" % (w, k))
                if "name" in p and not _text(p["name"]):
                    err.append("%s: name must be a non-empty string" % w)
                if "kind" in p and p["kind"] not in KINDS:
                    err.append("%s: kind %r is not one of %s" % (w, p["kind"], ", ".join(KINDS)))
                ic = p.get("in_catalog_id")
                if ic is not None:
                    if not isinstance(ic, str) or not ic.strip():
                        err.append("%s: in_catalog_id must be a robot id or null" % w)
                    elif ic not in catalog_ids:
                        err.append("%s: in_catalog_id %r is not a robot in data/parts/" % (w, ic))
                if "url" in p and p["url"] is not None and not is_https(p["url"]):
                    err.append("%s: url must be an https:// URL or null" % w)
                if "summary" in p:
                    s = p["summary"]
                    if not isinstance(s, dict):
                        err.append("%s: summary must be an object {en, ko}" % w)
                    else:
                        for k in sorted(set(s) - {"en", "ko"}):
                            err.append("%s: summary has unknown field %r" % (w, k))
                        for lang in ("en", "ko"):
                            if not _text(s.get(lang)):
                                err.append("%s: summary.%s is missing or empty (both languages are required)"
                                           % (w, lang))
    if "sources" in doc:
        src = doc["sources"]
        if not isinstance(src, list) or not src:
            err.append("%s: sources must be a non-empty list of https:// URLs" % at)
        else:
            for i, u in enumerate(src):
                if not is_https(u):
                    err.append("%s: sources[%d] is not an https:// URL (%r)" % (at, i, u))
    if "checked" in doc:
        c = doc["checked"]
        ok = isinstance(c, str) and bool(DATE_RX.match(c))
        if ok:
            try:
                datetime.date.fromisoformat(c)
            except ValueError:
                ok = False
        if not ok:
            err.append("%s: checked must be an ISO date YYYY-MM-DD" % at)
    return err


def _default_inputs(root):
    """(known maker slugs, catalog ids) from the repository data."""
    import build_api
    data_path = os.path.join(root, "data", "robots.json")
    robots = []
    if os.path.exists(data_path):
        with open(data_path, encoding="utf-8") as f:
            robots = json.load(f).get("robots") or []
    known = {e["slug"] for e in build_api.maker_entries(robots)}
    catalog_ids = set()
    for path in sorted(glob.glob(os.path.join(root, "data", "parts", "*.json"))):
        with open(path, encoding="utf-8") as f:
            for r in json.load(f):
                if isinstance(r, dict) and r.get("id"):
                    catalog_ids.add(r["id"])
    if not catalog_ids:
        catalog_ids = {r.get("id") for r in robots if r.get("id")}
    return known, catalog_ids


def check(root=ROOT, known_slugs=None, catalog_ids=None):
    """Everything wrong with data/makers/*.json, as a list of messages (scripts/validate.py).

    Passes when no profile file exists: the profile layer is optional and the site is built with
    zero profiles until the data batches land."""
    if known_slugs is None or catalog_ids is None:
        d_known, d_ids = _default_inputs(root)
        known_slugs = d_known if known_slugs is None else known_slugs
        catalog_ids = d_ids if catalog_ids is None else catalog_ids
    folder = profiles_dir(root)
    err = []
    if not os.path.isdir(folder):
        return err
    for name in sorted(os.listdir(folder)):
        if not name.endswith(".json"):
            continue
        slug = name[:-5]
        path = os.path.join(folder, name)
        try:
            with open(path, encoding="utf-8") as f:
                doc = json.load(f)
        except ValueError as e:
            err.append("%s/%s: not valid JSON (%s)" % (PROFILES_SUBDIR.replace(os.sep, "/"), name, e))
            continue
        err += validate_profile(slug, doc, known_slugs, catalog_ids)
    return err


def profile_of(profiles, slug):
    """The usable profile for a slug, or None (an invalid/unreadable file renders as missing;
    validate.py reports it)."""
    p = (profiles or {}).get(slug)
    return p if isinstance(p, dict) else None
