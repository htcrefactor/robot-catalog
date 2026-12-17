#!/usr/bin/env python3
"""Unit test for the software-ecosystem fields (issue #186).

1. Data: every `ros_distros` names a distribution from the schema's list, is sorted, and comes with a
   `ros_source` that is also in the record's `sources`; every `api_access` agrees with `api_support`
   and carries an `api_source` in `sources`; every SDK language is one of the catalog's names; every
   `sim_models` key is a format the schema knows.
2. The helpers the pages use: `sdkLangs`, `simFormats` and `rosDistros` are read out of assets/app.js
   and run through quickjs (python3 -m pip install quickjs), so what is tested is what ships.
3. EN/KO parity: every string the robot, table and chips pages use for these fields exists in both
   languages, and the pages reference the helpers instead of re-deriving the values.

Run: python3 scripts/test_software.py
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROBOTS = os.path.join(ROOT, "data", "robots.json")
APP_JS = os.path.join(ROOT, "assets", "app.js")
I18N_JS = os.path.join(ROOT, "assets", "i18n.js")

ROS_DISTROS = {"kinetic", "melodic", "noetic", "foxy", "galactic", "humble", "iron", "jazzy", "kilted", "rolling"}
SDK_LANGS = {"C", "C++", "C#", "Python", "Rust", "Java", "Go", "JavaScript", "TypeScript", "Kotlin", "Swift",
             "MATLAB", "LabVIEW"}
SIM_KEYS = {"urdf", "mjcf", "usd", "isaac", "mujoco", "gazebo"}
API_ACCESS = {"open", "gated", "none"}
NEW_I18N = ["ros_distros", "api_access", "api_open", "api_gated", "api_none", "col_sdklang", "col_sim",
            "col_rosd", "col_apiv", "sw_lang", "sw_sim", "sw_api", "all_lang", "all_simf", "all_apiv",
            "dev_apio", "dev_distro", "chips_sw_title", "chips_sw_sub"]

fails = []


def ok(cond, label, detail=""):
    print(("ok   " if cond else "FAIL ") + label + (("  — " + detail) if detail and not cond else ""))
    if not cond:
        fails.append(label)


def main():
    robots = json.load(open(ROBOTS, encoding="utf-8"))["robots"]

    # 1. data invariants
    bad = []
    for r in robots:
        rid = r["id"]
        src = r.get("sources") or []
        rd = r.get("ros_distros")
        if rd is not None:
            if not isinstance(rd, list) or not rd or any(d not in ROS_DISTROS for d in rd):
                bad.append("%s: ros_distros value" % rid)
            elif rd != sorted(set(rd)):
                bad.append("%s: ros_distros not sorted" % rid)
            if r.get("ros_support") is not True:
                bad.append("%s: ros_distros without ros_support" % rid)
            if not r.get("ros_source") or r["ros_source"] not in src:
                bad.append("%s: ros_source missing from sources" % rid)
        aa = r.get("api_access")
        if aa is not None:
            if aa not in API_ACCESS:
                bad.append("%s: api_access value" % rid)
            if aa in ("open", "gated") and r.get("api_support") is not True:
                bad.append("%s: api_access without api_support" % rid)
            if aa == "none" and r.get("api_support") is not False:
                bad.append("%s: api_access none but api_support is not false" % rid)
            if not r.get("api_source") or r["api_source"] not in src:
                bad.append("%s: api_source missing from sources" % rid)
        for lang in ((r.get("sdk") or {}).get("languages") or []):
            if lang not in SDK_LANGS:
                bad.append("%s: sdk language %r" % (rid, lang))
        for k, v in (r.get("sim_models") or {}).items():
            if k not in SIM_KEYS or not isinstance(v, dict) or not str(v.get("url", "")).startswith("http"):
                bad.append("%s: sim_models.%s" % (rid, k))
    ok(not bad, "data: ros_distros / api_access / sdk languages / sim formats are consistent", "; ".join(bad[:5]))

    filled = {
        "sim_models": sum(1 for r in robots if r.get("sim_models")),
        "sdk": sum(1 for r in robots if r.get("sdk")),
        "ros2_support": sum(1 for r in robots if r.get("ros2_support") is True),
        "ros_distros": sum(1 for r in robots if r.get("ros_distros")),
        "api_access": sum(1 for r in robots if r.get("api_access")),
    }
    print("     filled: " + ", ".join("%s %d" % (k, v) for k, v in filled.items()))
    ok(filled["sim_models"] >= 40 and filled["api_access"] >= 40 and filled["ros2_support"] >= 20,
       "data: at least 40 records carry a simulation model and an access mode")

    # 2. the shipped helpers, through quickjs
    app = open(APP_JS, encoding="utf-8").read()
    m_sim = re.search(r"const SIMK=\[[^\]]*\];\nconst hasSim=[^\n]*\n", app)
    m_help = re.search(r"const sdkLangs=[^\n]*\nconst simFormats=[^\n]*\nconst rosDistros=[^\n]*\n", app)
    m_dev = re.search(r"const DEV_FILTERS=\[.*?\];\n", app, re.S)
    ok(bool(m_sim and m_help and m_dev), "app.js: SIMK/hasSim, the three helpers and DEV_FILTERS are there")
    if m_sim and m_help and m_dev:
        import quickjs
        sample = [
            {"id": "a", "sdk": {"languages": ["C++", "Python"]},
             "sim_models": {"urdf": {"url": "https://x"}, "isaac": {"url": "https://x"}},
             "ros_distros": ["foxy", "humble"], "api_access": "open"},
            {"id": "b", "sim_models": {"gazebo": {"url": "https://x"}}, "api_access": "gated"},
            {"id": "c"},
        ]
        src = (m_sim.group(0) + m_help.group(0) + m_dev.group(0) +
               "const S=%s;JSON.stringify(S.map(r=>({l:sdkLangs(r),f:simFormats(r),d:rosDistros(r),"
               "dev:DEV_FILTERS.filter(([,p])=>p(r)).map(([k])=>k)})))" % json.dumps(sample))
        out = json.loads(quickjs.Context().eval(src))
        ok(out[0]["l"] == ["C++", "Python"] and out[0]["f"] == ["urdf", "isaac"] and out[0]["d"] == ["foxy", "humble"],
           "helpers: SDK languages, simulation formats and ROS distributions read the record")
        ok(out[0]["dev"] == ["sdk", "urdf", "usd", "apio", "distro"],
           "helpers: the dev filters pick open API and a named distro", str(out[0]["dev"]))
        ok(out[1]["dev"] == [] and out[2]["dev"] == [],
           "helpers: a gated record joins no open-API filter, and an empty record joins none",
           str(out[1]["dev"]))

    # 3. i18n parity and page wiring
    i18n = open(I18N_JS, encoding="utf-8").read()
    ko_at = i18n.find("\nko:{")
    en_text, ko_text = i18n[:ko_at], i18n[ko_at:]
    missing = [k for k in NEW_I18N
               if not re.search(r"[{,]\s*%s:\"" % re.escape(k), en_text) or not re.search(r"[{,]\s*%s:\"" % re.escape(k), ko_text)]
    ok(not missing, "i18n: every software string exists in EN and KO", ", ".join(missing))
    for page, needles in (("table.html", ["sdkLangs(r)", "simFormats(r)", "rosDistros(r)", "col_sdklang", "sw_lang"]),
                          ("chips.html", ["sdkLangs", "simFormats", "swGroups", "chips_sw_title"]),
                          ("robot.html", ["api_access", "ros_distros"])):
        text = open(os.path.join(ROOT, page), encoding="utf-8").read()
        miss = [n for n in needles if n not in text]
        ok(not miss, "%s: uses the shared helpers and the software strings" % page, ", ".join(miss))

    print("")
    if fails:
        print("software: %d check(s) failed" % len(fails))
        return 1
    print("software: all checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
