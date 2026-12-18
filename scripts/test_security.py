#!/usr/bin/env python3
"""Unit test for the security and provenance fields (issue #193).

1. Data: at least 30 records carry a maker-stated security/provenance value; every `assembly_country`
   is an ISO 3166-1 alpha-2 code; every `data_residency_options` entry is an ISO code, EU or EEA and
   sorted; every `security_certs` value is one of the schema's vocabulary and in its order; every
   record with a value has a `security_source`/`security_sources` that is also in `sources` and a
   `security_checked` date; no record says offline_operation true and cloud_required true; no value
   is a string where a boolean is expected.
2. The helpers the pages use: `SEC_FIELDS`, `SEC_FILTERS`, `hasSecurity` and `securitySource` are read
   out of assets/app.js and run through quickjs (python3 -m pip install quickjs), so what is tested is
   what ships. A record without the values joins neither chip and hasSecurity is false.
3. EN/KO parity: every string the robot and index pages use exists in both languages, and the pages
   reference the helpers and query keys (?sec=offline, ?sec=certified) instead of re-deriving them.
4. Exports: the CSV columns, md/llms rows and JSON-LD properties exist for the new fields.

Run: python3 scripts/test_security.py
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
ROBOTS = os.path.join(ROOT, "data", "robots.json")
APP_JS = os.path.join(ROOT, "assets", "app.js")
I18N_JS = os.path.join(ROOT, "assets", "i18n.js")

SEC_CERTS = ["ETSI EN 303 645", "EN 18031", "IEC 62443-4-1", "IEC 62443-4-2", "IEC 62443",
             "ISO/IEC 27001", "ISO/IEC 27017", "ISO/IEC 27018", "ISO/IEC 27701",
             "SOC 2 Type II", "SOC 2 Type I", "SOC 3", "TISAX", "KC", "UL 2900",
             "FIPS 140-2", "FIPS 140-3", "FedRAMP"]
BOOLS = ["offline_operation", "cloud_required", "secure_boot", "signed_ota_updates", "sbom_available"]
VALUE_FIELDS = ["assembly_country", "offline_operation", "cloud_required", "data_residency_options",
                "security_certs", "secure_boot", "signed_ota_updates", "sbom_available"]
NEW_I18N = ["sec_title", "sec_assembly", "sec_offline", "sec_cloud", "sec_residency", "sec_certs",
            "sec_secure_boot", "sec_signed_ota", "sec_sbom", "sec_source", "sec_checked", "sec_note",
            "sec_absence", "sec_none", "sec_see_offline", "sec_see_certified", "flt_sec",
            "sec_offline_chip", "sec_certified_chip", "sec_chip_note"]

fails = []


def ok(cond, label, detail=""):
    print(("ok   " if cond else "FAIL ") + label + (("  — " + detail) if detail and not cond else ""))
    if not cond:
        fails.append(label)


def main():
    robots = json.load(open(ROBOTS, encoding="utf-8"))["robots"]

    # 1. data invariants
    bad = []
    filled = 0
    for r in robots:
        rid = r["id"]
        if not any(r.get(k) is not None for k in VALUE_FIELDS):
            continue
        filled += 1
        src = r.get("sources") or []
        ac = r.get("assembly_country")
        if ac is not None and not (isinstance(ac, str) and re.fullmatch(r"[A-Z]{2}", ac)):
            bad.append("%s: assembly_country" % rid)
        for k in BOOLS:
            v = r.get(k)
            if v is not None and v not in (True, False):
                bad.append("%s: %s not boolean" % (rid, k))
        if r.get("offline_operation") is True and r.get("cloud_required") is True:
            bad.append("%s: offline true and cloud required true" % rid)
        dr = r.get("data_residency_options")
        if dr is not None and (not isinstance(dr, list) or dr != sorted(set(dr))
                               or any(not (re.fullmatch(r"[A-Z]{2}", str(c))) for c in dr)):
            bad.append("%s: data_residency_options" % rid)
        sc = r.get("security_certs")
        if sc is not None:
            if not isinstance(sc, list) or not sc or any(x not in SEC_CERTS for x in sc):
                bad.append("%s: security_certs value" % rid)
            elif [SEC_CERTS.index(x) for x in sc] != sorted(SEC_CERTS.index(x) for x in sc):
                bad.append("%s: security_certs order" % rid)
        srcs = ([r["security_source"]] if r.get("security_source") else list(r.get("security_sources") or []))
        if not srcs:
            bad.append("%s: no security source" % rid)
        for u in srcs:
            if not str(u).startswith("http") or u not in src:
                bad.append("%s: security source not in sources" % rid)
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(r.get("security_checked") or "")):
            bad.append("%s: security_checked" % rid)
    ok(not bad, "data: security fields are consistent", "; ".join(bad[:5]))
    print("     filled records: %d" % filled)
    ok(filled >= 30, "data: at least 30 records carry a security/provenance value")

    # 2. the shipped helpers, through quickjs
    app = open(APP_JS, encoding="utf-8").read()
    m_val = re.search(r"const hasVal=[^\n]*\n", app)
    m_help = re.search(r"const SEC_FIELDS=\[[^\n]*\nconst SEC_FILTERS=\[[^\n]*\nconst hasSecurity=[^\n]*\nconst securitySource=[^\n]*\n", app)
    ok(bool(m_val and m_help), "app.js: hasVal and the SEC_FIELDS/SEC_FILTERS/hasSecurity/securitySource helpers are there")
    if m_val and m_help:
        import quickjs
        sample = [
            {"id": "a", "offline_operation": True, "cloud_required": False, "security_certs": ["ISO/IEC 27001"],
             "security_source": "https://x/a"},
            {"id": "b", "offline_operation": False, "cloud_required": True, "security_source": "https://x/b"},
            {"id": "c"},
        ]
        src = (m_val.group(0) + m_help.group(0) +
               "const S=%s;JSON.stringify(S.map(r=>({h:hasSecurity(r),f:SEC_FILTERS.filter(([,p])=>p(r)).map(([k])=>k),"
               "s:securitySource(r)})))" % json.dumps(sample))
        out = json.loads(quickjs.Context().eval(src))
        ok(out[0]["h"] is True and out[0]["f"] == ["offline", "certified"] and out[0]["s"] == "https://x/a",
           "helpers: an offline, certified record joins both chips and reports its source")
        ok(out[1]["h"] is True and out[1]["f"] == [] and out[2]["h"] is False and out[2]["f"] == [],
           "helpers: a record that needs cloud joins no chip; an empty record joins none")

    # 3. i18n parity and page wiring
    i18n = open(I18N_JS, encoding="utf-8").read()
    ko_at = i18n.find("\nko:{")
    en_text, ko_text = i18n[:ko_at], i18n[ko_at:]
    missing = [k for k in NEW_I18N
               if not re.search(r"[{,\s]%s:\"" % re.escape(k), en_text)
               or not re.search(r"[{,\s]%s:\"" % re.escape(k), ko_text)]
    ok(not missing, "i18n: every security string exists in EN and KO", ", ".join(missing))
    for page, needles in (
        ("robot.html", ["hasSecurity(r)", "sec_absence", "security_certs", "security_checked", "secPanel",
                        "index.html?sec=offline", "index.html?sec=certified", "sec_certs"]),
        ("index.html", ["secchips", "secPass(r)", "SEC_FILTERS", 'set("sec"', "P0.get(\"sec\")"]),
    ):
        text = open(os.path.join(ROOT, page), encoding="utf-8").read()
        miss = [n for n in needles if n not in text]
        ok(not miss, "%s: uses the security helpers and strings" % page, ", ".join(miss))

    # 4. exports
    import catalog_data
    for col in ("assembly_country", "offline_operation", "cloud_required", "data_residency_options",
                "security_certs", "secure_boot", "signed_ota_updates", "sbom_available", "security_source",
                "security_checked", "security_note"):
        ok(col in catalog_data.CSV_COLUMNS, "CSV: column %s exists" % col)
    llms = open(os.path.join(ROOT, "scripts", "build_llms.py"), encoding="utf-8").read()
    ok("def security_rows(" in llms and "## Security and provenance" in llms, "md/llms: security section is built")
    jl = open(os.path.join(ROOT, "scripts", "build_jsonld.py"), encoding="utf-8").read()
    ok("def security_props(" in jl, "JSON-LD: security properties are built")

    print("")
    if fails:
        print("security: %d check(s) failed" % len(fails))
        return 1
    print("security: all checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
