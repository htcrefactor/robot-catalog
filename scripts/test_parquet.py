#!/usr/bin/env python3
"""Tests for the Parquet export and Hugging Face dataset card (issue #202).

Needs PyArrow and pandas:  python3 -m pip install -r scripts/requirements.txt

1. Files and footer: both Parquet files exist, the pure-Python footer reader (used by validate.py
   without PyArrow) agrees with PyArrow on row count and top-level columns, and each metadata hash
   equals the current data.
2. robots.parquet: one row per record in data/robots.json (same count, same ids, same order),
   every core column and value equals the stored record, null where the record is empty, and the
   mixed bool/text fields keep their stored text.
3. robot_specs.parquet: every non-empty stored full-spec row is present once, in order, with its
   stored value, unit, note, ref and source URL; no empty value or placeholder row; `official` is
   true exactly where the record's verification is "official", and the verification column keeps
   unconfirmed apart.
4. Determinism: rebuilding unchanged data gives byte-identical files.
5. validate.py catches a mismatch: dropping a record, or changing a value without rebuilding, makes
   build_parquet.check fail; a non-Parquet footer fails cleanly.
6. Quickstart: examples/load.py and the notebook code run (with the URL base swapped for the local
   export folder) and return the quadrupeds with payload >= 10 kg.
7. Docs: dataset card frontmatter and markers, data.html links with GTM/meta description kept,
   i18n EN/KO keys, llms.txt section, the HF workflow snapshot (secret from Actions, none committed),
   and merge.py calling the Parquet build.

Run: python3 scripts/test_parquet.py
"""
import contextlib
import io
import json
import os
import shutil
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import build_parquet as bp  # noqa: E402

try:
    import pyarrow as pa
    import pyarrow.parquet as pq
except ImportError:  # pragma: no cover
    print("PyArrow is needed: python3 -m pip install -r scripts/requirements.txt")
    sys.exit(2)

fails = []


def ok(cond, label, detail=""):
    print(("ok   " if cond else "FAIL ") + label + (("  — " + detail) if detail and not cond else ""))
    if not cond:
        fails.append(label)


def read_table(path):
    return pq.read_table(path).to_pylist()


def main():
    robots_data, specs = bp.load_inputs(ROOT)
    robots = robots_data["robots"]
    meta = robots_data["meta"]
    ids = {r["id"] for r in robots}
    export_dir = os.path.join(ROOT, "data", "export")
    rp = os.path.join(export_dir, bp.ROBOTS_FILE)
    sp = os.path.join(export_dir, bp.SPECS_FILE)
    expected_core = bp.core_rows(robots)
    expected_specs = bp.spec_rows(robots, specs)
    digest = bp.export_hash(expected_core, expected_specs)

    # 1. Files, footer reader and metadata ---------------------------------------------------
    ok(os.path.exists(rp) and os.path.exists(sp), "data/export holds robots.parquet and robot_specs.parquet")
    ok(os.path.exists(os.path.join(export_dir, bp.CARD_FILE)), "data/export/README.md (dataset card) exists")
    for path, cols, label in ((rp, [c for c, _ in bp.CORE_COLUMNS], "robots.parquet"),
                              (sp, [c for c, _ in bp.SPEC_COLUMNS], "robot_specs.parquet")):
        foot = bp.parquet_footer(path)
        pf = pq.ParquetFile(path)
        ok(foot["num_rows"] == pf.metadata.num_rows, "%s: footer row count agrees with PyArrow (%d)" % (label, foot["num_rows"]))
        ok(foot["columns"] == cols == pf.schema_arrow.names,
           "%s: footer top-level columns agree with PyArrow and the build schema (%d columns)" % (label, len(cols)),
           "%r vs %r" % (foot["columns"][:5], pf.schema_arrow.names[:5]))
        kv = foot["metadata"]
        ok(kv.get(bp.META_VERSION) == meta["version"] and kv.get(bp.META_COUNT) == str(len(robots))
           and kv.get(bp.META_SPEC_ROWS) == str(len(expected_specs)) and kv.get(bp.META_HASH) == digest
           and kv.get(bp.META_LICENSE) == meta["license"],
           "%s: key-value metadata names the current catalog, counts and hash %s" % (label, digest))
    ok(bp.parquet_footer(rp)["num_rows"] == len(robots) == meta["count"],
       "robots.parquet row count equals data/robots.json count (%d)" % len(robots))

    # 2. robots.parquet ------------------------------------------------------------------------
    got_core = read_table(rp)
    ok(len(got_core) == len(expected_core) == len(robots), "robots.parquet has one row per robot (%d)" % len(got_core))
    ok([r["id"] for r in got_core] == sorted(ids), "robots.parquet ids are every robots.json id once, sorted by id")
    ok([r["id"] for r in got_core] == [r["id"] for r in expected_core], "robots.parquet id order matches the build")
    diff_core = [(g.get("id"), k) for g, e in zip(got_core, expected_core) for k in e
                 if g.get(k) != e.get(k)]
    ok(not diff_core, "every robots.parquet cell equals the stored record (null where empty, nothing added)",
       ", ".join("%s.%s" % d for d in diff_core[:5]))
    schema = pq.read_schema(rp)
    want_types = {"string": pa.string(), "bool": pa.bool_(), "float": pa.float64(), "int": pa.int64(),
                  "bool_text": pa.string(), "list": pa.list_(pa.string())}
    bad_types = [c for c, kind in bp.CORE_COLUMNS if schema.field(c).type != want_types[kind]]
    ok(not bad_types, "robots.parquet column types match the build schema", ", ".join(bad_types[:5]))
    by_id = {r["id"]: r for r in got_core}
    spot = by_id.get("boston-dynamics-spot") or {}
    ok(spot.get("weight_kg") == 33.8 and spot.get("payload_kg") is None and spot.get("battery_wh") == 564.0
       and isinstance(spot.get("sources"), list) and spot.get("verification") == "official",
       "stored values are passed through (Spot: weight 33.8, payload null, 564 Wh, sources list)")
    mixed = by_id.get("galbot-g1") or {}
    ok(mixed.get("onboard_compute") == "NVIDIA Jetson AGX Orin 64GB",
       "mixed bool/text field onboard_compute keeps the stored text (galbot-g1)")
    bool_vals = {r["onboard_compute"] for r in got_core if r["onboard_compute"] is not None}
    ok({"true", "false"} <= bool_vals, "mixed bool/text field writes stored booleans as true/false text")
    empty_lists = [r["id"] for r in robots if r.get("sources") == [] and by_id[r["id"]]["sources"] is not None]
    ok(not empty_lists, "an empty list column is null, not an empty list", ", ".join(empty_lists[:3]))

    # 3. robot_specs.parquet --------------------------------------------------------------------
    got_specs = read_table(sp)
    ok(len(got_specs) == len(expected_specs), "robot_specs.parquet has %d rows, one per non-empty stored spec value" % len(got_specs))
    ok(got_specs == expected_specs, "every robot_specs.parquet row equals the stored spec row (value, unit, source, official, verification)")
    stored_rows = 0
    for r in robots:
        stored_rows += sum(1 for s in (specs.get(r["id"]) or {}).get("specs") or []
                           if s.get("key") and s.get("value") is not None
                           and not (isinstance(s.get("value"), str) and not s["value"].strip()))
    ok(len(got_specs) == stored_rows and all(
        s["value"] is not None and str(s["value"]).strip() != "" for s in got_specs),
       "no row with an empty value; no placeholder rows (%d non-empty stored values)" % stored_rows)
    ok(all(s["robot_id"] in ids for s in got_specs), "every robot_id in robot_specs.parquet is a robots.json id")
    ok(all(str(s["source_url"]).startswith(("http://", "https://")) for s in got_specs),
       "every long-form row carries its stored source URL")
    official_ids = {r["id"] for r in robots if r.get("verification") == "official"}
    unconf_ids = {r["id"] for r in robots if r.get("verification") == "unconfirmed"}
    ok(all(s["official"] == (s["robot_id"] in official_ids) for s in got_specs),
       "official is true exactly where the record's verification is official")
    ok(all(s["official"] is False and s["verification"] == "unconfirmed"
           for s in got_specs if s["robot_id"] in unconf_ids),
       "unconfirmed records stay in the data with official false and verification unconfirmed (%d rows)"
       % sum(1 for s in got_specs if s["robot_id"] in unconf_ids))
    ok(any(s["robot_id"] in unconf_ids for s in got_specs), "at least one unconfirmed spec row is exported")
    num_rows = [s for s in got_specs if s["value_num"] is not None]
    ok(len(num_rows) > 2500 and all(float(s["value"]) == s["value_num"] for s in num_rows),
       "value_num mirrors the stored numbers and equals the text value (%d rows)" % len(num_rows))
    bool_rows = [s for s in got_specs if s["value_bool"] is not None]
    ok(len(bool_rows) == 212 and all(s["value"] in ("true", "false") and isinstance(s["value_bool"], bool) for s in bool_rows),
       "value_bool mirrors the stored booleans (%d rows)" % len(bool_rows))
    # duplicate keys inside one robot are kept (one fact per row, never collapsed)
    dup_pairs = {(s["robot_id"], s["key"]) for s in got_specs}
    ok(len(got_specs) > len(dup_pairs), "a robot's repeated key rows are all kept (%d rows, %d robot+key pairs)"
       % (len(got_specs), len(dup_pairs)))
    spec_schema = pq.read_schema(sp)
    want_spec_types = {"string": pa.string(), "bool": pa.bool_(), "float": pa.float64()}
    bad_spec_types = [c for c, kind in bp.SPEC_COLUMNS if spec_schema.field(c).type != want_spec_types[kind]]
    ok(not bad_spec_types, "robot_specs.parquet column types match the build schema", ", ".join(bad_spec_types[:5]))
    for col in ("robot_id", "key", "value", "unit", "source_url", "official"):
        ok(col in got_specs[0], "robot_specs.parquet carries the required column %s" % col)

    # 4. Determinism ------------------------------------------------------------------------------
    rb, sb, stats = bp.build_all(robots_data, specs)
    ok(rb == open(rp, "rb").read() and sb == open(sp, "rb").read(),
       "rebuilding unchanged data is byte-identical (robots %d bytes, specs %d bytes)" % (len(rb), len(sb)))
    ok(stats["robots_rows"] == len(robots) and stats["specs_rows"] == len(got_specs)
       and stats["hash"] == digest, "build stats report the same rows and hash")

    # 5. validate.py catches a mismatch -----------------------------------------------------------
    with tempfile.TemporaryDirectory() as tmp:
        def make_root(drop_id=None, bump_id=None):
            t = os.path.join(tmp, "root%d" % len(os.listdir(tmp)))
            os.makedirs(os.path.join(t, "data", "export"))
            for src in ("data.html", "llms.txt"):
                shutil.copy(os.path.join(ROOT, src), os.path.join(t, src))
            for sub in ("assets", "examples", "docs"):
                shutil.copytree(os.path.join(ROOT, sub), os.path.join(t, sub))
            os.symlink(os.path.join(ROOT, "data", "specs"), os.path.join(t, "data", "specs"))
            # the Wikidata maker mapping feeds the maker_wikidata_qid column (issue #250)
            shutil.copy(os.path.join(ROOT, "data", "wikidata_makers.json"),
                        os.path.join(t, "data", "wikidata_makers.json"))
            for name in (bp.ROBOTS_FILE, bp.SPECS_FILE, bp.CARD_FILE):
                shutil.copy(os.path.join(export_dir, name), os.path.join(t, "data", "export", name))
            changed = json.loads(json.dumps(robots_data))
            if drop_id:
                changed["robots"] = [r for r in changed["robots"] if r["id"] != drop_id]
                changed["meta"]["count"] = len(changed["robots"])
            if bump_id:
                for r in changed["robots"]:
                    if r["id"] == bump_id:
                        r["payload_kg"] = (r.get("payload_kg") or 0) + 1
            with open(os.path.join(t, "data", "robots.json"), "w", encoding="utf-8") as f:
                json.dump(changed, f, ensure_ascii=False)
            return t

        clean = make_root()
        ok(bp.check(clean) == [], "build_parquet.check passes on an unchanged copy", "; ".join(bp.check(clean)[:2]))
        dropped = make_root(drop_id=robots[0]["id"])
        errs = bp.check(dropped)
        ok(any("robots.parquet has" in e and "rows" in e for e in errs),
           "validate fails when robots.parquet row count differs from data/robots.json", "; ".join(errs[:2]))
        bumped = make_root(bump_id="boston-dynamics-spot")
        errs = bp.check(bumped)
        ok(any("content hash" in e for e in errs),
           "validate fails when a value changes without rebuilding the export", "; ".join(errs[:2]))
        bogus = os.path.join(tmp, "not-a-parquet-file")
        with open(bogus, "wb") as f:
            f.write(b"not a parquet file")
        try:
            bp.parquet_footer(bogus)
            ok(False, "parquet_footer rejects a non-Parquet file")
        except ValueError:
            ok(True, "parquet_footer rejects a non-Parquet file")

    # 6. Quickstart examples ------------------------------------------------------------------------
    heavy_n = sum(1 for r in robots if r.get("category") == "Quadruped"
                  and isinstance(r.get("payload_kg"), (int, float)) and r["payload_kg"] >= 10)
    load_src = open(os.path.join(ROOT, "examples", "load.py"), encoding="utf-8").read()
    local_base = "file://" + export_dir.replace(os.sep, "/") + "/"
    run_src = load_src.replace("https://htcrefactor.github.io/robot-catalog/data/export/", local_base)
    buf = io.StringIO()
    ns = {"__name__": "__main__"}
    try:
        with contextlib.redirect_stdout(buf):
            exec(compile(run_src, "examples/load.py", "exec"), ns)
        out = buf.getvalue()
        ok(out.count("\n") >= heavy_n + 1 and "payload_kg" in out and "source_url" in out,
           "examples/load.py runs and prints the payload >= 10 kg quadrupeds (%d rows) and spec rows" % heavy_n)
        ok(len(ns["heavy"]) == heavy_n and set(ns["heavy"]["category"]) == {"Quadruped"}
           and ns["heavy"]["payload_kg"].min() >= 10 and ns["heavy"]["id"].is_unique,
           "examples/load.py filter selects exactly the %d quadrupeds with payload >= 10 kg" % heavy_n)
    except Exception as e:
        ok(False, "examples/load.py runs without error", repr(e))
    nb = json.load(open(os.path.join(ROOT, "docs", "notebook.ipynb"), encoding="utf-8"))
    cells = ["".join(c.get("source") or []) for c in nb.get("cells") or [] if c.get("cell_type") == "code"]
    nbns = {}
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            for src in cells:
                exec(compile(src.replace("https://htcrefactor.github.io/robot-catalog/data/export/", local_base),
                             "docs/notebook.ipynb", "exec"), nbns)
        ok("heavy_quadrupeds" in nbns and len(nbns["heavy_quadrupeds"]) == heavy_n
           and "spot" in nbns and len(nbns["spot"]) > 0,
           "docs/notebook.ipynb code cells run and return the same filter and Spot's spec rows")
    except Exception as e:
        ok(False, "docs/notebook.ipynb code cells run without error", repr(e))

    # 7. Docs, UI strings and pipeline wiring -------------------------------------------------------
    card = open(os.path.join(export_dir, bp.CARD_FILE), encoding="utf-8").read()
    ok(card.startswith("---\n") and "license: cc-by-4.0" in card.split("\n---", 1)[0]
       and "config_name: robots" in card and "path: robots.parquet" in card
       and "config_name: robot_specs" in card and "path: robot_specs.parquet" in card,
       "dataset card has Hugging Face frontmatter with licence and both configs")
    ok("HF_TOKEN" in card and "secrets" in card and "hf upload" in card and "huggingface_hub" in card,
       "dataset card documents the HF push workflow with an Actions secret")
    wf = open(os.path.join(ROOT, "snapshots", "hf-dataset.workflow.yml"), encoding="utf-8").read()
    ok("${{ secrets.HF_TOKEN }}" in wf and "data/export" in wf and "--repo-type dataset" in wf,
       "snapshots/hf-dataset.workflow.yml reads HF_TOKEN from Actions secrets and uploads data/export")
    ok("hf_" not in wf.replace("hf-dataset", "").replace("hf upload", "") and "HF_TOKEN=..." not in wf,
       "no literal Hugging Face token is committed in the workflow snapshot")
    page = open(os.path.join(ROOT, "data.html"), encoding="utf-8").read()
    head = page.split("</head>", 1)[0]
    ok("GTM-N5QZLXVX" in head and 'name="description"' in head, "data.html head keeps GTM-N5QZLXVX and the meta description")
    ok(all(x in page for x in ("data/export/robots.parquet", "data/export/robot_specs.parquet",
                               "data/export/README.md", 'data-i18n="data_parquet_h"',
                               'data-i18n="data_parquet_py"', 'id="parquet"')) and
       "pandas as pd" in page and "payload_kg" in page, "data.html links the export, the card and the pandas example")
    import build_usecases
    strings, _ = build_usecases.load_strings()
    ok(all(k in strings["en"] and k in strings["ko"] for k in bp.REQUIRED_I18N),
       "assets/i18n.js carries every data_parquet_* key in EN and KO")
    ok(set(strings["en"]) == set(strings["ko"]), "assets/i18n.js EN/KO keys are in parity")
    llms = open(os.path.join(ROOT, "llms.txt"), encoding="utf-8").read()
    ok(all(x in llms for x in ("## Parquet export", "data/export/robots.parquet", "data/export/robot_specs.parquet",
                               "data/export/README.md", "examples/load.py", "docs/notebook.ipynb")),
       "llms.txt has the Parquet export section with every link")
    merge_src = open(os.path.join(ROOT, "scripts", "merge.py"), encoding="utf-8").read()
    ok("import build_parquet" in merge_src and "build_parquet.write_all()" in merge_src,
       "merge.py regenerates the Parquet export on every merge")
    ok(bp.check(ROOT) == [], "build_parquet.check reports no problem on the repository", "; ".join(bp.check(ROOT)[:2]))

    print("\n%d checks failed" % len(fails) if fails else "\nall checks passed")
    sys.exit(1 if fails else 0)



if __name__ == "__main__":
    main()
