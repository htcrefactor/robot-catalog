#!/usr/bin/env python3
"""Tests for ID aliases / permalink stability (issue #276).

1. Data: data/aliases.json is a sorted old_id -> current_id object; every target is a record in
   data/robots.json, no old id is still a record id, no self or chained mapping, and the file is
   in the canonical dump form. Every id that ever disappeared from data/robots.json in git history
   (and every variant id that is not a current record id) is seeded.
2. No silent id loss: scripts/id_aliases.no_loss_errors() accepts the repository and flags a
   record id removed from a historical baseline without an alias; check_structure() flags a bad
   target / self map / live old id; from_merge() carries an alias when a disappeared id is kept
   as a variant, keeps existing aliases and never guesses a target.
3. API, llms and docs: data/api/aliases.json equals a fresh build, data/api/index.json lists the
   endpoint with its count, data/api/openapi.json describes it, llms.txt has the alias section
   with every old -> current mapping, data.html links the file, merge.py and validate.py wire it.
4. Client resolution (shipped assets/app.js + assets/shortlist.js + assets/worksheet.js +
   assets/explore.js run through quickjs, else Node.js): aliasMap/aliasResolve (plain, chain,
   cycle, unknown), aliasNoticeHTML EN/KO, shortlistResolve with aliases (old id -> current row,
   moved report, duplicate collapse, unknown stays unknown), wsPickRobot with an alias id,
   explore exFocus/exFocusTarget/exQuery/exView focus highlight and moved-from note.
5. Pages and i18n: robot.html resolves the alias before the variant lookup and renders
   aliasNoticeHTML; shortlist pages load aliases and show sl_alias; worksheet resolves an old id
   and shows the notice; explore.js resolves ?focus= through the alias map; every new key exists
   in EN and KO with the same placeholder set.

Usage: python3 scripts/test_aliases.py
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
QUIET = False

REQUIRED_KEYS = ["alias_moved_from", "sl_alias", "ex_focus_note", "data_api_aliases"]

fails = []


def ok(cond, label, detail=""):
    if not QUIET:
        print(("ok   " if cond else "FAIL ") + label + (("  — " + detail) if detail and not cond else ""))
    if not cond:
        fails.append(label)


STUB = """
var __STORE={};
var localStorage={getItem:function(k){return Object.prototype.hasOwnProperty.call(__STORE,k)?__STORE[k]:null;},setItem:function(k,v){__STORE[k]=String(v);},removeItem:function(k){delete __STORE[k];}};
var matchMedia=function(){return {matches:false};};
var document={documentElement:{dataset:{},lang:""},addEventListener:function(){},querySelectorAll:function(){return [];},getElementById:function(){return null;},createElement:function(){return {classList:{add:function(){},remove:function(){}},setAttribute:function(){},appendChild:function(){}};},body:null,write:function(){}};
var navigator={language:"en"};
var location={href:"https://htcrefactor.github.io/robot-catalog/robot.html",search:"",pathname:"/robot-catalog/robot.html"};
var history={replaceState:function(){}};
var setTimeout=function(){return 0;},clearTimeout=function(){};
"""

JS_TEST = r"""
function __run(robots, aliases) {
  var out = {};
  out.map = aliasMap({a:"b", self:"self", empty:"", num:5, b:"c"});
  out.r1 = aliasResolve("duatic-alpha", aliases);
  out.r2 = aliasResolve("agibot-x2", aliases);
  out.r3 = aliasResolve("no-such-id", aliases);
  out.r4 = aliasResolve("duatic-alpha", null);
  out.chain = aliasResolve("a", {a:"b", b:"c"});
  out.cycle = aliasResolve("a", {a:"b", b:"a"});
  out.noticeEn = aliasNoticeHTML("duatic-alpha", "duatic-dxtr").replace(/\s+/g, " ");
  var sl1 = shortlistResolve(["duatic-alpha", "zzz", "agibot-x2", "xiaomi-tieda"], robots, aliases);
  out.sl1Rows = sl1.rows.map(function (r) { return r.id; });
  out.sl1Unknown = sl1.unknown;
  out.sl1Moved = sl1.moved;
  var sl2 = shortlistResolve(["duatic-alpha", "duatic-dxtr", "duatic-alpha"], robots, aliases);
  out.sl2Rows = sl2.rows.map(function (r) { return r.id; });
  var sl3 = shortlistResolve(["duatic-alpha"], robots);
  out.sl3Unknown = sl3.unknown;
  out.pick1 = wsPickRobot("duatic-alpha", robots, aliases) ? wsPickRobot("duatic-alpha", robots, aliases).id : null;
  out.pick2 = wsPickRobot("duatic-alpha", robots) ? wsPickRobot("duatic-alpha", robots).id : null;
  out.focus1 = exFocus("?focus=duatic-alpha&x=weight_kg");
  out.focus2 = exFocus("");
  out.ft1 = exFocusTarget("duatic-alpha", robots, aliases);
  out.ft2 = exFocusTarget("nope-nope", robots, aliases);
  out.q = exQuery({x:"weight_kg", y:"payload_kg", cat:"", log:false, focus:"atomrobot-tianbing-1"});
  out.q0 = exQuery({x:"weight_kg", y:"payload_kg", cat:"", log:false});
  var fields = exFields(robots);
  var st = {x:"weight_kg", y:"payload_kg", cat:"", log:false, focus:"atomrobot-tianbing-1", focusFrom:"atomrobot-skybot-ar-h1"};
  var v = exView(robots, st, fields);
  out.focusCounts = v.counts;
  out.focusSvg = v.chart.indexOf('class="expt exfocus"') >= 0;
  out.focusTable = v.table.indexOf('<tr class="exfocus">') >= 0;
  out.focusNote = v.counts.indexOf("Focused:") >= 0;
  out.focusMoved = v.counts.indexOf("Moved from") >= 0;
  var v0 = exView(robots, {x:"weight_kg", y:"payload_kg", cat:"", log:false}, fields);
  out.noFocusSvg = v0.chart.indexOf("exfocus") < 0 && v0.counts.indexOf("Focused:") < 0;
  out.enKeys = Object.keys(I18N.en); out.koKeys = Object.keys(I18N.ko);
  LANG = "ko";
  out.noticeKo = aliasNoticeHTML("duatic-alpha", "duatic-dxtr");
  out.focusCountsKo = exView(robots, st, fields).counts;
  LANG = "en";
  return out;
}
"""


def run_js(root, robots, aliases):
    files = ["assets/i18n.js", "assets/specs-i18n.js", "assets/app.js", "assets/shortlist.js",
             "assets/price.js", "assets/worksheet.js", "assets/explore.js"]
    src = STUB + "\n".join(open(os.path.join(root, f), encoding="utf-8").read() for f in files)
    body = (src + "\nvar __R=" + json.dumps(robots, ensure_ascii=False)
            + ";\nvar __A=" + json.dumps(aliases, ensure_ascii=False)
            + ";\n" + JS_TEST + "\n")
    try:
        import quickjs  # type: ignore
    except ImportError:
        quickjs = None
    if quickjs is not None:
        try:
            return json.loads(quickjs.Context().eval(body + "JSON.stringify(__run(__R,__A));")), "quickjs"
        except Exception as e:
            return None, "quickjs failed: %s" % e
    node = shutil.which("node")
    if not node:
        return None, "no JS engine (quickjs not installed, node not found)"
    fd, path = tempfile.mkstemp(suffix=".js", prefix="aliases_")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(body + "\nprocess.stdout.write(JSON.stringify(__run(__R,__A)));\n")
        p = subprocess.run([node, path], capture_output=True, text=True, timeout=120)
        if p.returncode != 0:
            return None, "node failed: %s" % p.stderr.strip()[:300]
        return json.loads(p.stdout.strip().splitlines()[-1]), "node"
    except Exception as e:
        return None, "node failed: %s" % e
    finally:
        try:
            os.unlink(path)
        except OSError:
            pass


def check(root):
    """Return (errors, info). Used by scripts/validate.py (CI) and main()."""
    errors, info = [], {}
    del fails[:]
    import id_aliases

    robots_doc = json.load(open(os.path.join(root, "data", "robots.json"), encoding="utf-8"))
    robots = robots_doc["robots"]
    ids = {r["id"] for r in robots}
    by_id = {r["id"]: r for r in robots}
    info["robots"] = len(robots)

    # ---- 1. data/aliases.json
    apath = os.path.join(root, "data", "aliases.json")
    ok(os.path.exists(apath), "data/aliases.json exists")
    aliases = id_aliases.load(root)
    info["aliases"] = len(aliases)
    raw = open(apath, encoding="utf-8").read() if os.path.exists(apath) else ""
    ok(isinstance(aliases, dict) and aliases, "data/aliases.json is a non-empty JSON object")
    ok(raw == id_aliases.dump(aliases), "data/aliases.json is sorted and in canonical form")
    struct_err = id_aliases.check_structure(aliases, ids)
    ok(not struct_err, "every alias target is a current record; no self map; no old id is still a record",
       "; ".join(struct_err[:4]))
    variant_ids = {v.get("id") for r in robots for v in (r.get("variants") or [])
                   if isinstance(v, dict) and isinstance(v.get("id"), str) and v.get("id") not in ids}
    miss_var = sorted(variant_ids - set(aliases))
    ok(not miss_var, "every variant id that is not a current record resolves through aliases.json",
       ", ".join(miss_var))
    hist, hist_note = id_aliases.historical_ids(root)
    lost = sorted(set(hist) - ids)
    info["historical_ids"] = len(hist)
    info["lost_ids"] = len(lost)
    miss_lost = [x for x in lost if x not in aliases]
    ok(not miss_lost, "every id seen in an earlier release/snapshot is still a record or an alias (%d lost: %s)"
       % (len(lost), ", ".join(lost[:8])), ", ".join(miss_lost))
    ok(all(by_id.get(aliases[k], {}).get("id") == aliases[k] for k in aliases),
       "every alias points at a real record id in data/robots.json")
    for known in ("duatic-alpha", "xiaomi-tieda", "faraday-future-fx-aegis-ultra-w", "atomrobot-skybot-ar-h1"):
        ok(known in aliases, "seed: git-history id %s is aliased" % known)
    ok(aliases.get("duatic-alpha") == "duatic-dxtr" and aliases.get("xiaomi-tieda") == "xiaomi-cyberone"
       and aliases.get("faraday-future-fx-aegis-ultra-w") == "faraday-future-fx-aegis"
       and aliases.get("atomrobot-skybot-ar-h1") == "atomrobot-tianbing-1",
       "seed: each disappeared record id maps to the record that lists it as a variant")

    # ---- 2. no-silent-id-loss rule and merge carry-forward
    ok(id_aliases.no_loss_errors(root, ids, aliases) == [], "no-silent-id-loss check passes on the repository",
       "; ".join(id_aliases.no_loss_errors(root, ids, aliases)[:3]))
    victim = next((x for x in sorted(lost) if x in aliases), None)
    one_id = next(iter(sorted(ids)))
    test_id = one_id
    drop = id_aliases.no_loss_errors(root, ids - {test_id}, aliases)
    ok(any(test_id in e for e in drop), "a record id removed from the catalog without an alias fails the check",
       str(drop[:2]))
    fixed = dict(aliases)
    target = next(x for x in sorted(ids) if x != test_id)
    fixed[test_id] = target
    ok(not any(test_id in e for e in id_aliases.no_loss_errors(root, ids - {test_id}, fixed)),
       "adding the alias clears the no-silent-id-loss error")
    bad_self = id_aliases.check_structure(dict(aliases, **{"x-old": "x-old"}), ids)
    ok(any("x-old" in e for e in bad_self), "check_structure flags a self map")
    bad_tgt = id_aliases.check_structure(dict(aliases, **{"x-old": "no-such-record"}), ids)
    ok(any("x-old" in e for e in bad_tgt), "check_structure flags a missing target")
    bad_live = id_aliases.check_structure(dict(aliases, **{target: next(x for x in sorted(ids) if x != target)}), ids)
    ok(any(target in e for e in bad_live), "check_structure flags an old id that is still a current record")
    new_robots = [{"id": "cur-a", "variants": [{"id": "old-a", "name": "Old A"}]}, {"id": "cur-b"}]
    merged, added, unresolved = id_aliases.from_merge(["cur-a", "cur-b", "old-a", "old-b", "already"], new_robots,
                                                     {"already": "cur-a"})
    ok(merged.get("old-a") == "cur-a" and added == [("old-a", "cur-a")],
       "from_merge maps a disappeared id kept as a variant of the new record", str((added, unresolved)))
    ok(merged.get("already") == "cur-a" and "already" not in [a[0] for a in added],
       "from_merge keeps an existing alias")
    ok("old-b" not in merged and unresolved == ["old-b"],
       "from_merge never guesses: a removed id with no variant target is reported unresolved", str(unresolved))
    merge_py = open(os.path.join(root, "scripts", "merge.py"), encoding="utf-8").read()
    ok("id_aliases.from_merge" in merge_py and "id_aliases.write" in merge_py,
       "scripts/merge.py carries aliases forward from the merge")
    validate_py = open(os.path.join(root, "scripts", "validate.py"), encoding="utf-8").read()
    ok("no_loss_errors" in validate_py and "import test_aliases" in validate_py,
       "scripts/validate.py runs the no-silent-id-loss rule and imports these tests")

    # ---- 3. API, llms, docs
    import build_api
    robots_data, specs, spec_keys, spec_aliases = build_api.load_inputs(root)
    expected = build_api.build_all(robots_data, specs, spec_keys, spec_aliases, aliases)
    api_path = os.path.join(root, "data", "api", "aliases.json")
    ok("aliases.json" in expected and os.path.exists(api_path), "data/api/aliases.json is built")
    if os.path.exists(api_path):
        on_disk = open(api_path, encoding="utf-8").read()
        ok(on_disk == expected["aliases.json"], "data/api/aliases.json equals a fresh build")
        doc = json.loads(on_disk)
        ok(doc.get("count") == len(aliases) and doc.get("aliases") == aliases,
           "data/api/aliases.json carries the same map and count as data/aliases.json")
        for meta_key in ("schema_version", "version", "generated_date", "data_version"):
            ok(bool(doc.get(meta_key)), "data/api/aliases.json carries %s" % meta_key)
    index = json.loads(open(os.path.join(root, "data", "api", "index.json"), encoding="utf-8").read())
    ep = (index.get("endpoints") or {}).get("aliases") or {}
    ok(index.get("counts", {}).get("aliases") == len(aliases) and ep.get("count") == len(aliases)
       and ep.get("url") == build_api.API_BASE + "aliases.json",
       "data/api/index.json lists the alias endpoint and its count")
    ok(len(ep.get("items") or []) == len(aliases) and all(
        i.get("old_id") in aliases and i.get("current_id") == aliases[i["old_id"]] for i in ep.get("items") or []),
       "data/api/index.json lists every alias old_id -> current_id")
    oa = json.loads(open(os.path.join(root, "data", "api", "openapi.json"), encoding="utf-8").read())
    ok("/data/api/aliases.json" in (oa.get("paths") or {})
       and "AliasesFile" in ((oa.get("components") or {}).get("schemas") or {})
       and oa.get("x-counts", {}).get("aliases") == len(aliases),
       "data/api/openapi.json describes /data/api/aliases.json and carries the alias count")
    ok(not build_api.check(root), "build_api.check reports no problem", "; ".join(build_api.check(root)[:3]))
    llms = open(os.path.join(root, "llms.txt"), encoding="utf-8").read()
    ok("## ID aliases" in llms and "data/api/aliases.json" in llms and "data/aliases.json" in llms,
       "llms.txt has the ID aliases section and links both alias files")
    missing_llms = [k for k in sorted(aliases) if ("- %s -> %s" % (k, aliases[k])) not in llms]
    ok(not missing_llms, "llms.txt lists every alias old_id -> current_id", ", ".join(missing_llms))
    data_html = open(os.path.join(root, "data.html"), encoding="utf-8").read()
    ok("data/api/aliases.json" in data_html and "data_api_aliases" in data_html,
       "data.html links data/api/aliases.json with the data_api_aliases label")

    # ---- 4. i18n
    import build_usecases
    strings, _ = build_usecases.load_strings()
    en, ko = strings["en"], strings["ko"]
    ok(set(en) == set(ko), "assets/i18n.js EN/KO keys are in parity")
    ok(all(k in en and k in ko and en[k].strip() and ko[k].strip() for k in REQUIRED_KEYS),
       "assets/i18n.js carries every alias key in EN and KO")
    for k, want in (("alias_moved_from", {"{old}", "{id}"}), ("ex_focus_note", {"{name}", "{id}"}),
                    ("sl_alias", {"{n}", "{ids}"})):
        got_en = set(re.findall(r"\{[a-z]+\}", en.get(k, "")))
        got_ko = set(re.findall(r"\{[a-z]+\}", ko.get(k, "")))
        ok(got_en == want and got_ko == want, "assets/i18n.js %s carries exactly its placeholders" % k,
           "%s / %s" % (sorted(got_en), sorted(got_ko)))
    ok("Moved from" in en.get("alias_moved_from", "") and "이동" in ko.get("alias_moved_from", ""),
       "alias_moved_from is written in EN and KO")

    # ---- 5. JS resolution through quickjs / Node.js
    out, engine = run_js(root, robots, aliases)
    info["engine"] = engine
    if out is None:
        errors.append("scripts/test_aliases.py: JS checks could not run (%s)" % engine)
        ok(False, "shipped JS runs in the JS engine", engine)
    else:
        ok(True, "shipped JS runs in the JS engine (%s)" % engine)
        ok(out["map"] == {"a": "b", "b": "c"}, "aliasMap drops self maps, blanks and non-string values", str(out["map"]))
        ok(out["r1"] == {"id": "duatic-dxtr", "movedFrom": "duatic-alpha", "hops": 1},
           "aliasResolve resolves duatic-alpha -> duatic-dxtr with movedFrom", str(out["r1"]))
        ok(out["r2"] == {"id": "agibot-x2", "movedFrom": None, "hops": 0},
           "aliasResolve leaves a current id unchanged", str(out["r2"]))
        ok(out["r3"] == {"id": "no-such-id", "movedFrom": None, "hops": 0},
           "aliasResolve leaves an unknown id unknown (not-found state)", str(out["r3"]))
        ok(out["r4"] == {"id": "duatic-alpha", "movedFrom": None, "hops": 0},
           "aliasResolve handles a missing alias map")
        ok(out["chain"] == {"id": "c", "movedFrom": "a", "hops": 2}, "aliasResolve follows a chain", str(out["chain"]))
        ok(out["cycle"] == {"id": "a", "movedFrom": None, "hops": 0}, "aliasResolve stops on a cycle", str(out["cycle"]))
        ok("Moved from “duatic-alpha”" in out["noticeEn"] and "duatic-dxtr" in out["noticeEn"] and "aliasnote" in out["noticeEn"],
           "aliasNoticeHTML renders the EN moved-from notice", out["noticeEn"])
        ok("duatic-alpha" in out["noticeKo"] and "이동" in out["noticeKo"] and "duatic-dxtr" in out["noticeKo"],
           "aliasNoticeHTML renders the KO moved-from notice", out["noticeKo"])
        ok(out["sl1Rows"] == ["duatic-dxtr", "agibot-x2", "xiaomi-cyberone"] and out["sl1Unknown"] == ["zzz"]
           and out["sl1Moved"] == [["duatic-alpha", "duatic-dxtr"], ["xiaomi-tieda", "xiaomi-cyberone"]],
           "shortlistResolve resolves old ids to current rows and reports them", json.dumps(out["sl1Moved"]))
        ok(out["sl2Rows"] == ["duatic-dxtr"], "shortlistResolve collapses an old id and its current id into one row",
           str(out["sl2Rows"]))
        ok(out["sl3Unknown"] == ["duatic-alpha"], "shortlistResolve without aliases keeps old behaviour")
        ok(out["pick1"] == "duatic-dxtr" and out["pick2"] is None,
           "wsPickRobot resolves an alias id when given the map")
        ok(out["focus1"] == "duatic-alpha" and out["focus2"] == "", "exFocus reads ?focus= from the address")
        ok(out["ft1"] == {"id": "duatic-dxtr", "from": "duatic-alpha"} and out["ft2"] == {"id": "", "from": None},
           "exFocusTarget resolves an old focus id and ignores an unknown one", json.dumps(out["ft1"]))
        ok("focus=atomrobot-tianbing-1" in out["q"] and "focus=" not in out["q0"],
           "exQuery keeps ?focus= only when a focus is set", out["q"])
        ok(out["focusNote"] and out["focusMoved"] and out["focusSvg"] and out["focusTable"],
           "exView highlights the focused point/row and prints the focus + moved-from note",
           json.dumps(out["focusCounts"])[:200])
        ok(out["noFocusSvg"], "exView without a focus renders the unchanged neutral points")
        ok("강조" in out["focusCountsKo"] and "이동" in out["focusCountsKo"],
           "exView renders the focus note in Korean", out["focusCountsKo"][:200])
        ok(set(out["enKeys"]) == set(out["koKeys"]), "i18n: EN and KO carry the same key set")

    # ---- 6. page wiring
    app_js = open(os.path.join(root, "assets", "app.js"), encoding="utf-8").read()
    for fn in ("function aliasMap(", "function aliasResolve(", "function aliasLoad(", "function aliasNoticeHTML("):
        ok(fn in app_js, "assets/app.js exposes %s" % fn.replace("function ", "").rstrip("("))
    rob = open(os.path.join(root, "robot.html"), encoding="utf-8").read()
    for needle, why in (("await aliasLoad()", "loads data/aliases.json for an unknown id"),
                        ("aliasResolve(id,AL)", "resolves the requested id through the alias map"),
                        ("MOVED_FROM=AH.movedFrom", "remembers the old id for the notice"),
                        ("aliasNoticeHTML(MOVED_FROM,r.id)", "renders the moved-from banner"),
                        ("if(!r)r=d.robots.find(x=>(x.variants||[]).some(v=>v.id===id))",
                         "keeps the variant lookup as a fallback")):
        ok(needle in rob, "robot.html: " + why)
    ok(rob.find("aliasResolve(id,AL)") < rob.find("x.variants||[]).some(v=>v.id===id)"),
       "robot.html: alias resolution runs before the variant fallback (so an old id shows the notice)")
    ok('if(!r){m.innerHTML=`<h1>${t("not_found")}</h1>' in rob,
       "robot.html: an id in neither the catalog nor the alias map keeps the not-found state")
    for name in ("shortlist.html", "shortlist.ko.html"):
        text = open(os.path.join(root, name), encoding="utf-8").read()
        for needle, why in (("const al=await aliasLoad();", "loads aliases"),
                            ("shortlistResolve(shared?qIds:shortlistLoad(),robots,al)", "passes aliases to shortlistResolve"),
                            ("res.moved.length", "reports resolved old ids"),
                            ('t("sl_alias"', "uses the sl_alias string")):
            ok(needle in text, "%s: %s" % (name, why))
    ws_js = open(os.path.join(root, "assets", "worksheet.js"), encoding="utf-8").read()
    for needle, why in (("function wsPickRobot(text, robots, aliases)", "accepts the alias map in the picker"),
                        ("aliasResolve(String(text || \"\").trim(), aliases)", "resolves an alias id in the picker"),
                        ("aliasLoad()", "loads data/aliases.json"),
                        ("aliasResolve(st.id, aliases)", "resolves ?id= through the alias map"),
                        ("aliasNoticeHTML(aliasFrom, robot.id)", "shows the moved-from notice")):
        ok(needle in ws_js, "assets/worksheet.js: " + why)
    ex_js = open(os.path.join(root, "assets", "explore.js"), encoding="utf-8").read()
    for needle, why in (("function exFocus(", "exposes exFocus()"), ("function exFocusTarget(", "exposes exFocusTarget()"),
                        ("aliasResolve(raw,aliases)", "resolves a ?focus= alias"),
                        ("aliasLoad()", "loads data/aliases.json"),
                        ("ex_focus_note", "prints the focus note"), ("alias_moved_from", "prints the moved-from note"),
                        ("expt\"+(foc?\" exfocus\":\"\")", "marks the focused point")):
        ok(needle in ex_js, "assets/explore.js: " + why)
    css = open(os.path.join(root, "assets", "style.css"), encoding="utf-8").read()
    ok(".aliasnote{" in css and ".expt.exfocus{" in css, "style.css carries the alias notice and focus styles")

    ok(not errors and not fails, "id aliases: data, API, llms, client resolution, pages and i18n",
       "; ".join(errors[:5] or fails[:5]))
    return errors + [f for f in fails if f not in errors], info


def main():
    errors, info = check(ROOT)
    print("\n%s  (%s)" % ("all checks passed" if not errors else "%d problem(s)" % len(errors),
                          ", ".join("%s=%s" % kv for kv in sorted(info.items()))))
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
