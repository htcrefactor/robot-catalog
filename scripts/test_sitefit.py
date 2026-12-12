#!/usr/bin/env python3
"""Unit test for the site-fit checks (issue #170).

The page runs assets/sitefit.js, and this test runs the very same file through a JavaScript engine
(quickjs) instead of re-implementing the arithmetic in Python, so what is tested is what ships.

It checks three things:
1. Unknown-vs-fail on three catalog robots: a robot that meets every limit, a robot whose published
   dimensions fail, and a robot whose maker publishes no width at all. The third one must come out
   "cannot check" — never a pass, never a fail — and a fourth, synthetic case shows a real "no" for
   stairs is a fail while a missing width stays unknown.
2. The slope conversion and the URL round trip (limits come back from the query string unchanged).
3. EN/KO parity in assets/i18n.js, and that every string sitefit.html uses exists in both languages.

Run: python3 scripts/test_sitefit.py   (needs the quickjs module: python3 -m pip install quickjs)
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITEFIT_JS = os.path.join(ROOT, "assets", "sitefit.js")
I18N_JS = os.path.join(ROOT, "assets", "i18n.js")
PAGE = os.path.join(ROOT, "sitefit.html")
ROBOTS = os.path.join(ROOT, "data", "robots.json")

fails = []


def ok(cond, label, detail=""):
    if cond:
        print(f"ok   {label}")
    else:
        fails.append(f"{label}{(' — ' + detail) if detail else ''}")
        print(f"FAIL {label}{(' — ' + detail) if detail else ''}")


def eq(got, want, label):
    ok(got == want, label, f"got {got!r}, want {want!r}")


def close(got, want, label, tol=0.01):
    ok(got is not None and abs(got - want) <= tol, label, f"got {got!r}, want ≈ {want!r}")


def main():
    try:
        import quickjs
    except ImportError:
        sys.exit("test_sitefit: quickjs is required — python3 -m pip install quickjs")

    ctx = quickjs.Context()
    ctx.eval(open(SITEFIT_JS, encoding="utf-8").read())
    robots = {r["id"]: r for r in json.load(open(ROBOTS, encoding="utf-8"))["robots"]}

    def fit(robot_id, c):
        return json.loads(ctx.eval("JSON.stringify(sfFit(%s, %s))"
                                   % (json.dumps(robots[robot_id], ensure_ascii=False), json.dumps(c))))

    def fit_record(record, c):
        return json.loads(ctx.eval("JSON.stringify(sfFit(%s, %s))"
                                   % (json.dumps(record, ensure_ascii=False), json.dumps(c))))

    # One site: a 800 mm door, a 1000 mm aisle, a 1000 × 1200 mm lift car, 200 kg of payload needed
    # and a 2 % ramp, no stairs.
    site = {"door": 800, "aisle": 1000, "lift_w": 1000, "lift_d": 1200,
            "payload": 200, "slope": 2.0, "stairs": False}

    # 1. Sample robots ---------------------------------------------------------------------------
    # MiR250 (MiR): 580 × 800 mm, 250 kg, 2.86° — every published value meets the site.
    a = fit("mir-mir250", site)
    eq(a["state"], "fit", "mir-mir250 fits a 800 mm door and a 1000 × 1200 mm lift")
    margins = {c["key"]: c["margin"] for c in a["checks"]}
    eq(margins["door"], 220, "mir-mir250 door margin = 800 − 580 mm")
    eq(margins["aisle"], 420, "mir-mir250 aisle margin = 1000 − 580 mm")
    eq(margins["lift_w"], 420, "mir-mir250 lift-width margin = 1000 − 580 mm")
    eq(margins["lift_d"], 400, "mir-mir250 lift-depth margin = 1200 − 800 mm")
    eq(margins["payload"], 50, "mir-mir250 payload margin = 250 − 200 kg")
    close(margins["slope"], 2.9955, "mir-mir250 ramp margin = tan(2.86°) − 2 %p")
    eq(a["unknown"], [], "mir-mir250 has no unchecked limit")

    # PUDU MP2000: 910 × 1585 mm — wider than the door and longer than the lift car.
    b = fit("pudu-mp2000", site)
    eq(b["state"], "nofit", "pudu-mp2000 does not fit")
    eq(sorted(b["fail"]), ["door", "lift_d"], "pudu-mp2000 fails the door and the lift depth")
    bm = {c["key"]: c["margin"] for c in b["checks"]}
    eq(bm["door"], -110, "pudu-mp2000 door margin = 800 − 910 mm")
    eq(bm["lift_d"], -385, "pudu-mp2000 lift-depth margin = 1200 − 1585 mm")
    eq(b["unknown"], [], "pudu-mp2000 has no unchecked limit")

    # HIKROBOT Q8-2000A: payload published (2000 kg), no width or length at all.
    c = fit("hikrobot-q8-2000a", site)
    eq(c["state"], "cannot", "hikrobot-q8-2000a with no published width is 'cannot check', not a fail")
    eq(sorted(c["unknown"]), ["aisle", "door", "lift_d", "lift_w", "slope"],
       "hikrobot-q8-2000a leaves door, aisle, lift and slope unchecked")
    eq(c["fail"], [], "an unpublished value never counts as a fail")
    cm = {k["key"]: k["margin"] for k in c["checks"]}
    eq(cm["payload"], 1800, "hikrobot-q8-2000a still answers the payload it publishes")

    # Boston Dynamics Spot: dimensions and slope published, payload not; it does climb stairs.
    d = fit("boston-dynamics-spot", dict(site, payload=30, stairs=True))
    eq(d["state"], "cannot", "boston-dynamics-spot cannot be checked on payload")
    eq(d["unknown"], ["payload"], "boston-dynamics-spot's only unchecked limit is payload")
    eq([k["state"] for k in d["checks"] if k["key"] == "stairs"], ["pass"], "Spot passes the stairs limit")

    # A maker-stated "no" for stairs is a fail, while a missing width stays unknown in the same robot.
    synth = {"id": "test-synthetic", "name": "Synthetic", "manufacturer": "Test", "category": "AMR",
             "width_mm": None, "length_mm": 1000, "payload_kg": 250, "max_slope_deg": 10, "stairs": "no"}
    e = fit_record(synth, dict(site, stairs=True))
    eq(e["state"], "nofit", "a stated 'no' for stairs is a fail even with a missing width")
    eq(e["fail"], ["stairs"], "'no' is a fail")
    eq(sorted(e["unknown"]), ["aisle", "door", "lift_w"], "the missing width stays unknown, not a fail")

    # Clearpath Ridgeback: 793 mm wide, but the maker states a 800 mm minimum doorway, so the
    # door margin uses 800 mm — the figure a buyer can count on — not the body width alone.
    g = fit("clearpath-ridgeback", dict(site, door=800))
    gm = [k for k in g["checks"] if k["key"] == "door"][0]
    eq(gm["margin"], 0, "ridgeback door margin uses the maker's 800 mm minimum doorway")
    eq(gm["state"], "pass", "ridgeback fits an 800 mm door exactly")
    eq(gm["note"], "min_door_width_mm", "ridgeback's door margin records which value governed")
    h = fit("clearpath-ridgeback", dict(site, door=790))
    eq([k for k in h["checks"] if k["key"] == "door"][0]["state"], "fail",
       "ridgeback does not fit a 790 mm door")

    # No limit entered: nothing is filtered and nothing is classified.
    none = fit("mir-mir250", {"door": None, "aisle": None, "lift_w": None, "lift_d": None,
                              "payload": None, "slope": None, "stairs": False})
    eq(none["state"], "none", "no limit set means no filtering")

    # 2. Slope conversion and the URL round trip ------------------------------------------------
    close(ctx.eval("sfSlopePctFromDeg(45)"), 100, "45° is a 100 % grade")
    close(ctx.eval("sfSlopeDegFromPct(100)"), 45, "a 100 % grade is 45°")
    close(ctx.eval("sfSlopePctFromDeg(sfSlopeDegFromPct(7.5))"), 7.5, "percent -> degree -> percent round trip")
    q = {"door": 800, "aisle": None, "lift_w": 1200, "lift_d": None, "payload": 200, "slope": 3.5, "stairs": True}
    rt = json.loads(ctx.eval(
        "(function(){var q=sfParams(%s);var p={};q.split('&').forEach(function(kv){"
        "var i=kv.indexOf('=');p[decodeURIComponent(kv.slice(0,i))]=decodeURIComponent(kv.slice(i+1));});"
        "return JSON.stringify(sfRead(function(k){return p[k]===undefined?null:p[k];}));})()" % json.dumps(q)))
    eq(rt, q, "the site limits survive a query-string round trip")

    # 3. EN/KO parity ---------------------------------------------------------------------------
    i18n = quickjs.Context()
    i18n.eval(open(I18N_JS, encoding="utf-8").read())
    en = set(json.loads(i18n.eval("JSON.stringify(Object.keys(I18N.en))")))
    ko = set(json.loads(i18n.eval("JSON.stringify(Object.keys(I18N.ko))")))
    eq(sorted(en - ko), [], "every EN string has a KO string")
    eq(sorted(ko - en), [], "every KO string has an EN string")
    page = open(PAGE, encoding="utf-8").read()
    used = set(re.findall(r'data-i18n="([a-z0-9_]+)"', page)) | set(re.findall(r't\("([a-z0-9_]+)"', page))
    used |= {"nav_sitefit"}
    used |= set(re.findall(r'"(sf_[a-z0-9_]+)"', page))  # MARGIN / SHORT key tables
    used = {k for k in used if not k.startswith("sf_m_") or k in en}  # dynamic margin keys checked below
    missing_en = sorted(k for k in used if k not in en)
    missing_ko = sorted(k for k in used if k not in ko)
    eq(missing_en, [], "every string sitefit.html uses exists in EN")
    eq(missing_ko, [], "every string sitefit.html uses exists in KO")
    for k in ("door", "aisle", "lift_w", "lift_d", "payload", "slope", "stairs"):
        ok("sf_m_" + k in en and "sf_m_" + k in ko, f"margin header for {k} exists in EN and KO")

    print()
    if fails:
        print(f"{len(fails)} failure(s):")
        for f in fails:
            print(" -", f)
        return 1
    print("site-fit: all checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
