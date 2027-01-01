#!/usr/bin/env python3
"""Build the AI-facing views of the catalog for LLM agents (issue #25).

Run after scripts/merge.py, next to scripts/build_sitemap.py, whenever robots are added or updated.
GitHub Pages serves the files as they are in the repo (.nojekyll), so these are generated here and
committed together with the data change.

  llms.txt        site summary plus one link per robot — the index an agent reads first
  llms-full.txt    every robot's core specs and sources in a single file
  md/<id>.md       one robot per file: core specs, full spec sheet with a source on every value

Every file is written from data/robots.json and data/specs/*.json only, with no clock of its own
(the date shown is the merge date already in robots.json), so re-running on unchanged data
produces byte-identical output.
"""
import glob
import json
import os
import re
import sys
from urllib.parse import urlparse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

BASE = "https://htcrefactor.github.io/robot-catalog/"
REPO = "https://github.com/htcrefactor/robot-catalog"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Category order used by the site (assets/app.js CATS).
CATS = ["AMR", "AGV", "Humanoid", "Quadruped", "Wheel-legged",
        "Indoor delivery", "Outdoor delivery", "Mobile platform", "Misc"]

# Full-spec group order used by the site (assets/specs-i18n.js GROUPS), plus the legacy Payload group.
GROUPS = ["Identity", "Dimensions & Mass", "Mobility & Performance", "Terrain & Navigation Limits",
          "Power & Battery", "Charging & Docking", "Environment & Protection", "Sensors & Perception",
          "Compute & Software", "Connectivity & Interfaces", "Payload & Mounting", "Manipulation",
          "Actuation & Joints", "Safety & Compliance", "Controls & Operation", "Audio, Lights & HMI",
          "Transport & Storage", "Commercial", "Payload"]

VERIFICATION = {
    "official": "official — checked against a maker source",
    "unconfirmed": "unconfirmed — no maker source found yet",
    None: "not recorded",
}

# Availability and where to buy (issue #178). The values as the robot page words them.
ORDER_MODES = {
    "direct": "direct — the maker's own store",
    "distributor-only": "distributors only",
    "quote-only": "quote only",
    "pre-order": "pre-order",
    "research-program": "research programme",
}


def availability_rows(r, archive=None):
    """The record's `availability` block as Markdown lines. Only stored values are printed; nothing
    is inferred, and a record without the block prints nothing."""
    av = r.get("availability")
    if not av:
        return []
    rows = []
    if av.get("sold_in"):
        rows.append("Sold in (ISO 3166-1 alpha-2): " + ", ".join(av["sold_in"]))
    if av.get("ordering"):
        rows.append("Ordering: " + ORDER_MODES.get(av["ordering"], av["ordering"]))
    if av.get("support_regions"):
        rows.append("Support in: " + ", ".join(av["support_regions"]))
    for d in av.get("distributors") or []:
        rows.append("Distributor: %s (%s) %s" % (plain(d.get("name") or ""), d.get("country") or "",
                                                d.get("url") or ""))
    srcs = [av["source"]] if av.get("source") else list(av.get("sources") or [])
    for u in srcs:
        rows.append("Maker source: %s%s" % (link(u), archived(u, archive)))
    return rows


def interop_rows(r, archive=None):
    """The record's `interop` block (issue #187) as Markdown lines. Only stored values are printed —
    a protocol or an interface the maker does not state never appears — and a record without the block
    prints nothing."""
    it = r.get("interop")
    if not it:
        return []
    rows = []
    if it.get("fleet_protocols"):
        rows.append("Fleet protocols: " + ", ".join(it["fleet_protocols"]))
    if it.get("integration_interfaces"):
        rows.append("Integration interfaces: " + ", ".join(it["integration_interfaces"]))
    for u in ([it["source"]] if it.get("source") else list(it.get("sources") or [])):
        rows.append("Maker source: %s%s" % (link(u), archived(u, archive)))
    if it.get("note"):
        rows.append("Maker wording: " + plain(it["note"]))
    return rows


DOCK_TYPES = {"charging dock": "charging dock", "battery swap station": "battery swap station",
              "wireless charging": "wireless charging", "cable": "charging cable",
              "contact plate": "charging contact plate"}


def battery_rows(r):
    """The record's battery and charging fields (issue #192) as Markdown lines. Only stored values
    are printed; a value the maker does not state never appears, and nothing is inferred."""
    rows = []

    def put(label, value, unit=""):
        if value is None or value == "" or value == []:
            return
        if isinstance(value, bool):
            text = "yes" if value else "no"
        elif isinstance(value, (int, float)):
            text = number(value) + (" " + unit if unit else "")
        else:
            text = str(value)
        rows.append("%s: %s" % (label, text))

    put("Battery capacity (maker-stated)", r.get("battery_capacity_wh"), "Wh")
    put("Battery chemistry", r.get("battery_chemistry"))
    put("Swappable battery", r.get("battery_swappable"))
    put("Full charge time", r.get("charge_time_full_min"), "min")
    put("Auto-dock", r.get("auto_dock"))
    if r.get("dock_type"):
        rows.append("Dock type: " + DOCK_TYPES.get(r["dock_type"], r["dock_type"]))
    put("Opportunity charging", r.get("opportunity_charging"))
    if r.get("battery_certs"):
        rows.append("Battery certifications: " + ", ".join(r["battery_certs"]))
    return rows


def downloads_rows(r, archive=None):
    """The record's `downloads` list (issue #206) as Markdown lines: one per entry, with its type,
    language and label. Only stored entries are printed; nothing is inferred."""
    rows = []
    for d in r.get("downloads") or []:
        if not isinstance(d, dict) or not d.get("url"):
            continue
        kind = d.get("type") or "other"
        lang = d.get("lang") or ""
        tag = "%s%s" % (kind, (" · " + lang) if lang else "")
        rows.append("%s — %s%s" % (tag, link(d["url"], plain(d.get("label") or d["url"])),
                                     archived(d["url"], archive)))
    return rows


def lineage_rows(r, archive=None, names=None):
    """The record's product-lineage fields (issue #235) as Markdown lines. Only stored values are
    printed — the maker's own family name and the predecessor/successor links the maker's page
    states — and a record without them prints nothing. Nothing is inferred."""
    rows = []
    if r.get("product_family"):
        rows.append("Product family: " + plain(r["product_family"]))
    for key, label in (("predecessor_ids", "Predecessor"), ("successor_ids", "Successor")):
        ids = r.get(key) or []
        if ids:
            names = names or {}
            rows.append("%s: %s" % (label, ", ".join(
                "%s (%srobot.html?id=%s)" % (plain(names.get(i) or i), BASE, i) for i in ids)))
    if r.get("lineage_source"):
        rows.append("Maker source: %s%s" % (link(r["lineage_source"]), archived(r["lineage_source"], archive)))
    return rows


def downloads_bits(r):
    """The record's `downloads` list as short `type label — url` strings for llms-full.txt."""
    out = []
    for d in r.get("downloads") or []:
        if not isinstance(d, dict) or not d.get("url"):
            continue
        out.append("%s %s — %s" % (d.get("type") or "other", plain(d.get("label") or ""), d["url"]))
    return out


def load():
    data = json.load(open(os.path.join(ROOT, "data", "robots.json"), encoding="utf-8"))
    specs = {}
    for path in glob.glob(os.path.join(ROOT, "data", "specs", "*.json")):
        spec = json.load(open(path, encoding="utf-8"))
        specs[spec["id"]] = spec
    return data, specs


def load_archive():
    """data/archive.json (issue #167) as robot id -> {source URL: archive entry}. Only URLs that
    carry a Wayback snapshot are returned, so a missing key means no archived copy."""
    path = os.path.join(ROOT, "data", "archive.json")
    if not os.path.exists(path):
        return {}
    data = json.load(open(path, encoding="utf-8"))
    out = {}
    for rid, entry in data.items():
        if rid == "_meta" or not isinstance(entry, dict):
            continue
        m = {}
        for kind in ("sources", "documents"):
            for e in entry.get(kind) or []:
                if isinstance(e, dict) and e.get("url") and e.get("archive_url"):
                    m[e["url"]] = e
        out[rid] = m
    return out


def archived(url, archive):
    """The small \"archived copy\" link printed beside a source or document (issue #167)."""
    e = (archive or {}).get(url)
    return " · [archived copy](%s)" % e["archive_url"] if e else ""


def host(url):
    try:
        return urlparse(url).netloc.replace("www.", "") or url
    except ValueError:
        return url


def cell(value):
    """One table cell: no newlines, pipes escaped."""
    return re.sub(r"\s+", " ", str(value)).strip().replace("|", "\\|")


def link(url, text=None):
    return "[%s](%s)" % (cell(text if text else host(url)), url)


def number(value):
    if isinstance(value, bool):
        return "yes" if value else "no"
    if isinstance(value, float):
        value = int(value) if value.is_integer() else round(value, 4)
    return "{:,}".format(value) if isinstance(value, int) else str(value)


def plain(value):
    """A sentence on one line, safe inside a bullet."""
    return re.sub(r"\s+", " ", str(value)).strip()


def core_rows(r):
    """The record's own spec fields, in the order the site shows them. Absent values are left out."""
    rows = []

    def put(label, value, unit=""):
        if value is None or value == "" or value == []:
            return
        if isinstance(value, bool):
            text = "yes" if value else "no"
        elif isinstance(value, (int, float)):
            text = number(value) + (" " + unit if unit else "")
        else:
            text = str(value)
        rows.append((label, text))

    put("Length", r.get("length_mm"), "mm")
    put("Width", r.get("width_mm"), "mm")
    put("Height", r.get("height_mm"), "mm")
    put("Weight", r.get("weight_kg"), "kg")
    put("Payload", r.get("payload_kg"), "kg")
    if r.get("max_speed_mps") is not None:
        speed = number(r["max_speed_mps"])
        rows.append(("Max speed", "%s m/s (%s km/h)" % (speed, round(r["max_speed_mps"] * 3.6, 1))))
    put("Min speed", r.get("min_speed_mps"), "m/s")
    put("Wheel diameter", r.get("wheel_diameter_mm"), "mm")
    put("Wheels", r.get("wheel_count"))
    put("Degrees of freedom", r.get("dof"))
    put("Max slope", r.get("max_slope_deg"), "°")
    put("Max step height", r.get("max_step_height_mm"), "mm")
    if r.get("stairs"):
        rows.append(("Stairs", r["stairs"]))
    put("Max stair riser", r.get("stairs_max_riser_mm"), "mm")
    put("Min turning radius", r.get("min_turning_radius_mm"), "mm")
    put("Ground clearance", r.get("ground_clearance_mm"), "mm")
    put("Min door width", r.get("min_door_width_mm"), "mm")
    put("Runtime", r.get("runtime_h"), "h")
    put("Battery", r.get("battery_wh"), "Wh")
    put("IP rating", r.get("ip_rating"))
    if r.get("release_year"):
        rows.append(("Released", str(r["release_year"])))
    put("Status", r.get("status"))
    if r.get("price_usd") is not None:
        price = "US$" + number(r["price_usd"])
        if r.get("price_note"):
            price += " (%s)" % plain(r["price_note"])
        rows.append(("Price", price))
    elif r.get("price_note"):
        rows.append(("Price", plain(r["price_note"])))
    put("API", r.get("api_support"))
    put("SDK", r.get("sdk_available"))
    put("SDK name", r.get("sdk_name"))
    put("ROS", r.get("ros_support"))
    put("ROS 2", r.get("ros2_support"))
    put("ROS distributions", ", ".join(r.get("ros_distros") or []))
    put("SDK languages", ", ".join((r.get("sdk") or {}).get("languages") or []))
    sims = {"urdf": "URDF", "mjcf": "MJCF", "usd": "USD", "isaac": "Isaac Sim", "mujoco": "MuJoCo", "gazebo": "Gazebo"}
    put("Simulation models", ", ".join(sims[k] for k in (r.get("sim_models") or {}) if k in sims))
    put("API access", r.get("api_access"))
    put("On-board compute", r.get("onboard_compute"))
    put("Compute", r.get("compute_detail"))
    put("Sensors", ", ".join(r.get("sensors") or []))
    return rows


def spec_table(spec):
    """Full spec sheet grouped like the robot page: one row per published value, with its source."""
    groups = {}
    for s in spec.get("specs") or []:
        groups.setdefault(s.get("group") or "Other", []).append(s)
    order = [g for g in GROUPS if g in groups] + sorted(g for g in groups if g not in GROUPS)
    out = []
    for g in order:
        out.append("### " + g)
        out.append("")
        out.append("| Spec | Value | Note | Source |")
        out.append("|---|---|---|---|")
        for s in groups[g]:
            label = s.get("label") or s.get("key") or ""
            value = s.get("value")
            if isinstance(value, bool):
                value = "yes" if value else "no"
            elif isinstance(value, (int, float)):
                value = number(value)
            else:
                value = plain(value if value is not None else "")
            if s.get("unit") and str(s["unit"]).strip():
                value = (value + " " + str(s["unit"]).strip()).strip()
            note = plain(s.get("note") or "")
            source = ""
            if s.get("source"):
                source = link(s["source"])
                if s.get("ref"):
                    source += " · " + cell(s["ref"])
            out.append("| %s | %s | %s | %s |" % (cell(label), cell(value), cell(note), source))
        out.append("")
    return out


def robot_md(r, meta, spec, archive=None, names=None):
    out = []
    a = out.append
    a("# %s %s" % (r["manufacturer"], r["name"]))
    a("")
    if r.get("summary"):
        a("> " + plain(r["summary"]))
        a("")
    a("- Catalog page: %srobot.html?id=%s" % (BASE, r["id"]))
    a("- Structured data (schema.org Product, JSON-LD): %sjsonld/%s.json" % (BASE, r["id"]))
    if r.get("wikidata_qid"):
        a("- Wikidata: %s" % link("https://www.wikidata.org/wiki/" + r["wikidata_qid"], r["wikidata_qid"]))
    a("- Category: %s" % r["category"])
    if r.get("locomotion"):
        a("- Locomotion: %s" % r["locomotion"])
    a("- Manufacturer: %s%s" % (r["manufacturer"], " (%s)" % r["country"] if r.get("country") else ""))
    a("- Verification: %s" % VERIFICATION.get(r.get("verification"), r.get("verification")))
    if r.get("data_source"):
        a("- Data source: %s" % plain(r["data_source"]))
    a("")
    if r.get("misc_reason"):
        a("**Why Misc:** %s" % plain(r["misc_reason"]))
        a("")
        if r.get("original_category"):
            a("Listed by others as: %s" % plain(r["original_category"]))
            a("")

    a("## Core specs")
    a("")
    rows = core_rows(r)
    if rows:
        a("| Field | Value |")
        a("|---|---|")
        for label, value in rows:
            a("| %s | %s |" % (cell(label), cell(value)))
    else:
        a("No core field is published for this robot yet.")
    a("")
    a("Fields the maker does not publish are left out here — the catalog never fills a value by guess. "
      "Prices are list or starting prices where the maker states one.")
    a("")

    av_rows = availability_rows(r, archive)
    if av_rows:
        a("## Availability and where to buy")
        a("")
        for line in av_rows:
            a("- " + line)
        a("")
        a("Only what the maker's own site states: the countries it names a sales or support channel in, "
          "how it takes orders, and the distributors it lists. A country the maker does not name is "
          "never filled in.")
        a("")

    io_rows = interop_rows(r, archive)
    if io_rows:
        a("## Fleet interoperability")
        a("")
        for line in io_rows:
            a("- " + line)
        a("")
        a("Only a fleet interface standard or an integration interface the maker states is recorded here. "
          "Marketing wording such as 'open' is not read as VDA 5050 support, and a robot whose maker states "
          "nothing keeps no block.")
        a("")

    b_rows = battery_rows(r)
    if b_rows:
        a("## Battery and charging")
        a("")
        for line in b_rows:
            a("- " + line)
        a("")
        a("Only battery and charging values the maker states are recorded here. Capacity is in Wh, full "
          "charge time in minutes (upper bound of a stated range), and a value the maker does not state is "
          "left out rather than estimated. Nothing is scored or ranked.")
        a("")

    dl_rows = downloads_rows(r, archive)
    if dl_rows:
        a("## Official downloads")
        a("")
        for line in dl_rows:
            a("- " + line)
        a("")
        a("Only documents the maker publishes on its own site, documentation site or repository are "
          "listed here. A mirror, reseller or community copy is never linked, and a robot whose maker "
          "publishes none has no list rather than a guessed link.")
        a("")

    ln_rows = lineage_rows(r, archive, names)
    if ln_rows:
        a("## Product lineage")
        a("")
        for line in ln_rows:
            a("- " + line)
        a("")
        a("Only the maker's own product family name and the predecessor/successor models the maker's "
          "page states are recorded here; a relation the maker does not state is left out. Nothing is "
          "scored or ranked.")
        a("")

    if spec and spec.get("specs"):
        docs = spec.get("documents") or []
        a("## Full spec sheet")
        a("")
        header = "%d values" % len(spec["specs"])
        if docs:
            header += " from %d document%s" % (len(docs), "" if len(docs) == 1 else "s")
        if spec.get("checked"):
            header += ", checked against maker sources on %s" % spec["checked"]
        a(header + ".")
        a("")
        out.extend(spec_table(spec))
        if docs:
            a("## Documents")
            a("")
            for d in docs:
                if d.get("url"):
                    a("- %s%s" % (link(d["url"], d.get("title") or d["url"]), archived(d["url"], archive)))
            a("")
    else:
        a("## Full spec sheet")
        a("")
        a("The full spec sheet for this robot is still being researched; the catalog core fields above "
          "are every value recorded so far.")
        a("")

    if r.get("variants"):
        a("## Variants")
        a("")
        for v in r["variants"]:
            text = "- **%s**" % plain(v.get("name") or v.get("id") or "")
            if v.get("note"):
                text += " — " + plain(v["note"])
            if v.get("url"):
                text += " ([maker page](%s))" % v["url"]
            a(text)
        a("")

    if r.get("note"):
        a("## Notes")
        a("")
        a(plain(r["note"]))
        a("")

    a("## Sources")
    a("")
    official = r.get("official_url")
    listed = []
    if official:
        a("- Official page: %s%s" % (link(official), archived(official, archive)))
        listed.append(official)
    for url in r.get("sources") or []:
        if url not in listed:
            a("- %s%s" % (link(url), archived(url, archive)))
            listed.append(url)
    if not listed:
        a("- No source URL recorded for this robot yet.")
    if r.get("seen_on"):
        a("")
        a("Listed by these directories (discovery only, never used as a spec source):")
        a("")
        for s in r["seen_on"]:
            a("- %s" % link(s))
    a("")
    a("---")
    a("")
    a("*Robot Catalog — generated from data/robots.json (last merged %s). Source repository: %s*"
      % (meta.get("updated") or "unknown", REPO))
    a("")
    return "\n".join(out)


def load_usecases():
    """The use-case landing pages (issue #171), from data/usecases.json."""
    path = os.path.join(ROOT, "data", "usecases.json")
    if not os.path.exists(path):
        return []
    return json.load(open(path, encoding="utf-8")).get("usecases") or []


def use_case_count(robots, uc):
    """How many robots a use-case rule lists — the same rule the page is built from."""
    import build_usecases
    return len(build_usecases.matched(robots, uc))


def maker_entries(robots):
    """The maker profile pages (issue #174), from the same rule scripts/build_makers.py builds."""
    import build_makers
    return [e for e in build_makers.maker_entries(robots) if e["slug"]]


def atom_feed_counts(robots):
    """Recorded changes per category, capped at the scoped feed limit (issue #203)."""
    import build_feed
    events = build_feed.all_events(build_feed.robot_info(robots))
    out = {}
    for e in events:
        c = e.get("category")
        if c:
            out[c] = out.get(c, 0) + 1
    return {c: min(n, build_feed.SCOPED_LIMIT) for c, n in out.items()}


def short_summary(r, limit=110):
    s = plain(r.get("summary") or "")
    if len(s) <= limit:
        return s
    cut = s[:limit].rsplit(" ", 1)[0].rstrip(",;:")
    return cut + "…"


def build_llms(data, specs):
    robots = data["robots"]
    meta = data["meta"]
    cats = [c for c in CATS if any(r["category"] == c for r in robots)]
    makers = len({r["manufacturer"] for r in robots})
    official = sum(1 for r in robots if r.get("verification") == "official")
    with_specs = sum(1 for r in robots if specs.get(r["id"], {}).get("specs"))
    with_availability = sum(1 for r in robots if r.get("availability"))
    with_interop = sum(1 for r in robots if r.get("interop"))
    with_battery = sum(1 for r in robots if battery_rows(r))
    with_downloads = sum(1 for r in robots if downloads_bits(r))
    with_lineage = sum(1 for r in robots if r.get("product_family") or r.get("predecessor_ids") or r.get("successor_ids"))
    families = len({r.get("product_family") for r in robots if r.get("product_family")})
    with_wikidata = sum(1 for r in robots if r.get("wikidata_qid"))
    with_launch = sum(1 for r in robots if any(r.get(f) for f in ("announced_date", "preorder_open_date", "first_delivery_date", "ship_window")))
    wd_makers = 0
    try:
        wd_doc = json.load(open(os.path.join(ROOT, "data", "wikidata_makers.json"), encoding="utf-8"))
        wd_makers = len(wd_doc.get("makers") or {})
    except Exception:
        pass

    out = []
    a = out.append
    a("# Robot Catalog")
    a("")
    a("> Open catalog of %d mobile robots in %d categories — humanoids, quadrupeds, AMRs, AGVs, "
      "wheel-legged robots, delivery robots and development platforms — each with its published "
      "specs and the maker source behind every value." % (len(robots), len(cats)))
    a("")
    a("Robot Catalog is a static, bilingual (English/Korean) catalog of mobile robots by %d makers. "
      "Every value comes from the maker's own page, datasheet, manual, press release or lab paper and "
      "is linked on the robot's page; where the maker states nothing the field stays empty rather than "
      "being estimated. The catalog records published specs only — there is no scoring, no rating and "
      "no ranking." % makers)
    a("")
    a("- Robots: %d. %d records are verified against a maker source, %d carry a full spec sheet."
      % (len(robots), official, with_specs))
    a("- One page per robot: %srobot.html?id=<id>" % BASE)
    a("- One Markdown file per robot, with the full spec sheet and a source on every value: "
      "%smd/<id>.md" % BASE)
    a("- Structured data (schema.org JSON-LD): one Product per robot at %sjsonld/<id>.json — the same "
      "block the robot page injects, linked from the robot's Markdown file; a Dataset block on "
      "index.html and data.html; Organization and ItemList on each maker page." % BASE)
    a("- Data last merged: %s." % (meta.get("updated") or "unknown"))
    a("- Availability and where to buy: %d records state the countries the maker sells the robot in "
      "(ISO 3166-1 alpha-2), how a buyer can order it and the distributors the maker lists, each "
      "taken from a maker page; the mega table filters on it with ?avail=<country code>. The other "
      "records leave it empty because the maker states nothing." % with_availability)
    a("- Fleet interoperability: %d records state a standard fleet interface (VDA 5050, the MassRobotics "
      "AMR Interoperability Standard, OPC UA, Open-RMF) or the integration interfaces the maker publishes "
      "(REST API, MQTT, ROS 2, PLC I/O, a WMS connector), each taken from a maker page; the mega table "
      "filters on it with ?interop=<value> and interop.html groups the robots by protocol. A record whose "
      "maker states nothing keeps no block." % with_interop)
    a("- Battery and charging: %d records state at least one maker-sourced battery or charging value "
      "(maker-stated capacity, chemistry, swappable pack, full-charge time, auto-dock, dock type, "
      "opportunity charging, battery certifications); the mega table filters on swappable with "
      "?swappable=1|0 and auto-dock with ?auto-dock=1|0. A record whose maker states nothing keeps none."
      % with_battery)
    a("- Official downloads: %d records link maker-published documents — datasheets, manuals, CAD and "
      "simulation models (URDF, MJCF, USD, Isaac Lab), and SDKs. Every link is the maker's own site, "
      "documentation site or repository, and is also listed in the record's sources; the mega table "
      "filters on them with ?dl=has|<type>. A record whose maker publishes none has no list."
      % with_downloads)
    a("- Product lineage: %d records name the maker's own product family (%d families) and, where the "
      "maker's page states it, link the previous or next model (predecessor_ids / successor_ids, always "
      "reciprocal) with the maker page behind it. The robot page shows a Lineage strip only when a record "
      "carries one of these values, and the mega table filters on the family with ?family=<name>. A "
      "relation the maker does not state is left empty." % (with_lineage, families))
    a("- Wikidata linkage: %d robots carry a Wikidata item (the record field `wikidata_qid`) and "
      "%d maker names map to a Wikidata item in data/wikidata_makers.json; the JSON-LD Product "
      "sameAs lists the Wikidata URL. Identifiers only — no spec value comes from Wikidata — and a "
      "robot or maker whose match is not verified is left empty. data/wikidata_links.csv exports "
      "id,qid,maker_qid." % (with_wikidata, wd_makers))
    a("- Launch calendar: %d robots record a maker-stated launch milestone — announced date, "
      "pre-order open date, first delivery date or a shipping window — and each field carries its own "
      "maker source URL (announced_date_source, preorder_open_date_source, first_delivery_date_source, "
      "ship_window_source) that is also listed in the record's sources. launches.html and "
      "launches.ko.html group the future and recent milestones by month; a date the maker does not "
      "state stays empty and a shipping window stays text, never turned into a date."
      % with_launch)
    a("- To cite a spec, link the robot's page and the maker document printed next to the value in "
      "its Markdown file.")
    a("- Attribution: some humanoid prices and sales status come from HumanoidStore open data "
      "(CC BY 4.0, humanoidstore.co); the records that use it say so in their Markdown file.")
    a("")
    a("## Pages")
    a("")
    a("- [All robots](%sindex.html): every robot as a card, filterable by category and searchable by "
      "name or maker." % BASE)
    a("- [Korean market](%skorea.html): the robots from South Korean makers, with a Korean sales "
      "channel or with a Korean name, with counts and a link to each maker's page." % BASE)
    a("- [Mega table](%stable.html): every robot and every field in one sortable table, with CSV download."
      % BASE)
    a("- [Fleet interoperability](%sinterop.html): the AMR, AGV, delivery and platform records grouped by "
      "the fleet interface their maker states (VDA 5050, the MassRobotics AMR Interoperability Standard, "
      "OPC UA, Open-RMF) with the integration interfaces the maker publishes, and what counts as "
      "supported. A robot whose maker states nothing is listed apart, never assumed." % BASE)
    a("- [Will it fit?](%ssitefit.html): the catalog filtered by a site's door width, aisle width, "
      "lift car size, payload and ramp limits, with the clearance left as a plain number and robots "
      "whose maker publishes no value listed separately as cannot check." % BASE)
    a("- [Pipeline](%spipeline.html): the robots the catalog records as announced, in prototype or on "
      "pre-order, grouped by the release year the record states, with maker, category, the price "
      "only where the maker states one, and the source. A record that states no year is grouped as "
      "unspecified, never guessed." % BASE)
    a("- [Launch calendar](%slaunches.html): the robots whose maker states a launch milestone — "
      "announced date, pre-order open date, first delivery date or a shipping window — grouped by "
      "month, each with its maker source. A shipping window in the maker's own words is kept as text, "
      "never turned into a date; nothing is estimated or ranked. Calendar feed: %sdata/launches.ics · "
      "Atom feed: %slaunches.xml — Korean: %slaunches.ko.html" % (BASE, BASE, BASE, BASE))
    a("- [Dashboard](%sdashboard.html): speed, payload, wheel diameter, IP rating and feature coverage "
      "across the catalog." % BASE)
    a("- [All specs](%sspecs.html): every spec field in the catalog, with the robots that publish it."
      % BASE)
    a("- [Spec glossary](%sglossary.html): what every spec field means — the definition, the unit it is "
      "shown in, the usual measurement ambiguity and the maker-stated conditions kept in the record's "
      "note — plus how the catalog records a value and the standards it cites. Every spec label on a "
      "robot page links to its entry — Korean: %sglossary.ko.html" % (BASE, BASE))
    a("- [Robotics data flywheel](%sflywheel.html): seven approaches to building a robotics data "
      "flywheel (teleoperation, simulation, foundation models, shadow mode and fleet telemetry, human "
      "demonstration capture, web pretraining, active learning), each with its definition, flywheel "
      "construction, pros and cons, a comparison table, and an industry player map in which every "
      "claim links to a dated primary source — Korean: %sflywheel.ko.html" % (BASE, BASE))
    a("- [Scatter explorer](%sexplore.html): pick any two numeric record fields with at least 30 "
      "published values and plot every robot that publishes both as an inline SVG scatter coloured "
      "by category, with an accessible point table. A robot missing either value is counted as "
      "missing, never estimated; points are neutral — no scoring, no ranking and no trend line — "
      "Korean: %sexplore.ko.html" % (BASE, BASE))
    a("- [Owner cost worksheet](%sworksheet.html): enter your own ownership assumptions (years, "
      "shifts per day, electricity price, service contract %%, battery replacement interval) over "
      "ONE robot's published dated price, runtime and battery values; a plain arithmetic table "
      "with CSV export. A value the record lacks stays blank and is never imputed; no scoring, no "
      "ranking, no comparison between robots — Korean: %sworksheet.ko.html" % (BASE, BASE))
    a("- [Maker spec gaps](%smakers-gaps.html): every maker, alphabetically, with the 10 tracked core "
      "buyer fields (length, width, height, weight, payload, max speed, runtime, battery, IP rating, "
      "price) that are still empty on its records, the models missing each value, and an EN/KO "
      "confirmation request template a community member can send to the maker. A gap list only — "
      "no scoring or ranking — Korean: %smakers-gaps.ko.html" % (BASE, BASE))
    a("- [Data freshness](%sfreshness.html): when each record was last checked against a maker source, "
      "by age bucket per category, with the oldest records to re-check first — a work queue, not a ranking."
      % BASE)
    a("- [Recent changes](%schanges.html): the last 12 weeks of recorded changes, grouped by week and "
      "newest first — added robots, changed spec fields with old → new values and the source, status "
      "changes, and removed or moved records, each linking to the robot page. No scoring or ranking — "
      "Korean: %schanges.ko.html" % (BASE, BASE))
    a("- [Full catalog in one file](%sllms-full.txt): every robot's core specs and sources in a single "
      "text file." % BASE)
    a("- [Full spec sheets as JSON](%sdata/specs/): one file per robot, keyed by the same id."
      % BASE)
    a("")
    a("## Static JSON API")
    a("")
    a("Small read-only JSON files generated from the same records on every build (issue #197). "
      "Every file carries a content-hash `version`, `generated_date` and `data_version`, and stays "
      "under 1 MB. Values and source URLs pass through exactly as stored — no derived scores, no "
      "rankings, mobile robots only. A small category is one file with `robots`; a category whose "
      "single file would pass 1 MB is a small index (`paged: true`, `pages` with each page's URL, "
      "count and ids) and its records are in `<slug>-p1.json`, `<slug>-p2.json`, … each ~600 KB or "
      "less.")
    a("")
    a("- [API endpoint index](%sdata/api/index.json): every maker, category and spec-field endpoint "
      "with its count and URL." % BASE)
    a("- [OpenAPI 3.0 schema](%sdata/api/openapi.json): describes the files and their fields." % BASE)
    a("- Per manufacturer: %sdata/api/makers/<slug>.json — the maker's stored records, sorted by id."
      % BASE)
    a("- Per category: %sdata/api/categories/<slug>.json — the category's stored records, sorted by id "
      "(or, when the single file would pass 1 MB, a small index with `pages` and the records in "
      "<slug>-p1.json, <slug>-p2.json, … each ~600 KB or less)."
      % BASE)
    a("- Per spec field: %sdata/api/fields/<spec_key>.json — robot id, value, unit and source URL "
      "for every robot whose spec sheet stores that key." % BASE)
    a("- Per maker spec-gap report: %sdata/api/maker-gaps/<slug>.json — the 10 tracked buyer fields "
      "still empty across that maker's records, the models missing each, and a prefilled EN/KO "
      "confirmation request; %sdata/api/maker-gaps/index.json lists every maker alphabetically. "
      "Empty means the maker publishes no value." % (BASE, BASE))
    a("- [JSON Schema for a robot record](%sdata/schema/robot.schema.json): JSON Schema draft 2020-12 "
      "generated from the field registry — every record field and every full-spec key (the same keys "
      "as data/api/fields/) with type, unit, enum where the catalog has one, category applicability, and "
      "EN/KO label. Empty stays allowed on every field and unconfirmed records are valid; nothing is "
      "scored or ranked. Validation guide: %sdata/schema/README.md · Python client (standard library "
      "only): %sclients/python/robotcatalog.py — load(), get(id), filter(category=, min_payload_kg=)."
      % (BASE, BASE, BASE))
    a("- [ID aliases](%sdata/api/aliases.json) (also %sdata/aliases.json): old_id -> current_id for "
      "record ids that were renamed or merged into another record, so an old robot.html?id=, md/ or "
      "API link still opens the current record (with a moved-from notice). Open data/aliases.json "
      "in a browser to read the same map." % (BASE, BASE))
    a("")
    a("## ID aliases")
    a("")
    a("A record id that was renamed, merged into another record or kept as a variant now resolves "
      "to the current record: robot.html?id=<old_id> opens the current robot with a moved-from "
      "notice, and the shortlist, worksheet and scatter explorer resolve the same map. An id that "
      "is neither a record nor listed here still shows the not-found state. The map lives in "
      "%sdata/aliases.json and is published as %sdata/api/aliases.json." % (BASE, BASE))
    a("")
    _aliases_path = os.path.join(ROOT, "data", "aliases.json")
    try:
        _aliases = json.load(open(_aliases_path, encoding="utf-8")) if os.path.exists(_aliases_path) else {}
    except Exception:
        _aliases = {}
    if isinstance(_aliases, dict) and _aliases:
        for _old in sorted(_aliases):
            _new = _aliases[_old]
            a("- %s -> %s (%srobot.html?id=%s)" % (_old, _new, BASE, _new))
    else:
        a("- No aliases yet.")
    a("")
    a("## Parquet export")
    a("")
    a("Two Apache Parquet files for pandas, Polars and notebooks, built from the same records by "
      "scripts/build_parquet.py on every merge — no key and no authentication (issue #202). Empty "
      "values are omitted rather than filled with placeholders; each spec row keeps its source URL, "
      "and `official` is true only where the record is verified against a maker source. No values "
      "are added, scored or ranked.")
    a("")
    a("- [robots.parquet](%sdata/export/robots.parquet): one row per robot (%d rows) with the core "
      "columns." % (BASE, len(robots)))
    a("- [robot_specs.parquet](%sdata/export/robot_specs.parquet): long-form full-spec-sheet rows — "
      "robot_id, key, value, unit, source_url, official." % BASE)
    a("- [Hugging Face dataset card](%sdata/export/README.md): schema, licence (CC BY 4.0), update "
      "cadence, data rules and the GitHub Action that pushes the files to Hugging Face." % BASE)
    a("- pandas quickstart: [examples/load.py](%sexamples/load.py) and "
      "[docs/notebook.ipynb](%sdocs/notebook.ipynb)." % (REPO, REPO))
    a("## Atom feeds")
    a("")
    a("Atom 1.0 feeds of the changes the catalog records (issue #203), rebuilt on every merge from "
      "the same field-level history as feed.xml: each entry restates one recorded change with its "
      "date, old and new values, the robot page, the changelog entry and the source. A record whose "
      "verification is unconfirmed is labelled unconfirmed in its entries. No score, no ranking.")
    a("")
    a("- [Global change feed](%sfeed.xml): the latest 100 changes across the catalog." % BASE)
    a("- [Feed index](%sfeeds/index.json): every per-maker and per-category feed with its URL, page, "
      "latest date and entry count." % BASE)
    a("- Per maker: %sfeeds/maker/<slug>.xml — one feed for every maker with a profile page (the "
      "maker page slug), the latest 50 entries; each maker line below links its feed." % BASE)
    a("- Per category: %sfeeds/category/<slug>.xml — the latest 50 entries of one category (the "
      "data/api category slug)." % BASE)
    import build_api
    fc = atom_feed_counts(robots)
    for c in build_api.category_entries(robots):
        a("  - [%s](%sfeeds/category/%s.xml): %d changes recorded — page: %stable.html?cat=%s"
          % (c["category"], BASE, c["slug"], fc.get(c["category"], 0),
             BASE, c["category"].replace(" ", "%20")))
    use_cases = load_usecases()
    if use_cases:
        a("")
        a("## Use cases")
        a("")
        a("Static landing pages for the task a visitor arrives with. Each page lists every robot "
          "whose published specs match one plain-language rule, with the count, the rule in words, "
          "the maker source behind each value and the same filters in the mega table. Alphabetical, "
          "no score, no ranking. The Korean page is listed beside each English one.")
        a("")
        for uc in use_cases:
            n = use_case_count(robots, uc)
            a("- [%s](%suse/%s.html): %d robots — Korean: %suse/%s.ko.html"
              % (uc["title"]["en"], BASE, uc["slug"], n, BASE, uc["slug"]))
    maker_pages = maker_entries(robots)
    if maker_pages:
        a("")
        a("## Makers")
        a("")
        a("One page per manufacturer, built from the catalog's own records: the models the maker "
          "holds, each model's category, status, release year and published price, its Korean sales "
          "channels and the official page each record states. A maker with two or more models has a "
          "page of its own. Alphabetical, no score, no ranking. The Korean page is listed beside "
          "each English one.")
        a("")
        a("- [Makers index](%smaker/index.html): every maker with its model count — Korean: "
          "%smaker/index.ko.html" % (BASE, BASE))
        for e in maker_pages:
            a("- [%s](%smaker/%s.html): %d models — [Atom feed](%sfeeds/maker/%s.xml) — Korean: %smaker/%s.ko.html"
              % (e["name"], BASE, e["slug"], e["count"], BASE, e["slug"], BASE, e["slug"]))
    a("")
    a("## Robots")
    a("")
    for c in cats:
        group = sorted((r for r in robots if r["category"] == c),
                       key=lambda r: (r["manufacturer"].lower(), r["name"].lower()))
        a("### %s (%d)" % (c, len(group)))
        a("")
        for r in group:
            line = "- [%s %s](%smd/%s.md): %s" % (r["manufacturer"], r["name"], BASE, r["id"],
                                                   short_summary(r) or r["category"])
            a(line)
        a("")
    a("## Optional")
    a("")
    a("- [Data schema](%sdata/SCHEMA.md): what each record field means, and how unknown values are "
      "recorded." % BASE)
    a("- [Raw records](%sdata/robots.json): every robot as JSON — the file the site reads."
      % BASE)
    a("- [Wikidata links CSV](%sdata/wikidata_links.csv): id,qid,maker_qid — the robots and makers "
      "that match a Wikidata item (issue #250). Identifiers only; blank when no match is verified."
      % BASE)
    a("- [Re-verification queue](%sdata/stale_queue.json): every record in the order a verify agent "
      "should work it — never-dated records first, then the oldest check date (last_verified)."
      % BASE)
    a("- [Contributor and agent rules](%sAGENTS.md): scope, source rules and the per-issue workflow."
      % BASE)
    a("- [Changelog](%schangelog.html): what changed in the data and when." % BASE)
    a("")
    return "\n".join(out)


def build_llms_full(data, specs):
    robots = data["robots"]
    meta = data["meta"]
    cats = [c for c in CATS if any(r["category"] == c for r in robots)]
    out = []
    a = out.append
    a("# Robot Catalog — full catalog")
    a("")
    a("> Every robot in Robot Catalog (%d) with its core specs and sources, in one file. Values are as "
      "the maker publishes them; fields the maker does not publish are left out rather than estimated."
      % len(robots))
    a("")
    a("- Canonical site: %s" % BASE)
    a("- Index for agents: %sllms.txt" % BASE)
    a("- Per-robot Markdown with the full spec sheet and a source on every value: %smd/<id>.md" % BASE)
    a("- Generated from data/robots.json, last merged %s. No scoring, no ranking."
      % (meta.get("updated") or "unknown"))
    a("")
    for c in cats:
        group = sorted((r for r in robots if r["category"] == c),
                       key=lambda r: (r["manufacturer"].lower(), r["name"].lower()))
        a("## %s (%d)" % (c, len(group)))
        a("")
        for r in group:
            a("### %s %s" % (r["manufacturer"], r["name"]))
            a("")
            a("- id: `%s`" % r["id"])
            a("- Page: %srobot.html?id=%s" % (BASE, r["id"]))
            a("- Markdown: %smd/%s.md" % (BASE, r["id"]))
            facts = [r["category"]]
            if r.get("locomotion"):
                facts.append(r["locomotion"])
            if r.get("status"):
                facts.append(r["status"])
            if r.get("country"):
                facts.append(r["country"])
            if r.get("release_year"):
                facts.append("released %s" % r["release_year"])
            a("- " + " · ".join(facts))
            if r.get("summary"):
                a("- Summary: " + plain(r["summary"]))
            if r.get("wikidata_qid"):
                a("- Wikidata: %s — https://www.wikidata.org/wiki/%s" % (r["wikidata_qid"], r["wikidata_qid"]))
            rows = core_rows(r)
            if rows:
                a("- Specs: " + "; ".join("%s %s" % (label, value) for label, value in rows))
            bring = battery_rows(r)
            if bring:
                a("- Battery and charging: " + "; ".join(bring))
            dl_bits = downloads_bits(r)
            if dl_bits:
                a("- Official downloads: " + "; ".join(dl_bits))
            if r.get("product_family") or r.get("predecessor_ids") or r.get("successor_ids"):
                ln_bits = []
                if r.get("product_family"):
                    ln_bits.append("family " + plain(r["product_family"]))
                if r.get("predecessor_ids"):
                    ln_bits.append("predecessor " + ", ".join(r["predecessor_ids"]))
                if r.get("successor_ids"):
                    ln_bits.append("successor " + ", ".join(r["successor_ids"]))
                if r.get("lineage_source"):
                    ln_bits.append("source " + r["lineage_source"])
                a("- Product lineage: " + "; ".join(ln_bits))
            av = r.get("availability") or {}
            av_bits = []
            if av.get("sold_in"):
                av_bits.append("sold in " + ", ".join(av["sold_in"]))
            if av.get("ordering"):
                av_bits.append("ordering " + ORDER_MODES.get(av["ordering"], av["ordering"]))
            if av.get("support_regions"):
                av_bits.append("support in " + ", ".join(av["support_regions"]))
            if av.get("distributors"):
                av_bits.append("distributors " + ", ".join(
                    "%s (%s)" % (plain(d.get("name") or ""), d.get("country") or "")
                    for d in av["distributors"]))
            if av_bits:
                srcs = [av["source"]] if av.get("source") else list(av.get("sources") or [])
                a("- Availability: " + "; ".join(av_bits) + (" — " + ", ".join(srcs) if srcs else ""))
            sources = []
            if r.get("official_url"):
                sources.append(r["official_url"])
            sources += [s for s in (r.get("sources") or []) if s != r.get("official_url")]
            a("- Sources: " + (", ".join(sources) if sources else "none recorded"))
            a("")
    return "\n".join(out)


def write(path, text):
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    return len(text)


def main():
    data, specs = load()
    archive = load_archive()
    meta = {"updated": data["meta"].get("updated")}
    robots = data["robots"]

    md_dir = os.path.join(ROOT, "md")
    os.makedirs(md_dir, exist_ok=True)
    written = set()
    names = {r["id"]: "%s %s" % (r["manufacturer"], r["name"]) for r in robots}
    for r in robots:
        path = os.path.join(md_dir, r["id"] + ".md")
        write(path, robot_md(r, meta, specs.get(r["id"]), archive.get(r["id"]), names))
        written.add(r["id"] + ".md")
    # Drop Markdown for robots that no longer exist.
    removed = 0
    for name in os.listdir(md_dir):
        if name.endswith(".md") and name not in written:
            os.remove(os.path.join(md_dir, name))
            removed += 1

    llms = write(os.path.join(ROOT, "llms.txt"), build_llms(data, specs))
    full = write(os.path.join(ROOT, "llms-full.txt"), build_llms_full(data, specs))
    print("%d robots, %d spec sheets" % (len(robots), len(specs)))
    print("llms.txt: %d chars" % llms)
    print("llms-full.txt: %d chars" % full)
    print("md/: %d files%s" % (len(written), ", %d removed" % removed if removed else ""))


if __name__ == "__main__":
    main()
