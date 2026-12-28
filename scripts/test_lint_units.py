#!/usr/bin/env python3
"""Tests for the unit and magnitude lint (issue #236).

1. Fixture: every rule fires on a tiny synthetic catalog (non-numeric string, unit-scale suspect,
   implausible magnitude, category limit, cross-field contradiction, spec-sheet unit in value,
   unit conflict, unconverted spec value) and descriptive spec text is not flagged.
2. Report: findings are grouped by field and maker, each carries record id and source URL, and
   the JSON + markdown reports are written deterministically.
3. Real data: the lint is read-only, deterministic, runs under 30 s, and `--check` exits 0 even
   with warnings (CI treats findings as warnings, never failures).

Run: python3 scripts/test_lint_units.py
"""
import contextlib
import hashlib
import io
import json
import os
import shutil
import sys
import tempfile
import time

SCRIPTS = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(SCRIPTS)
sys.path.insert(0, SCRIPTS)
import lint_units  # noqa: E402

fails = []


def ok(cond, label, detail=""):
    print(("ok   " if cond else "FAIL ") + label + (("  — " + detail) if detail and not cond else ""))
    if not cond:
        fails.append(label)


def _write(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=1)


def make_fixture(root):
    parts = [
        {
            "id": "quad-heavy", "name": "Heavy Quad", "manufacturer": "Acme Robotics",
            "category": "Quadruped", "locomotion": "Legged",
            "payload_kg": 5000, "max_speed_mps": 12, "height_mm": 400,
            "sources": ["https://acme.example/quad-heavy"], "verification": "official",
            "notes": "Fixture record.",
        },
        {
            "id": "bad-payload-unit", "name": "Unit String", "manufacturer": "Acme Robotics",
            "category": "AMR", "payload_kg": "5 kg",
            "sources": ["https://acme.example/unit-string"],
        },
        {
            "id": "meter-height", "name": "Metre Height", "manufacturer": "Beta Works",
            "category": "Humanoid", "height_mm": 1.8, "runtime_h": 120, "battery_wh": 0.842,
            "sources": ["https://beta.example/metre-height"],
        },
        {
            "id": "cross-fields", "name": "Cross Fields", "manufacturer": "Gamma Ltd",
            "category": "Wheel-legged", "locomotion": "Legged",
            "min_speed_mps": 2, "max_speed_mps": 1,
            "battery_wh": 842, "battery_capacity_wh": 900,
            "wheel_diameter_mm": 100,
            "sources": ["https://gamma.example/cross-fields"],
        },
        {
            "id": "humanoid-heavy", "name": "Heavy Humanoid", "manufacturer": "Delta Corp",
            "category": "Humanoid", "height_mm": 4000, "weight_kg": 2000,
            "payload_kg": 600, "max_speed_mps": 6, "runtime_h": 20,
            "sources": ["https://delta.example/humanoid-heavy"],
        },
        {
            "id": "unconverted", "name": "Unconverted", "manufacturer": "Epsilon",
            "category": "AMR", "max_speed_mps": 4.3,
            "sources": ["https://epsilon.example/unconverted"],
        },
        {
            "id": "env-ok", "name": "Env OK", "manufacturer": "Zeta",
            "category": "AMR", "cleanroom_class": "ISO 14644-1 Class 5", "operating_noise_db": 62,
            "sources": ["https://zeta.example/env-ok"], "env_source": "https://zeta.example/env-ok",
        },
        {
            "id": "env-alt", "name": "Env Alt", "manufacturer": "Zeta",
            "category": "AMR", "cleanroom_class": "ISO Class 5", "operating_noise_db": 42.5,
            "sources": ["https://zeta.example/env-alt"], "env_source": "https://zeta.example/env-alt",
        },
        {
            "id": "env-iso5", "name": "Env ISO 5", "manufacturer": "Zeta",
            "category": "AMR", "cleanroom_class": "ISO 5 / Class 100",
            "sources": ["https://zeta.example/env-iso5"], "env_source": "https://zeta.example/env-iso5",
        },
        {
            "id": "env-bad", "name": "Env Bad", "manufacturer": "Zeta",
            "category": "AMR", "cleanroom_class": "Class 100", "operating_noise_db": 420,
            "sources": ["https://zeta.example/env-bad"], "env_source": "https://zeta.example/env-bad",
        },
    ]
    _write(os.path.join(root, "data", "parts", "fixture.json"), parts)
    specs = {
        "unconverted": {
            "id": "unconverted", "specs": [
                {"group": "Mobility", "key": "max_speed", "label": "Top speed",
                 "value": 4.3, "unit": "km/h", "note": "", "source": "https://epsilon.example/spec"},
                {"group": "Charging", "key": "charge_time", "label": "Charge time",
                 "value": "52 min", "unit": "", "note": "", "source": "https://epsilon.example/spec"},
                {"group": "Charging", "key": "charge_time", "label": "Charge time",
                 "value": "1.5 h", "unit": "min", "note": "", "source": "https://epsilon.example/spec"},
                {"group": "Charging", "key": "charge_time", "label": "Charge time",
                 "value": "10 minutes charge for 1.5 hours of work", "unit": "", "note": "",
                 "source": "https://epsilon.example/spec"},
            ],
        }
    }
    for rid, d in specs.items():
        _write(os.path.join(root, "data", "specs", rid + ".json"), d)
    _write(os.path.join(root, "data", "spec_keys.json"), {
        "keys": [
            {"key": "max_speed", "dim": "speed", "unit": "m/s", "numeric": 1},
            {"key": "charge_time", "dim": "time", "unit": "h", "numeric": 1},
        ]
    })


def test_fixture():
    tmp = tempfile.mkdtemp(prefix="unit-lint-fixture-")
    try:
        make_fixture(tmp)
        before = {p: hashlib.sha256(open(p, "rb").read()).hexdigest()
                  for p in [os.path.join(tmp, "data", "parts", "fixture.json"),
                            os.path.join(tmp, "data", "specs", "unconverted.json")]}
        report = lint_units.build_report(tmp)
        by = {}
        for f in report["findings"]:
            by.setdefault((f["id"], f["layer"], f["field"], f["rule"]), []).append(f)

        def has(rid, layer, field, rule):
            return (rid, layer, field, rule) in by

        ok(has("bad-payload-unit", "record", "payload_kg", "non_numeric"),
           "non_numeric fires on a '5 kg' string")
        ok(has("quad-heavy", "record", "payload_kg", "category_implausible"),
           "category_implausible fires on a 5000 kg quadruped")
        ok(has("quad-heavy", "record", "max_speed_mps", "implausible_magnitude"),
           "implausible_magnitude fires on speed > 10 m/s")
        ok(has("meter-height", "record", "height_mm", "unit_suspect"),
           "unit_suspect fires on height_mm 1.8 (metres)")
        ok(has("meter-height", "record", "runtime_h", "unit_suspect"),
           "unit_suspect fires on runtime_h 120 (minutes)")
        ok(has("meter-height", "record", "battery_wh", "unit_suspect"),
           "unit_suspect fires on battery_wh 0.842 (kWh)")
        ok(has("cross-fields", "record", "min_speed_mps", "cross_field"),
           "cross_field fires on min_speed > max_speed")
        ok(has("cross-fields", "record", "battery_wh", "cross_field"),
           "cross_field fires on battery_wh != battery_capacity_wh")
        ok(has("cross-fields", "record", "wheel_diameter_mm", "cross_field"),
           "cross_field fires on wheel diameter on a Legged robot")
        ok(has("humanoid-heavy", "record", "payload_kg", "category_implausible")
           and has("humanoid-heavy", "record", "weight_kg", "category_implausible")
           and has("humanoid-heavy", "record", "height_mm", "category_implausible")
           and has("humanoid-heavy", "record", "max_speed_mps", "category_implausible")
           and has("humanoid-heavy", "record", "runtime_h", "category_implausible"),
           "category limits fire for a 2 t / 4 m / 600 kg humanoid")
        ok(has("unconverted", "record", "max_speed_mps", "unconverted_spec_value"),
           "unconverted_spec_value fires when record equals the raw km/h number")
        ok(has("unconverted", "spec_sheet", "charge_time", "spec_unit_in_value"),
           "spec_unit_in_value fires on '52 min' with an empty unit column")
        ok(has("unconverted", "spec_sheet", "charge_time", "spec_unit_conflict"),
           "spec_unit_conflict fires on '1.5 h' with unit column 'min'")
        vals = [f["value"] for f in report["findings"]
                if f["id"] == "unconverted" and f["layer"] == "spec_sheet"]
        ok("10 minutes charge for 1.5 hours of work" not in vals,
           "descriptive spec text mentioning a unit is not flagged")
        ok(not any(f["id"] == "env-ok" for f in report["findings"]),
           "dB noise (62) and ISO 14644-1 Class 5 are accepted without a warning")
        ok(not any(f["id"] == "env-alt" for f in report["findings"]),
           "ISO Class 5 (accepted maker wording) and 42.5 dB draw no warning")
        ok(not any(f["id"] == "env-iso5" for f in report["findings"]),
           "ISO 5 / Class 100 is accepted")
        ok(has("env-bad", "record", "cleanroom_class", "cleanroom_format"),
           "cleanroom_format fires when cleanroom_class is a bare Class 100")
        ok(has("env-bad", "record", "operating_noise_db", "implausible_magnitude"),
           "implausible_magnitude fires on 420 dB")
        ok(any(f["id"] == "env-bad" and f["field"] == "operating_noise_db"
               and f["source"] == "https://zeta.example/env-bad" for f in report["findings"]),
           "a noise finding cites the record's env_source")

        # every finding has id, maker, field, rule and a source URL; groups mirror the findings
        ok(all(f.get("id") and f.get("maker") and f.get("field") and f.get("rule")
               and isinstance(f.get("source"), str) and f["source"].startswith("https://")
               for f in report["findings"]),
           "every finding carries id, maker, field, rule and source URL")
        grouped = sum(len(m["findings"]) for g in report["groups"] for m in g["makers"])
        ok(grouped == len(report["findings"]), "groups hold exactly the flat findings",
           f"{grouped} != {len(report['findings'])}")
        payload_group = [g for g in report["groups"] if g["field"] == "payload_kg" and g["layer"] == "record"]
        ok(payload_group and payload_group[0]["makers"]
           and any(m["maker"] == "Acme Robotics" for m in payload_group[0]["makers"]),
           "findings are grouped by field and maker")

        # writing reports is deterministic and does not touch the data
        lint_units.write_report(tmp, report)
        j1 = open(os.path.join(tmp, "data", "reports", "unit_lint.json"), encoding="utf-8").read()
        m1 = open(os.path.join(tmp, "data", "reports", "unit_lint.md"), encoding="utf-8").read()
        report2 = lint_units.build_report(tmp)
        lint_units.write_report(tmp, report2)
        j2 = open(os.path.join(tmp, "data", "reports", "unit_lint.json"), encoding="utf-8").read()
        m2 = open(os.path.join(tmp, "data", "reports", "unit_lint.md"), encoding="utf-8").read()
        ok(j1 == j2 and m1 == m2, "report output is deterministic")
        ok("quad-heavy" in m1 and "https://acme.example/quad-heavy" in m1,
           "markdown report lists the record id and source URL")
        after = {p: hashlib.sha256(open(p, "rb").read()).hexdigest() for p in before}
        ok(before == after, "lint leaves data files untouched")

        # CLI: warning count, exit 0 by default, --strict exits 1
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = lint_units.main(["--root", tmp, "--check"])
        ok(rc == 0 and "warning(s)" in buf.getvalue() and "record fields" in buf.getvalue(),
           "--check prints the warning count and exits 0", buf.getvalue().strip())
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = lint_units.main(["--root", tmp, "--check", "--strict"])
        ok(rc == 1, "--strict exits 1 when there is a warning")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def test_real_data():
    t0 = time.time()
    report = lint_units.build_report(ROOT)
    elapsed = time.time() - t0
    ok(elapsed < 30, f"lint runs under 30 s on the real data ({elapsed:.2f}s)")
    report2 = lint_units.build_report(ROOT)
    ok(json.dumps(report, sort_keys=True, ensure_ascii=False) ==
       json.dumps(report2, sort_keys=True, ensure_ascii=False), "real-data report is deterministic")
    ok(report["records_scanned"] > 1000, "scans the catalog records", str(report["records_scanned"]))
    ok(report["spec_sheets_scanned"] > 100, "scans the spec sheets", str(report["spec_sheets_scanned"]))
    for field in ("payload_kg", "max_speed_mps", "runtime_h", "height_mm", "battery_wh", "weight_kg",
                  "operating_noise_db"):
        ok(field in report["fields_checked"], f"field {field} is covered")
    ok(report["summary"]["warnings"] == len(report["findings"]),
       "summary warning count equals the findings list")
    ok(all(f["source"].startswith(("http://", "https://")) for f in report["findings"]),
       "every real-data finding has an http(s) source URL")
    # committed report files are present and consistent with the markdown renderer
    pj = os.path.join(ROOT, lint_units.REPORT_JSON)
    pm = os.path.join(ROOT, lint_units.REPORT_MD)
    ok(os.path.exists(pj) and os.path.exists(pm), "data/reports/unit_lint.json and .md are present")
    if os.path.exists(pj):
        saved = json.load(open(pj, encoding="utf-8"))
        ok(saved.get("report") == "unit_lint" and "summary" in saved and "groups" in saved,
           "saved JSON report has summary and groups")
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = lint_units.main(["--root", ROOT, "--check"])
    ok(rc == 0 and "warning(s)" in buf.getvalue(),
       "real-data --check exits 0 (warnings never fail CI)", buf.getvalue().strip())


def main():
    print("== fixture ==")
    test_fixture()
    print("== real data ==")
    test_real_data()
    print()
    if fails:
        print(f"{len(fails)} FAILED: " + "; ".join(fails))
        return 1
    print("All lint_units tests passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
