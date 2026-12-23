#!/usr/bin/env python3
"""Tests for per-spec field sources (issue #222).

1. Validation: the data/field_sources rules fire — unknown id, a non-spec / null / metadata field,
   a non-https URL, a denylisted aggregator/competitor host (static list and the record's own
   `seen_on` host), `derived` required when the record's note says the value is derived, bad
   `checked`, unknown keys — and a valid document passes. Zero files under data/field_sources/ is
   valid (validate_dir returns no error).
2. Merge: `with_field_sources()` merges the entries for filled fields, counts `sourced_fields` /
   `filled_fields` / `field_source_ratio` as coverage (never a score), ignores null fields and
   leaves a record without a file at 0; `merge.field_changes()` ignores the generated keys so a
   source link does not show up as a spec change; data/robots.json matches the fresh merge.
3. Migration integrity: every entry in the repo's files that carries `migrated: true` points at
   one of the record's group-level `*_source` URLs and names a filled field in that group; the
   migration script is idempotent, keeps an existing field entry, copies `archive` when
   data/archive.json has it, and never attributes a single record-level `sources` URL or the
   `data_source` attribution to a field.
4. Denylist: aggregator hosts and their subdomains are rejected; a maker host passes.
5. Warning-only CI check: a changed spec value warns without a new/updated field source entry, and
   is quiet when the entry is updated or the value is unchanged.
6. Pages and i18n: EN/KO parity for fsrc_* / fresh_src_* keys, robot.html, specs.js and
   freshness.html wire the helpers, and freshness.html carries the coverage table.

Run: python3 scripts/test_field_sources.py
"""
import copy
import json
import os
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import field_sources as fs  # noqa: E402
import migrate_field_sources as mig  # noqa: E402
import check_field_sources as cfs  # noqa: E402

fails = []


def ok(cond, label, detail=""):
    print(("ok   " if cond else "FAIL ") + label + (("  — " + detail) if detail and not cond else ""))
    if not cond:
        fails.append(label)


def load_parts():
    robots = {}
    for name in sorted(os.listdir(os.path.join(ROOT, "data", "parts"))):
        if name.endswith(".json"):
            with open(os.path.join(ROOT, "data", "parts", name), encoding="utf-8") as f:
                for r in json.load(f):
                    robots[r["id"]] = r
    return robots


def sample_rec():
    return {
        "id": "demo-bot", "name": "Demo", "manufacturer": "Demo Co", "category": "Humanoid",
        "height_mm": 1600, "weight_kg": 50, "max_speed_mps": 2.0, "payload_kg": None,
        "battery_wh": 1000, "notes": "battery_wh computed from 48V×21Ah.",
        "sources": ["https://demo.example/bot"],
    }


def main():
    robots = load_parts()
    built = {r["id"]: r for r in json.load(open(os.path.join(ROOT, "data", "robots.json"), encoding="utf-8"))["robots"]}

    # 1. Validation on the repo data and on synthetic documents --------------------------------
    errs, warns = fs.validate_dir(robots, ROOT)
    ok(not errs, "data/field_sources passes validate_dir on the repository data", "; ".join(errs[:3]))
    ok(not any("quote is" in w for w in warns), "no over-long quote warning", "; ".join(warns[:3]))

    rec = sample_rec()
    good = {"id": "demo-bot", "fields": {
        "height_mm": {"url": "https://demo.example/bot", "locator": "Specs", "quote": "1600 mm", "checked": "2026-12-23"},
        "battery_wh": {"url": "https://demo.example/bot", "locator": "Specs", "quote": "48V 21Ah",
                       "checked": "2026-12-23", "derived": "V × Ah"},
    }}
    e, w = fs.validate_doc("demo-bot", rec, good)
    ok(not e, "a valid document passes validation", "; ".join(e))

    def bad_doc(mutate):
        doc = copy.deepcopy(good)
        mutate(doc)
        return fs.validate_doc("demo-bot", rec, doc)[0]

    ok(any("not a spec field" in x for x in bad_doc(lambda d: d["fields"].update({"name": {"url": "https://demo.example/x"}}))),
       "a metadata field (name) is rejected")
    ok(any("not a spec field" in x for x in bad_doc(lambda d: d["fields"].update({"no_such": {"url": "https://demo.example/x"}}))),
       "an unknown field key is rejected")
    ok(any("null on record" in x for x in bad_doc(lambda d: d["fields"].update({"payload_kg": {"url": "https://demo.example/x"}}))),
       "a null field on the record is rejected")
    ok(any("https URL" in x for x in bad_doc(lambda d: d["fields"]["height_mm"].update({"url": "http://demo.example/bot"}))),
       "a non-https URL is rejected")
    ok(any("denylist" in x for x in bad_doc(lambda d: d["fields"]["height_mm"].update({"url": "https://www.humanoidstore.co/robots/demo"}))),
       "an aggregator host is rejected")
    ok(any("denylist" in x for x in bad_doc(lambda d: d["fields"]["height_mm"].update({"url": "https://shop.humanoidstore.co/x"}))),
       "a subdomain of an aggregator is rejected")
    e2, _ = fs.validate_doc("demo-bot", rec, good, fs.seen_on_hosts(robots))
    ok(not e2, "a maker host passes the denylist check")
    ok(any("denylist" in x for x in fs.validate_doc(
        "demo-bot", rec, {**good, "fields": {"height_mm": {"url": "https://embodied.guide/demo", "checked": "2026-12-23"}}},
        fs.seen_on_hosts(robots))[0]), "a competitor catalog host seen in seen_on is rejected")
    ok(any("derived" in x for x in bad_doc(lambda d: d["fields"]["battery_wh"].pop("derived"))),
       "derived is required when the record note says the value was derived")
    ok(any("YYYY-MM-DD" in x for x in bad_doc(lambda d: d["fields"]["height_mm"].update({"checked": "23/12/2026"}))),
       "a malformed checked date is rejected")
    ok(any("unknown keys" in x for x in bad_doc(lambda d: d["fields"]["height_mm"].update({"confidence": "high"}))),
       "an unknown entry key is rejected")
    ok(any("file name" in x for x in fs.validate_doc("other-id", rec, good)[0]),
       "an id that does not match the file name is rejected")
    ok(any("unknown top-level keys" in x for x in bad_doc(lambda d: d.update({"note": "x"}))),
       "an unknown top-level key is rejected")

    # Zero files is valid: a root with no data/field_sources directory at all.
    with tempfile.TemporaryDirectory() as tmp:
        e0, w0 = fs.validate_dir(robots, tmp)
        ok(e0 == [] and w0 == [], "zero field_sources files validates with no error", repr(e0[:2]))
        ok(fs.load_docs(tmp) == {}, "load_docs on a missing directory returns {}")
        z = fs.with_field_sources(rec, None)
        ok(z["sourced_fields"] == 0 and z["filled_fields"] == 4 and z["field_source_ratio"] == 0
           and "field_sources" not in z, "a record without a file carries 0 sourced fields and no map", repr(z))

    # 2. Merge ---------------------------------------------------------------------------------
    m = fs.with_field_sources(rec, good)
    ok(m["sourced_fields"] == 2 and m["filled_fields"] == 4 and m["field_source_ratio"] == 0.5,
       "with_field_sources merges entries and counts coverage", repr({k: m.get(k) for k in fs.GENERATED_KEYS}))
    ok(list(m["field_sources"]) == ["height_mm", "battery_wh"], "merged fields keep SPEC_FIELDS order",
       repr(list(m["field_sources"])))
    partial = {"fields": {**good["fields"], "payload_kg": {"url": "https://demo.example/x", "checked": "2026-12-23"}}}
    ok("payload_kg" not in fs.merged_fields(rec, partial), "an entry for a null field is not merged")
    ok(fs.check_merged(robots, list(built.values()), ROOT) == [], "data/robots.json carries the fresh merge",
       "; ".join(fs.check_merged(robots, list(built.values()), ROOT)[:2]))
    # generated keys do not enter history diffs
    import merge as mg
    ok(mg.field_changes({"height_mm": 1}, {"height_mm": 1, "sourced_fields": 1, "filled_fields": 2,
                                           "field_source_ratio": 0.5, "field_sources": {}}) == [],
       "merge.field_changes ignores the generated field-source keys")
    ok(mg.field_changes({"height_mm": 1}, {"height_mm": 2}) != [], "merge.field_changes still sees real value changes")

    # 3. Migration integrity -------------------------------------------------------------------
    docs = fs.load_docs(ROOT)
    bad_mig = []
    for rid, doc in docs.items():
        rec = robots.get(rid)
        if not rec:
            bad_mig.append(f"{rid}: unknown id")
            continue
        for field, e in (doc.get("fields") or {}).items():
            if not e.get("migrated"):
                continue
            group = [g for g, fields in fs.GROUP_FIELDS.items() if field in fields]
            if not group:
                bad_mig.append(f"{rid}.{field}: migrated field is in no group")
                continue
            if e.get("url") not in [rec.get(g) for g in group]:
                bad_mig.append(f"{rid}.{field}: url is not the record's group source")
            if fs.notes_say_derived(rec, field) and not e.get("derived"):
                # a migrated group URL that carries a value the note calls derived still needs derived
                bad_mig.append(f"{rid}.{field}: derived missing on a migrated entry")
    ok(not bad_mig, "every migrated entry points at its group source and a filled group field",
       "; ".join(bad_mig[:5]))
    ok(all(e.get("checked") for d in docs.values() for e in d["fields"].values()),
       "migrated entries carry a checked date")
    n_mig = sum(1 for d in docs.values() for e in d["fields"].values() if e.get("migrated"))
    ok(n_mig > 0, f"the repository has migrated entries ({n_mig} fields in {len(docs)} files)")

    with tempfile.TemporaryDirectory() as tmp:
        os.makedirs(os.path.join(tmp, "data", "parts"))
        os.makedirs(os.path.join(tmp, "data", "field_sources"))
        rec2 = sample_rec()
        rec2.update({"compute_soc": "Demo SoC", "compute_tops": 50, "safety_standards": ["ISO 3691-4"],
                     "safety_source": "https://demo.example/safety", "compute_source": "https://demo.example/compute",
                     "terrain_source": "https://demo.example/terrain", "image_url": "https://demo.example/i.jpg",
                     "image_source": "https://demo.example/img", "data_source": "Maker sources (verified)"})
        rec3 = {"id": "solo-bot", "name": "Solo", "manufacturer": "Demo Co", "category": "AMR",
                "height_mm": 500, "sources": ["https://demo.example/solo"]}
        with open(os.path.join(tmp, "data", "parts", "demo.json"), "w", encoding="utf-8") as f:
            json.dump([rec2, rec3], f)
        with open(os.path.join(tmp, "data", "archive.json"), "w", encoding="utf-8") as f:
            json.dump({"demo-bot": {"sources": [{"url": "https://demo.example/compute",
                                                 "archive_url": "https://web.archive.org/web/20261201000000/https://demo.example/compute"}]}}, f)
        # pre-existing entry for safety_standards must be kept
        existing = {"id": "demo-bot", "fields": {"safety_standards": {
            "url": "https://demo.example/safety", "locator": "Confirmed table", "quote": "ISO 3691-4",
            "checked": "2026-12-20"}}}
        with open(os.path.join(tmp, "data", "field_sources", "demo-bot.json"), "w", encoding="utf-8") as f:
            json.dump(existing, f)
        s = mig.migrate("2026-12-23", root=tmp)
        mdoc = json.load(open(os.path.join(tmp, "data", "field_sources", "demo-bot.json"), encoding="utf-8"))
        fields = mdoc["fields"]
        ok(fields["safety_standards"]["locator"] == "Confirmed table" and not fields["safety_standards"].get("migrated"),
           "migration keeps an existing field entry")
        ok(fields["compute_soc"].get("migrated") is True and fields["compute_soc"]["url"] == "https://demo.example/compute",
           "migration copies compute_source onto compute fields")
        ok(fields["compute_soc"].get("archive", "").startswith("https://web.archive.org/web/"),
           "migration copies the Wayback archive when data/archive.json has one")
        ok("compute_tops" in fields and "image_url" in fields and "safety_pl" not in fields,
           "migration copies only non-null fields of the group")
        ok("height_mm" not in fields and "battery_wh" not in fields,
           "migration does not attribute the single record-level sources URL to fields")
        ok("data_source" not in fields, "data_source is never migrated as a URL")
        ok(not os.path.exists(os.path.join(tmp, "data", "field_sources", "solo-bot.json")),
           "a record with only a record-level sources URL gets no migrated file")
        with open(os.path.join(tmp, "data", "field_sources", fs.SCHEMA_DOC), "w", encoding="utf-8") as f:
            f.write("schema")
        ok(not fs.validate_dir({"demo-bot": rec2, "solo-bot": rec3}, tmp)[0], "migrated output passes validate_dir",
           "; ".join(fs.validate_dir({"demo-bot": rec2, "solo-bot": rec3}, tmp)[0][:2]))
        s2 = mig.migrate("2026-12-23", root=tmp)
        ok(s2["fields_added"] == 0 and s2["files_written"] == 0, "migration is idempotent", repr(s2))

    # 4. Denylist helpers ----------------------------------------------------------------------
    ok(fs.host_denied("www.amazon.com") and fs.host_denied("a.b.amazon.com") and fs.host_denied("droid.monster"),
       "denylisted hosts and subdomains are denied")
    ok(not fs.host_denied("www.unitree.com") and not fs.host_denied("github.com"), "a maker host is allowed")
    ok(fs.host_denied("embodied.guide", {"embodied.guide"}), "seen_on domains are denied through extra_domains")

    # 5. Warning-only CI comparison ------------------------------------------------------------
    base = {"bot": {"id": "bot", "height_mm": 100, "weight_kg": 10}}
    head = {"bot": {"id": "bot", "height_mm": 120, "weight_kg": 10}}
    no_entry = {"bot": {"id": "bot", "fields": {"height_mm": {"url": "https://m.example/x", "checked": "2026-12-23"}}}}
    old_entry = {"bot": {"id": "bot", "fields": {"height_mm": {"url": "https://m.example/x", "checked": "2026-12-20"}}}}
    w1 = cfs.compare(base, head, {}, {})
    ok(len(w1) == 1 and "changed without an entry" in w1[0], "a changed value without an entry warns", repr(w1))
    w2 = cfs.compare(base, head, old_entry, old_entry)
    ok(len(w2) == 1 and "was not updated" in w2[0], "a changed value with an unchanged entry warns", repr(w2))
    ok(cfs.compare(base, head, {}, no_entry) == [], "a changed value with a new entry is quiet")
    ok(cfs.compare(base, base, {}, {}) == [], "an unchanged value is quiet")
    ok(cfs.compare(base, {"bot": {"id": "bot", "height_mm": None, "weight_kg": 10}}, {}, {}) == [],
       "emptying a value is quiet (no source needed)")
    added = {"bot": {"id": "bot", "height_mm": 100, "weight_kg": 10}, "new": {"id": "new", "payload_kg": 5}}
    ok(any("new: spec value payload_kg" in x for x in cfs.compare(base, added, {}, {})),
       "an added record with a spec value warns without an entry")

    # 6. Pages and i18n ------------------------------------------------------------------------
    import build_usecases
    strings, _ = build_usecases.load_strings()
    need = ["fsrc_source", "fsrc_link_aria", "fsrc_not_linked", "fsrc_not_linked_short", "fsrc_checked",
            "fsrc_derived", "fsrc_migrated", "fresh_src_h", "fresh_src_sub", "fresh_src_col_records",
            "fresh_src_col_with", "fresh_src_col_filled", "fresh_src_col_sourced", "fresh_src_col_share",
            "fresh_src_total", "fresh_src_none"]
    ok(all(k in strings["en"] and k in strings["ko"] for k in need), "EN/KO parity for the field-source strings")
    ok(set(strings["en"]) == set(strings["ko"]), "assets/i18n.js EN/KO keys are in parity overall")
    app = open(os.path.join(ROOT, "assets", "app.js"), encoding="utf-8").read()
    ok(all(x in app for x in ("function fieldSourceHTML", "function fieldSourceEntry", "fsrc-tip")),
       "assets/app.js defines the field-source helpers")
    robot = open(os.path.join(ROOT, "robot.html"), encoding="utf-8").read()
    ok("fieldSourceHTML(r,f)" in robot and "fsrc-muted" not in robot,
       "robot.html adds the source link/mark through the shared helper to every spec row")
    ok("GTM-N5QZLXVX" in robot and 'name="description"' in robot, "robot.html keeps the GTM snippet and meta description")
    specs = open(os.path.join(ROOT, "assets", "specs.js"), encoding="utf-8").read()
    ok("fieldSourceEntry" in specs and "fieldSourceHTML" in specs, "specs.js adds the field-source link to its table")
    fresh = open(os.path.join(ROOT, "freshness.html"), encoding="utf-8").read()
    ok("source_coverage" in fresh and "drawSourceCoverage" in fresh and "fresh_src_h" in fresh,
       "freshness.html renders the per-category source coverage table")
    ok("GTM-N5QZLXVX" in fresh and 'name="description"' in fresh, "freshness.html keeps the GTM snippet and meta description")
    css = open(os.path.join(ROOT, "assets", "style.css"), encoding="utf-8").read()
    ok(".fsrc-tip" in css and ".fsrc-muted" in css, "assets/style.css styles the source link and tip")
    # Run the shipped JS helper through quickjs (what is tested is what ships).
    try:
        import quickjs
        src = app
        start = src.index("// ---- per-spec source links")
        end = src.index("// Per-robot change history")
        code = src[start:end]
        code = code[:code.index("// Tap (not on the link itself)")]
        ctx = quickjs.Context()
        ctx.eval("const I18N={en:{" + ",".join(
            '"%s":"%s"' % (k, strings["en"][k].replace('"', '\\"')) for k in need) + "}};"
                 "function t(k,v){let s=I18N.en[k]||k;if(v)for(const x in v)s=s.replace('{'+x+'}',v[x]);return s;}"
                 "const esc=s=>String(s??'').replace(/[&<>\"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','\"':'&quot;'}[c]));")
        ctx.eval(code)
        ctx.eval('const R=%s;' % json.dumps({"field_sources": {
            "height_mm": {"url": "https://www.1x.tech/neo", "locator": "Specs section",
                          "quote": "Height 5'6\"", "checked": "2026-12-23"}}}))
        linked = ctx.eval('fieldSourceHTML(R,"height_mm")')
        unlinked = ctx.eval('fieldSourceHTML(R,"payload_kg")')
        ok('href="https://www.1x.tech/neo"' in linked and 'fsrc-tip' in linked and 'Specs section' in linked
           and "Height 5'6" in linked and 'Checked 2026-12-23' in linked,
           "fieldSourceHTML renders the deep link with host, locator, quote and checked date")
        ok('fsrc-muted' in unlinked and 'Source not linked yet' in unlinked,
           "fieldSourceHTML renders the muted not-linked mark for a value without an entry")
    except ImportError:
        print("skip quickjs helper test (quickjs not installed)")
    ok("## 17. Per-spec field sources" in open(os.path.join(ROOT, "AGENTS.md"), encoding="utf-8").read(),
       "AGENTS.md documents the field-source rule and schema")
    ok(os.path.exists(os.path.join(ROOT, "data", "field_sources", "SCHEMA.md")), "data/field_sources/SCHEMA.md exists")

    print("\n%d checks failed" % len(fails) if fails else "\nall checks passed")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
