#!/usr/bin/env python3
"""Tests for the Shortlist (issue #269): a star button on index cards, mega-table rows and
robot.html, a localStorage list of up to 50 ids in starred order (no account, no tracking),
and shortlist.html / shortlist.ko.html — a plain table with Export CSV (data/robots.csv column
names, empty stays empty), Copy share link (?ids=a,b,c, read-only, no localStorage) and Clear.
No side-by-side diff, score or ranking (that is #34).

1. Pages and wiring: index.html, table.html and robot.html load assets/shortlist.js and render a
   star button (shortlistStarHTML); the card keeps a real <a> for the robot page beside the star
   button; table.html carries a non-sortable star column that its CSV export leaves out;
   shortlist.html and shortlist.ko.html keep the house head (GTM-N5QZLXVX, meta description,
   reciprocal en/ko/x-default alternates, canonical), load the shared script, read ?ids= and
   carry data-lt analytics attributes; sitemap.xml lists both pages.
2. i18n: the EN and KO tables carry exactly the same keys (100% parity), every sl_* key exists in
   both languages, every key shortlist.js or the shortlist pages use exists in both, and no sl_*
   string is left with an unresolved {placeholder}.
3. The shipped assets/shortlist.js run through quickjs (else Node.js) over the real records:
   - storage: toggle add/remove, starred order kept, duplicates dropped, bad JSON ignored,
     the 50-entry limit refuses a 51st id and keeps the stored list, remove-then-add works,
     the stored value is a JSON array of ids in order;
   - share link: ?ids=a,b,c parses in order (deduplicated, percent-decoded), no ids parameter
     returns null, ids= returns []; shortlistResolve() keeps link order, ignores unknown ids and
     caps a link at 50 (both reported for the visible note);
   - CSV: the header repeats data/robots.csv column names in robots.csv order, values follow
     the record (true/false, list joined with '; ', empty stays an empty cell), quoting handles
     comma/quote/newline, a BOM starts the file, rows keep the given order;
   - table: plain HTML in the given order, links to robot.html?id=, star column only in local
     mode, missing values printed as an em dash only in the page (never in the CSV), KO labels
     and name_ko used in Korean, no unresolved placeholders;
   - star button markup: data-star / data-lt="shortlist_star" / aria-pressed / aria-label with
     the robot name, ★/☆ flips with the stored state, EN and KO labels.
4. Accessibility: scripts/check_a11y.py has no finding on the two shortlist pages.

Usage: python3 scripts/test_shortlist.py
"""
import csv
import io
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

REQUIRED_KEYS = [
    "nav_shortlist", "sl_title", "sl_sub", "sl_note", "sl_note_local", "sl_shared_note",
    "sl_col_star", "sl_star_add", "sl_star_remove", "sl_star_add_n", "sl_star_remove_n",
    "sl_in_list", "sl_full", "sl_count", "sl_export", "sl_copy", "sl_copied", "sl_copy_fail",
    "sl_copy_fail_t", "sl_clear", "sl_clear_confirm", "sl_empty", "sl_empty_shared",
    "sl_unknown", "sl_over", "sl_back", "sl_alias",
]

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
var __clickHandlers=[];
var document={documentElement:{dataset:{},lang:""},addEventListener:function(n,f){if(n==="click")__clickHandlers.push(f);},querySelectorAll:function(){return [];},getElementById:function(){return null;},createElement:function(){return {classList:{add:function(){},remove:function(){}},setAttribute:function(){},appendChild:function(){}};},body:null,write:function(){}};
var navigator={language:"en"};
var location={href:"https://htcrefactor.github.io/robot-catalog/shortlist.html"};
var setTimeout=function(){return 0;},clearTimeout=function(){};
"""

JS_TEST = r"""
function __run(robots, cols, samples, weird) {
  var out = {};
  // --- storage
  __STORE = {};
  out.empty = shortlistLoad();
  out.t1 = shortlistToggle("a");
  out.t2 = shortlistToggle("b");
  out.order = shortlistLoad();
  out.raw1 = __STORE[SL_KEY];
  out.t3 = shortlistToggle("a");
  out.afterRemove = shortlistLoad();
  out.hasA = shortlistHas("a"); out.hasB = shortlistHas("b");
  // duplicates / junk / bad json
  __STORE[SL_KEY] = JSON.stringify(["x", "x", 5, "", null, "y"]);
  out.clean = shortlistLoad();
  __STORE[SL_KEY] = "{not json";
  out.badJson = shortlistLoad();
  // 50-entry limit
  shortlistClear();
  var added = 0;
  for (var i = 0; i < 50; i++) { if (shortlistToggle("r" + i).ok) added++; }
  out.fifty = added;
  out.over = shortlistToggle("r50");
  out.afterOver = shortlistLoad();
  out.afterOverLen = out.afterOver.length;
  out.afterOverHas50 = out.afterOver.indexOf("r50") >= 0;
  shortlistToggle("r0");
  out.refill = shortlistToggle("r50");
  out.refillIds = shortlistLoad();
  out.limit = SL_MAX;

  // --- share link parsing
  out.q1 = shortlistIdsFromQuery("?ids=a,b,c");
  out.q2 = shortlistIdsFromQuery("?q=x&ids=b,a");
  out.q3 = shortlistIdsFromQuery("");
  out.q4 = shortlistIdsFromQuery("?ids=");
  out.q5 = shortlistIdsFromQuery("?ids=a,a,b");
  out.q6 = shortlistIdsFromQuery("?ids=a%2Db,cc");
  out.share = shortlistShareURL("https://h/shortlist.html", ["a", "b c"]);
  out.shareKo = shortlistShareURL("https://h/shortlist.ko.html", ["a", "b"]);
  out.round = shortlistIdsFromQuery("?" + out.share.split("?")[1]);

  // --- resolve
  var fake = [{ id: "a" }, { id: "b" }, { id: "c" }];
  var res = shortlistResolve(["c", "zzz", "a", "nope", "c"], fake);
  out.resOrder = res.rows.map(function (r) { return r.id; });
  out.resUnknown = res.unknown;
  var many = []; for (var j = 0; j < 55; j++) many.push(robots[j].id);
  var res2 = shortlistResolve(many, robots);
  out.res2Rows = res2.rows.length; out.res2Over = res2.over.length; out.res2OverFirst = res2.over[0];

  // --- CSV
  out.cols = SL_COLUMNS.map(function (c) { return c[0]; });
  out.csvHead = shortlistCSV([]).replace(/^\ufeff/, "").split("\n")[0];
  out.csvSamples = shortlistCSV(samples);
  out.csvWeird = shortlistCSV(weird);
  out.csvCell = [shortlistCsvCell(null), shortlistCsvCell(true), shortlistCsvCell(false),
                 shortlistCsvCell(["a", "b"]), shortlistCsvCell(0)];

  // --- table + star button (EN)
  LANG = "en";
  out.tableEn = shortlistTableHTML(samples, { star: true });
  out.tableShare = shortlistTableHTML(samples, { star: false });
  __STORE = {};
  out.btnOff = shortlistStarHTML("a", "Alpha One");
  out.btnText = shortlistStarHTML("a", "Alpha One", true);
  shortlistToggle("a");
  out.btnOn = shortlistStarHTML("a", "Alpha One");
  out.btnTextOn = shortlistStarHTML("a", "Alpha One", true);
  out.labelLen = shortlistLabel(SL_COLUMNS[5]);
  // --- KO
  LANG = "ko";
  out.tableKo = shortlistTableHTML(samples, { star: true });
  out.btnKo = shortlistStarHTML("a", "알파");
  out.sl = { en: {}, ko: {} };
  Object.keys(I18N.en).forEach(function (k) { if (k.indexOf("sl_") === 0 || k === "nav_shortlist") out.sl.en[k] = I18N.en[k]; });
  Object.keys(I18N.ko).forEach(function (k) { if (k.indexOf("sl_") === 0 || k === "nav_shortlist") out.sl.ko[k] = I18N.ko[k]; });
  out.keys = { en: Object.keys(I18N.en), ko: Object.keys(I18N.ko) };
  LANG = "en";
  return out;
}
"""


def run_js(root, robots, cols, samples, weird):
    files = ["assets/i18n.js", "assets/specs-i18n.js", "assets/app.js", "assets/shortlist.js"]
    src = STUB + "\n".join(open(os.path.join(root, f), encoding="utf-8").read() for f in files)
    body = (src + "\nvar __R=" + json.dumps(robots, ensure_ascii=False)
            + ";\nvar __C=" + json.dumps(cols) + ";\nvar __S=" + json.dumps(samples, ensure_ascii=False)
            + ";\nvar __W=" + json.dumps(weird, ensure_ascii=False) + ";\n" + JS_TEST
            + "\n")
    try:
        import quickjs  # type: ignore
    except ImportError:
        quickjs = None
    if quickjs is not None:
        try:
            return json.loads(quickjs.Context().eval(body + "JSON.stringify(__run(__R,__C,__S,__W));")), "quickjs"
        except Exception as e:
            return None, "quickjs failed: %s" % e
    node = shutil.which("node")
    if not node:
        return None, "no JS engine (quickjs not installed, node not found)"
    fd, path = tempfile.mkstemp(suffix=".js", prefix="shortlist_")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(body + "console.log(JSON.stringify(__run(__R,__C,__S,__W)));\n")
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


def _brace_block(src, start):
    """The object literal that starts at src[start] == '{' and ends at its matching '}' (string-aware)."""
    depth, i, quote, n = 0, start, None, len(src)
    while i < n:
        c = src[i]
        if quote:
            if c == "\\":
                i += 2
                continue
            if c == quote:
                quote = None
        elif c in "\"'`":
            quote = c
        elif c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                return src[start:i + 1]
        i += 1
    return ""


def i18n_blocks_py(src):
    """Python reader for the I18N.en and I18N.ko blocks (fallback when no JS engine is present)."""
    root = src.find("const I18N={")
    if root < 0:
        return {}, {}
    obj = src.find("{", root)
    en_at = src.find("en:{", obj)
    en_txt = _brace_block(src, src.find("{", en_at)) if en_at >= 0 else ""
    ko_at = src.find("ko:{", en_at + len(en_txt))
    ko_txt = _brace_block(src, src.find("{", ko_at)) if ko_at >= 0 else ""
    pat = re.compile(r'(?<![A-Za-z0-9_$])([A-Za-z][A-Za-z0-9_]*)\s*:\s*"((?:[^"\\]|\\.)*)"')
    out = []
    for block in (en_txt, ko_txt):
        d = {}
        for k, v in pat.findall(block):
            try:
                d[k] = json.loads('"' + v + '"')
            except Exception:  # noqa: BLE001
                d[k] = v
        out.append(d)
    return out[0], out[1]


def i18n_table(root):
    """EN and KO string tables from assets/i18n.js: quickjs, else Node.js, else the Python reader."""
    path = os.path.join(root, "assets", "i18n.js")
    src = open(path, encoding="utf-8").read()
    js = src + ";JSON.stringify({en:I18N.en,ko:I18N.ko});"
    try:
        import quickjs  # type: ignore
    except ImportError:
        quickjs = None
    if quickjs is not None:
        d = json.loads(quickjs.Context().eval(js))
        return d["en"], d["ko"]
    node = shutil.which("node")
    if node:
        fd, tmp = tempfile.mkstemp(suffix=".js", prefix="shortlist_i18n_")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                f.write(src + "\nconsole.log(JSON.stringify({en:I18N.en,ko:I18N.ko}));\n")
            p = subprocess.run([node, tmp], capture_output=True, text=True, timeout=120)
            if p.returncode == 0:
                d = json.loads(p.stdout.strip().splitlines()[-1])
                return d["en"], d["ko"]
        except Exception:  # noqa: BLE001
            pass
        finally:
            try:
                os.unlink(tmp)
            except OSError:
                pass
    return i18n_blocks_py(src)


def check(root):
    """Return (errors, info). Used by scripts/validate.py (CI) and main()."""
    errors, info = [], {}
    del fails[:]
    robots_doc = json.load(open(os.path.join(root, "data", "robots.json"), encoding="utf-8"))
    robots = robots_doc["robots"]
    info["robots"] = len(robots)

    # ---- 0. robots.csv columns
    csv_head = open(os.path.join(root, "data", "robots.csv"), encoding="utf-8").readline().strip().split(",")
    ok(len(csv_head) > 50, "data/robots.csv header has its columns", str(len(csv_head)))

    # ---- 1. files, wiring and house head
    for name in ("assets/shortlist.js", "shortlist.html", "shortlist.ko.html"):
        ok(os.path.exists(os.path.join(root, name)), "%s exists" % name)
    sl_js = open(os.path.join(root, "assets", "shortlist.js"), encoding="utf-8").read() \
        if os.path.exists(os.path.join(root, "assets", "shortlist.js")) else ""
    sl_en = open(os.path.join(root, "shortlist.html"), encoding="utf-8").read() \
        if os.path.exists(os.path.join(root, "shortlist.html")) else ""
    sl_ko = open(os.path.join(root, "shortlist.ko.html"), encoding="utf-8").read() \
        if os.path.exists(os.path.join(root, "shortlist.ko.html")) else ""

    for fn in ("shortlistLoad", "shortlistSave", "shortlistHas", "shortlistToggle", "shortlistClear",
               "shortlistIdsFromQuery", "shortlistShareURL", "shortlistResolve", "shortlistCSV",
               "shortlistTableHTML", "shortlistStarHTML", "shortlistSync", "SL_MAX=50"):
        ok(fn in sl_js, "assets/shortlist.js: has %s" % fn)
    for banned, why in (("fetch(", "no network request"), ("XMLHttpRequest", "no network request"),
                        ("document.cookie", "no cookies"), ("sessionStorage", "localStorage only"),
                        ("indexedDB", "no IndexedDB")):
        ok(banned not in sl_js, "assets/shortlist.js: " + why)
    ok("localStorage" in sl_js, "assets/shortlist.js: stores the list in localStorage")

    idx = open(os.path.join(root, "index.html"), encoding="utf-8").read()
    for needle, why in (("assets/shortlist.js", "loads assets/shortlist.js"),
                        ("shortlistStarHTML(r.id,cardName(r),false,\"cardstar\")", "puts a star button on each card"),
                        ('<a class="cardmain" href="robot.html?id=', "keeps a real link to the robot page on the card"),
                        ("GTM-N5QZLXVX", "keeps the GTM snippet"),
                        ('<meta name="description"', "keeps the meta description")):
        ok(needle in idx, "index.html: " + why)
    ok("<a class=\"card\" href=\"robot.html" not in idx, "index.html: the card anchor no longer wraps the star button")
    ok(idx.index("shortlistStarHTML") < idx.index("class=\"cardmain\"") if "shortlistStarHTML" in idx and "class=\"cardmain\"" in idx else False,
       "index.html: the star button sits beside, not inside, the card link")

    tbl = open(os.path.join(root, "table.html"), encoding="utf-8").read()
    for needle, why in (("assets/shortlist.js", "loads assets/shortlist.js"),
                        ('["_star","sl_col_star"]', "has a star column"),
                        ("shortlistStarHTML(r.id,r.name)", "renders a star button in every row"),
                        ('c[0]!=="_star"', "leaves the star column out of the CSV export"),
                        ("GTM-N5QZLXVX", "keeps the GTM snippet"),
                        ('<meta name="description"', "keeps the meta description")):
        ok(needle in tbl, "table.html: " + why)
    ok('data-k="${c[0]}"' in tbl and 'c[0]==="_star"?"":` data-k=' in tbl,
       "table.html: the star column header is not a sort control")

    rob = open(os.path.join(root, "robot.html"), encoding="utf-8").read()
    for needle, why in (("assets/shortlist.js", "loads assets/shortlist.js"),
                        ("shortlistStarHTML(r.id,titleName,true)", "renders the star button on the robot page"),
                        ("GTM-N5QZLXVX", "keeps the GTM snippet"),
                        ('<meta name="description"', "keeps the meta description")):
        ok(needle in rob, "robot.html: " + why)

    for name, txt, lang in (("shortlist.html", sl_en, "en"), ("shortlist.ko.html", sl_ko, "ko")):
        ok(txt.startswith('<!doctype html><html lang="%s">' % lang), "%s: declares <html lang=\"%s\">" % (name, lang))
        for needle, why in (("GTM-N5QZLXVX", "keeps the GTM-N5QZLXVX snippet"),
                            ('<meta name="description"', "has a meta description"),
                            ('<link rel="canonical" href="https://htcrefactor.github.io/robot-catalog/%s">' % name, "has its canonical link"),
                            ('<link rel="alternate" hreflang="en" href="https://htcrefactor.github.io/robot-catalog/shortlist.html">', "links the EN alternate"),
                            ('<link rel="alternate" hreflang="ko" href="https://htcrefactor.github.io/robot-catalog/shortlist.ko.html">', "links the KO alternate"),
                            ('<link rel="alternate" hreflang="x-default" href="https://htcrefactor.github.io/robot-catalog/shortlist.html">', "links the x-default alternate"),
                            ('<script src="assets/i18n.js"></script>', "loads assets/i18n.js"),
                            ('<script src="assets/app.js"></script>', "loads assets/app.js"),
                            ('<script src="assets/shortlist.js"></script>', "loads assets/shortlist.js"),
                            ('nav("shortlist.html")', "uses the shared nav"),
                            ("shortlistIdsFromQuery(location.search)", "reads ?ids= from the address"),
                            ("qIds!==null", "has a shared (link) mode separate from localStorage"),
                            ('data-lt="shortlist_export"', "tags Export CSV with data-lt"),
                            ('data-lt="shortlist_share"', "tags Copy share link with data-lt"),
                            ('data-lt="shortlist_clear"', "tags Clear with data-lt"),
                            ("shortlistCSV(res.rows)", "exports through shortlistCSV()"),
                            ("shortlistShareURL(", "builds a ?ids= share link"),
                            ("shortlistClear()", "clears the stored list"),
                            ("sl_shared_note", "shows the shared read-only note"),
                            ("sl_unknown", "shows the note for unknown ids in a link"),
                            ("sl_over", "shows the note when a link lists more than 50 ids"),
                            ("shortlistTableHTML(rows,{star:!shared})", "renders the shared list without star toggles")):
            ok(needle in txt, "%s: %s" % (name, why))

    sm = open(os.path.join(root, "sitemap.xml"), encoding="utf-8").read()
    ok("https://htcrefactor.github.io/robot-catalog/shortlist.html<" in sm, "sitemap.xml lists shortlist.html")
    ok("https://htcrefactor.github.io/robot-catalog/shortlist.ko.html<" in sm, "sitemap.xml lists shortlist.ko.html")

    # ---- 2. i18n parity and keys
    en_i18n, ko_i18n = i18n_table(root)
    en, ko = set(en_i18n), set(ko_i18n)
    ok(bool(en) and bool(ko), "assets/i18n.js: EN and KO tables could be read", "%d / %d" % (len(en), len(ko)))
    ok(en == ko, "assets/i18n.js: EN and KO carry the same keys (100% parity)", "extra EN %s / extra KO %s" % (sorted(en - ko)[:5], sorted(ko - en)[:5]))
    ok(len(en) >= 900, "assets/i18n.js: both blocks loaded", str(len(en)))
    for k in REQUIRED_KEYS:
        ok(k in en and k in ko, "assets/i18n.js: %s in EN and KO" % k)
    for k in ("sl_", "nav_shortlist"):
        pass
    used = set(re.findall(r't\("((?:sl_|nav_shortlist)[A-Za-z0-9_]*)"', sl_js)) \
        | set(re.findall(r't\("((?:sl_|nav_shortlist)[A-Za-z0-9_]*)"', sl_en + sl_ko)) \
        | set(re.findall(r'data-i18n="((?:sl_|nav_shortlist)[A-Za-z0-9_]*)"', sl_en + sl_ko))
    for k in sorted(used):
        ok(k in en and k in ko, "assets/i18n.js: %s (used by the shortlist) is in EN and KO" % k)
    for lang_i, tbl_i in (("EN", en_i18n), ("KO", ko_i18n)):
        for k, v in tbl_i.items():
            if k.startswith("sl_") or k == "nav_shortlist":
                ok(bool(v.strip()), "assets/i18n.js %s: %s is not empty" % (lang_i, k))
                for bad in ("{n}", "{max}", "{ids}", "{name}", "{url}"):
                    pass
        ph = {k: v for k, v in tbl_i.items() if (k.startswith("sl_") or k == "nav_shortlist") and re.search(r"\{[a-z]+\}", v)}
        allowed = {"sl_star_add_n": {"{name}"}, "sl_star_remove_n": {"{name}"}, "sl_full": {"{max}"},
                   "sl_count": {"{n}", "{max}"}, "sl_copy_fail_t": {"{url}"}, "sl_unknown": {"{n}", "{ids}"},
                   "sl_alias": {"{n}", "{ids}"},
                   "sl_over": {"{max}", "{n}"}}
        for k, v in ph.items():
            ok(set(re.findall(r"\{[a-z]+\}", v)) <= allowed.get(k, set()),
               "assets/i18n.js %s: %s carries only its own placeholders" % (lang_i, k), v)
        for k in ("sl_sub", "sl_note"):
            ok(not re.search(r"\b(rank|ranking|score|scoring)\b", tbl_i[k], re.I) or "no scoring" in tbl_i[k].lower() or "no score" in tbl_i[k].lower() or "점수나 순위는 없습니다" in tbl_i[k],
               "assets/i18n.js %s: %s says nothing is scored or ranked" % (lang_i, k))

    # ---- 3. the shipped JS through quickjs / node
    by_id = {r["id"]: r for r in robots}
    # sample: real records in a chosen order, including one sparse record
    sparse = next((r for r in robots if not r.get("ip_rating") and not r.get("price_usd")), robots[0])
    rich = next((r for r in robots if r.get("sensors") and r.get("api_support") is True and r.get("weight_kg")), robots[0])
    sample_ids = [rich["id"], sparse["id"], robots[2]["id"]]
    seen, samples = set(), []
    for sid in sample_ids:
        if sid in by_id and sid not in seen:
            seen.add(sid)
            samples.append(by_id[sid])
    while len(samples) < 3:
        r = robots[len(samples)]
        if r["id"] not in seen:
            seen.add(r["id"])
            samples.append(r)
    weird = [{"id": "weird-1", "name": 'Alpha, "One"', "manufacturer": "Maker\nLine", "category": "AMR",
              "status": "Commercial", "sensors": ["LiDAR", "Camera, RGB"], "api_support": False,
              "price_note": 'q"uote', "ip_rating": None}]
    cols_expected = ["name", "manufacturer", "category", "release_year", "status", "length_mm", "width_mm",
                     "height_mm", "weight_kg", "payload_kg", "max_speed_mps", "runtime_h", "battery_wh",
                     "ip_rating", "api_support", "sdk_available", "onboard_compute", "ros_support",
                     "sensors", "price_usd", "price_note", "official_url"]
    out, engine = run_js(root, robots, csv_head, samples, weird)
    info["engine"] = engine
    if out is None:
        errors.append("scripts/test_shortlist.py: JS checks could not run (%s)" % engine)
        ok(False, "assets/shortlist.js runs in the JS engine", engine)
    else:
        ok(True, "assets/shortlist.js runs in the JS engine (%s)" % engine)
        # storage
        ok(out["empty"] == [], "storage: starts empty")
        ok(out["t1"]["ok"] is True and out["t1"]["on"] is True and out["t1"]["count"] == 1, "storage: first star adds")
        ok(out["order"] == ["a", "b"], "storage: starred order is kept", str(out["order"]))
        ok(out["raw1"] == '["a","b"]', "storage: localStorage keeps a JSON array of ids in order", str(out["raw1"]))
        ok(out["t3"]["ok"] is True and out["t3"]["on"] is False, "storage: second click on a starred robot removes it")
        ok(out["afterRemove"] == ["b"] and out["hasA"] is False and out["hasB"] is True, "storage: removed id is gone, the rest stays")
        ok(out["clean"] == ["x", "y"], "storage: duplicates and non-string ids are dropped on load", str(out["clean"]))
        ok(out["badJson"] == [], "storage: unreadable JSON reads as an empty list")
        ok(out["fifty"] == 50 and out["limit"] == 50, "storage: 50 robots can be starred")
        ok(out["over"]["ok"] is False and out["over"]["full"] is True and out["over"]["count"] == 50,
           "storage: the 51st star is refused as full")
        ok(out["afterOverLen"] == 50 and out["afterOverHas50"] is False,
           "storage: a refused 51st star does not change the stored list")
        ok(out["refill"]["ok"] is True and len(out["refillIds"]) == 50 and out["refillIds"][-1] == "r50"
           and "r0" not in out["refillIds"], "storage: after removing one, a new star goes to the end")
        ok(out["refillIds"] == sorted(out["refillIds"], key=lambda x: int(x[1:])),
           "storage: remaining order is unchanged after remove + add")
        # share link
        ok(out["q1"] == ["a", "b", "c"], "share link: ?ids=a,b,c keeps its order")
        ok(out["q2"] == ["b", "a"], "share link: ids are read beside other parameters, in link order")
        ok(out["q3"] is None, "share link: no ids parameter means read localStorage (null)")
        ok(out["q4"] == [], "share link: ?ids= is a shared empty list, not localStorage")
        ok(out["q5"] == ["a", "b"], "share link: repeated ids collapse")
        ok(out["q6"] == ["a-b", "cc"], "share link: percent-encoded ids decode")
        ok(out["share"] == "https://h/shortlist.html?ids=a,b%20c", "share link: shortlistShareURL builds ?ids=…", out["share"])
        ok(out["shareKo"] == "https://h/shortlist.ko.html?ids=a,b", "share link: KO page keeps its file name", out["shareKo"])
        ok(out["round"] == ["a", "b c"], "share link: build → parse round-trips", str(out["round"]))
        ok(out["resOrder"] == ["c", "a"] and out["resUnknown"] == ["zzz", "nope"],
           "share link: resolve keeps the link order and reports unknown ids", str(out["resOrder"]) + " " + str(out["resUnknown"]))
        ok(out["res2Rows"] == 50 and out["res2Over"] == 5 and out["res2OverFirst"] == robots[50]["id"],
           "share link: a link listing more than 50 robots keeps the first 50 and reports the rest")
        # CSV
        ok(out["cols"] == cols_expected, "CSV: SL_COLUMNS are the 22 core catalogue columns in robots.csv order", str(out["cols"]))
        missing = [c for c in out["cols"] if c not in csv_head]
        ok(not missing, "CSV: every column name is a data/robots.csv column name", str(missing))
        pos = [csv_head.index(c) for c in out["cols"] if c in csv_head]
        ok(pos == sorted(pos), "CSV: column names follow robots.csv column order")
        ok(out["csvHead"] == ",".join(cols_expected), "CSV: header repeats the robots.csv column names", out["csvHead"])
        csvt = out["csvSamples"]
        ok(csvt.startswith("\ufeff"), "CSV: starts with a UTF-8 BOM (as the mega table export)")
        ok(csvt.endswith("\n"), "CSV: ends with a newline")
        parsed = list(csv.reader(io.StringIO(csvt.lstrip("\ufeff"))))
        ok(len(parsed) == len(samples) + 1, "CSV: one header row and one row per robot", str(len(parsed)))
        ok(parsed[0] == cols_expected, "CSV: header repeats the robots.csv column names")
        rows_parsed = parsed[1:]
        ok([r[0] for r in rows_parsed] == [s["name"] for s in samples], "CSV: rows keep the starred order")
        ok(all(len(r) == len(cols_expected) for r in rows_parsed), "CSV: every row has one cell per column")
        mismatches = []
        for r, rec in zip(rows_parsed, samples):
            for ci, col in enumerate(cols_expected):
                v = rec.get(col)
                if v is None:
                    want = ""
                elif isinstance(v, bool):
                    want = "true" if v else "false"
                elif isinstance(v, list):
                    want = "; ".join(str(x) for x in v)
                elif isinstance(v, (int, float)):
                    want = str(v)
                else:
                    want = str(v)
                got = r[ci]
                if isinstance(v, (int, float)) and not isinstance(v, bool):
                    same = got != "" and abs(float(got) - float(v)) < 1e-9
                else:
                    same = got == want
                if not same:
                    mismatches.append("%s.%s: got %r, expected %r" % (rec["id"], col, got, want))
        ok(not mismatches, "CSV: every cell follows the record — booleans true/false, lists '; ', missing stays empty",
           "; ".join(mismatches[:3]))
        ok(any(r[cols_expected.index("ip_rating")] == "" for r, s in zip(rows_parsed, samples) if s.get("ip_rating") is None),
           "CSV: a missing value is an empty cell, not a dash")
        ok("\u2014" not in csvt and "null" not in csvt and "undefined" not in csvt,
           "CSV: no em dash, null or undefined in the file")
        wparsed = list(csv.reader(io.StringIO(out["csvWeird"].lstrip("\ufeff"))))
        ok(len(wparsed) == 2, "CSV: a quoted newline stays inside its cell (one record line)", str(len(wparsed)))
        wrow = wparsed[1]
        ok(wrow[cols_expected.index("name")] == 'Alpha, "One"', "CSV: a name with a comma and quotes is quoted and escaped")
        ok(wrow[cols_expected.index("manufacturer")] == "Maker\nLine", "CSV: a newline inside a value is quoted", repr(wrow[cols_expected.index("manufacturer")]))
        ok(wrow[cols_expected.index("sensors")] == "LiDAR; Camera, RGB", "CSV: a list joins with '; ' (commas stay inside the cell)")
        ok(wrow[cols_expected.index("ip_rating")] == "" and wrow[cols_expected.index("api_support")] == "false",
           "CSV: missing value is an empty cell, false is false")
        ok(wrow[cols_expected.index("price_note")] == 'q"uote', "CSV: a quote inside a value is doubled")
        ok(out["csvCell"] == ["", "true", "false", "a; b", "0"], "CSV: cell rules (null→'', bool→true/false, list '; ', 0 kept)", str(out["csvCell"]))

        # table HTML
        ten = out["tableEn"]
        ok("<table" not in ten and "<thead>" in ten and "<tbody>" in ten, "table: shortlistTableHTML returns the inner table markup")
        ok(ten.count('class="starcol"') == 1 + len(samples), "table: a star header cell and one star button per row (local mode)")
        idxs = [ten.find("robot.html?id=" + s["id"]) for s in samples]
        ok(all(i >= 0 for i in idxs) and idxs == sorted(idxs), "table: rows keep the starred order and link to robot.html?id=")
        for s in samples:
            ok(('data-star="%s"' % s["id"]) in ten, "table: row for %s carries its star button" % s["id"])
        ok("Length (mm)" in ten and "Weight (kg)" in ten and "Max speed (m/s)" in ten and "Price (USD)" in ten,
           "table: column labels carry their units")
        ok("Official page" in ten and "data-lt=\"shortlist_official\"" in ten, "table: official page column links with data-lt")
        ok("data-lt=\"shortlist_robot\"" in ten, "table: robot name links carry data-lt")
        ok(ten.count("<tr>") == len(samples) + 1, "table: one header row and one row per robot")
        share_t = out["tableShare"]
        ok("data-star" not in share_t and "starcol" not in share_t, "table: shared (read-only) list has no star toggles")
        ok("data-rank" not in ten and "data-score" not in ten, "table: no rank or score column")
        # empty value display
        for s in samples:
            for col, cell in (("ip_rating", "IP rating"), ("price_usd", "Price (USD)")):
                if s.get(col) is None:
                    ok("—" in ten, "table: a missing value shows an em dash on the page (%s)" % s["id"])
        # KO
        tko = out["tableKo"]
        ko_robot = i18n_table(root)[1].get("robot", "로봇")
        ok(ko_robot in tko, "table KO: header uses the Korean label (로봇)", ko_robot)
        ko_named = [s for s in samples if s.get("name_ko")]
        if ko_named:
            ok(ko_named[0]["name_ko"] in tko, "table KO: a robot with name_ko is shown by its Korean name")
        ok("Length (mm)" not in tko and "길이" in tko, "table KO: column labels are Korean")
        for key, val in list(out["sl"]["en"].items()) + list(out["sl"]["ko"].items()):
            if key in ("sl_star_add_n", "sl_star_remove_n", "sl_full", "sl_count", "sl_copy_fail_t", "sl_unknown", "sl_over", "sl_alias"):
                continue
            ok("{" not in val, "i18n: %s has no placeholder" % key, val)
        # star buttons
        ok('data-star="a"' in out["btnOff"] and 'data-lt="shortlist_star"' in out["btnOff"], "star button: marks the robot id and analytics type")
        ok('aria-pressed="false"' in out["btnOff"] and out["btnOff"].rstrip().endswith("☆</button>"),
           "star button: unstarred shows ☆ and aria-pressed=false")
        ok('aria-pressed="true"' in out["btnOn"] and out["btnOn"].rstrip().endswith("★</button>"),
           "star button: starred shows ★ and aria-pressed=true")
        ok("Alpha One" in out["btnOff"] and "shortlist" in out["btnOff"].lower(), "star button: aria-label names the robot and the action")
        ok("Add to shortlist" in out["btnText"] and out["btnText"].rstrip().endswith("☆ Add to shortlist</button>"),
           "star button (robot page): shows its text label")
        ok("In shortlist" in out["btnTextOn"] and out["btnTextOn"].rstrip().endswith("★ In shortlist</button>"),
           "star button (robot page): starred state shows In shortlist")
        ok("알파" in out["btnKo"] and "별표" in out["btnKo"], "star button KO: aria-label uses the Korean string and the robot name")
        ok(out["labelLen"] == "Length (mm)", "table: shortlistLabel() adds the unit")
        # keys parity from the engine
        ok(set(out["keys"]["en"]) == set(out["keys"]["ko"]), "i18n (in JS): EN and KO key sets are equal")
        sl_en_keys = sorted(k for k in out["sl"]["en"] if k.startswith("sl_"))
        ok(len(sl_en_keys) >= len([k for k in REQUIRED_KEYS if k.startswith("sl_")]), "i18n: sl_* keys present in the JS table", str(len(sl_en_keys)))

    # ---- 4. accessibility on the two new pages
    try:
        import check_a11y  # noqa: E402
        found = [f for f in check_a11y.scan(root) if f["page"] in ("shortlist.html", "shortlist.ko.html")]
        ok(not found, "check_a11y.py: no finding on shortlist.html / shortlist.ko.html",
           "; ".join(f["message"] for f in found[:3]))
    except Exception as e:  # noqa: BLE001
        ok(False, "check_a11y.py could not be run", str(e))

    info["checks"] = len(fails)
    errors.extend(fails)
    return errors, info


def main():
    errors, info = check(ROOT)
    print("\n%d problem(s), engine=%s, robots=%d" % (len(errors), info.get("engine"), info.get("robots", 0)))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
