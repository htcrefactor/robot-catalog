"""Shared definition of the open-data CSV (data/robots.csv).

Used by scripts/merge.py (which writes the file) and scripts/validate.py (which
checks that the committed file still matches data/parts/*.json).
"""

# Column order of data/robots.csv. Mirrors data/SCHEMA.md, so a field is named
# the same in the CSV and in the JSON records.
CSV_COLUMNS = [
    "id", "name", "manufacturer", "country", "category", "locomotion",
    "release_year", "status",
    "length_mm", "width_mm", "height_mm", "weight_kg", "payload_kg",
    "max_speed_mps", "min_speed_mps", "wheel_diameter_mm", "wheel_count",
    "dof", "runtime_h", "battery_wh",
    "battery_capacity_wh", "battery_chemistry", "battery_swappable", "charge_time_full_min",
    "auto_dock", "dock_type", "opportunity_charging", "battery_certs",
    "ip_rating",
    "max_slope_deg", "max_step_height_mm", "stairs", "stairs_max_riser_mm",
    "min_turning_radius_mm", "ground_clearance_mm", "min_door_width_mm", "terrain_source",
    "sold_in", "ordering", "distributors", "support_regions", "availability_source",
    "fleet_protocols", "integration_interfaces", "interop_source",
    "api_support", "sdk_available", "sdk_name", "onboard_compute",
    "compute_detail", "ros_support", "ros2_support", "ros_distros", "ros_source",
    "sdk_languages", "sdk_url", "sim_models", "api_access", "api_source",
    "has_downloads", "download_types", "downloads", "has_dev_assets", "dev_asset_types", "dev_assets", "sensors",
    "product_family", "predecessor_ids", "successor_ids", "lineage_source",
    "wikidata_qid",
    "announced_date", "preorder_open_date", "first_delivery_date", "ship_window",
    "price_usd", "price_note", "official_url", "summary",
    "sources", "verification", "last_verified", "data_source",
    "archive_url_count",
]


def csv_cell(v):
    """One record value as CSV text. Unknown (None) is an empty cell; booleans
    are true/false; lists keep their order, joined with '; '."""
    if v is None:
        return ""
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (list, tuple)):
        return "; ".join(str(x) for x in v)
    return str(v)


def archive_url_count(entry):
    """How many archived copies one robot has in data/archive.json (issue #167). Counts only
    entries that carry an archive_url, so a failed lookup never inflates the number."""
    if not isinstance(entry, dict):
        return 0
    n = 0
    for kind in ("sources", "documents"):
        for item in entry.get(kind) or []:
            if isinstance(item, dict) and item.get("archive_url"):
                n += 1
    return n


def availability_cells(record):
    """The `availability` block (issue #178) flattened into CSV columns. Only values the record
    carries are printed; a record without the block leaves every one of these cells empty."""
    av = record.get("availability") or {}
    dists = "; ".join(
        "%s (%s)" % (d.get("name", ""), d.get("country", ""))
        for d in av.get("distributors") or []
        if isinstance(d, dict)
    )
    src = av.get("source") or "; ".join(av.get("sources") or [])
    return {
        "sold_in": csv_cell(av.get("sold_in")),
        "ordering": csv_cell(av.get("ordering")),
        "distributors": csv_cell(dists or None),
        "support_regions": csv_cell(av.get("support_regions")),
        "availability_source": csv_cell(src or None),
    }


def software_cells(record):
    """The software-ecosystem fields (issue #186) flattened into CSV columns. `sdk_languages` reads the
    `sdk` object's languages, `sim_models` lists the official model formats the record carries (never
    a value it does not hold), and `ros_distros`/`api_access` print only what the maker states."""
    sdk = record.get("sdk") or {}
    sim = record.get("sim_models") or {}
    return {
        "sdk_languages": csv_cell(sdk.get("languages") or None),
        "sdk_url": csv_cell(sdk.get("url")),
        "sim_models": csv_cell(list(sim.keys()) or None),
        "ros_distros": csv_cell(record.get("ros_distros") or None),
        "ros_source": csv_cell(record.get("ros_source")),
        "api_access": csv_cell(record.get("api_access")),
        "api_source": csv_cell(record.get("api_source")),
    }


DOWNLOAD_TYPES = ["datasheet", "manual", "cad", "urdf", "mjcf", "sdk", "other"]
DEV_ASSET_TYPES = ["urdf", "mjcf", "usd", "ros2", "sdk", "docs"]


def dev_assets_cells(record):
    """The `dev_assets` list (issue #277) flattened into CSV columns: whether the record carries any
    maker-official simulation model or developer asset, the asset kinds in the schema's order, and
    one `type|url|source_url` entry per asset."""
    das = [d for d in (record.get("dev_assets") or []) if isinstance(d, dict) and d.get("url")]
    types = [t for t in DEV_ASSET_TYPES if any(d.get("type") == t for d in das)]
    entries = ["%s|%s|%s" % (d.get("type", ""), d.get("url", ""), d.get("source_url", "")) for d in das]
    return {
        "has_dev_assets": "true" if das else "false",
        "dev_asset_types": csv_cell(types or None),
        "dev_assets": csv_cell(entries or None),
    }


def downloads_cells(record):
    """The `downloads` list (issue #206) flattened into CSV columns: whether the record carries any
    maker download, the document kinds in the schema's order, and one `type|lang|label|url` entry
    per download (the label carries no semicolons or newlines, as the catalog writes it)."""
    dls = [d for d in (record.get("downloads") or []) if isinstance(d, dict) and d.get("url")]
    types = [t for t in DOWNLOAD_TYPES if any(d.get("type") == t for d in dls)]
    entries = ["%s|%s|%s|%s" % (d.get("type", ""), d.get("lang", ""), d.get("label", ""), d.get("url", ""))
               for d in dls]
    return {
        "has_downloads": "true" if dls else "false",
        "download_types": csv_cell(types or None),
        "downloads": csv_cell(entries or None),
    }


def interop_cells(record):
    """The `interop` block (issue #187) flattened into CSV columns: the fleet protocols and the
    integration interfaces the maker states, and the maker page behind them."""
    it = record.get("interop") or {}
    src = it.get("source") or "; ".join(it.get("sources") or [])
    return {
        "fleet_protocols": csv_cell(it.get("fleet_protocols")),
        "integration_interfaces": csv_cell(it.get("integration_interfaces")),
        "interop_source": csv_cell(src or None),
    }


def csv_row(record, archive_count=None):
    """One record as a CSV row, in CSV_COLUMNS order. `archive_count` fills the last column, the
    number of archived copies the record has in data/archive.json (0 when none or unknown)."""
    avail = availability_cells(record)
    soft = software_cells(record)
    interop = interop_cells(record)
    dls = downloads_cells(record)
    das = dev_assets_cells(record)
    cells = dict(avail)
    cells.update(soft)
    cells.update(interop)
    cells.update(dls)
    cells.update(das)
    row = [cells[k] if k in cells else csv_cell(record.get(k)) for k in CSV_COLUMNS if k != "archive_url_count"]
    row.append(csv_cell(archive_count or 0))
    return row
