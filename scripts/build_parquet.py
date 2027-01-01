#!/usr/bin/env python3
"""Build the Parquet export and the files behind the Hugging Face dataset card (issue #202).

Writes, from data/robots.json and data/specs/*.json only (it takes no clock of its own):

  data/export/robots.parquet       one row per robot — the same count as data/robots.json — with the
                                   core columns (identity, classification, physical, mobility, power,
                                   software, price, provenance)
  data/export/robot_specs.parquet  long-form full-spec-sheet rows: robot_id, key, value, unit,
                                   source_url, official (plus label, group, note, ref, verification
                                   and typed value_num / value_bool mirrors of `value`)

Rows and columns are passed through as stored: nothing is derived, normalised, scored or ranked.
A value a record does not carry is null (never a placeholder), and a full-spec row is written only
where the spec sheet stores a non-empty value. `official` is true only when the record's
`verification` is "official"; the `verification` column keeps the record's own value ("official",
"unconfirmed", or null when unchecked) so the three states stay apart. Every spec row keeps its
stored source URL, unit, note and ref.

PyArrow writes the files (and scripts/test_parquet.py needs it):

    pip install -r scripts/requirements.txt

scripts/validate.py never imports PyArrow: it reads the Parquet footer (row count, column names and
key-value metadata) with the small pure-Python thrift reader below, so CI keeps working without the
package. merge.py calls write_all() on every merge, so the export is regenerated with the catalog
and is never edited by hand. data/export/README.md is the Hugging Face dataset card (edited by hand).
"""
import glob
import hashlib
import json
import os
import struct
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://htcrefactor.github.io/robot-catalog/"
EXPORT_DIR = os.path.join("data", "export")
ROBOTS_FILE = "robots.parquet"
SPECS_FILE = "robot_specs.parquet"
CARD_FILE = "README.md"

# Core columns of robots.parquet, in order: (record field, kind).
# Kinds: string, float, int, bool, bool_text, list (list<string>). An absent value is null.
# bool_text is for the two fields whose older records store free text beside true/false
# (onboard_compute, ros_support): the value is kept as stored — "true"/"false" or the text — so no
# record is recast or dropped (data/robots.json holds both kinds, like data/robots.csv).
CORE_COLUMNS = [
    ("id", "string"), ("name", "string"), ("name_ko", "string"),
    ("manufacturer", "string"), ("manufacturer_ko", "string"), ("country", "string"),
    ("category", "string"), ("locomotion", "string"), ("release_year", "int"), ("status", "string"),
    ("length_mm", "float"), ("width_mm", "float"), ("height_mm", "float"), ("weight_kg", "float"),
    ("payload_kg", "float"), ("max_speed_mps", "float"), ("min_speed_mps", "float"),
    ("wheel_diameter_mm", "float"), ("wheel_count", "int"), ("dof", "int"),
    ("runtime_h", "float"), ("battery_wh", "float"), ("battery_capacity_wh", "float"),
    ("battery_chemistry", "string"), ("battery_swappable", "bool"), ("charge_time_full_min", "float"),
    ("auto_dock", "bool"), ("dock_type", "string"), ("opportunity_charging", "bool"), ("ip_rating", "string"),
    ("max_slope_deg", "float"), ("max_step_height_mm", "float"), ("stairs", "string"),
    ("stairs_max_riser_mm", "float"), ("min_turning_radius_mm", "float"), ("ground_clearance_mm", "float"),
    ("min_door_width_mm", "float"),
    ("api_support", "bool"), ("sdk_available", "bool"), ("sdk_name", "string"), ("onboard_compute", "bool_text"),
    ("compute_detail", "string"), ("compute_soc", "string"), ("compute_tops", "float"),
    ("compute_memory_gb", "float"), ("ros_support", "bool_text"), ("ros2_support", "bool"),
    ("api_access", "string"),
    ("has_downloads", "bool"), ("download_types", "list"), ("downloads", "list"),
    ("has_dev_assets", "bool"), ("dev_asset_types", "list"), ("dev_assets", "list"),
    ("product_family", "string"), ("predecessor_ids", "list"), ("successor_ids", "list"),
    ("lineage_source", "string"),
    ("wikidata_qid", "string"), ("maker_wikidata_qid", "string"),
    ("announced_date", "string"), ("preorder_open_date", "string"), ("first_delivery_date", "string"),
    ("ship_window", "string"),
    ("sensors", "list"), ("certifications", "list"), ("safety_standards", "list"), ("ros_distros", "list"),
    ("price_usd", "float"), ("price_note", "string"), ("official_url", "string"), ("summary", "string"),
    ("verification", "string"), ("last_verified", "string"), ("sources", "list"),
]

# Columns of robot_specs.parquet, in order (all required by the issue are present):
# robot_id, key, value, unit, source_url, official.
SPEC_COLUMNS = [
    ("robot_id", "string"), ("key", "string"), ("label", "string"), ("group", "string"),
    ("value", "string"), ("value_num", "float"), ("value_bool", "bool"),
    ("unit", "string"), ("source_url", "string"), ("official", "bool"), ("verification", "string"),
    ("note", "string"), ("ref", "string"),
]

# Key-value metadata written into both Parquet files (and checked by validate.py).
META_VERSION = "robot_catalog_version"
META_UPDATED = "robot_catalog_updated"
META_COUNT = "robot_catalog_count"
META_SPEC_ROWS = "robot_catalog_spec_rows"
META_HASH = "robot_catalog_export_hash"
META_LICENSE = "robot_catalog_license"
META_HOMEPAGE = "robot_catalog_homepage"

# Every string data.html needs for the Parquet panel, in both languages (assets/i18n.js).
REQUIRED_I18N = ["data_parquet_h", "data_parquet_sub", "data_parquet_robots", "data_parquet_specs",
                 "data_parquet_card", "data_parquet_py", "data_parquet_note"]

# The three README.md checks docs need before the card is pushed to Hugging Face (the owner creates
# the dataset repo and the token; no secret lives in the repository).
README_MARKERS = [
    ("license: cc-by-4.0", "Hugging Face frontmatter licence"),
    ("robots.parquet", "robots.parquet schema"),
    ("robot_specs.parquet", "robot_specs.parquet schema"),
    ("CC BY 4.0", "licence section"),
    ("Update cadence", "update cadence section"),
    ("Data rules", "data rules section"),
    ("HF_TOKEN", "GitHub Action push snippet using the HF_TOKEN secret"),
    ("huggingface_hub", "the push CLI install"),
    ("secrets.", "the workflow reads the token from a secret"),
]


def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def load_specs(root=ROOT):
    """data/specs/<id>.json by robot id."""
    out = {}
    for path in sorted(glob.glob(os.path.join(root, "data", "specs", "*.json"))):
        d = load_json(path)
        out[d["id"]] = d
    return out


def load_inputs(root=ROOT):
    robots_data = load_json(os.path.join(root, "data", "robots.json"))
    specs = load_specs(root)
    ids = {r["id"] for r in robots_data["robots"]}
    specs = {rid: d for rid, d in specs.items() if rid in ids}
    return robots_data, specs


def _opt_text(v):
    """Stored text as-is; empty string and None become null (no placeholder)."""
    if v is None:
        return None
    if isinstance(v, str):
        return v if v.strip() else None
    return str(v)


def _convert(rid, column, kind, value):
    """One stored record value in its Parquet type; absent is None. Fails loudly on a type the
    schema does not expect instead of silently dropping or stringifying it."""
    if value is None or value == "" or value == []:
        return None
    if kind == "string":
        if isinstance(value, str):
            return value
        raise ValueError("%s.%s: expected text, got %r" % (rid, column, value))
    if kind == "bool":
        if isinstance(value, bool):
            return value
        raise ValueError("%s.%s: expected true/false, got %r" % (rid, column, value))
    if kind == "bool_text":
        if isinstance(value, bool):
            return "true" if value else "false"
        if isinstance(value, str):
            return value
        raise ValueError("%s.%s: expected true/false or stored text, got %r" % (rid, column, value))
    if kind == "float":
        if isinstance(value, (int, float)) and not isinstance(value, bool):
            return float(value)
        raise ValueError("%s.%s: expected a number, got %r" % (rid, column, value))
    if kind == "int":
        if isinstance(value, int) and not isinstance(value, bool):
            return value
        raise ValueError("%s.%s: expected an integer, got %r" % (rid, column, value))
    if kind == "list":
        if isinstance(value, list):
            return [x if isinstance(x, str) else str(x) for x in value]
        raise ValueError("%s.%s: expected a list, got %r" % (rid, column, value))
    raise ValueError("unknown column kind %r" % kind)


def value_text(v):
    """The stored spec value as text, as the JSON holds it: true/false, 66, 8.0, -20 to 45."""
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, int):
        return str(v)
    if isinstance(v, float):
        return repr(v)
    return str(v)


DOWNLOAD_TYPES = ["datasheet", "manual", "cad", "urdf", "mjcf", "sdk", "other"]
DEV_ASSET_TYPES = ["urdf", "mjcf", "usd", "ros2", "sdk", "docs"]


def dev_assets_values(r):
    """The `dev_assets` list (issue #277) flattened for the core columns: whether the record carries
    any maker-official simulation model or developer asset, the asset kinds in the schema's order,
    and one `type|url|source_url` string per asset. A record without the list gives false and nulls."""
    das = [d for d in (r.get("dev_assets") or []) if isinstance(d, dict) and d.get("url")]
    types = [t for t in DEV_ASSET_TYPES if any(d.get("type") == t for d in das)]
    entries = ["%s|%s|%s" % (d.get("type", ""), d.get("url", ""), d.get("source_url", "")) for d in das]
    return {"has_dev_assets": bool(das), "dev_asset_types": types or None, "dev_assets": entries or None}



def download_values(r):
    """The `downloads` list (issue #206) flattened for the core columns: whether the record carries
    any maker download, the document kinds in the schema's order, and one `type|lang|label|url`
    string per download. A record without the list gives false and nulls, never an empty placeholder."""
    dls = [d for d in (r.get("downloads") or []) if isinstance(d, dict) and d.get("url")]
    types = [t for t in DOWNLOAD_TYPES if any(d.get("type") == t for d in dls)]
    entries = ["%s|%s|%s|%s" % (d.get("type", ""), d.get("lang", ""), d.get("label", ""), d.get("url", ""))
               for d in dls]
    return {"has_downloads": bool(dls), "download_types": types or None, "downloads": entries or None}


def load_wikidata_makers(root=ROOT):
    """manufacturer name -> Wikidata QID from data/wikidata_makers.json (issue #250)."""
    path = os.path.join(root, "data", "wikidata_makers.json")
    if not os.path.exists(path):
        return {}
    try:
        doc = load_json(path)
    except Exception:
        return {}
    return {name: e.get("wikidata_qid") for name, e in (doc.get("makers") or {}).items()
            if isinstance(e, dict) and isinstance(e.get("wikidata_qid"), str)}


def core_rows(robots, maker_qids=None):
    """robots.parquet rows: one per robot, sorted by id (a join key, not a ranking).

    `maker_wikidata_qid` is the Wikidata item of the robot's manufacturer from
    data/wikidata_makers.json (issue #250); it is an identifier only and empty when unmapped.
    """
    if maker_qids is None:
        maker_qids = load_wikidata_makers()
    rows = []
    for r in sorted(robots, key=lambda x: x.get("id") or ""):
        rid = r.get("id")
        row = {}
        derived = download_values(r)
        derived.update(dev_assets_values(r))
        derived["maker_wikidata_qid"] = maker_qids.get(r.get("manufacturer"))
        for column, kind in CORE_COLUMNS:
            value = derived[column] if column in derived else r.get(column)
            row[column] = _convert(rid, column, kind, value)
        rows.append(row)
    return rows


def spec_rows(robots, specs):
    """robot_specs.parquet rows: every non-empty stored full-spec-sheet value of a catalog robot,
    grouped by robot id (sorted) and in the spec sheet's own row order.

    A row whose value is null, empty or only whitespace is left out (no placeholders). `official` is
    true only when the record's verification is "official"; `verification` keeps the stored tri-state.
    """
    rows = []
    for r in sorted(robots, key=lambda x: x.get("id") or ""):
        rid = r["id"]
        spec = specs.get(rid) or {}
        verification = r.get("verification")
        if verification not in ("official", "unconfirmed"):
            verification = None
        official = verification == "official"
        for s in spec.get("specs") or []:
            if not isinstance(s, dict):
                continue
            key = s.get("key")
            value = s.get("value")
            if not key or value is None:
                continue
            if isinstance(value, str) and not value.strip():
                continue
            is_num = isinstance(value, (int, float)) and not isinstance(value, bool)
            rows.append({
                "robot_id": rid,
                "key": str(key),
                "label": _opt_text(s.get("label")),
                "group": _opt_text(s.get("group")),
                "value": value_text(value),
                "value_num": float(value) if is_num else None,
                "value_bool": value if isinstance(value, bool) else None,
                "unit": _opt_text(s.get("unit")),
                "source_url": _opt_text(s.get("source")),
                "official": official,
                "verification": verification,
                "note": _opt_text(s.get("note")),
                "ref": _opt_text(s.get("ref")),
            })
    return rows


def export_hash(core, specs_long):
    """Content hash of the two row sets (16 hex chars). Written into the Parquet metadata so
    validate.py can tell, without PyArrow, that the committed files match the current data."""
    h = hashlib.sha256()
    for part in (core, specs_long):
        h.update(json.dumps(part, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8"))
    return h.hexdigest()[:16]


def _metadata(robots_data, n_spec_rows, digest):
    meta = robots_data.get("meta") or {}
    return {
        META_VERSION: str(meta.get("version", "")),
        META_UPDATED: str(meta.get("updated", "")),
        META_COUNT: str(len(robots_data["robots"])),
        META_SPEC_ROWS: str(n_spec_rows),
        META_HASH: digest,
        META_LICENSE: str(meta.get("license", "CC BY 4.0")),
        META_HOMEPAGE: str(meta.get("homepage", BASE + "data.html")),
    }


def _import_pyarrow():
    try:
        import pyarrow as pa
        import pyarrow.parquet as pq
    except ImportError as e:  # pragma: no cover - environment without the build dependency
        raise RuntimeError(
            "PyArrow is needed to write data/export/*.parquet: pip install -r scripts/requirements.txt"
        ) from e
    return pa, pq


def _arrow_type(pa, kind):
    return {"string": pa.string(), "float": pa.float64(), "int": pa.int64(),
            "bool": pa.bool_(), "bool_text": pa.string(), "list": pa.list_(pa.string())}[kind]


def _table(pa, columns, rows, metadata):
    fields = [pa.field(name, _arrow_type(pa, kind)) for name, kind in columns]
    arrays = [pa.array([row.get(name) for row in rows], type=field.type) for name, field in zip([c[0] for c in columns], fields)]
    schema = pa.schema(fields, metadata={k.encode("utf-8"): v.encode("utf-8") for k, v in metadata.items()})
    return pa.Table.from_arrays(arrays, schema=schema)


def table_bytes(pa, pq, table):
    """Deterministic Parquet bytes (same table -> same bytes; no clock, no random ids)."""
    sink = pa.BufferOutputStream()
    pq.write_table(table, sink, compression="snappy", version="2.6")
    return sink.getvalue().to_pybytes()


def build_all(robots_data, specs, maker_qids=None):
    """(robots.parquet bytes, robot_specs.parquet bytes, stats) as a fresh build."""
    pa, pq = _import_pyarrow()
    robots = robots_data["robots"]
    core = core_rows(robots, maker_qids)
    long_rows = spec_rows(robots, specs)
    digest = export_hash(core, long_rows)
    meta = _metadata(robots_data, len(long_rows), digest)
    rt = _table(pa, CORE_COLUMNS, core, meta)
    st = _table(pa, SPEC_COLUMNS, long_rows, meta)
    rb = table_bytes(pa, pq, rt)
    sb = table_bytes(pa, pq, st)
    stats = {
        "robots_rows": len(core), "robots_bytes": len(rb),
        "specs_rows": len(long_rows), "specs_bytes": len(sb),
        "spec_robots": len({row["robot_id"] for row in long_rows}),
        "hash": digest, "version": meta[META_VERSION],
    }
    return rb, sb, stats


def write_all(root=ROOT):
    """Write both Parquet files under data/export/ (atomically). Returns stats."""
    robots_data, specs = load_inputs(root)
    rb, sb, stats = build_all(robots_data, specs, load_wikidata_makers(root))
    out_dir = os.path.join(root, EXPORT_DIR)
    os.makedirs(out_dir, exist_ok=True)
    for name, data in ((ROBOTS_FILE, rb), (SPECS_FILE, sb)):
        path = os.path.join(out_dir, name)
        tmp = path + ".tmp"
        with open(tmp, "wb") as f:
            f.write(data)
        os.replace(tmp, path)
    return stats


# ---------------------------------------------------------------------------------------------
# Pure-Python Parquet footer reader (Thrift compact protocol), so scripts/validate.py can check the
# export in CI without installing PyArrow. It reads only FileMetaData: num_rows, the top-level
# column names in the schema, created_by and the key-value metadata.

_T_STOP, _T_TRUE, _T_FALSE, _T_BYTE = 0, 1, 2, 3
_T_I16, _T_I32, _T_I64, _T_DOUBLE = 4, 5, 6, 7
_T_BINARY, _T_LIST, _T_SET, _T_MAP, _T_STRUCT = 8, 9, 10, 11, 12


class _ThriftReader:
    def __init__(self, buf):
        self.b = buf
        self.i = 0

    def _byte(self):
        if self.i >= len(self.b):
            raise ValueError("unexpected end of thrift data")
        v = self.b[self.i]
        self.i += 1
        return v

    def _varint(self):
        result = 0
        shift = 0
        while True:
            c = self._byte()
            result |= (c & 0x7F) << shift
            if not (c & 0x80):
                return result
            shift += 7
            if shift > 70:
                raise ValueError("thrift varint too long")

    def _zigzag(self):
        n = self._varint()
        return (n >> 1) ^ -(n & 1)

    def _binary(self):
        n = self._varint()
        raw = self.b[self.i:self.i + n]
        if len(raw) != n:
            raise ValueError("truncated thrift binary")
        self.i += n
        return raw.decode("utf-8", "replace")

    def _value(self, t):
        if t == _T_TRUE:
            return True
        if t == _T_FALSE:
            return False
        if t == _T_BYTE:
            v = self._byte()
            return v - 256 if v > 127 else v
        if t in (_T_I16, _T_I32, _T_I64):
            return self._zigzag()
        if t == _T_DOUBLE:
            if self.i + 8 > len(self.b):
                raise ValueError("truncated thrift double")
            v = struct.unpack_from("<d", self.b, self.i)[0]
            self.i += 8
            return v
        if t == _T_BINARY:
            return self._binary()
        if t in (_T_LIST, _T_SET):
            return self._list()
        if t == _T_MAP:
            return self._map()
        if t == _T_STRUCT:
            return self._struct()
        raise ValueError("unknown thrift compact type %r" % t)

    def _list(self):
        h = self._byte()
        size = (h >> 4) & 0x0F
        etype = h & 0x0F
        if size == 15:
            size = self._varint()
        if etype in (_T_TRUE, _T_FALSE):
            # collection booleans: one byte each (1 true, 2 false)
            return [self._byte() == _T_TRUE for _ in range(size)]
        return [self._value(etype) for _ in range(size)]

    def _map(self):
        size = self._varint()
        if size == 0:
            return {}
        kv = self._byte()
        kt, vt = (kv >> 4) & 0x0F, kv & 0x0F
        out = {}
        for _ in range(size):
            k = self._value(kt)
            out[str(k)] = self._value(vt)
        return out

    def _struct(self):
        out = {}
        last = 0
        while True:
            h = self._byte()
            if h == 0:
                break
            t = h & 0x0F
            delta = (h >> 4) & 0x0F
            fid = last + delta if delta else self._zigzag()
            last = fid
            if t == _T_TRUE:
                out[fid] = True
            elif t == _T_FALSE:
                out[fid] = False
            else:
                out[fid] = self._value(t)
        return out


def _subtree_size(elems, i):
    children = elems[i].get(5) or 0
    j = i + 1
    for _ in range(children):
        j += _subtree_size(elems, j)
    return j - i


def parquet_footer(path):
    """Read a Parquet file's footer (FileMetaData) without PyArrow.

    Returns {num_rows, columns (top-level schema names in order), metadata (key-value pairs),
    created_by}. Raises ValueError for anything that is not a Parquet file with a readable footer.
    """
    with open(path, "rb") as f:
        raw = f.read()
    if len(raw) < 12 or raw[:4] != b"PAR1" or raw[-4:] != b"PAR1":
        raise ValueError("not a Parquet file (PAR1 magic missing)")
    length = struct.unpack_from("<I", raw, len(raw) - 8)[0]
    start = len(raw) - 8 - length
    if length <= 0 or start < 4:
        raise ValueError("bad Parquet footer length")
    meta = _ThriftReader(raw[start:len(raw) - 8])._struct()
    num_rows = meta.get(3)
    if not isinstance(num_rows, int):
        raise ValueError("Parquet footer has no num_rows")
    elems = meta.get(2) or []
    columns = []
    if elems:
        # SchemaElement: 4 name, 5 num_children; element 0 is the root group.
        root_children = elems[0].get(5) or 0
        i = 1
        for _ in range(root_children):
            if i >= len(elems):
                break
            columns.append(elems[i].get(4))
            i += _subtree_size(elems, i)
    kv = {}
    for item in meta.get(5) or []:
        # KeyValue: 1 key, 2 value
        if isinstance(item, dict) and item.get(1):
            kv[item[1]] = item.get(2) or ""
    return {"num_rows": num_rows, "columns": columns, "metadata": kv, "created_by": meta.get(6)}


def check(root=ROOT):
    """Validation for scripts/validate.py (issue #202). No PyArrow needed.

    Fails when either Parquet file is missing, unreadable, missing a column or holding an unexpected
    one, when data/export/robots.parquet's row count differs from data/robots.json (the issue's
    acceptance criterion), when robot_specs.parquet's row count differs from the non-empty spec rows
    the spec sheets hold, or when the export was built from other data (metadata version / count /
    content hash). Also checks the dataset card, data.html, llms.txt, i18n strings in EN and KO, and
    the quickstart examples.
    """
    err = []
    robots_path = os.path.join(root, "data", "robots.json")
    if not os.path.exists(robots_path):
        return ["data/robots.json is missing"]
    try:
        robots_data = load_json(robots_path)
        specs = load_specs(root)
    except Exception as e:
        return ["data/export: could not read the inputs (%s)" % e]
    robots = robots_data.get("robots") or []
    meta = robots_data.get("meta") or {}
    ids = {r.get("id") for r in robots}
    specs = {rid: d for rid, d in specs.items() if rid in ids}
    try:
        core = core_rows(robots, load_wikidata_makers(root))
        long_rows = spec_rows(robots, specs)
    except Exception as e:
        return ["data/export: could not build the expected rows (%s)" % e]
    digest = export_hash(core, long_rows)

    export_dir = os.path.join(root, EXPORT_DIR)
    jobs = (
        (ROBOTS_FILE, len(robots), [c for c, _ in CORE_COLUMNS], "data/robots.json"),
        (SPECS_FILE, len(long_rows), [c for c, _ in SPEC_COLUMNS], "data/specs/*.json"),
    )
    for name, want_rows, want_cols, source in jobs:
        path = os.path.join(export_dir, name)
        if not os.path.exists(path):
            err.append("data/export/%s is missing: run python3 scripts/build_parquet.py" % name)
            continue
        try:
            foot = parquet_footer(path)
        except Exception as e:
            err.append("data/export/%s: cannot read the Parquet footer (%s): run python3 scripts/build_parquet.py"
                       % (name, e))
            continue
        if foot["num_rows"] != want_rows:
            err.append("data/export/%s has %d rows but %s holds %d: run python3 scripts/build_parquet.py"
                       % (name, foot["num_rows"], source, want_rows))
        if name == ROBOTS_FILE and foot["num_rows"] != meta.get("count"):
            err.append("data/export/%s has %d rows but data/robots.json meta.count is %r: run python3 scripts/build_parquet.py"
                       % (name, foot["num_rows"], meta.get("count")))
        missing = [c for c in want_cols if c not in foot["columns"]]
        if missing:
            err.append("data/export/%s is missing column(s) %s: run python3 scripts/build_parquet.py"
                       % (name, ", ".join(missing)))
        extra = [c for c in foot["columns"] if c not in want_cols]
        if extra:
            err.append("data/export/%s has column(s) the build does not write (%s): run python3 scripts/build_parquet.py"
                       % (name, ", ".join(extra)))
        kv = foot["metadata"]
        if kv.get(META_VERSION) != str(meta.get("version", "")):
            err.append("data/export/%s was built from catalog version %r, not the current %r: run python3 scripts/build_parquet.py"
                       % (name, kv.get(META_VERSION), meta.get("version")))
        if kv.get(META_COUNT) != str(len(robots)):
            err.append("data/export/%s records count %r, but data/robots.json holds %d records: run python3 scripts/build_parquet.py"
                       % (name, kv.get(META_COUNT), len(robots)))
        if kv.get(META_SPEC_ROWS) != str(len(long_rows)):
            err.append("data/export/%s records %r long-form spec rows, but the spec sheets hold %d: run python3 scripts/build_parquet.py"
                       % (name, kv.get(META_SPEC_ROWS), len(long_rows)))
        if kv.get(META_HASH) != digest:
            err.append("data/export/%s does not match the current data (content hash %r, current %r): run python3 scripts/build_parquet.py"
                       % (name, kv.get(META_HASH), digest))

    # The Hugging Face dataset card (data/export/README.md).
    card_path = os.path.join(export_dir, CARD_FILE)
    if not os.path.exists(card_path):
        err.append("data/export/%s is missing: the Hugging Face dataset card" % CARD_FILE)
    else:
        card = open(card_path, encoding="utf-8").read()
        if not card.startswith("---\n") or card.find("\n---", 4) < 0:
            err.append("data/export/%s has no YAML frontmatter" % CARD_FILE)
        for needle, why in README_MARKERS:
            if needle not in card:
                err.append("data/export/%s has no %s" % (CARD_FILE, why))

    # data.html documents the Parquet export; llms.txt links it.
    page_path = os.path.join(root, "data.html")
    page_text = open(page_path, encoding="utf-8").read() if os.path.exists(page_path) else ""
    for needle, why in (("data/export/robots.parquet", "the robots.parquet link"),
                        ("data/export/robot_specs.parquet", "the robot_specs.parquet link"),
                        ("data/export/README.md", "the dataset card link"),
                        ('data-i18n="data_parquet_h"', "the Parquet section"),
                        ('data-i18n="data_parquet_py"', "the pandas example label")):
        if needle not in page_text:
            err.append("data.html has no %s" % why)
    llms_path = os.path.join(root, "llms.txt")
    llms_text = open(llms_path, encoding="utf-8").read() if os.path.exists(llms_path) else ""
    for needle in ("data/export/robots.parquet", "data/export/robot_specs.parquet",
                   "data/export/README.md", "examples/load.py"):
        if needle not in llms_text:
            err.append("llms.txt does not link %s: run python3 scripts/build_llms.py" % needle)

    # EN/KO strings for the Parquet panel.
    try:
        import build_usecases
        strings, _ = build_usecases.load_strings()
        for lang in ("en", "ko"):
            missing = [k for k in REQUIRED_I18N if k not in strings[lang]]
            if missing:
                err.append("assets/i18n.js: %s is missing %s" % (lang, ", ".join(missing)))
    except Exception as e:
        err.append("assets/i18n.js: could not read the Parquet strings (%s)" % e)

    # Quickstart examples.
    load_path = os.path.join(root, "examples", "load.py")
    if not os.path.exists(load_path):
        err.append("examples/load.py is missing")
    else:
        src = open(load_path, encoding="utf-8").read()
        for needle in ("robots.parquet", "robot_specs.parquet", "payload_kg", "Quadruped", "CITATION.cff"):
            if needle not in src:
                err.append("examples/load.py does not mention %s" % needle)
        try:
            compile(src, load_path, "exec")
        except SyntaxError as e:
            err.append("examples/load.py has a syntax error (%s)" % e)
    nb_path = os.path.join(root, "docs", "notebook.ipynb")
    if not os.path.exists(nb_path):
        err.append("docs/notebook.ipynb is missing")
    else:
        try:
            nb = json.load(open(nb_path, encoding="utf-8"))
            if nb.get("nbformat") != 4 or not nb.get("cells"):
                err.append("docs/notebook.ipynb is not an nbformat 4 notebook with cells")
            joined = "".join("".join(c.get("source") or []) for c in nb.get("cells") or [])
            for needle in ("robots.parquet", "payload_kg", "CITATION.cff"):
                if needle not in joined:
                    err.append("docs/notebook.ipynb does not mention %s" % needle)
        except Exception as e:
            err.append("docs/notebook.ipynb is not valid notebook JSON (%s)" % e)
    return err


def main():
    stats = write_all()
    print("data/export/: robots.parquet %d rows (%d bytes), robot_specs.parquet %d rows from %d robots "
          "(%d bytes), catalog version %s, hash %s"
          % (stats["robots_rows"], stats["robots_bytes"], stats["specs_rows"], stats["spec_robots"],
             stats["specs_bytes"], stats["version"], stats["hash"]))


if __name__ == "__main__":
    main()
