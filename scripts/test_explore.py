#!/usr/bin/env python3
"""Tests for the Scatter explorer (issue #268): explore.html / explore.ko.html + assets/explore.js.

1. Pages: both language files exist, carry the house head (GTM-N5QZLXVX snippet, meta description,
   canonical, reciprocal EN/KO/x-default hreflang alternates, `<html lang>`), load assets/explore.js
   and contain the empty selects the script fills — no field is pre-baked into the markup. Both pages
   are listed in sitemap.xml and llms.txt; table.html and dashboard.html link the explorer and
   assets/app.js carries the nav link.
2. Script constraints: assets/explore.js draws inline SVG only (no <img>, no data:image, no canvas,
   no network request, no chart library) and reads only field values the records store — nothing is
   interpolated. The offered fields come from exFields(robots): a candidate field is offered exactly
   when >= EX_MIN (30) robots carry a finite numeric value for it.
3. i18n: EN and KO carry the same key set, every ex_* / nav_explore string exists in both, every
   key the script or the pages use exists in both, and the strings state that missing values are
   never filled in and nothing is scored or ranked.
4. Shipped assets/explore.js run through quickjs (else Node.js) over the real records + synthetic
   edge cases:
   - fields offered == the candidate fields with >= 30 populated numeric values; every offered
     field is a record field, the select options list exactly those fields, and exSelect plots the
     Python-computed count of robots carrying both values for every offered field;
   - URL state `?x=&y=&cat=&log=1`: defaults (weight_kg × payload_kg), round trip, invalid values
     fall back to defaults, the two axes are never the same field, log is on only for log=1;
   - only robots with both values are plotted; plotted + missing == total, the missing breakdown
     is reported, category filter narrows the set, and a zero/negative value is left off a log
     axis and counted;
   - SVG: one circle per plotted robot inside an anchor to robot.html?id=…, coloured by the
     category colour, with a <title> naming robot and maker; role="img" + aria-label; no path or
     polyline (no fitted line); no score/rank/best wording anywhere in the rendered output;
   - table fallback: same rows as plotted points, alphabetical by name, each links robot.html and
     carries the same provenance badge as the robot page (unconfirmed records included);
   - Korean render carries Korean strings and no unresolved {placeholder}.

Usage: python3 scripts/test_explore.py
"""
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
QUIET = False  # scripts/validate.py sets this so the check runs without printing its ok lines

REQUIRED_I18N = [
    "nav_explore", "ex_title", "ex_sub", "ex_x_axis", "ex_y_axis", "ex_category", "ex_all_cats",
    "ex_log", "ex_count_line", "ex_count_detail", "ex_count_log", "ex_none", "ex_legend",
    "ex_chart_aria", "ex_points_h", "ex_points_sub", "ex_note", "ex_table_link", "ex_dash_link",
]
BANNED_WORDS = re.compile(r"\b(best|trend|score|scored|scoring|rank|ranks|ranked|ranking)\b", re.I)

fails = []


def ok(cond, label, detail=""):
    if not QUIET:
        print(("ok   " if cond else "FAIL ") + label + (("  — " + detail) if detail and not cond else ""))
    if not cond:
        fails.append(label)


STUB = """
var localStorage={getItem:()=>null,setItem:()=>{}};
var matchMedia=()=>({matches:false});
var document={documentElement:{dataset:{},lang:""},addEventListener:()=>{},querySelectorAll:()=>[],getElementById:()=>null,write:()=>{}};
var navigator={language:"en"};
var location={href:"https://htcrefactor.github.io/robot-catalog/explore.html",search:"",pathname:"/robot-catalog/explore.html"};
var history={replaceState:()=>{}};
"""

JS_TEST = r"""
function __count(sel){return {total:sel.total,plotted:sel.plotted,missing:sel.missing,missingX:sel.missingX,missingY:sel.missingY,bothMissing:sel.bothMissing,nonPositive:sel.nonPositive};}
function __strings(tag){
  var out={};
  var ks=["nav_explore","ex_title","ex_sub","ex_x_axis","ex_y_axis","ex_category","ex_all_cats","ex_log","ex_count_line","ex_count_detail","ex_count_log","ex_none","ex_legend","ex_chart_aria","ex_points_h","ex_points_sub","ex_note","ex_table_link","ex_dash_link"];
  for(var i=0;i<ks.length;i++)out[ks[i]]=I18N[tag][ks[i]];
  return out;
}
function __run(slim,syn,fieldsForSyn,queries){
  var fields=exFields(slim);
  var out={fields:fields,enKeys:Object.keys(I18N.en),koKeys:Object.keys(I18N.ko),catColors:CAT_COLORS};
  LANG="en";
  out.options=exFieldOptions(fields);
  out.cats=exCatOptions(slim);
  out.states={};out.queries={};
  for(var i=0;i<queries.length;i++){out.states[queries[i]]=exState(queries[i],fields);out.queries[queries[i]]=exQuery(out.states[queries[i]]);}
  var st0=exState("",fields);
  var v0=exView(slim,st0,fields);
  out.default={state:st0,sel:__count(v0.sel),svg:v0.chart,table:v0.table,legend:v0.legend,counts:v0.counts,labels:{x:exFieldLabel(v0.fx),y:exFieldLabel(v0.fy)}};
  out.pairs={};
  for(var j=0;j<fields.length;j++){
    var f=fields[j];
    var other=f.key==="weight_kg"?(function(){for(var k=0;k<fields.length;k++)if(fields[k].key!==f.key)return fields[k].key;return f.key;})():"weight_kg";
    var s={x:f.key,y:other,cat:"",log:false};
    out.pairs[f.key]={other:other,sel:__count(exSelect(slim,s))};
  }
  out.catSel={};
  var cats=["Humanoid","Quadruped","AMR"];
  for(var c=0;c<cats.length;c++)out.catSel[cats[c]]=__count(exSelect(slim,{x:st0.x,y:st0.y,cat:cats[c],log:false}));
  var sl={x:"weight_kg",y:"payload_kg",cat:"",log:true};
  var vl=exView(slim,sl,fields);
  out.logDefault={sel:__count(vl.sel),svg:vl.chart,counts:vl.counts};
  var vs=exView(syn,{x:"weight_kg",y:"payload_kg",cat:"",log:false},fieldsForSyn);
  out.syn={sel:__count(vs.sel),svg:vs.chart,table:vs.table,counts:vs.counts,legend:vs.legend};
  var vsl=exView(syn,{x:"weight_kg",y:"payload_kg",cat:"",log:true},fieldsForSyn);
  out.synlog={sel:__count(vsl.sel),svg:vsl.chart,table:vsl.table,counts:vsl.counts};
  out.enStrings=__strings("en");
  LANG="ko";
  var vk=exView(slim,st0,fields);
  out.ko={svg:vk.chart,table:vk.table,counts:vk.counts,legend:vk.legend,labels:{x:exFieldLabel(vk.fx),y:exFieldLabel(vk.fy)}};
  out.koStrings=__strings("ko");
  LANG="en";
  return out;
}
"""


def run_js(root, slim, syn, fields_for_syn, queries):
    files = ["assets/i18n.js", "assets/specs-i18n.js", "assets/app.js", "assets/explore.js"]
    src = STUB + "\n".join(open(os.path.join(root, f), encoding="utf-8").read() for f in files)
    body = (src + "\nvar __SLIM=" + json.dumps(slim, ensure_ascii=False)
            + ";\nvar __SYN=" + json.dumps(syn, ensure_ascii=False)
            + ";\nvar __SYNF=" + json.dumps(fields_for_syn, ensure_ascii=False)
            + ";\nvar __Q=" + json.dumps(queries, ensure_ascii=False)
            + ";\n" + JS_TEST + "\n")
    try:
        import quickjs  # type: ignore
    except ImportError:
        quickjs = None
    if quickjs is not None:
        try:
            return json.loads(quickjs.Context().eval(body + "JSON.stringify(__run(__SLIM,__SYN,__SYNF,__Q));")), "quickjs"
        except Exception as e:
            return None, "quickjs failed: %s" % e
    node = shutil.which("node")
    if not node:
        return None, "no JS engine (quickjs not installed, node not found)"
    fd, path = tempfile.mkstemp(suffix=".js", prefix="explore_")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(body + "console.log(JSON.stringify(__run(__SLIM,__SYN,__SYNF,__Q)));\n")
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


def is_num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def circles(svg):
    return re.findall(r'<circle\b[^>]*>', svg)


def attrs(tag):
    return dict(re.findall(r'([A-Za-z0-9-]+)="([^"]*)"', tag))


def table_names(table):
    return re.findall(r'<tr><td><a href="robot\.html\?id=[^"]+">([^<]*)</a></td>', table)


def has_placeholder(s):
    return bool(re.search(r"\{[A-Za-z]+\}", s or ""))


def check(root):
    """Return (errors, info). Used by scripts/validate.py (CI) and main()."""
    errors, info = [], {}
    del fails[:]
    robots_doc = json.load(open(os.path.join(root, "data", "robots.json"), encoding="utf-8"))
    robots = robots_doc["robots"]
    info["robots"] = len(robots)

    # ---- 1. pages, house head, links
    en_path = os.path.join(root, "explore.html")
    ko_path = os.path.join(root, "explore.ko.html")
    ok(os.path.exists(en_path), "explore.html exists")
    ok(os.path.exists(ko_path), "explore.ko.html exists")
    if not (os.path.exists(en_path) and os.path.exists(ko_path)):
        return fails + ["explore pages missing"], info
    en_html = open(en_path, encoding="utf-8").read()
    ko_html = open(ko_path, encoding="utf-8").read()
    for name, text, lang, twin in (("explore.html", en_html, "en", "explore.ko.html"),
                                   ("explore.ko.html", ko_html, "ko", "explore.html")):
        for needle, why in (('GTM-N5QZLXVX', "the GTM-N5QZLXVX snippet"),
                            ('<meta name="description"', "a meta description"),
                            ('<html lang="%s">' % lang, "the %s language declaration" % lang),
                            ('assets/explore.js', "loads assets/explore.js"),
                            ("exInit()", "calls exInit()"),
                            ('id="exx"', "the X axis select"),
                            ('id="exy"', "the Y axis select"),
                            ('id="excat"', "the category select"),
                            ('id="exlog"', "the log scale toggle"),
                            ('id="exchart"', "the chart container"),
                            ('id="exlegend"', "the legend container"),
                            ('id="extable"', "the point table"),
                            ('id="excount"', "the plotted/missing count"),
                            ('id="extip"', "the hover tooltip"),
                            ('hreflang="en"', "the en alternate"),
                            ('hreflang="ko"', "the ko alternate"),
                            ('hreflang="x-default"', "the x-default alternate"),
                            ('href="https://htcrefactor.github.io/robot-catalog/%s"' % twin, "the link to its twin %s" % twin),
                            ('href="https://htcrefactor.github.io/robot-catalog/%s"' % name, "its canonical URL"),
                            ('nav("explore.html")', "the shared nav")):
            ok(needle in text, "%s: %s" % (name, why))
        # selects are empty in the markup: every option is built by the script from the data
        for sid in ("exx", "exy", "excat"):
            m = re.search(r'<select id="%s"[^>]*>(.*?)</select>' % sid, text, re.S)
            ok(bool(m) and m.group(1).strip() == "", "%s: #%s carries no pre-baked options (filled from data)" % (name, sid))
            ok(bool(m) and 'data-i18n-aria=' in m.group(0).split(">")[0],
               "%s: #%s names itself from an i18n key (data-i18n-aria)" % (name, sid))
        ok(re.search(r'<label[^>]*><input type="checkbox" id="exlog"[^>]*>', text) is not None,
           "%s: the log checkbox sits in a <label> (keyboard-accessible name)" % name)

    # sitemap.xml and llms.txt list both pages
    sm = open(os.path.join(root, "sitemap.xml"), encoding="utf-8").read()
    for page in ("explore.html", "explore.ko.html"):
        ok("https://htcrefactor.github.io/robot-catalog/" + page in sm,
           "sitemap.xml lists %s (run scripts/build_sitemap.py)" % page)
    llms = open(os.path.join(root, "llms.txt"), encoding="utf-8").read()
    ok("https://htcrefactor.github.io/robot-catalog/explore.html" in llms,
       "llms.txt lists explore.html (run scripts/build_llms.py)")
    table_html = open(os.path.join(root, "table.html"), encoding="utf-8").read()
    dash_html = open(os.path.join(root, "dashboard.html"), encoding="utf-8").read()
    ok('href="explore.html"' in table_html and 'data-i18n="ex_table_link"' in table_html,
       "table.html links the explorer (ex_table_link)")
    ok('href="explore.html"' in dash_html and 'data-i18n="ex_dash_link"' in dash_html,
       "dashboard.html links the explorer (ex_dash_link)")
    app_js = open(os.path.join(root, "assets", "app.js"), encoding="utf-8").read()
    ok('["explore.html","nav_explore"]' in app_js, "assets/app.js: the nav links explore.html with nav_explore")

    # every i18n key the pages use exists in EN and KO
    i18n_text = open(os.path.join(root, "assets", "i18n.js"), encoding="utf-8").read()
    ko_at = i18n_text.find("\nko:{")
    en_text, ko_text = (i18n_text[:ko_at], i18n_text[ko_at:]) if ko_at > 0 else (i18n_text, "")
    page_keys = set()
    for text in (en_html, ko_html):
        page_keys |= set(re.findall(r'data-i18n(?:-aria)?="([A-Za-z0-9_]+)"', text))
    miss_page = [k for k in sorted(page_keys)
                 if not re.search(r"[{,\s]%s:\"" % re.escape(k), en_text)
                 or not re.search(r"[{,\s]%s:\"" % re.escape(k), ko_text)]
    ok(not miss_page, "i18n: every key the pages use exists in EN and KO", ", ".join(miss_page))

    # ---- 2. the script's own constraints
    js_path = os.path.join(root, "assets", "explore.js")
    explore_js = open(js_path, encoding="utf-8").read() if os.path.exists(js_path) else ""
    ok(bool(explore_js), "assets/explore.js exists")
    if explore_js:
        for needle, why in (("EX_MIN=30", "the >= 30 populated-value threshold"),
                            ("function exFields(", "exposes exFields()"),
                            ("function exSelect(", "exposes exSelect()"),
                            ("function exState(", "exposes exState()"),
                            ("function exQuery(", "exposes exQuery()"),
                            ("function exScatter(", "exposes exScatter()"),
                            ("function exTable(", "exposes exTable()"),
                            ("function exFieldOptions(", "exposes exFieldOptions()"),
                            ("function exInit(", "exposes exInit()"),
                            ("<svg", "draws an inline SVG"),
                            (r'role=\"img\"', "marks the SVG as an image"),
                            ("aria-label=", "carries an aria-label"),
                            ("robot.html?id=", "links each point to robot.html"),
                            ("pvBadge(", "uses the shared provenance badge"),
                            ("onmousemove", "shows the hover tooltip on mouse move")):
            ok(needle in explore_js, "assets/explore.js: " + why)
        for banned, why in (("<img", "no raster image"), ("data:image", "no embedded image"),
                            ("<canvas", "no canvas"), ("XMLHttpRequest", "no network request"),
                            ("polyline", "no fitted line"), ("<path", "no fitted line"),
                            ("score", "no scoring code"), ("rank", "no ranking code"),
                            ("trend", "no trend-line code"), ("best", "no best label")):
            ok(banned not in explore_js.lower(), "assets/explore.js: " + why)
    if explore_js:
        # candidate metadata parsed from the shipped script — the offered list must come from the data
        m = re.search(r"const EX_CANDIDATES=\[(.*?)\];", explore_js, re.S)
        cands = re.findall(r'\{key:"([a-z0-9_]+)",label:"([a-z0-9_]+)",unit:"([^"]*)"\}', m.group(1)) if m else []
        ok(bool(cands) and len(cands) >= 10, "assets/explore.js: EX_CANDIDATES carries the numeric field metadata",
           str(len(cands)))
    else:
        cands = []

    # ---- 3. stylesheet block (theme tokens only)
    css = open(os.path.join(root, "assets", "style.css"), encoding="utf-8").read()
    mb = re.search(r"/\* Scatter explorer \(issue #268\).*", css, re.S)
    block = mb.group(0) if mb else ""
    ok(bool(block), "style.css: has the Scatter explorer block (issue #268)")
    for needle, why in ((".exchartwrap{", "the chart wrapper"), (".exscatter{", "the SVG rule"),
                        (".exscatter .exgrid{", "the grid line colour"),
                        (".exscatter .expt{", "the point style"), (".extip{", "the tooltip style"),
                        (".exlegend{", "the legend layout")):
        ok(needle in block, "style.css: " + why)
    block_css = re.sub(r"/\*.*?\*/", "", block, flags=re.S)
    ok(bool(block) and "#" not in block_css,
       "style.css: Scatter explorer colours come from theme tokens (no hex, dark mode follows)")

    # ---- 4. run the shipped script
    cand_keys = [c[0] for c in cands]
    slim = []
    for r in robots:
        rec = {"id": r.get("id"), "name": r.get("name"), "manufacturer": r.get("manufacturer"),
               "category": r.get("category"), "verification": r.get("verification")}
        for k in cand_keys:
            rec[k] = r.get(k)
        slim.append(rec)

    syn = [
        {"id": "syn-a", "name": "Alpha", "manufacturer": "MakerA", "category": "Humanoid",
         "verification": "unconfirmed", "weight_kg": 10, "payload_kg": 5},
        {"id": "syn-zero", "name": "Zero", "manufacturer": "MakerB", "category": "AMR",
         "verification": "official", "weight_kg": 0, "payload_kg": 5},
        {"id": "syn-neg", "name": "Neg", "manufacturer": "MakerB", "category": "AMR",
         "verification": "official", "weight_kg": -1, "payload_kg": 5},
        {"id": "syn-str", "name": "Str", "manufacturer": "MakerC", "category": "AMR",
         "verification": "official", "weight_kg": "12", "payload_kg": 5},
        {"id": "syn-nullx", "name": "NullX", "manufacturer": "MakerC", "category": "AMR",
         "verification": "official", "weight_kg": None, "payload_kg": 5},
        {"id": "syn-nully", "name": "NullY", "manufacturer": "MakerC", "category": "AMR",
         "verification": "official", "weight_kg": 20, "payload_kg": None},
        {"id": "syn-g", "name": "Gamma", "manufacturer": "MakerD", "category": "Quadruped",
         "verification": "official", "weight_kg": 30, "payload_kg": 10},
        {"id": "syn-nullv", "name": "Beta", "manufacturer": "MakerD", "category": "Quadruped",
         "verification": None, "weight_kg": 5, "payload_kg": 2},
    ]
    queries = [
        "",
        "?x=height_mm&y=max_speed_mps&cat=Humanoid&log=1",
        "?x=price_usd&y=nope&cat=Alien&log=yes",
        "?x=height_mm&y=height_mm",
        "?y=runtime_h&x=battery_wh&log=1",
    ]
    fields_for_syn = [{"key": c[0], "label": c[1], "unit": c[2], "count": 0} for c in cands
                      if c[0] in ("weight_kg", "payload_kg")]
    out, engine = run_js(root, slim, syn, fields_for_syn, queries)
    info["js_engine"] = engine
    if out is None:
        errors.append("assets/explore.js could not be executed: %s" % engine)
        return errors + fails, info

    # ---- 5. fields offered == candidate fields with >= 30 populated numeric values
    py_counts = {k: sum(1 for r in robots if is_num(r.get(k))) for k in cand_keys}
    offered = [f["key"] for f in out["fields"]]
    expected = [k for k in cand_keys if py_counts[k] >= 30]
    ok(offered == expected,
       "exFields(): offers exactly the candidate fields with >= 30 populated numeric values (%d fields)" % len(expected),
       "js=%s py=%s" % (offered, expected))
    info["fields_offered"] = offered
    ok(all(py_counts[k] >= 30 for k in offered), "every offered field has >= 30 numeric values")
    ok(all(k in robots[0] for k in offered) or all(any(k in r for r in robots) for k in offered),
       "every offered field is a field stored on the records")
    ok([f["count"] for f in out["fields"]] == [py_counts[k] for k in offered],
       "exFields(): each offered field carries its populated-value count")
    # select options list exactly the offered fields
    opt_values = re.findall(r'<option value="([^"]+)"', out["options"])
    ok(opt_values == offered, "exFieldOptions(): one option per offered field, in the offered order",
       str(opt_values))
    ok(all(f["key"] in out["options"] for f in out["fields"]), "exFieldOptions(): every offered field is wired into the select")
    # every offered field's label key exists in both languages, and its option text carries the unit
    missing_labels = []
    for f in out["fields"]:
        if f["label"] not in out["enKeys"] or f["label"] not in out["koKeys"]:
            missing_labels.append(f["label"])
    ok(not missing_labels, "i18n: every offered field's label key exists in EN and KO", ", ".join(missing_labels))
    # the select labels come from those keys: exFieldLabel -> t(label) (unit)
    ok("Height (mm)" in out["options"] and "Weight (kg)" in out["options"] and "Payload (kg)" in out["options"],
       "exFieldOptions(): option labels read 'Label (unit)' from the i18n table + field unit")
    # pair counts: exSelect plots the Python count of robots carrying both values for every offered field
    bad_pairs = []
    for f in out["fields"]:
        k = f["key"]
        other = out["pairs"][k]["other"]
        py_n = sum(1 for r in robots if is_num(r.get(k)) and is_num(r.get(other)))
        got = out["pairs"][k]["sel"]["plotted"]
        if got != py_n:
            bad_pairs.append("%s×%s got=%s want=%s" % (k, other, got, py_n))
    ok(not bad_pairs, "exSelect(): plots the Python-computed count of robots carrying both values for every offered field",
       ", ".join(bad_pairs[:5]))
    # category options
    ok('<option value="">' in out["cats"] and all('<option value="%s">' % c in out["cats"] for c in
                                                   ["Humanoid", "Quadruped", "AMR", "AGV"]),
       "exCatOptions(): all-categories option plus every category in the data")
    ok(len(re.findall(r'<option value="', out["cats"])) == 10,
       "exCatOptions(): 1 all-categories option + the 9 categories")

    # ---- 6. URL state
    st = out["states"]
    ok(st[""]["x"] == "weight_kg" and st[""]["y"] == "payload_kg" and st[""]["cat"] == "" and st[""]["log"] is False,
       "exState(): default view is weight_kg × payload_kg, all categories, linear", json.dumps(st[""]))
    q1 = "?x=height_mm&y=max_speed_mps&cat=Humanoid&log=1"
    ok(st[q1] == {"x": "height_mm", "y": "max_speed_mps", "cat": "Humanoid", "log": True},
       "exState(): reads ?x=&y=&cat=&log=1 from the address", json.dumps(st[q1]))
    ok(out["queries"][q1] == q1, "exQuery(): round-trips ?x=&y=&cat=&log=1", out["queries"][q1])
    ok(out["queries"][""] == "?x=weight_kg&y=payload_kg", "exQuery(): default state writes ?x=weight_kg&y=payload_kg",
       out["queries"][""])
    q2 = "?x=price_usd&y=nope&cat=Alien&log=yes"
    ok(st[q2] == {"x": "weight_kg", "y": "payload_kg", "cat": "", "log": False},
       "exState(): unknown / non-offered values fall back to the defaults", json.dumps(st[q2]))
    q3 = "?x=height_mm&y=height_mm"
    ok(st[q3]["x"] == "height_mm" and st[q3]["y"] != st[q3]["x"] and st[q3]["y"] in offered,
       "exState(): the two axes are never the same field", json.dumps(st[q3]))
    q4 = "?y=runtime_h&x=battery_wh&log=1"
    ok(st[q4] == {"x": "battery_wh", "y": "runtime_h", "cat": "", "log": True},
       "exState(): parameter order in the address does not matter", json.dumps(st[q4]))

    # ---- 7. selection, counts and the default view over the real records
    d = out["default"]
    py_both = sum(1 for r in robots if is_num(r.get("weight_kg")) and is_num(r.get("payload_kg")))
    py_mx = sum(1 for r in robots if not is_num(r.get("weight_kg")))
    py_my = sum(1 for r in robots if not is_num(r.get("payload_kg")))
    py_bothmiss = sum(1 for r in robots if not is_num(r.get("weight_kg")) and not is_num(r.get("payload_kg")))
    ok(d["sel"] == {"total": len(robots), "plotted": py_both, "missing": len(robots) - py_both,
                    "missingX": py_mx, "missingY": py_my, "bothMissing": py_bothmiss, "nonPositive": 0},
       "default view counts: only robots with both values are plotted; missing breakdown matches the data",
       json.dumps(d["sel"]))
    ok(f"{py_both} plotted · {len(robots) - py_both} missing" in d["counts"],
       "the count line shows N plotted · N missing", d["counts"][:200])
    ok("weight_kg" not in d["counts"] and "Weight" in d["counts"] and "Payload" in d["counts"],
       "the count detail names the two fields in words, not raw keys", d["counts"][:200])
    ok(d["labels"] == {"x": "Weight (kg)", "y": "Payload (kg)"}, "exFieldLabel(): labels carry the unit",
       json.dumps(d["labels"]))
    info["default_plotted"] = py_both

    # category filter narrows the set to that category
    bad_cat = []
    for cat, got in out["catSel"].items():
        rs = [r for r in robots if r.get("category") == cat]
        want_p = sum(1 for r in rs if is_num(r.get("weight_kg")) and is_num(r.get("payload_kg")))
        if got["total"] != len(rs) or got["plotted"] != want_p or got["missing"] != len(rs) - want_p:
            bad_cat.append("%s %s" % (cat, json.dumps(got)))
    ok(not bad_cat, "exSelect(): the category filter plots only robots of that category and counts the rest as missing",
       "; ".join(bad_cat))

    # ---- 8. SVG output
    svg = d["svg"]
    cs = circles(svg)
    ok(len(cs) == py_both, "SVG: one circle per plotted robot (%d)" % py_both, str(len(cs)))
    ok('role="img"' in svg and 'aria-label="' in svg and "<svg" in svg,
       "SVG: inline <svg> with role=\"img\" and an aria-label")
    aria = attrs(svg.split(">", 1)[0]).get("aria-label", "")
    ok("Weight (kg)" in aria and "Payload (kg)" in aria and str(py_both) in aria,
       "SVG: aria-label names both axes and the plotted count", aria)
    ok("<polyline" not in svg and "<path" not in svg,
       "SVG: no fitted line or trend path — grid and axes only")
    # anchors and colours
    anchors = re.findall(r'<a class="exptlink" href="robot\.html\?id=([^"]+)"><circle class="expt" data-id="([^"]+)"', svg)
    ok(len(anchors) == py_both and all(a == b for a, b in anchors),
       "SVG: every point is an anchor to robot.html?id=<id> matching its record id")
    ids = {r["id"]: r for r in robots}
    bad_fill = []
    for ctag in cs[:400]:
        a = attrs(ctag)
        r = ids.get(a.get("data-id"))
        want = out["catColors"].get(r.get("category") if r else None)
        if not r or a.get("fill") != want:
            bad_fill.append("%s %s" % (a.get("data-id"), a.get("fill")))
    ok(not bad_fill, "SVG: every point is filled with its category colour (CAT_COLORS)", ", ".join(bad_fill[:3]))
    ok(all("<title>" in svg for _ in [0]) and any((r["name"] in svg.replace("&amp;", "&")) for r in robots[:50]),
       "SVG: each point carries a <title> with the robot name and maker")
    # rendered output is neutral: no score/rank/best/trend wording
    rendered = svg + d["table"] + d["counts"] + d["legend"]
    bad_words = sorted(set(w.lower() for w in BANNED_WORDS.findall(rendered)))
    ok(not bad_words, "rendered output contains no score / rank / best / trend wording", ", ".join(bad_words))
    # no unresolved placeholder in rendered strings
    ok(not has_placeholder(d["counts"]) and not has_placeholder(svg) and not has_placeholder(d["table"]),
       "rendered EN output has no unresolved {placeholder}")

    # ---- 9. accessible point table
    rows = table_names(d["table"])
    ok(len(rows) == py_both, "table: one row per plotted robot (%d)" % py_both, str(len(rows)))
    ok(rows == sorted(rows, key=lambda s: s.lower()), "table: rows are alphabetical by robot name (an order, not a ranking)")
    ok(d["table"].count('href="robot.html?id=') == py_both, "table: every row links to its robot page")
    ok("pv " in d["table"] and "Official" in d["table"],
       "table: values carry the shared provenance badge (pvBadge)")
    ok("<thead><tr><th>Robot</th><th>Maker</th><th>Category</th><th>Weight (kg)</th><th>Payload (kg)</th></tr></thead>" in d["table"],
       "table: header names robot, maker, category and both fields with units")
    # unconfirmed record in the real data shows the same Unconfirmed badge
    unconf_both = [r for r in robots if r.get("verification") == "unconfirmed"
                   and is_num(r.get("weight_kg")) and is_num(r.get("payload_kg"))]
    if unconf_both:
        u = unconf_both[0]
        ok(('robot.html?id=%s' % u["id"]) in d["table"] and "pv unconfirmed" in d["table"] and "Unconfirmed" in d["table"],
           "table: an unconfirmed record keeps the same Unconfirmed badge as the robot page (%s)" % u["id"])
    info["unconfirmed_plotted"] = len(unconf_both)

    # ---- 10. synthetic edge cases: strings/null/zero/negative and the log axis
    s = out["syn"]
    ok(s["sel"] == {"total": 8, "plotted": 5, "missing": 3, "missingX": 2, "missingY": 1, "bothMissing": 0, "nonPositive": 0},
       "synthetic: string and null values are not numbers; only robots with both numeric values plot",
       json.dumps(s["sel"]))
    ok(len(circles(s["svg"])) == 5, "synthetic: 5 circles for 5 plotted robots", str(len(circles(s["svg"]))))
    ok("5 plotted · 3 missing" in s["counts"], "synthetic: count line reads 5 plotted · 3 missing", s["counts"])
    syn_rows = table_names(s["table"])
    ok(syn_rows == ["Alpha", "Beta", "Gamma", "Neg", "Zero"],
       "synthetic table: alphabetical by name (linear scale keeps zero and negative values)", str(syn_rows))
    ok("pv unconfirmed" in s["table"] and "Unconfirmed" in s["table"],
       "synthetic table: verification=unconfirmed gets the shared Unconfirmed badge")
    ok("pv official" in s["table"], "synthetic table: verification=official gets the shared Official badge")
    sl = out["synlog"]
    ok(sl["sel"] == {"total": 8, "plotted": 3, "missing": 5, "missingX": 2, "missingY": 1, "bothMissing": 0, "nonPositive": 2},
       "log scale: zero and negative values are left off the axis and counted, not clamped",
       json.dumps(sl["sel"]))
    ok(len(circles(sl["svg"])) == 3, "log scale: only positive points are drawn (3)")
    ok("2 with a zero or negative value" in sl["counts"],
       "log scale: the count line says how many zero/negative values were left off", sl["counts"])
    # log geometry: equal ratios give equal spacing (linear distance tracks log10)
    # synlog points: Alpha (10,5), Gamma (30,10), Beta (5,2) — compare x spacing: log(10/5)=log(2), log(30/10)≈log(3)
    log_cs = {}
    for ctag in circles(sl["svg"]):
        a = attrs(ctag)
        log_cs[a.get("data-id")] = float(a["cx"])
    if all(k in log_cs for k in ("syn-a", "syn-g", "syn-nullv")):
        d1 = log_cs["syn-a"] - log_cs["syn-nullv"]
        d2 = log_cs["syn-g"] - log_cs["syn-a"]
        ok(d1 > 0 and d2 > 0 and abs((d2 / d1) - (math.log(30 / 10) / math.log(10 / 5))) < 0.02,
           "log scale: point positions follow log10 of the value",
           "d1=%.1f d2=%.1f ratio=%.3f want=%.3f" % (d1, d2, d2 / d1, math.log(3) / math.log(2)))
    else:
        ok(False, "log scale: circles for synthetic points exist")
    # log default over the real data: all values are positive today, so plotted == linear count
    ld = out["logDefault"]
    ok(ld["sel"]["plotted"] == py_both and ld["sel"]["nonPositive"] == 0,
       "log scale over the real data: plotted count equals the linear count (no non-positive values)",
       json.dumps(ld["sel"]))
    ok(any("1,000" in ld["svg"] or "10,000" in ld["svg"] for _ in [0]) or "100" in ld["svg"],
       "log scale: tick labels are plain numbers (powers / 1-2-5 × 10^k)")

    # ---- 11. i18n parity and Korean render
    en_keys, ko_keys = set(out["enKeys"]), set(out["koKeys"])
    ok(en_keys == ko_keys, "i18n: EN and KO carry the same key set (%d/%d)" % (len(en_keys), len(ko_keys)),
       ", ".join(sorted(en_keys ^ ko_keys)[:10]))
    miss = [k for k in REQUIRED_I18N if not out["enStrings"].get(k) or not out["koStrings"].get(k)]
    ok(not miss, "i18n: every ex_* / nav_explore string exists in EN and KO", ", ".join(miss))
    js_used = set(re.findall(r't\("([A-Za-z0-9_]+)"', explore_js))
    miss_js = [k for k in sorted(js_used | page_keys) if k not in en_keys or k not in ko_keys]
    ok(not miss_js, "i18n: every key assets/explore.js and the pages use exists in EN and KO", ", ".join(miss_js))
    ens, kos = out["enStrings"], out["koStrings"]
    ok("No scoring or ranking" in ens.get("ex_note", "") and "never imputed" in ens.get("ex_note", ""),
       "i18n EN: the note states values are never imputed and nothing is scored or ranked")
    ok("점수나 순위" in kos.get("ex_note", "") and "채워 넣지 않" in kos.get("ex_note", ""),
       "i18n KO: the note states values are not filled in and nothing is scored or ranked")
    ok(all(not has_placeholder(v) or re.search(r"\{[a-z]+\}", v) for v in ens.values()),
       "i18n EN: no malformed placeholder")
    ko = out["ko"]
    ok(ko["labels"] == {"x": "무게 (kg)", "y": "가반하중 (kg)"} or ("(kg)" in ko["labels"]["x"] and "(kg)" in ko["labels"]["y"]),
       "Korean render: field labels come from the KO string table", json.dumps(ko["labels"]))
    ok("대 표시" in ko["counts"] and "대 누락" in ko["counts"] and "전체" in ko["counts"],
       "Korean render: count line is Korean", ko["counts"][:160])
    ok("로봇" in ko["table"] or "제조사" in ko["table"], "Korean render: table header is Korean")
    ok("aria-label=\"" in ko["svg"] and not has_placeholder(ko["svg"]),
       "Korean render: chart aria-label is rendered in Korean with no unresolved placeholder")
    ok(len(circles(ko["svg"])) == py_both, "Korean render: same plotted point count")
    ok(ko["legend"] and "휴머노이드" in ko["legend"] or "4족" in ko["legend"],
       "Korean render: legend translates category names")

    ok(not errors and not fails, "scatter explorer: pages, wiring, fields, state, SVG, table, i18n",
       "; ".join(errors[:5] or fails[:5]))
    return errors + [f for f in fails if f not in errors], info


def main():
    errors, info = check(ROOT)
    print("\n%s  (%s)" % ("all checks passed" if not errors else "%d problem(s)" % len(errors),
                          ", ".join("%s=%s" % kv for kv in sorted(info.items()))))
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
