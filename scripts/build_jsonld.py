#!/usr/bin/env python3
"""Write the schema.org structured data (JSON-LD) the site publishes (issue #183).

Three places carry structured data, all written from `data/robots.json` and `CITATION.cff` here:

  index.html, data.html   one `Dataset` block in the head, describing the catalog itself: its name,
                          description, license, the two download files, the release years the
                          records state, the creator and the citation from CITATION.cff. The block
                          sits between two markers the script owns, so a rerun replaces it in place.
  jsonld/<id>.json        one `Product` per robot: name, brand, manufacturer, category, image, url and
                          one `additionalProperty` per spec value the record actually carries. The
                          robot page injects this file as it is (assets/structured-data.js), so the
                          page and a crawler reading the snapshot cannot drift apart, and md/<id>.md
                          links it for crawlers that run no JavaScript.
  maker/*.html            `Organization` plus `ItemList`, written by scripts/build_makers.py with the
                          same helpers imported from here.

Rules the whole file follows (AGENTS.md 3): only fields the record already holds, a value the record
does not carry is left out rather than guessed, and no `offers`, `price`, `aggregateRating`, score or
ranking is ever written. `scripts/validate.py` fails on any of those, on a block that does not parse,
and on a JSON-LD node without an `@type`.

EN and KO: index.html, data.html and robot.html are one page whose language is switched in the
browser, so their block says `inLanguage: ["en", "ko"]` and carries both names (the English `name`,
the Korean `alternateName`). The pages that exist as an English and a Korean file — maker/,
use/ and glossary — set the language of the page itself and that language's names.

The output is deterministic: re-running on unchanged input produces byte-identical files, which is
what scripts/validate.py compares against. Run after scripts/merge.py, next to
scripts/build_makers.py and scripts/build_llms.py.
"""
import json
import os
import re
import sys
from urllib.parse import quote

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_usecases as uc  # noqa: E402  shared helpers: i18n table, number formatting, BASE

ROOT = uc.ROOT
BASE = uc.BASE
REPO = uc.REPO
OUT_DIR = os.path.join(ROOT, "jsonld")
CITATION = os.path.join(ROOT, "CITATION.cff")

# Pages that carry the site-wide Dataset block, in the order they are written.
DATASET_PAGES = ["index.html", "data.html"]
# The markers the block sits between. Everything between them belongs to this script.
BEGIN = "<!-- jsonld:begin — written by scripts/build_jsonld.py; do not edit by hand -->"
END = "<!-- jsonld:end -->"

# The spec values a Product carries as `additionalProperty`, in the order the robot page shows them:
# (PropertyValue name, record field, unit). A field the record does not carry is left out.
PRODUCT_FIELDS = [
    ("country", "country", ""),
    ("category", "category", ""),
    ("locomotion", "locomotion", ""),
    ("status", "status", ""),
    ("release year", "release_year", ""),
    ("length", "length_mm", "mm"),
    ("width", "width_mm", "mm"),
    ("height", "height_mm", "mm"),
    ("weight", "weight_kg", "kg"),
    ("payload", "payload_kg", "kg"),
    ("maximum speed", "max_speed_mps", "m/s"),
    ("minimum speed", "min_speed_mps", "m/s"),
    ("degrees of freedom", "dof", ""),
    ("runtime", "runtime_h", "h"),
    ("battery capacity", "battery_wh", "Wh"),
    ("IP rating", "ip_rating", ""),
    ("maximum slope", "max_slope_deg", "deg"),
    ("maximum step height", "max_step_height_mm", "mm"),
    ("stairs", "stairs", ""),
    ("maximum stair riser", "stairs_max_riser_mm", "mm"),
    ("minimum turning radius", "min_turning_radius_mm", "mm"),
    ("ground clearance", "ground_clearance_mm", "mm"),
    ("minimum door width", "min_door_width_mm", "mm"),
    ("verification", "verification", ""),
]

# Software ecosystem (issue #186): the values a Product block states beyond the spec fields — the SDK
# languages, the ROS distributions, the official simulation formats and how the SDK is obtained. Only a
# value the record already holds is written; nothing is inferred.
SIM_LABELS = {"urdf": "URDF", "mjcf": "MJCF", "usd": "USD", "isaac": "Isaac Sim", "mujoco": "MuJoCo", "gazebo": "Gazebo"}


def battery_props(r):
    """Battery and charging values (issue #192) as additionalProperty entries: only what the record
    carries, with the units Wh and min. A maker-stated capacity equal to the existing headline
    battery_wh is not repeated."""
    out = []
    cap = r.get("battery_capacity_wh")
    if cap is not None and cap != r.get("battery_wh"):
        out.append({"@type": "PropertyValue", "name": "stated battery capacity", "value": cap, "unitText": "Wh"})
    if r.get("battery_chemistry"):
        out.append({"@type": "PropertyValue", "name": "battery chemistry", "value": r["battery_chemistry"]})
    for key, name in (("battery_swappable", "swappable battery"), ("auto_dock", "auto-dock"),
                      ("opportunity_charging", "opportunity charging")):
        v = r.get(key)
        if v is not None:
            out.append({"@type": "PropertyValue", "name": name, "value": "yes" if v else "no"})
    ct = r.get("charge_time_full_min")
    if ct is not None:
        out.append({"@type": "PropertyValue", "name": "full charge time", "value": ct, "unitText": "min"})
    if r.get("dock_type"):
        out.append({"@type": "PropertyValue", "name": "dock type", "value": r["dock_type"]})
    if r.get("battery_certs"):
        out.append({"@type": "PropertyValue", "name": "battery certifications", "value": "; ".join(r["battery_certs"])})
    return out


def env_props(r):
    """Environment and compliance values (issue #246) as additionalProperty entries: only what the
    record carries — the cleanroom class, ESD-safety, food-grade / washdown rating, operating noise
    level (dB) and export-control note. Nothing is inferred, and a record without the values adds
    nothing."""
    out = []
    if r.get("cleanroom_class"):
        out.append({"@type": "PropertyValue", "name": "cleanroom class", "value": r["cleanroom_class"]})
    for key, name in (("esd_safe", "ESD-safe"), ("washdown_food_grade", "food-grade / washdown")):
        v = r.get(key)
        if isinstance(v, bool):
            out.append({"@type": "PropertyValue", "name": name, "value": "yes" if v else "no"})
    nz = r.get("operating_noise_db")
    if isinstance(nz, (int, float)) and not isinstance(nz, bool):
        out.append({"@type": "PropertyValue", "name": "operating noise", "value": nz, "unitText": "dB"})
    if r.get("export_control_note"):
        out.append({"@type": "PropertyValue", "name": "export control", "value": r["export_control_note"]})
    return out


def download_props(r):
    """Official downloads (issue #206) as additionalProperty entries: one per entry the record
    carries, with the maker URL as the value and the label as the description. A record without the
    list adds nothing, and no value is inferred."""
    out = []
    for d in r.get("downloads") or []:
        if not isinstance(d, dict) or not d.get("url"):
            continue
        prop = {"@type": "PropertyValue", "name": "download: %s" % (d.get("type") or "other"),
                "value": d["url"]}
        if d.get("label"):
            prop["description"] = d["label"]
        out.append(prop)
    return out


def software_props(r):
    out = []
    sdk = r.get("sdk") or {}
    if sdk.get("languages"):
        out.append({"@type": "PropertyValue", "name": "SDK languages", "value": "; ".join(sdk["languages"])})
    if r.get("ros_distros"):
        out.append({"@type": "PropertyValue", "name": "ROS distributions", "value": "; ".join(r["ros_distros"])})
    sim = [SIM_LABELS[k] for k in (r.get("sim_models") or {}) if k in SIM_LABELS]
    if sim:
        out.append({"@type": "PropertyValue", "name": "Simulation models", "value": "; ".join(sim)})
    if r.get("api_access"):
        out.append({"@type": "PropertyValue", "name": "API access", "value": r["api_access"]})
    return out


# Keys the blocks need from assets/i18n.js, in both languages (the Dataset text).
REQUIRED_I18N = ["jl_dataset_name", "jl_dataset_desc"]

SITE = {"@type": "WebSite", "name": "Robot Catalog", "url": BASE}

# A property that says what a robot costs, how it was rated or where it stands in a list. The
# catalog records prices as dated observations and publishes no score or ranking, so none of these
# may appear in a block: a rich result must not promise a price or a rating the data does not state
# (issue #183, AGENTS.md 3).
BANNED = {"offers", "price", "priceCurrency", "priceSpecification", "priceValidUntil",
          "aggregateRating", "ratingValue", "review", "reviewCount", "score", "rank", "ranking"}

# What each node type cannot do without.
REQUIRED = {
    "Dataset": ("name", "description", "license", "distribution"),
    "Product": ("name", "url"),
    "Organization": ("name",),
    "ItemList": ("itemListElement", "numberOfItems"),
    "CollectionPage": ("name",),
    "DefinedTermSet": ("name",),
    "WebSite": ("name", "url"),
    "Brand": ("name",),
    "ListItem": ("position", "url", "name"),
    "DataDownload": ("contentUrl", "encodingFormat"),
    "PropertyValue": ("name", "value"),
    "CreativeWork": ("name",),
    "WebPage": ("name",),
}

URL_KEYS = ("url", "@id", "mainEntityOfPage", "sameAs", "image", "license", "contentUrl")


def dumps(node):
    """One block, compact, exactly as it is written into the page and the snapshot file."""
    return json.dumps(node, ensure_ascii=False, separators=(",", ":"))


def page_url(page):
    """The address a page is published at (the index is the site root, as its canonical says)."""
    return BASE if page == "index.html" else BASE + page


def robot_url(rid):
    return BASE + "robot.html?id=" + quote(rid or "", safe="")


# ---------------------------------------------------------------- CITATION.cff
def _unquote(v):
    return v[1:-1] if len(v) >= 2 and v[0] == v[-1] == '"' else v


def cff_fields(path=CITATION):
    """The top-level fields of CITATION.cff, plus its author and keyword lists.

    A small reader for the file as it stands (plain `key: value` lines and two short lists), so the
    script stays stdlib-only with no YAML dependency. A field the file does not carry is absent here
    too, and then the block leaves it out instead of filling one in.
    """
    out = {"authors": [], "keywords": []}
    if not os.path.exists(path):
        return out
    section = None
    for line in open(path, encoding="utf-8"):
        line = line.rstrip("\n")
        text = line.strip()
        if not text or text.startswith("#"):
            continue
        if not line[:1].isspace():
            key, _, value = line.partition(":")
            key, value = key.strip(), value.strip()
            section = key if value == "" else None
            if value.startswith((">", "|")) or (value[:1] in ("'", '"') and value[:1] != value[-1:]):
                continue  # a folded block, or a quote that runs past this line: not needed here
            if value:
                out[key] = _unquote(value)
            continue
        if section == "authors" and text.startswith("- "):
            key, _, value = text[2:].partition(":")
            if key.strip() == "name" and value.strip():
                out["authors"].append(_unquote(value.strip()))
        elif section == "keywords" and text.startswith("- "):
            out["keywords"].append(_unquote(text[2:].strip()))
    return out


# ---------------------------------------------------------------- the Dataset
def dataset_node(robots, meta, strings, page):
    """The catalog as one schema.org Dataset, for the head of `page` (index.html or data.html).

    `temporalCoverage` is the span of the release years the records state — the period the dataset
    describes, read from the records and never from a clock. `license` and the citation come from
    CITATION.cff, the same file a paper is told to cite.
    """
    en, ko = uc.T(strings, "en"), uc.T(strings, "ko")
    cff = cff_fields()
    makers = len({r.get("manufacturer") for r in robots if r.get("manufacturer")})
    cats = len({r.get("category") for r in robots if r.get("category")})
    vals = {"n": uc.num_text(len(robots)), "c": cats, "m": makers}
    author = (cff.get("authors") or ["Robot Catalog contributors"])[0]
    node = {
        "@context": "https://schema.org",
        "@type": "Dataset",
        # One dataset, described from two pages: the id is the root plus a fragment, not the page.
        "@id": BASE + "#dataset",
        "name": en("jl_dataset_name"),
        "alternateName": ko("jl_dataset_name"),
        "description": en("jl_dataset_desc", vals),
        "url": BASE,
        "mainEntityOfPage": page_url(page),
        "inLanguage": ["en", "ko"],
        "isPartOf": dict(SITE),
        "creator": {"@type": "Organization", "name": author, "url": BASE},
        "publisher": {"@type": "Organization", "name": author, "url": BASE},
        "sameAs": cff.get("repository-code") or REPO,
        "distribution": [
            {"@type": "DataDownload", "name": "robots.json", "encodingFormat": "application/json",
             "contentUrl": BASE + "data/robots.json"},
            {"@type": "DataDownload", "name": "robots.csv", "encodingFormat": "text/csv",
             "contentUrl": BASE + "data/robots.csv"},
        ],
    }
    license_url = cff.get("license-url") or meta.get("license_url")
    if license_url:
        node["license"] = license_url
    if meta.get("updated"):
        node["dateModified"] = meta["updated"]
    if meta.get("version"):
        node["version"] = meta["version"]
    if cff.get("keywords"):
        node["keywords"] = ", ".join(cff["keywords"])
    citation = {"@type": "CreativeWork", "name": cff.get("title") or "Robot Catalog",
                "url": cff.get("repository-code") or REPO,
                "author": {"@type": "Organization", "name": author}}
    if license_url:
        citation["license"] = license_url
    node["citation"] = citation
    years = [r["release_year"] for r in robots
             if isinstance(r.get("release_year"), int) and not isinstance(r.get("release_year"), bool)]
    if years:
        node["temporalCoverage"] = "%d/%d" % (min(years), max(years))
    return node


def dataset_block(node):
    """The markers plus the block, as it is inserted into a page head."""
    return '%s\n<script type="application/ld+json">%s</script>\n%s' % (BEGIN, dumps(node), END)


def with_dataset(text, block):
    """`text` with the Dataset block in its head: the marked region replaced when it is there, the
    block added before </head> when it is not. Idempotent — the same block twice gives the same text."""
    if BEGIN in text:
        start = text.index(BEGIN)
        end = text.index(END, start) + len(END)
        return text[:start] + block + text[end:]
    at = text.index("</head>")
    return text[:at] + block + text[at:]


# ---------------------------------------------------------------- the Product
def robot_node(r):
    """One robot as a schema.org Product: what the record carries, and nothing else.

    No `offers`, `price` or `aggregateRating` — the catalog keeps prices as dated observations and
    never scores a robot, so a rich result must not claim one.
    """
    url = robot_url(r.get("id"))
    node = {
        "@context": "https://schema.org",
        "@type": "Product",
        "@id": url + "#product",
        "name": r.get("name"),
        "url": url,
        "identifier": r.get("id"),
        "category": r.get("category"),
        "brand": {"@type": "Brand", "name": r.get("manufacturer")},
        "manufacturer": {"@type": "Organization", "name": r.get("manufacturer")},
        "inLanguage": ["en", "ko"],
        "mainEntityOfPage": url,
        "isPartOf": dict(SITE),
    }
    if r.get("name_ko"):
        node["alternateName"] = r["name_ko"]
    if r.get("summary"):
        node["description"] = r["summary"]
    if r.get("image_url"):
        node["image"] = r["image_url"]
    # sameAs: the maker's own page plus, when the record carries one, the Wikidata item (issue #250).
    # The QID is an identifier only — no value is copied from Wikidata.
    same_as = []
    if r.get("official_url"):
        same_as.append(r["official_url"])
    if r.get("wikidata_qid"):
        same_as.append("https://www.wikidata.org/wiki/" + r["wikidata_qid"])
    if len(same_as) == 1:
        node["sameAs"] = same_as[0]
    elif same_as:
        node["sameAs"] = same_as
    props = []
    for name, field, unit in PRODUCT_FIELDS:
        value = r.get(field)
        if value is None or value == "" or value == []:
            continue
        prop = {"@type": "PropertyValue", "name": name, "value": value}
        if unit:
            prop["unitText"] = unit
        props.append(prop)
    props.extend(software_props(r))
    # Battery and charging (issue #192): only the values the record holds, with Wh and min units.
    props.extend(battery_props(r))
    # Official downloads (issue #206): one PropertyValue per maker document the record lists.
    props.extend(download_props(r))
    # Environment and compliance (issue #246): only the values the record holds, noise in dB.
    props.extend(env_props(r))
    # Fleet interoperability (issue #187): the standards and interfaces the maker states, as two
    # properties. A value the record does not carry is left out, and nothing is inferred.
    interop = r.get("interop") or {}
    for name, key in (("fleet protocols", "fleet_protocols"), ("integration interfaces", "integration_interfaces")):
        values = interop.get(key) or []
        if values:
            props.append({"@type": "PropertyValue", "name": name, "value": "; ".join(values)})
    if props:
        node["additionalProperty"] = props
    return node


def robot_file(rid):
    return os.path.join(OUT_DIR, rid + ".json")


# ---------------------------------------------------------------- checks
def validate_node(node, where):
    """Every problem with one JSON-LD block, as a list of messages.

    Each node needs an `@type` and the properties its type cannot do without, every URL has to be
    absolute, each `ListItem` has to carry its position in order, and no block may carry a price,
    an offer, a rating or a ranking. Used by scripts/validate.py, so CI fails on a broken block.
    """
    err = []
    if not isinstance(node, dict):
        return ["%s: a JSON-LD block must be an object" % where]
    if "@graph" in node:
        graph = node["@graph"]
        if not isinstance(graph, list) or not graph:
            err.append("%s: @graph must be a non-empty list" % where)
            return err
        for i, sub in enumerate(graph):
            err += validate_node(sub, "%s @graph[%d]" % (where, i))
        return err
    context = node.get("@context")
    if context is not None and context != "https://schema.org":
        err.append("%s: @context must be https://schema.org, got %r" % (where, context))
    kind = node.get("@type")
    if not kind:
        return ["%s: JSON-LD node without @type" % where]
    if not isinstance(kind, str):
        return ["%s: @type must be one type name, got %r" % (where, kind)]
    for key in REQUIRED.get(kind, ()):
        if node.get(key) in (None, "", [], {}):
            err.append("%s: %s node has no %s" % (where, kind, key))
    for key in sorted(BANNED & set(node)):
        err.append("%s: %s markup is not allowed in a %s block" % (where, key, kind))
    for key in URL_KEYS:
        value = node.get(key)
        if value is None:
            continue
        for url in (value if isinstance(value, list) else [value]):
            if not (isinstance(url, str) and re.match(r"^https?://", url)):
                err.append("%s: %s must be an absolute http(s) URL, got %r" % (where, key, url))
    for prop in node.get("additionalProperty") or []:
        if not isinstance(prop, dict) or prop.get("@type") != "PropertyValue":
            err.append("%s: every additionalProperty entry must be a PropertyValue" % where)
            continue
        if not prop.get("name"):
            err.append("%s: a PropertyValue has no name" % where)
        if prop.get("value") in (None, "", []):
            err.append("%s: PropertyValue %r carries no value" % (where, prop.get("name")))
        if prop.get("unitText") and prop.get("value") in (None, ""):
            err.append("%s: PropertyValue %r has a unit but no value" % (where, prop.get("name")))
    items = node.get("itemListElement")
    if items is not None:
        if not isinstance(items, list) or not items:
            err.append("%s: itemListElement must be a non-empty list" % where)
        else:
            if node.get("numberOfItems") is not None and node["numberOfItems"] != len(items):
                err.append("%s: numberOfItems is %r but itemListElement lists %d"
                           % (where, node["numberOfItems"], len(items)))
            for i, item in enumerate(items):
                if not isinstance(item, dict) or item.get("@type") != "ListItem":
                    err.append("%s: itemListElement[%d] must be a ListItem" % (where, i))
                    continue
                if item.get("position") != i + 1:
                    err.append("%s: itemListElement[%d] has position %r, expected %d"
                               % (where, i, item.get("position"), i + 1))
                if not item.get("url") or not item.get("name"):
                    err.append("%s: itemListElement[%d] needs a url and a name" % (where, i))
    for dist in node.get("distribution") or []:
        if not isinstance(dist, dict) or dist.get("@type") != "DataDownload":
            err.append("%s: every distribution entry must be a DataDownload" % where)
    return err


def check(robots, meta, strings):
    """Everything wrong with the structured data as data, as a list of messages (scripts/validate.py)."""
    err = []
    for lang in ("en", "ko"):
        for key in REQUIRED_I18N:
            if key not in strings.get(lang, {}):
                err.append("assets/i18n.js: %s is missing %s" % (lang, key))
    for page in DATASET_PAGES:
        try:
            node = dataset_node(robots, meta, strings, page)
        except KeyError as e:
            err.append("assets/i18n.js: the Dataset block needs %s" % (e,))
            break
        err += validate_node(node, "%s Dataset" % page)
    for r in robots:
        err += validate_node(robot_node(r), "jsonld/%s.json" % r.get("id"))
    return err


# ---------------------------------------------------------------- main
def main():
    data = json.load(open(os.path.join(ROOT, "data", "robots.json"), encoding="utf-8"))
    robots, meta = data["robots"], data["meta"]
    strings, _ = uc.load_strings()
    errs = check(robots, meta, strings)
    if errs:
        print("the structured data has %d problem(s):" % len(errs))
        for e in errs[:60]:
            print("ERROR:", e)
        sys.exit(1)

    os.makedirs(OUT_DIR, exist_ok=True)
    written = set()
    for r in robots:
        name = r["id"] + ".json"
        with open(robot_file(r["id"]), "w", encoding="utf-8") as f:
            f.write(dumps(robot_node(r)) + "\n")
        written.add(name)
    removed = 0
    for name in os.listdir(OUT_DIR):
        if name.endswith(".json") and name not in written:
            os.remove(os.path.join(OUT_DIR, name))
            removed += 1

    changed = []
    for page in DATASET_PAGES:
        path = os.path.join(ROOT, page)
        block = dataset_block(dataset_node(robots, meta, strings, page))
        text = open(path, encoding="utf-8").read()
        new = with_dataset(text, block)
        if new != text:
            with open(path, "w", encoding="utf-8") as f:
                f.write(new)
            changed.append(page)
    print("jsonld/: %d Product files%s" % (len(written), ", %d removed" % removed if removed else ""))
    print("Dataset block: %s%s" % (", ".join(DATASET_PAGES), " (updated %s)" % ", ".join(changed)
                                   if changed else " (unchanged)"))


if __name__ == "__main__":
    main()
