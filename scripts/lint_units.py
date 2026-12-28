#!/usr/bin/env python3
"""Unit and magnitude lint for the catalog's numeric spec fields (issue #236).

Reads the source of truth (`data/parts/*.json`) and the per-robot spec sheets
(`data/specs/*.json`) without changing anything, then writes:

  data/reports/unit_lint.json  — machine-readable findings, grouped by field and maker
  data/reports/unit_lint.md    — short markdown summary

What it flags:
  * non_numeric           — a numeric spec field holds a string (e.g. "5 kg"), bool or list
  * unit_suspect          — a number in the wrong unit's magnitude band (mm field holding metres,
                            hours field holding minutes, Wh field holding kWh, ...)
  * implausible_magnitude — outside the field's plausible range (speed > 10 m/s, runtime > 24 h, ...)
  * category_implausible  — outside the range plausible for the robot's category
                            (e.g. payload > 200 kg on a Humanoid, > 200 kg on a Quadruped)
  * cross_field           — two fields that contradict each other (min_speed > max_speed,
                            battery_wh != battery_capacity_wh, wheel diameter on a legged robot)
  * spec_unit_in_value    — a spec-sheet value carries its unit in the free text ("52 min") with an
                            empty unit column, so a machine cannot read it
  * spec_unit_conflict    — the unit inside a spec-sheet value disagrees with the unit column
  * unconverted_spec_value— a record's number equals the raw spec-sheet number although the spec
                            sheet states it in a different unit (km/h, lb, min, cm, ...), which
                            suggests the conversion was skipped
  * cleanroom_format      — cleanroom_class is not an ISO 14644 class format (ISO 14644-1 Class N,
                            ISO Class N, ISO N or Class N, N 1-9; a trailing / Class 100 or
                            FED-STD-209E equivalent is accepted)

The lint is advisory: findings are warnings and never fail CI. It is deterministic (sorted inputs
and outputs, no clock) and runs in well under 30 seconds.

Usage:
  python3 scripts/lint_units.py            # write both report files and print the warning count
  python3 scripts/lint_units.py --check    # print the warning count only (CI warning step)
  python3 scripts/lint_units.py --strict   # exit 1 when there is a finding (for local use)
  python3 scripts/lint_units.py --root DIR # lint another checkout/fixture directory
"""
import argparse
import glob
import json
import os
import re
import sys
from collections import defaultdict

DEFAULT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPORT_JSON = os.path.join("data", "reports", "unit_lint.json")
REPORT_MD = os.path.join("data", "reports", "unit_lint.md")

# field -> (low, high, unit): a value outside low..high is implausible. `low` is exclusive for the
# unit-suspect band (0 < value < low) and inclusive for the plain bounds check on category fields.
FIELD_BOUNDS = {
    "length_mm": (20, 10000, "mm"),
    "width_mm": (20, 5000, "mm"),
    "height_mm": (50, 7000, "mm"),
    "wheel_diameter_mm": (20, 2000, "mm"),
    "weight_kg": (0.05, 20000, "kg"),
    "payload_kg": (0.01, 20000, "kg"),
    "max_speed_mps": (0.01, 10, "m/s"),
    "min_speed_mps": (0.01, 10, "m/s"),
    "wheel_count": (1, 16, "count"),
    "dof": (1, 150, "count"),
    "runtime_h": (0.1, 24, "h"),
    "battery_wh": (1, 100000, "Wh"),
    "battery_capacity_wh": (1, 100000, "Wh"),
    "charge_time_full_min": (5, 1440, "min"),
    "compute_tops": (0.1, 10000, "TOPS"),
    "compute_memory_gb": (0.5, 1024, "GB"),
    "release_year": (1980, 2027, "year"),
    "max_slope_deg": (0, 60, "deg"),
    "max_step_height_mm": (0, 1200, "mm"),
    "stairs_max_riser_mm": (0, 600, "mm"),
    "min_turning_radius_mm": (0, 10000, "mm"),
    "ground_clearance_mm": (0, 600, "mm"),
    "min_door_width_mm": (300, 5000, "mm"),
    "operating_noise_db": (0, 140, "dB"),
}

# Category-specific upper limits (only checked when the absolute bound above is not violated).
CATEGORY_MAX = {
    "payload_kg": {
        "Quadruped": 200, "Humanoid": 200, "Wheel-legged": 300, "Indoor delivery": 100,
        "Outdoor delivery": 500, "Mobile platform": 500,
        "AMR": 20000, "AGV": 20000, "Misc": 1000,
    },
    "weight_kg": {
        "Quadruped": 400, "Humanoid": 500, "Wheel-legged": 500, "Indoor delivery": 500,
        "Outdoor delivery": 3000, "Mobile platform": 2000,
        "AMR": 20000, "AGV": 20000, "Misc": 2000,
    },
    "max_speed_mps": {
        "Humanoid": 5, "Indoor delivery": 3, "AMR": 5, "AGV": 5, "Mobile platform": 6, "Misc": 5,
    },
    "height_mm": {"Humanoid": 2500, "Quadruped": 1500, "Indoor delivery": 2000, "Outdoor delivery": 2500},
    "runtime_h": {"Humanoid": 16},
}

MM_DIM_FIELDS = {"length_mm", "width_mm", "height_mm", "wheel_diameter_mm"}
TERRAIN_FIELDS = {"max_slope_deg", "max_step_height_mm", "stairs_max_riser_mm",
                  "min_turning_radius_mm", "ground_clearance_mm", "min_door_width_mm"}
# Environment and compliance (issue #246): fields whose source is the record's env_source.
ENV_FIELDS = {"cleanroom_class", "operating_noise_db"}
# ISO 14644-1 class formats the lint accepts: the catalog's canonical "ISO 14644-1 Class N" and the
# common maker wordings "ISO Class N", "ISO N" and "Class N" (N 1-9), optionally followed by the
# older FED-STD-209E equivalent (Class 100, 1,000, 10,000). A bare "Class 100" is not an ISO class.
ISO_CLASS_RE = re.compile(
    r"^\s*(?:ISO\s*14644(?:-1)?\s*Class\s*|ISO\s*Class\s*|ISO\s*|Class\s*)([1-9])"
    r"(?:\s*(?:/|,)?\s*(?:FED-STD-209E\s*)?Class\s*(?:10|100|1,?000|10,?000))?\s*$", re.I)


def iso_class_ok(v):
    """True when v is an accepted ISO 14644 class text (issue #246)."""
    return isinstance(v, str) and bool(ISO_CLASS_RE.match(v))

# Spec-sheet key -> record field(s) it feeds, and the factor that turns each spec-sheet unit into
# the record field's unit. Only these keys are cross-checked for an unconverted value.
SPEC_TO_RECORD = {
    "height": (("height_mm",), {"mm": 1, "cm": 10, "m": 1000, "in": 25.4, "ft": 304.8}),
    "length": (("length_mm",), {"mm": 1, "cm": 10, "m": 1000, "in": 25.4, "ft": 304.8}),
    "width": (("width_mm",), {"mm": 1, "cm": 10, "m": 1000, "in": 25.4, "ft": 304.8}),
    "weight": (("weight_kg",), {"kg": 1, "g": 0.001, "lb": 0.45359237, "t": 1000}),
    "rated_payload": (("payload_kg",), {"kg": 1, "g": 0.001, "lb": 0.45359237, "t": 1000}),
    "max_payload": (("payload_kg",), {"kg": 1, "g": 0.001, "lb": 0.45359237, "t": 1000}),
    "max_speed": (("max_speed_mps",), {"m/s": 1, "km/h": 1 / 3.6, "mph": 0.44704, "mm/s": 0.001}),
    "runtime": (("runtime_h",), {"h": 1, "hour": 1, "hours": 1, "min": 1 / 60}),
    "battery_capacity": (("battery_wh", "battery_capacity_wh"), {"Wh": 1, "kWh": 1000}),
    "charge_time": (("charge_time_full_min",), {"min": 1, "h": 60, "hour": 60, "hours": 60}),
}

# Unit tokens recognised inside free-text spec values -> canonical unit label.
UNIT_TOKEN = {
    "mm": "mm", "cm": "cm", "m": "m", "km": "km", "in": "in", "ft": "ft",
    "kg": "kg", "g": "g", "lb": "lb", "lbs": "lb", "t": "t",
    "m/s": "m/s", "km/h": "km/h", "mph": "mph", "mm/s": "mm/s",
    "h": "h", "hr": "h", "hrs": "h", "hour": "h", "hours": "h",
    "min": "min", "mins": "min", "minute": "min", "minutes": "min", "s": "s",
    "wh": "Wh", "kwh": "kWh", "ah": "Ah", "mah": "mAh",
    "v": "V", "vdc": "V", "a": "A", "w": "W", "kw": "kW",
    "°c": "°C", "°": "°", "%": "%", "rpm": "rpm", "n·m": "N·m", "nm": "N·m",
    "tops": "TOPS", "hz": "Hz", "db": "dB", "l": "L",
    "bar": "bar", "kpa": "kPa", "mpa": "MPa", "pa": "Pa",
}
_QTY_RE = re.compile(r"(?P<num>[-+]?\d[\d,]*(?:\.\d+)?)\s*(?P<unit>[A-Za-z°µ][A-Za-z0-9·/²°%\-]*)")
_UNIT_ALT = "|".join(re.escape(u) for u in sorted(UNIT_TOKEN, key=len, reverse=True))
_NUM = r"[-+]?\d[\d,]*(?:\.\d+)?"
# A value that is only a quantity: "52 min", "1.5 h", "7 h 40 min", "40 min-1 h", "≤ 1.5 h",
# "37 to 57 VDC". Descriptive sentences that merely mention a unit are not flagged.
_QTY_ONLY = re.compile(
    r"^\s*(?:[≤≥<>~≈]=?\s*)?(?:"
    r"(?:" + _NUM + r"\s*(?:" + _UNIT_ALT + r"))"
    r"(?:\s*(?:,|/|&|and|to|[-–—])?\s*" + _NUM + r"\s*(?:" + _UNIT_ALT + r"))?"
    r"|" + _NUM + r"\s*(?:to|[-–—])\s*" + _NUM + r"\s*(?:" + _UNIT_ALT + r")"
    r")\s*$", re.IGNORECASE)


def _num(v):
    if isinstance(v, bool):
        return None
    if isinstance(v, (int, float)):
        return float(v)
    return None


def _fmt(v):
    if isinstance(v, float) and v.is_integer():
        return str(int(v))
    return str(v)


def _clean(text, limit=200):
    return " ".join(str(text or "").split())[:limit]


def _short_id(rid):
    return rid


def _source_for_record(r, field):
    if field in TERRAIN_FIELDS and r.get("terrain_source"):
        return r["terrain_source"]
    if field in ENV_FIELDS and r.get("env_source"):
        return r["env_source"]
    if r.get("official_url"):
        return r["official_url"]
    srcs = r.get("sources") or []
    return srcs[0] if srcs else ""


def _spec_value_units(value):
    """Return the canonical unit tokens found in a free-text quantity value, in order."""
    if not isinstance(value, str):
        return []
    found = []
    for m in _QTY_RE.finditer(value):
        tok = m.group("unit").strip().lower()
        if tok in UNIT_TOKEN:
            found.append(UNIT_TOKEN[tok])
    return found


def _load_records(root):
    records = {}
    files = sorted(glob.glob(os.path.join(root, "data", "parts", "*.json")))
    for path in files:
        data = json.load(open(path, encoding="utf-8"))
        for r in data:
            rid = r.get("id")
            if isinstance(rid, str):
                records[rid] = r
    return records, files


def _load_specs(root):
    out = {}
    for path in sorted(glob.glob(os.path.join(root, "data", "specs", "*.json"))):
        try:
            d = json.load(open(path, encoding="utf-8"))
        except Exception:
            continue
        rid = d.get("id") or os.path.basename(path)[:-5]
        out[rid] = d
    return out


def _make_finding(layer, field, r, value, rule, detail, unit="", limit="", source=None,
                  record_field=None, extra=None):
    rid = r.get("id", "")
    note = _clean(r.get("notes") or r.get("note") or "", 160)
    f = {
        "layer": layer,
        "field": field,
        "maker": r.get("manufacturer") or "",
        "id": rid,
        "name": r.get("name") or "",
        "category": r.get("category") or "",
        "value": value,
        "unit": unit,
        "rule": rule,
        "detail": detail,
        "limit": limit,
        "verification": r.get("verification"),
        "source": source if source is not None else _source_for_record(r, field),
    }
    if record_field and record_field != field:
        f["record_field"] = record_field
    if note:
        f["note"] = note
    if extra:
        f.update(extra)
    return f


def _lint_record(r, findings):
    rid = r.get("id", "")
    category = r.get("category") or ""
    for field in sorted(FIELD_BOUNDS):
        if field not in r or r[field] is None:
            continue
        raw = r[field]
        unit = FIELD_BOUNDS[field][2]
        v = _num(raw)
        if v is None:
            # str with a unit ("5 kg"), bool, list, dict ...
            detail = f"{field} must be a number in {unit}; got {type(raw).__name__} {raw!r}"
            tokens = _spec_value_units(raw) if isinstance(raw, str) else []
            if tokens:
                detail += f" (carries unit {tokens[0]} — strip the unit and convert to {unit})"
            findings.append(_make_finding("record", field, r, raw, "non_numeric", detail, unit=unit))
            continue
        low, high, _ = FIELD_BOUNDS[field]
        if not (low <= v <= high):
            fv = _fmt(v)
            if field in MM_DIM_FIELDS and 0 < v < low:
                rule = "unit_suspect"
                detail = f"{fv} {unit} is below the {low} mm floor — looks like metres stored in an mm field"
            elif field in ("weight_kg", "payload_kg") and v > high:
                rule = "unit_suspect"
                detail = f"{fv} {unit} is above {high} kg — looks like grams stored in a kg field"
            elif field == "runtime_h" and v > high:
                rule = "unit_suspect"
                detail = f"{fv} h is above {high} h — looks like minutes stored in an hours field"
            elif field in ("battery_wh", "battery_capacity_wh") and 0 < v < low:
                rule = "unit_suspect"
                detail = f"{fv} {unit} is below {low} Wh — looks like kWh stored in a Wh field"
            elif field == "charge_time_full_min" and 0 < v < low:
                rule = "unit_suspect"
                detail = f"{fv} min is below {low} min — looks like hours stored in a minutes field"
            elif field == "max_speed_mps" and v > high:
                rule = "implausible_magnitude"
                detail = f"{fv} m/s is above the {high} m/s limit (issue #236 example: speed > 10 m/s)"
            else:
                rule = "implausible_magnitude"
                detail = f"{field}={fv} is outside the plausible {low}..{high} {unit} range"
            findings.append(_make_finding("record", field, r, raw, rule, detail, unit=unit,
                                          limit=f"{low}..{high} {unit}"))
        cat_map = CATEGORY_MAX.get(field)
        if low <= v <= high and cat_map and category in cat_map and v > cat_map[category]:
            lim = cat_map[category]
            findings.append(_make_finding(
                "record", field, r, raw, "category_implausible",
                f"{_fmt(v)} {unit} exceeds the {lim} {unit} upper limit for {category}",
                unit=unit, limit=f"<= {lim} {unit} ({category})"))
    # Environment and compliance (issue #246): the cleanroom class must be an ISO 14644 format. A
    # noise level is a number in dB and goes through FIELD_BOUNDS above.
    cc = r.get("cleanroom_class")
    if cc is not None and not iso_class_ok(cc):
        findings.append(_make_finding(
            "record", "cleanroom_class", r, cc, "cleanroom_format",
            f"cleanroom_class {cc!r} is not an ISO 14644 class format (ISO 14644-1 Class N, ISO Class N, "
            f"ISO N or Class N with N 1-9)", unit="ISO 14644 class",
            limit="ISO 14644-1 Class N (N 1-9)"))
    # cross-field contradictions
    mn, mx = _num(r.get("min_speed_mps")), _num(r.get("max_speed_mps"))
    if mn is not None and mx is not None and mn > mx:
        findings.append(_make_finding(
            "record", "min_speed_mps", r, r.get("min_speed_mps"), "cross_field",
            f"min_speed_mps {_fmt(mn)} is greater than max_speed_mps {_fmt(mx)}", unit="m/s",
            limit=f"<= {mx} m/s", source=_source_for_record(r, "max_speed_mps")))
    bw, bc = _num(r.get("battery_wh")), _num(r.get("battery_capacity_wh"))
    if bw is not None and bc is not None and abs(bw - bc) > 0.01 * max(abs(bw), abs(bc), 1):
        findings.append(_make_finding(
            "record", "battery_wh", r, r.get("battery_wh"), "cross_field",
            f"battery_wh {_fmt(bw)} and battery_capacity_wh {_fmt(bc)} disagree", unit="Wh",
            limit="must match when both are set", source=_source_for_record(r, "battery_wh")))
    if _num(r.get("wheel_diameter_mm")) is not None and r.get("locomotion") == "Legged":
        findings.append(_make_finding(
            "record", "wheel_diameter_mm", r, r.get("wheel_diameter_mm"), "cross_field",
            "wheel_diameter_mm is set on a Legged robot (schema: null for legged)", unit="mm",
            limit="null for Legged", source=_source_for_record(r, "wheel_diameter_mm")))
    return findings


def _lint_specs(records, specs, spec_key_meta, findings):
    for rid in sorted(specs):
        d = specs[rid]
        r = records.get(rid)
        if r is None:
            r = {"id": rid, "manufacturer": "", "name": ""}
        rows = d.get("specs") or []
        for idx, s in enumerate(rows):
            if not isinstance(s, dict):
                continue
            key = s.get("key") or ""
            value = s.get("value")
            unit_col = (s.get("unit") or "").strip()
            source = s.get("source") or _source_for_record(r, key)
            meta = spec_key_meta.get(key) or {}
            # 1. unit inside free-text value (unit column empty or conflicting) — only for a value
            # that is nothing but a quantity ("52 min", "1.5 h", "37 to 57 VDC")
            tokens = _spec_value_units(value) if isinstance(value, str) and _QTY_ONLY.match(value) else []
            if tokens and (meta.get("dim") or key in SPEC_TO_RECORD):
                col_canon = UNIT_TOKEN.get(unit_col.lower()) if unit_col else None
                if not unit_col:
                    findings.append(_make_finding(
                        "spec_sheet", key, r, value, "spec_unit_in_value",
                        f"value {value!r} carries its unit ({tokens[0]}) in free text while the unit "
                        f"column is empty", unit=tokens[0], limit="put the unit in the unit column",
                        source=source, record_field=None,
                        extra={"spec_row": idx}))
                elif col_canon and col_canon not in tokens:
                    findings.append(_make_finding(
                        "spec_sheet", key, r, value, "spec_unit_conflict",
                        f"value {value!r} states {', '.join(tokens)} but the unit column says "
                        f"{unit_col!r}", unit=col_canon, limit="unit column must agree with the value",
                        source=source, record_field=None, extra={"spec_row": idx}))
            # 2. record value equals the raw spec value although the spec unit needs conversion
            if key in SPEC_TO_RECORD and r is not None:
                rec_fields, fac_map = SPEC_TO_RECORD[key]
                fac = fac_map.get(unit_col) if unit_col else None
                raw_num = None
                if isinstance(value, (int, float)) and not isinstance(value, bool):
                    raw_num = float(value)
                elif isinstance(value, str):
                    try:
                        raw_num = float(value.replace(",", "").strip())
                    except ValueError:
                        raw_num = None
                if raw_num is not None and fac is not None and fac != 1:
                    for rf in rec_fields:
                        rv = _num(r.get(rf))
                        if rv is None:
                            continue
                        if abs(rv - raw_num) <= 0.01 * max(abs(raw_num), 1) and \
                                abs(raw_num * fac - rv) > 0.1 * max(abs(raw_num * fac), 0.01):
                            findings.append(_make_finding(
                                "record", rf, r, r.get(rf), "unconverted_spec_value",
                                f"{rf}={_fmt(rv)} equals the raw spec value {value!r} {unit_col}; "
                                f"converting gives {round(raw_num * fac, 4)}",
                                unit=FIELD_BOUNDS.get(rf, ("", "", ""))[2],
                                limit=f"{round(raw_num * fac, 4)} from spec sheet",
                                source=source, extra={"spec_value": value, "spec_unit": unit_col}))
    return findings


def lint(root):
    """Run every rule over `root` and return (findings, meta)."""
    records, files = _load_records(root)
    specs = _load_specs(root)
    try:
        sk = json.load(open(os.path.join(root, "data", "spec_keys.json"), encoding="utf-8"))
        spec_key_meta = {k["key"]: k for k in sk.get("keys", []) if isinstance(k, dict) and k.get("key")}
    except Exception:
        spec_key_meta = {}
    findings = []
    for rid in sorted(records):
        _lint_record(records[rid], findings)
    _lint_specs(records, specs, spec_key_meta, findings)
    findings.sort(key=lambda f: (f["layer"], f["field"], f["maker"], f["id"], f["rule"], str(f["value"])))
    meta = {
        "records_scanned": len(records),
        "parts_files": len(files),
        "spec_sheets_scanned": len(specs),
        "spec_rows_scanned": sum(len((d.get("specs") or [])) for d in specs.values()),
        "fields_checked": sorted(FIELD_BOUNDS),
    }
    return findings, meta


def build_report(root):
    findings, meta = lint(root)
    by_layer = defaultdict(int)
    by_rule = defaultdict(int)
    by_field = defaultdict(int)
    by_maker = defaultdict(int)
    grouped = defaultdict(lambda: defaultdict(list))
    for f in findings:
        by_layer[f["layer"]] += 1
        by_rule[f["rule"]] += 1
        by_field[f["field"]] += 1
        by_maker[f["maker"] or "(unknown)"] += 1
        grouped[f["layer"]][f["field"]].append(f)
    groups = []
    for layer in sorted(grouped):
        for field in sorted(grouped[layer]):
            makers = defaultdict(list)
            for f in grouped[layer][field]:
                makers[f["maker"] or "(unknown)"].append(f)
            groups.append({
                "layer": layer,
                "field": field,
                "unit": next((f["unit"] for f in grouped[layer][field] if f.get("unit")), ""),
                "count": len(grouped[layer][field]),
                "makers": [
                    {"maker": m, "count": len(items), "findings": items}
                    for m, items in sorted(makers.items())
                ],
            })
    by_maker_sorted = sorted(by_maker.items(), key=lambda kv: (-kv[1], kv[0]))
    report = {
        "report": "unit_lint",
        "issue": 236,
        "generator": "scripts/lint_units.py",
        "deterministic": True,
        "read_only": True,
        "fields_checked": meta["fields_checked"],
        "records_scanned": meta["records_scanned"],
        "parts_files": meta["parts_files"],
        "spec_sheets_scanned": meta["spec_sheets_scanned"],
        "spec_rows_scanned": meta["spec_rows_scanned"],
        "summary": {
            "warnings": len(findings),
            "by_layer": dict(sorted(by_layer.items())),
            "by_rule": dict(sorted(by_rule.items())),
            "by_field": dict(sorted(by_field.items())),
            "by_maker": dict(by_maker_sorted),
        },
        "groups": groups,
        "findings": findings,
    }
    return report


def summary_line(report):
    s = report["summary"]
    lay = s.get("by_layer") or {}
    return (f"Unit lint: {s['warnings']} warning(s) — record fields {lay.get('record', 0)}, "
            f"spec sheets {lay.get('spec_sheet', 0)} — across {report['records_scanned']} records "
            f"and {report['spec_rows_scanned']} spec rows")


def _md_cell(v):
    return str(v if v is not None else "").replace("|", "\\|").replace("\n", " ")


def render_markdown(report):
    s = report["summary"]
    lines = []
    lines.append("# Unit and magnitude lint (issue #236)")
    lines.append("")
    lines.append("Generated by `scripts/lint_units.py` from `data/parts/*.json` and `data/specs/*.json` "
                 "(read-only — no record is changed). Re-run with `python3 scripts/lint_units.py`.")
    lines.append("")
    lines.append(f"- Records scanned: **{report['records_scanned']}** in {report['parts_files']} parts files; "
                 f"fields checked: {len(report['fields_checked'])}")
    lines.append(f"- Spec sheets scanned: **{report['spec_sheets_scanned']}** "
                 f"({report['spec_rows_scanned']} spec rows)")
    lines.append(f"- Warnings: **{s['warnings']}** "
                 f"(record fields {s['by_layer'].get('record', 0)}, spec-sheet text "
                 f"{s['by_layer'].get('spec_sheet', 0)}) — warnings only, CI never fails on them")
    lines.append("")
    lines.append("## Warnings by rule")
    lines.append("")
    lines.append("| rule | count |")
    lines.append("| --- | ---: |")
    for rule, n in sorted(s["by_rule"].items(), key=lambda kv: (-kv[1], kv[0])):
        lines.append(f"| `{rule}` | {n} |")
    lines.append("")
    lines.append("## Warnings by field")
    lines.append("")
    lines.append("| layer | field | count |")
    lines.append("| --- | --- | ---: |")
    field_layer = defaultdict(int)
    for g in report["groups"]:
        field_layer[(g["layer"], g["field"])] = g["count"]
    for (layer, field), n in sorted(field_layer.items(), key=lambda kv: (-kv[1], kv[0])):
        lines.append(f"| {layer} | `{field}` | {n} |")
    lines.append("")
    for layer, title in (("record", "Record field warnings (grouped by field, then maker)"),
                         ("spec_sheet", "Spec-sheet free-text unit warnings (grouped by field, then maker)")):
        layer_groups = [g for g in report["groups"] if g["layer"] == layer]
        if not layer_groups:
            continue
        lines.append(f"## {title}")
        lines.append("")
        for g in layer_groups:
            unit = f" — {g['unit']}" if g["unit"] else ""
            lines.append(f"### `{g['field']}`{unit} ({g['count']})")
            lines.append("")
            lines.append("| maker | record id | category | value | rule | detail | source |")
            lines.append("| --- | --- | --- | --- | --- | --- | --- |")
            for m in g["makers"]:
                for f in m["findings"]:
                    src = f["source"] or ""
                    lines.append(
                        f"| {_md_cell(m['maker'])} | `{_md_cell(f['id'])}` | {_md_cell(f['category'])} | "
                        f"{_md_cell(f['value'])}, {_md_cell(f['unit'])} | `{f['rule']}` | "
                        f"{_md_cell(f['detail'])} | {_md_cell(src)} |")
            lines.append("")
    lines.append("## Follow-up (not changed in this PR)")
    lines.append("")
    lines.append("- Warnings are review cues, not confirmed errors: several flagged values are stated by the "
                 "maker or press and explained in the record's `notes` (for example Nuro R3 at 45 mph, "
                 "Boston Dynamics Cheetah on a treadmill, NeodraDynamics Neo1's 4 m / 1.2 t, the rideable "
                 "DaxAI Qiji X1, and KNR Systems' unconfirmed 2 t prototype).")
    lines.append("- Data values are not guessed or edited here. A follow-up batch PR should check the top "
                 "record-field warnings against official maker sources (id-level edits only), starting "
                 "with the `category_implausible`, `implausible_magnitude` and `unit_suspect` groups above.")
    lines.append("- Spec-sheet `spec_unit_in_value` rows (units written inside the value text with an empty "
                 "unit column, e.g. `24 min`, `1.5 h`, `7 h 40 min`) are the mixed-unit normalisation "
                 "batch for a follow-up PR.")
    lines.append("")
    return "\n".join(lines)


def write_report(root, report):
    report_dir = os.path.join(root, os.path.dirname(REPORT_JSON))
    os.makedirs(report_dir, exist_ok=True)
    with open(os.path.join(root, REPORT_JSON), "w", encoding="utf-8") as fh:
        json.dump(report, fh, ensure_ascii=False, indent=1)
        fh.write("\n")
    with open(os.path.join(root, REPORT_MD), "w", encoding="utf-8") as fh:
        fh.write(render_markdown(report))


def main(argv=None):
    ap = argparse.ArgumentParser(description="Unit and magnitude lint for numeric spec fields (issue #236)")
    ap.add_argument("--root", default=DEFAULT_ROOT, help="repository root (default: this checkout)")
    ap.add_argument("--check", action="store_true", help="print the warning count only; do not write reports")
    ap.add_argument("--strict", action="store_true", help="exit 1 when there is any warning (default: exit 0)")
    args = ap.parse_args(argv)
    root = os.path.abspath(args.root)
    report = build_report(root)
    if not args.check:
        write_report(root, report)
    print(summary_line(report))
    if not args.check:
        print(f"Reports: {REPORT_JSON}, {REPORT_MD}")
    if args.strict and report["summary"]["warnings"]:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
