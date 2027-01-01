#!/usr/bin/env python3
"""Tests for the owner cost worksheet (issue #273): worksheet.html / worksheet.ko.html,
assets/worksheet.js and the entry on robot.html.

1. Pages and wiring: both language files exist with the house head (GTM-N5QZLXVX snippet, meta
   description, canonical, reciprocal EN/KO/x-default hreflang alternates, `<html lang>`), load the
   shared scripts and leave every assumption box blank (no site defaults); robot.html loads
   assets/worksheet.js and renders its worksheet entry (worksheetEntryHTML(r)) linking the two
   pages; assets/app.js carries the nav link; sitemap.xml and llms.txt list the pages.
2. i18n: EN and KO carry exactly the same keys (100% parity), every ws_* / nav_worksheet string
   exists in both languages, every key the script or the pages use exists in both, no placeholder
   is unresolved, and the copy says missing values are never filled in and nothing is scored.
3. The shipped assets/worksheet.js run through quickjs (else Node.js) over the real records plus
   synthetic cases:
   - works from a dated price observation (amount, currency, date, kind, source) and shows
     exactly "price not published" when the record has no dated purchase price (a rental-only or
     undated legacy record included — neither is used as a purchase price);
   - each used catalog value carries the shared provenance badge and a date (observation date for
     the price, last_verified when the record has one, otherwise an explicit "not dated"); the FX
     table is the existing one and its rate date is shown;
   - the arithmetic follows the user's inputs exactly (python recomputes every line); a blank box
     or an unpublished value leaves the lines that need it blank (no imputation, no site default);
   - the user can fill a value the record lacks (quoted price, runtime, battery capacity);
   - URL state ?id=&years=&... round-trips; invalid values fall back to blank;
   - the plain table shows 10 line rows and an em dash for a blank line; the CSV export has the
     same rows with a UTF-8 BOM, empty cells for blank values and proper quoting;
   - no score, rank or "best value" wording in the rendered tables, and no comparison across robots.
4. Accessibility: scripts/check_a11y.py has no finding on the two worksheet pages.

Usage: python3 scripts/test_worksheet.py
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
    "nav_worksheet", "ws_title", "ws_sub", "ws_robot", "ws_robot_ph", "ws_copy", "ws_copied",
    "ws_copy_fail", "ws_export", "ws_pick", "ws_notfound", "ws_catalog_h", "ws_catalog_sub",
    "ws_col_value", "ws_col_data", "ws_col_prov", "ws_col_date", "ws_col_source", "ws_c_price",
    "ws_c_runtime", "ws_c_battery", "ws_c_charge", "ws_c_swap", "ws_c_warranty", "ws_c_fx",
    "ws_price_none", "ws_price_note_legacy", "ws_price_note_rental", "ws_not_published",
    "ws_input_ph", "ws_undated", "ws_date_note", "ws_snapshot", "ws_assume_h", "ws_assume_sub",
    "ws_a_years", "ws_a_shifts", "ws_a_hours", "ws_a_days", "ws_a_elec", "ws_a_service",
    "ws_a_batt_years", "ws_a_batt_cost", "ws_a_cur", "ws_u_years", "ws_u_shifts", "ws_u_hours",
    "ws_u_days", "ws_u_elec", "ws_u_service", "ws_u_batt_years", "ws_u_batt_cost", "ws_u_hour",
    "ws_u_wh", "ws_u_min", "ws_u_kwh", "ws_u_charge_day", "ws_u_rep", "ws_f_price",
    "ws_f_runtime", "ws_f_battery", "ws_assume_note", "ws_lines_h", "ws_lines_sub",
    "ws_col_item", "ws_col_amount", "ws_col_basis", "ws_l_purchase", "ws_l_charges_day",
    "ws_l_kwh_charge", "ws_l_kwh_year", "ws_l_kwh_total", "ws_l_elec", "ws_l_service",
    "ws_l_battery", "ws_l_total", "ws_l_per_year", "ws_b_purchase_cat", "ws_b_purchase_user",
    "ws_fx_suffix", "ws_b_charges", "ws_b_kwh_charge", "ws_b_kwh_year", "ws_b_kwh_total",
    "ws_b_elec", "ws_b_service", "ws_b_battery", "ws_b_total", "ws_b_per_year", "ws_need",
    "ws_need_fx", "ws_total_blank", "ws_note", "ws_entry_note", "ws_entry_link",
]

ALLOWED_PLACEHOLDERS = {
    "ws_price_note_rental": {"{amount}", "{kind}", "{date}"},
    "ws_snapshot": {"{d}"},
    "ws_b_purchase_cat": {"{amount}", "{kind}", "{date}"},
    "ws_b_purchase_user": {"{amount}"},
    "ws_fx_suffix": {"{rate}", "{cur}", "{fxdate}"},
    "ws_b_charges": {"{shifts}", "{hours}", "{runtime}"},
    "ws_b_kwh_charge": {"{wh}"},
    "ws_b_kwh_year": {"{charges}", "{days}", "{kwh}"},
    "ws_b_kwh_total": {"{kwh}", "{years}"},
    "ws_b_elec": {"{kwh}", "{price}", "{cur}"},
    "ws_b_service": {"{price}", "{pct}", "{years}"},
    "ws_b_battery": {"{years}", "{interval}", "{n}", "{cost}", "{cur}"},
    "ws_b_per_year": {"{total}", "{years}"},
    "ws_need": {"{items}"},
}

fails = []


def ok(cond, label, detail=""):
    if not QUIET:
        print(("ok   " if cond else "FAIL ") + label + (("  — " + detail) if detail and not cond else ""))
    if not cond:
        fails.append(label)


def close(a, b, tol=1e-6):
    if a is None or b is None:
        return a is None and b is None
    return abs(a - b) <= tol * max(1.0, abs(a), abs(b))


STUB = """
var __STORE={};
var localStorage={getItem:function(k){return Object.prototype.hasOwnProperty.call(__STORE,k)?__STORE[k]:null;},setItem:function(k,v){__STORE[k]=String(v);},removeItem:function(k){delete __STORE[k];}};
var matchMedia=function(){return {matches:false};};
var document={documentElement:{dataset:{},lang:""},addEventListener:function(){},querySelectorAll:function(){return [];},getElementById:function(){return null;},body:null,write:function(){}};
var navigator={language:"en"};
var location={href:"https://htcrefactor.github.io/robot-catalog/worksheet.html",search:"",pathname:"/robot-catalog/worksheet.html"};
var setTimeout=function(){return 0;},clearTimeout=function(){};
var history={replaceState:function(){}};
"""

JS_TEST = r"""
function __run(robots, fx, meta) {
  var out = {}, by = {};
  robots.forEach(function (r) { by[r.id] = r; });
  LANG = "en";

  var r = by["agibot-x2"];
  var st = { id: "agibot-x2", cur: "USD", years: 5, shifts: 2, hours: 8, days: 250, elec: 0.15,
    service: 8, batt_years: 3, batt_cost: 500, price: null, runtime: null, battery: null };
  var cat = wsCatalog(r, fx);
  out.catPrice = { amount: cat.price.amount, currency: cat.price.currency, date: cat.price.date,
    krw: cat.price.krw, prov: cat.price.prov, rate: cat.price.rate, kind: cat.price.kind, source: cat.price.source };
  out.catRuntime = { value: cat.runtime.value, prov: cat.runtime.prov };
  out.catBattery = { value: cat.battery.value, field: cat.battery.field, prov: cat.battery.prov };
  out.recordDate = cat.recordDate;
  out.fxDate = fx.date;
  out.fxUsd = fx.rates.USD;
  out.obs = wsPriceObs(r);
  out.fxMetaDate = meta.updated;

  // ---- full scenario (python recomputes every line)
  var calc = wsCalc(r, fx, st);
  out.lines = {};
  out.bases = {};
  calc.lines.forEach(function (L) {
    out.lines[L.key] = L.value === null ? null : L.value;
    out.bases[L.key] = L.basis;
  });
  out.lineCount = calc.lines.length;
  out.native = calc.lines[0].native;

  // ---- blank assumptions: only a published dated price can be filled
  var blank = wsState("?id=agibot-x2");
  out.blankState = blank;
  var cblank = wsCalc(r, fx, blank);
  out.blankLines = {};
  out.blankBases = {};
  cblank.lines.forEach(function (L) {
    out.blankLines[L.key] = L.value === null ? null : L.value;
    out.blankBases[L.key] = L.basis;
  });

  // ---- partial assumptions: years + service only
  var cp = wsCalc(r, fx, wsState("?id=agibot-x2&years=4&service=10"));
  out.partLines = {};
  cp.lines.forEach(function (L) { out.partLines[L.key] = L.value === null ? null : L.value; });

  // ---- URL state
  out.query = wsQuery(st);
  out.round = wsState(out.query);
  out.stateEmpty = wsState("");
  var bad = wsState("?years=-3&shifts=abc&cur=EUR&batt_years=-1&days=1e3&elec=");
  out.stateBad = bad;
  out.queryMin = wsQuery({ id: "x y", cur: "USD", years: 2 });
  out.queryKrw = wsQuery({ id: "x", cur: "KRW", years: 1 });
  out.queryFallback = wsQuery({ id: "x", cur: "USD", years: 1, price: 500, runtime: 3, battery: 600 });

  // ---- KRW amounts (rate 1) and service 0
  var ck = wsCalc(r, fx, { id: "agibot-x2", cur: "KRW", years: 2, shifts: 1, hours: 2, days: 10,
    elec: 100, service: 0, batt_years: 1, batt_cost: 1000 });
  out.krwLines = {};
  ck.lines.forEach(function (L) { out.krwLines[L.key] = L.value === null ? null : L.value; });

  // ---- missing FX table: quantities still computed, KRW amounts blank with a clear reason
  var cnf = wsCalc(r, null, st);
  out.noFxLines = {};
  cnf.lines.forEach(function (L) { out.noFxLines[L.key] = L.value === null ? null : L.value; });
  out.noFxPurchaseBasis = cnf.lines[0].basis;
  out.noFxCatalog = wsCatalogHTML(r, null, st);

  // ---- synthetic record: unconfirmed, no runtime/battery, warranty text, odd punctuation in note
  var syn = { id: "syn-1", name: "Synth One", manufacturer: "Synth Co", category: "AMR",
    verification: "unconfirmed", price_usd: null, price_note: null,
    price_observations: [{ date: "2026-11-20", amount: 10000, currency: "USD", kind: "list",
      source: "https://example.com/p", note: 'He said "hi", ok\nnext line' }],
    runtime_h: null, battery_wh: null, battery_capacity_wh: null, charge_time_full_min: null,
    battery_swappable: false, warranty_period: "24 months (parts 6 months)",
    official_url: "https://example.com/syn", last_verified: "2026-12-01" };
  var csyn = wsCatalog(syn, fx);
  out.synRuntime = csyn.runtime;
  out.synBattery = csyn.battery;
  out.synWarrantyProv = csyn.warranty ? csyn.warranty.prov : null;
  out.synSwappable = csyn.swappable ? csyn.swappable.value : null;
  out.synPriceProv = csyn.price ? csyn.price.prov : null;
  out.synRecordDate = csyn.recordDate;
  var synHtml = wsCatalogHTML(syn, fx, {});
  out.synHtml = synHtml;
  out.synHasRuntimeInput = synHtml.indexOf('id="wsRuntime"') >= 0;
  out.synHasBatteryInput = synHtml.indexOf('id="wsBattery"') >= 0;
  out.synHasWarranty = synHtml.indexOf("24 months (parts 6 months)") >= 0;

  var synSt = { id: "syn-1", cur: "USD", years: 2, shifts: 1, hours: 4, days: 200, elec: 0.1,
    service: 5, batt_years: 2, batt_cost: 200, price: null, runtime: 3, battery: 600 };
  var cs2 = wsCalc(syn, fx, synSt);
  out.syn2Lines = {};
  out.syn2Bases = {};
  cs2.lines.forEach(function (L) {
    out.syn2Lines[L.key] = L.value === null ? null : L.value;
    out.syn2Bases[L.key] = L.basis;
  });

  // ---- battery: battery_wh preferred, battery_capacity_wh used when battery_wh is empty
  out.h2batt = wsCatalog(by["unitree-h2"], fx).battery;
  out.masterbatt = wsCatalog(by["faraday-future-ff-master"], fx).battery;
  out.h2xLastVerified = by["unitree-h2-x"].last_verified;
  out.h2xRuntime = wsCatalog(by["unitree-h2-x"], fx).runtime;

  // ---- no dated price: exact phrase, blank field, user-quoted price
  var rn = by["geekplus-p800r"];
  out.noneCat = wsCatalog(rn, fx).price;
  var cnHtml = wsCatalogHTML(rn, fx, {});
  out.noneHtmlHasPhrase = cnHtml.indexOf("price not published") >= 0;
  out.noneHtmlHasInput = cnHtml.indexOf('id="wsPrice"') >= 0;
  var cn = wsCalc(rn, fx, { id: rn.id, cur: "USD", years: 1, service: 0, batt_years: 1, batt_cost: 0, price: 40000 });
  out.userPrice = cn.lines[0].value;
  out.userPriceNative = cn.lines[0].native;
  var cnNo = wsCalc(rn, fx, { id: rn.id, cur: "USD", years: 1 });
  out.noPriceNoUser = cnNo.lines[0].value;

  // ---- rental-only record: reported, never used as a purchase price
  var rr = by["brightpick-autopicker"];
  out.rentalCat = wsCatalog(rr, fx).price;
  out.rentalHtml = wsCatalogHTML(rr, fx, {});
  var cr = wsCalc(rr, fx, { id: rr.id, cur: "USD", years: 1 });
  out.rentalPurchase = cr.lines[0].value;
  out.rentalPurchaseBasis = cr.lines[0].basis;
  var crp = wsCalc(rr, fx, { id: rr.id, cur: "USD", years: 1, price: 5000, service: 0 });
  out.rentalUserPrice = crp.lines[0].value;

  // ---- rendered HTML
  out.linesHtml = wsLinesHTML(calc);
  out.linesHtmlBlank = wsLinesHTML(cblank);
  out.catHtml = wsCatalogHTML(r, fx, st);
  out.catHtmlNoDate = wsCatalogHTML(by["unitree-h2-x"], fx, st);

  // ---- CSV
  out.csv = wsCSV(r, fx, st);
  out.csvSyn = wsCSV(syn, fx, synSt);
  out.csvBlank = wsCSV(r, fx, blank);
  out.csvNone = wsCSV(rn, fx, {});
  out.csvNoFx = wsCSV(r, null, st);

  // ---- robot picker
  var p1 = wsPickRobot("agibot-x2", robots), p3 = wsPickRobot("AgiBot X2 Neo", robots);
  out.pickId = p1 ? p1.id : null;
  out.pickName = p3 ? p3.id : null;
  out.pickCase = wsPickRobot("AGIBOT-X2", robots) ? wsPickRobot("AGIBOT-X2", robots).id : null;
  out.pickNone = wsPickRobot("no such robot at all", robots);

  // ---- entry panel and KO
  LANG = "en"; out.entryEn = worksheetEntryHTML(r);
  LANG = "ko"; out.entryKo = worksheetEntryHTML(r);
  out.koLines = wsLinesHTML(wsCalc(r, fx, st));
  out.koCatNone = wsCatalogHTML(rn, fx, {});
  out.koCat = wsCatalogHTML(r, fx, st);
  LANG = "en";

  // ---- i18n tables from the engine
  out.keys = { en: Object.keys(I18N.en), ko: Object.keys(I18N.ko) };
  out.wsEn = {}; out.wsKo = {};
  Object.keys(I18N.en).forEach(function (k) {
    if (k.indexOf("ws_") === 0 || k === "nav_worksheet") out.wsEn[k] = I18N.en[k];
  });
  Object.keys(I18N.ko).forEach(function (k) {
    if (k.indexOf("ws_") === 0 || k === "nav_worksheet") out.wsKo[k] = I18N.ko[k];
  });

  // ---- sweep over every real record
  out.datedMissing = []; out.undatedMissing = [];
  out.dated = 0; out.undated = 0;
  for (var i = 0; i < robots.length; i++) {
    var x = robots[i], o = wsPriceObs(x);
    var h = wsCatalogHTML(x, fx, { cur: "USD" });
    if (o) {
      out.dated++;
      if (h.indexOf("price not published") >= 0 || h.indexOf(o.date) < 0 || h.indexOf('class="pv ') < 0) out.datedMissing.push(x.id);
    } else {
      out.undated++;
      if (h.indexOf("price not published") < 0) out.undatedMissing.push(x.id);
    }
  }
  return out;
}
"""


def run_js(root, robots, fx, meta):
    files = ["assets/i18n.js", "assets/specs-i18n.js", "assets/app.js", "assets/price.js", "assets/worksheet.js"]
    src = STUB + "\n".join(open(os.path.join(root, f), encoding="utf-8").read() for f in files)
    body = (src + "\nvar __R=" + json.dumps(robots, ensure_ascii=False)
            + ";\nvar __FX=" + json.dumps(fx, ensure_ascii=False)
            + ";\nvar __META=" + json.dumps(meta, ensure_ascii=False) + ";\n" + JS_TEST + "\n")
    try:
        import quickjs  # type: ignore
    except ImportError:
        quickjs = None
    if quickjs is not None:
        try:
            return json.loads(quickjs.Context().eval(body + "JSON.stringify(__run(__R,__FX,__META));")), "quickjs"
        except Exception as e:  # noqa: BLE001
            return None, "quickjs failed: %s" % e
    node = shutil.which("node")
    if not node:
        return None, "no JS engine (quickjs not installed, node not found)"
    fd, path = tempfile.mkstemp(suffix=".js", prefix="worksheet_")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(body + "console.log(JSON.stringify(__run(__R,__FX,__META)));\n")
        p = subprocess.run([node, path], capture_output=True, text=True, timeout=120)
        if p.returncode != 0:
            return None, "node failed: %s" % p.stderr.strip()[:300]
        return json.loads(p.stdout.strip().splitlines()[-1]), "node"
    except Exception as e:  # noqa: BLE001
        return None, "node failed: %s" % e
    finally:
        try:
            os.unlink(path)
        except OSError:
            pass


def _brace_block(src, start):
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
        fd, tmp = tempfile.mkstemp(suffix=".js", prefix="worksheet_i18n_")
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


def parse_csv(text):
    return list(csv.reader(io.StringIO(text.lstrip("\ufeff"))))


def check(root):
    """Return (errors, info). Used by scripts/validate.py (CI) and main()."""
    errors, info = [], {}
    del fails[:]
    robots_doc = json.load(open(os.path.join(root, "data", "robots.json"), encoding="utf-8"))
    robots = robots_doc["robots"]
    meta = robots_doc["meta"]
    fx = json.load(open(os.path.join(root, "data", "fx.json"), encoding="utf-8"))
    by_id = {r["id"]: r for r in robots}
    info["robots"] = len(robots)

    # ---- 1. files, wiring and the house head
    for name in ("assets/worksheet.js", "worksheet.html", "worksheet.ko.html"):
        ok(os.path.exists(os.path.join(root, name)), "%s exists" % name)
    ws_js = open(os.path.join(root, "assets", "worksheet.js"), encoding="utf-8").read() \
        if os.path.exists(os.path.join(root, "assets", "worksheet.js")) else ""
    ws_en = open(os.path.join(root, "worksheet.html"), encoding="utf-8").read() \
        if os.path.exists(os.path.join(root, "worksheet.html")) else ""
    ws_ko = open(os.path.join(root, "worksheet.ko.html"), encoding="utf-8").read() \
        if os.path.exists(os.path.join(root, "worksheet.ko.html")) else ""

    for fn in ("wsNum", "wsPriceObs", "wsCatalog", "wsState", "wsQuery", "wsCalc", "wsCatalogHTML",
               "wsLinesHTML", "wsCSV", "wsPickRobot", "worksheetEntryHTML", "wsInit"):
        ok(fn in ws_js, "assets/worksheet.js: has %s" % fn)
    for banned, why in (("fetch(", "no direct network request (loadData/loadFx live in app.js/price.js)"),
                        ("XMLHttpRequest", "no network request"), ("document.cookie", "no cookies"),
                        ("sessionStorage", "no browser storage"), ("localStorage", "no browser storage"),
                        ("indexedDB", "no IndexedDB")):
        ok(banned not in ws_js, "assets/worksheet.js: " + why)
    # no site estimates / scoring language in code identifiers or output strings
    ok("best value" not in ws_js.lower(), "assets/worksheet.js: no 'best value' label")

    app_js = open(os.path.join(root, "assets", "app.js"), encoding="utf-8").read()
    ok('["worksheet.html","nav_worksheet"]' in app_js, "assets/app.js: the nav links worksheet.html with nav_worksheet")

    rob = open(os.path.join(root, "robot.html"), encoding="utf-8").read()
    for needle, why in (("assets/worksheet.js", "loads assets/worksheet.js"),
                        ("worksheetEntryHTML(r)", "renders the worksheet entry for this robot"),
                        ("GTM-N5QZLXVX", "keeps the GTM snippet"),
                        ('<meta name="description"', "keeps the meta description")):
        ok(needle in rob, "robot.html: " + why)
    ok("assets/price.js" in rob and rob.index("assets/price.js") < rob.index("assets/worksheet.js"),
       "robot.html: worksheet.js loads after price.js (money/FX helpers)")

    for name, txt, lang in (("worksheet.html", ws_en, "en"), ("worksheet.ko.html", ws_ko, "ko")):
        ok(txt.startswith('<!doctype html><html lang="%s">' % lang), "%s: declares <html lang=\"%s\">" % (name, lang))
        for needle, why in (("GTM-N5QZLXVX", "keeps the GTM-N5QZLXVX snippet"),
                            ('<meta name="description"', "has a meta description"),
                            ('<link rel="canonical" href="https://htcrefactor.github.io/robot-catalog/%s">' % name, "has its canonical link"),
                            ('<link rel="alternate" hreflang="en" href="https://htcrefactor.github.io/robot-catalog/worksheet.html">', "links the EN alternate"),
                            ('<link rel="alternate" hreflang="ko" href="https://htcrefactor.github.io/robot-catalog/worksheet.ko.html">', "links the KO alternate"),
                            ('<link rel="alternate" hreflang="x-default" href="https://htcrefactor.github.io/robot-catalog/worksheet.html">', "links the x-default alternate"),
                            ('<script src="assets/i18n.js"></script>', "loads assets/i18n.js"),
                            ('<script src="assets/app.js"></script>', "loads assets/app.js"),
                            ('<script src="assets/price.js"></script>', "loads assets/price.js (the existing FX helpers)"),
                            ('<script src="assets/worksheet.js"></script>', "loads assets/worksheet.js"),
                            ('nav("worksheet.html")', "uses the shared nav"),
                            ("wsInit();", "starts the worksheet"),
                            ('id="wsRobot"', "has the robot picker"),
                            ('id="wsCatalog"', "has the catalog-values table"),
                            ('id="wsLines"', "has the arithmetic table"),
                            ('id="wsCopy"', "has Copy link"),
                            ('id="wsExport"', "has Export CSV"),
                            ("data-lt=\"worksheet_export\"", "tags Export CSV with data-lt"),
                            ('data-i18n-ph="ws_robot_ph"', "names the robot box from the string table")):
            ok(needle in txt, "%s: %s" % (name, why))
        for iid in ("wsYears", "wsShifts", "wsHours", "wsDays", "wsElec", "wsService", "wsBattYears", "wsBattCost"):
            ok(('id="%s"' % iid) in txt, "%s: has the %s box" % (name, iid))
        # no site defaults: every assumption box ships empty
        for iid in ("wsYears", "wsShifts", "wsHours", "wsDays", "wsElec", "wsService", "wsBattYears", "wsBattCost"):
            m = re.search(r'<input[^>]*id="%s"[^>]*>' % iid, txt)
            ok(bool(m) and 'value="' not in m.group(0), "%s: %s ships blank (no site default)" % (name, iid))
        ok('<select id="wsCur"' in txt and '<option value="USD">' in txt and '<option value="KRW">' in txt,
           "%s: offers USD and KRW for the user's amounts" % name)
        ok("<img" not in txt, "%s: no images" % name)

    sm = open(os.path.join(root, "sitemap.xml"), encoding="utf-8").read()
    ok("https://htcrefactor.github.io/robot-catalog/worksheet.html<" in sm, "sitemap.xml lists worksheet.html (run scripts/build_sitemap.py)")
    ok("https://htcrefactor.github.io/robot-catalog/worksheet.ko.html<" in sm, "sitemap.xml lists worksheet.ko.html (run scripts/build_sitemap.py)")
    llms = open(os.path.join(root, "llms.txt"), encoding="utf-8").read()
    ok("https://htcrefactor.github.io/robot-catalog/worksheet.html" in llms, "llms.txt lists worksheet.html (run scripts/build_llms.py)")

    # ---- 2. i18n parity and keys
    en_i18n, ko_i18n = i18n_table(root)
    en, ko = set(en_i18n), set(ko_i18n)
    ok(bool(en) and bool(ko), "assets/i18n.js: EN and KO tables could be read", "%d / %d" % (len(en), len(ko)))
    ok(en == ko, "assets/i18n.js: EN and KO carry the same keys (100% parity)",
       "extra EN %s / extra KO %s" % (sorted(en - ko)[:5], sorted(ko - en)[:5]))
    info["i18n_keys"] = len(en)
    for k in REQUIRED_KEYS:
        ok(k in en and k in ko, "assets/i18n.js: %s in EN and KO" % k)
    used = set(re.findall(r't\("((?:ws_|nav_worksheet)[A-Za-z0-9_]*)"', ws_js)) \
        | set(re.findall(r't\("((?:ws_|nav_worksheet)[A-Za-z0-9_]*)"', ws_en + ws_ko)) \
        | set(re.findall(r'data-i18n(?:-aria|-ph)?="((?:ws_|nav_worksheet)[A-Za-z0-9_]*)"', ws_en + ws_ko))
    miss = sorted(k for k in used if k not in en or k not in ko)
    ok(not miss, "i18n: every ws_* / nav_worksheet key the script or pages use exists in EN and KO", ", ".join(miss))
    for lang_i, tbl_i in (("EN", en_i18n), ("KO", ko_i18n)):
        for k in sorted(REQUIRED_KEYS):
            ok(bool(tbl_i.get(k, "").strip()), "assets/i18n.js %s: %s is not empty" % (lang_i, k))
        for k, v in tbl_i.items():
            if not (k.startswith("ws_") or k == "nav_worksheet"):
                continue
            ph = set(re.findall(r"\{[a-z]+\}", v))
            ok(ph <= ALLOWED_PLACEHOLDERS.get(k, set()),
               "assets/i18n.js %s: %s carries only its own placeholders" % (lang_i, k), v)
        sub, note = tbl_i.get("ws_sub", ""), tbl_i.get("ws_note", "")
        if lang_i == "EN":
            ok("no scoring" in sub.lower() or "nothing is scored" in sub.lower(), "assets/i18n.js EN: ws_sub says nothing is scored")
            ok("no scoring" in note.lower() and "no ranking" in note.lower(), "assets/i18n.js EN: ws_note says no scoring or ranking")
            ok("never" in sub.lower() and ("estimated" in sub.lower() or "filled in" in sub.lower()),
               "assets/i18n.js EN: ws_sub says missing values are never estimated or filled in")
            ok(tbl_i.get("ws_price_none") == "price not published", "assets/i18n.js EN: ws_price_none is exactly 'price not published'")
        else:
            ok("점수" in sub and "순위" in sub, "assets/i18n.js KO: ws_sub says nothing is scored or ranked")
            ok("점수" in note and "순위" in note, "assets/i18n.js KO: ws_note says no scoring or ranking")
            ok("추정" in sub, "assets/i18n.js KO: ws_sub says values are never estimated")
            ok("가격 미공개" in tbl_i.get("ws_price_none", ""), "assets/i18n.js KO: ws_price_none translates 'price not published'")

    # ---- 3. shipped JS through quickjs / node
    out, engine = run_js(root, robots, fx, meta)
    info["engine"] = engine
    if out is None:
        errors.append("scripts/test_worksheet.py: JS checks could not run (%s)" % engine)
        ok(False, "assets/worksheet.js runs in the JS engine", engine)
    else:
        ok(True, "assets/worksheet.js runs in the JS engine (%s)" % engine)
        usd = fx["rates"]["USD"]
        fx_date = fx["date"]
        r = by_id["agibot-x2"]

        # catalog values, provenance and date
        ok(close(out["catPrice"]["amount"], 25600) and out["catPrice"]["currency"] == "USD"
           and out["catPrice"]["date"] == "2026-11-17" and out["catPrice"]["kind"] == "list",
           "catalog: the dated price observation is used (amount, currency, date, kind)", str(out["catPrice"]))
        ok(close(out["catPrice"]["krw"], 25600 * usd) and close(out["catPrice"]["rate"], usd),
           "catalog: the USD price is converted with the existing FX table")
        ok(out["catPrice"]["prov"] == "official", "catalog: the price carries the shared provenance (official)")
        ok(out["catRuntime"]["value"] == 2 and out["catBattery"]["value"] == 500 and out["catBattery"]["field"] == "battery_wh",
           "catalog: runtime and battery capacity come from the record")
        ok(out["catRuntime"]["prov"] == "official" and out["catBattery"]["prov"] == "official",
           "catalog: each used value has its provenance label")
        ok(out["recordDate"] is None, "catalog: a record with no last_verified carries no invented date")
        ok(out["fxDate"] == fx_date, "FX: the rate date is the FX table's own date")

        # arithmetic (python recomputes)
        purchase = 25600 * usd
        charges_day = 2 * 8 / 2.0
        kwh_charge = 500 / 1000.0
        kwh_year = charges_day * 250 * kwh_charge
        kwh_total = kwh_year * 5
        elec = kwh_total * 0.15 * usd
        service = purchase * 0.08 * 5
        batt = 1 * 500 * usd
        total = purchase + elec + service + batt
        per_year = total / 5.0
        L = out["lines"]
        ok(out["lineCount"] == 10, "calc: ten plain lines (purchase .. average per year)", str(out["lineCount"]))
        ok(close(L["purchase"], purchase), "calc: purchase price = dated price × FX", str(L["purchase"]))
        ok(close(L["charges_day"], charges_day), "calc: charges per day = shifts × hours ÷ runtime", str(L["charges_day"]))
        ok(close(L["kwh_charge"], kwh_charge), "calc: energy per charge = battery Wh ÷ 1000", str(L["kwh_charge"]))
        ok(close(L["kwh_year"], kwh_year), "calc: energy per year = charges/day × days × energy/charge", str(L["kwh_year"]))
        ok(close(L["kwh_total"], kwh_total), "calc: energy over ownership = energy/year × years", str(L["kwh_total"]))
        ok(close(L["elec"], elec), "calc: electricity cost = energy over ownership × price per kWh × FX", str(L["elec"]))
        ok(close(L["service"], service), "calc: service contract = purchase × % × years", str(L["service"]))
        ok(close(L["battery"], batt), "calc: battery replacement = floor(years ÷ interval) × cost × FX", str(L["battery"]))
        ok(close(L["total"], total), "calc: total = the four cost lines", str(L["total"]))
        ok(close(L["per_year"], per_year), "calc: average per year = total ÷ years", str(L["per_year"]))
        ok(out["native"] and out["native"]["amount"] == 25600 and out["native"]["currency"] == "USD",
           "calc: the purchase line keeps the published native amount")
        ok("2026-11-17" in out["bases"]["purchase"] and "1,328.35" in out["bases"]["purchase"]
           and fx_date in out["bases"]["purchase"], "basis: purchase shows observation date, FX rate and rate date", out["bases"]["purchase"])
        ok("2 shifts/day" in out["bases"]["charges_day"] and "2 h per charge" in out["bases"]["charges_day"],
           "basis: charges per day shows the numbers used", out["bases"]["charges_day"])
        ok("500 Wh ÷ 1000" in out["bases"]["kwh_charge"], "basis: energy per charge shows the battery Wh used")

        # blank assumptions stay blank
        BL = out["blankLines"]
        ok(close(BL["purchase"], purchase), "blank: the published dated price is still shown")
        ok(close(BL["kwh_charge"], kwh_charge), "blank: energy per charge needs only the published battery value")
        for k in ("charges_day", "kwh_year", "kwh_total", "elec", "service", "battery", "total", "per_year"):
            ok(BL[k] is None, "blank: line %s stays blank (no site default, no imputation)" % k, str(BL[k]))
        ok(out["blankBases"]["charges_day"].startswith("Enter:"), "blank: a blank line says what to enter", out["blankBases"]["charges_day"])
        ok("Years of ownership" in out["blankBases"]["total"], "blank: the total lists the missing assumptions", out["blankBases"]["total"])
        ok(all(out["blankState"].get(k) is None for k in
               ("years", "shifts", "hours", "days", "elec", "service", "batt_years", "batt_cost", "price", "runtime", "battery")),
           "blank: an empty URL state carries no defaults")
        # partial assumptions
        PL = out["partLines"]
        ok(close(PL["service"], purchase * 0.10 * 4), "partial: service computes from the entered years and %")
        ok(PL["elec"] is None and PL["battery"] is None and PL["total"] is None,
           "partial: lines whose inputs are blank stay blank and the total does not show")

        # URL state
        ok(out["query"].startswith("?id=agibot-x2&") and "years=5" in out["query"] and "service=8" in out["query"]
           and "batt_years=3" in out["query"] and "batt_cost=500" in out["query"] and "elec=0.15" in out["query"],
           "URL: state is written as ?id=&years=&shifts=&hours=&days=&elec=&service=&batt_years=&batt_cost=", out["query"])
        rt = out["round"]
        ok(rt["id"] == "agibot-x2" and rt["cur"] == "USD" and close(rt["years"], 5) and close(rt["shifts"], 2)
           and close(rt["hours"], 8) and close(rt["days"], 250) and close(rt["elec"], 0.15)
           and close(rt["service"], 8) and close(rt["batt_years"], 3) and close(rt["batt_cost"], 500),
           "URL: query → state round-trips", str(rt))
        ok(out["stateEmpty"]["id"] is None and out["stateEmpty"]["cur"] == "USD",
           "URL: an empty address is a blank worksheet in USD")
        bad = out["stateBad"]
        ok(bad["years"] is None and bad["shifts"] is None and bad["batt_years"] is None and bad["elec"] is None
           and close(bad["days"], 1000) and bad["cur"] == "USD",
           "URL: invalid values read as blank and a bad currency falls back to USD", str(bad))
        ok(out["queryMin"] == "?id=x%20y&years=2", "URL: wsQuery encodes the id and omits blank values", out["queryMin"])
        ok("cur=KRW" in out["queryKrw"] and "cur=" not in out["queryMin"],
           "URL: a non-default currency is carried, USD is the default")
        ok("price=500" in out["queryFallback"] and "runtime=3" in out["queryFallback"] and "battery=600" in out["queryFallback"],
           "URL: user-filled fallback values are part of the shared link", out["queryFallback"])

        # KRW amounts, service 0, replacements floor
        K = out["krwLines"]
        kp = 25600 * usd
        ok(close(K["purchase"], kp), "KRW: the dated USD price converts to KRW")
        ok(close(K["charges_day"], 1) and close(K["kwh_charge"], 0.5) and close(K["kwh_year"], 5)
           and close(K["kwh_total"], 10), "KRW: quantity lines follow the entered KRW scenario", str(K))
        ok(close(K["elec"], 10 * 100), "KRW: an electricity price in KRW is used as entered (rate 1)")
        ok(close(K["service"], 0), "calc: a 0 %% service contract computes as 0")
        ok(close(K["battery"], 2 * 1000), "calc: 2 years ÷ 1-year interval = 2 replacements, cost in KRW")
        ok(close(K["total"], kp + 1000 + 0 + 2000) and close(K["per_year"], (kp + 3000) / 2.0),
           "KRW: total and average per year", str(K))

        # missing FX
        N = out["noFxLines"]
        ok(N["purchase"] is None and N["elec"] is None and N["service"] is None and N["battery"] is None and N["total"] is None,
           "no FX: KRW amounts stay blank (no invented rate)", str(N))
        ok(close(N["charges_day"], 8) and close(N["kwh_total"], 5000),
           "no FX: quantity lines that need no currency conversion are still computed")
        ok("FX rate unavailable" in out["noFxPurchaseBasis"], "no FX: the line says the FX rate is unavailable", out["noFxPurchaseBasis"])
        ok("FX table not loaded" in out["noFxCatalog"] or "KRW conversion unavailable" in out["noFxCatalog"],
           "no FX: the catalog table says the KRW conversion is unavailable")

        # synthetic record: unconfirmed badge, warranty text, user-filled runtime/battery
        ok(out["synPriceProv"] == "unconfirmed", "synthetic: an unconfirmed record keeps the unconfirmed provenance")
        ok(out["synRecordDate"] == "2026-12-01", "synthetic: the record's last_verified date is shown")
        ok(out["synRuntime"] is None and out["synBattery"] is None, "synthetic: missing runtime/battery read as blank (no guess)")
        ok(out["synHasRuntimeInput"] and out["synHasBatteryInput"],
           "synthetic: a missing runtime/battery is left as a blank input for the user")
        ok(out["synHasWarranty"] and out["synWarrantyProv"] == "unconfirmed",
           "synthetic: a published warranty period is shown with its provenance badge")
        ok(out["synSwappable"] is False, "synthetic: a stated false value is kept as false")
        ok("24 months (parts 6 months)" in out["synHtml"] and "2026-12-01" in out["synHtml"],
           "synthetic: the catalog table shows the warranty text and the record date")
        ok("Unconfirmed" in out["synHtml"], "synthetic: the shared provenance badge text is rendered")
        ok('not published — enter your own' in out["synHtml"], "synthetic: an unpublished field says it is not published")

        S = out["syn2Lines"]
        sp = 10000 * usd
        scd = 1 * 4 / 3.0
        skc = 600 / 1000.0
        sky = scd * 200 * skc
        skt = sky * 2
        sel = skt * 0.1 * usd
        sse = sp * 0.05 * 2
        sba = 1 * 200 * usd
        sto = sp + sel + sse + sba
        ok(close(S["purchase"], sp) and close(S["charges_day"], scd) and close(S["kwh_charge"], skc)
           and close(S["kwh_year"], sky) and close(S["kwh_total"], skt) and close(S["elec"], sel)
           and close(S["service"], sse) and close(S["battery"], sba) and close(S["total"], sto)
           and close(S["per_year"], sto / 2.0),
           "synthetic: the user-filled runtime and battery drive the arithmetic", str(S))
        ok("3 h per charge" in out["syn2Bases"]["charges_day"] and "600 Wh ÷ 1000" in out["syn2Bases"]["kwh_charge"],
           "synthetic: the basis names the user-filled values", out["syn2Bases"]["charges_day"])
        ok(out["syn2Bases"]["battery"].startswith("floor(2 years ÷ 2 years) = 1"),
           "synthetic: the battery line states the floor division", out["syn2Bases"]["battery"])

        # battery field choice
        ok(out["h2batt"]["value"] == 972 and out["h2batt"]["field"] == "battery_capacity_wh",
           "battery: battery_capacity_wh is used when battery_wh is empty", str(out["h2batt"]))
        ok(out["masterbatt"]["value"] == 500 and out["masterbatt"]["field"] == "battery_wh",
           "battery: battery_wh is preferred when the record carries it", str(out["masterbatt"]))
        ok(out["h2xLastVerified"] == "2026-12-16" and out["recordDate"] is None,
           "dates: the record's last_verified date is used where the record has one")

        # no dated price
        ok(out["noneCat"] is None, "no dated price: wsCatalog has no price value")
        ok(out["noneHtmlHasPhrase"], "no dated price: the catalog table says 'price not published'")
        ok(out["noneHtmlHasInput"], "no dated price: a blank field is offered for the user's own quoted price")
        ok(close(out["userPrice"], 40000 * usd) and out["userPriceNative"] == {"amount": 40000, "currency": "USD"},
           "no dated price: a quoted price the user types is used", str(out["userPrice"]))
        ok(out["noPriceNoUser"] is None, "no dated price: with no quoted price the purchase line stays blank")
        # rental-only record
        ok(out["rentalCat"] is None, "rental-only: the rental rate is not used as a purchase price")
        ok("price not published" in out["rentalHtml"] and "rental rate" in out["rentalHtml"],
           "rental-only: the page says price not published and names the rental observation")
        ok(out["rentalPurchase"] is None, "rental-only: purchase stays blank with no quoted price")
        ok(close(out["rentalUserPrice"], 5000 * usd), "rental-only: the user's quoted price is used when entered")

        # rendered tables
        lh = out["linesHtml"]
        ok(lh.count("<tr") == 11, "table: a header row and ten line rows", str(lh.count("<tr")))
        ok("Total over ownership" in lh and "Average per year" in lh, "table: total and per-year rows are labelled")
        ok('data-line="total"' in lh and "₩" in lh, "table: lines carry data-line keys and KRW amounts")
        ok(out["linesHtmlBlank"].count("<tr") == 11 and out["linesHtmlBlank"].count("—") >= 8,
           "table: a blank line shows an em dash")
        ch = out["catHtml"]
        ok('class="pv official"' in ch, "table: catalog values carry the shared provenance badge")
        ok("2026-11-17" in ch and "not dated in the record" in ch, "table: the price shows its date; a field with no date says so")
        ok("2026-12-31" in ch and "US$1 = " in ch or ("2026-12-31" in ch and "ECB reference rate" in ch),
           "table: the FX row shows the rate and its date")
        ok("2026-12-16" in out["catHtmlNoDate"], "table: a record with last_verified shows that date on its values")
        for label, html in (("catalog", ch), ("lines", lh), ("blank lines", out["linesHtmlBlank"])):
            low = html.lower()
            ok("rank" not in low and "score" not in low and "best" not in low,
               "render: %s table carries no score, rank or best wording" % label)
            ok("{" not in html, "render: %s table has no unresolved placeholder" % label)
        ok("{" not in out["synHtml"], "render: synthetic catalog table has no unresolved placeholder")

        # CSV
        c = out["csv"]
        ok(c.startswith("\ufeff"), "CSV: starts with a UTF-8 BOM")
        ok(c.endswith("\n"), "CSV: ends with a newline")
        parsed = parse_csv(c)
        head = ["section", "item", "value", "unit", "basis", "field", "provenance", "date", "source"]
        ok(parsed[0] == head, "CSV: header names the exported columns", str(parsed[0]))
        ok(all(len(row) == len(head) for row in parsed), "CSV: every row has one cell per column")
        rows = parsed[1:]
        secs = [row[0] for row in rows]
        ok(secs.count("catalog") == 6 and secs.count("input") == 8 and secs.count("line") == 10,
           "CSV: catalog values, the 8 entered assumptions and the 10 lines", str(secs))
        prow = [row for row in rows if row[0] == "catalog" and row[1] == "Purchase price (dated)"][0]
        ok(close(float(prow[2]), 25600) and prow[3] == "USD" and prow[7] == "2026-11-17"
           and prow[6] == "Official" and prow[8] == "https://store.agibot.com/products/x2" and "25600" not in prow[4],
           "CSV: the dated price row carries amount, currency, provenance, date and source", str(prow))
        frow = [row for row in rows if row[0] == "catalog" and row[1] == "FX rate USD"][0]
        ok(close(float(frow[2]), usd, 1e-4) and frow[7] == fx_date and "KRW per USD" in frow[3],
           "CSV: the FX row carries the rate, its unit and the rate date", str(frow))
        input_vals = {row[5]: row[2] for row in rows if row[0] == "input"}
        ok(input_vals.get("years") == "5" and input_vals.get("elec") == "0.15" and input_vals.get("batt_cost") == "500"
           and len(input_vals) == 8, "CSV: the entered assumptions are exported with their URL parameter names", str(input_vals))
        lines_csv = {row[1]: row for row in rows if row[0] == "line"}
        ok(close(float(lines_csv["Total over ownership"][2]), round(total), 1e-6)
           and lines_csv["Total over ownership"][3] == "KRW", "CSV: total line is the KRW amount", str(lines_csv.get("Total over ownership")))
        ok(close(float(lines_csv["Energy per year"][2]), kwh_year) and lines_csv["Energy per year"][3] == "kWh",
           "CSV: quantity lines carry their unit")
        ok("—" not in c and "null" not in c and "undefined" not in c, "CSV: no em dash, null or undefined in the file")
        ok("{" not in c, "CSV: no unresolved placeholder")

        # synthetic CSV: quoting of a note with a quote, comma and newline
        sp2 = parse_csv(out["csvSyn"])
        ok(all(len(row) == len(head) for row in sp2), "CSV: a note with quote, comma and newline stays in its cell", str(len(sp2)))
        srow = [row for row in sp2 if row[0] == "catalog" and row[1] == "Purchase price (dated)"][0]
        ok('He said "hi", ok' in srow[4] and "next line" in srow[4], "CSV: the quoted note survives the round trip", str(srow))
        ok("Unconfirmed" == srow[6], "CSV: provenance of an unconfirmed record is written out")

        # blank CSV: empty cells for blank lines
        bp = parse_csv(out["csvBlank"])
        bl = {row[1]: row for row in bp[1:] if row[0] == "line"}
        ok(bl["Total over ownership"][2] == "" and bl["Electricity cost"][2] == "",
           "CSV: a blank line is an empty cell, not 0 or a guess", str(bl.get("Total over ownership")))
        ok(bl["Electricity cost"][4].startswith("Enter:"),
           "CSV: the basis of a blank line says what to enter")

        # no-price CSV
        np_ = parse_csv(out["csvNone"])
        nrow = [row for row in np_ if row[0] == "catalog" and row[1] == "Purchase price (dated)"][0]
        ok(nrow[2] == "" and nrow[3] == "" and nrow[4] == "price not published",
           "CSV: a record with no dated price exports the price row as 'price not published'", str(nrow))
        ok(all(row[2] == "" for row in np_ if row[0] == "line" and row[1] not in ("Charges per day", "Energy per charge")),
           "CSV: lines needing blank inputs are empty cells")

        # no-FX CSV still lists quantities, blanks KRW amounts
        nf = parse_csv(out["csvNoFx"])
        nfl = {row[1]: row for row in nf[1:] if row[0] == "line"}
        ok(nfl["Purchase price (one-time)"][2] == "" and close(float(nfl["Energy over ownership"][2]), kwh_total),
           "CSV no FX: KRW lines stay empty while quantity lines are kept")

        # robot picker and entry panel
        ok(out["pickId"] == "agibot-x2" and out["pickName"] == "agibot-x2" and out["pickCase"] == "agibot-x2",
           "picker: an id (any case) or 'Maker Name' selects the robot")
        ok(out["pickNone"] is None,
           "picker: an unknown name returns no robot (nothing guessed)")
        ok('href="worksheet.html?id=agibot-x2"' in out["entryEn"] and 'data-lt="worksheet"' in out["entryEn"]
           and "worksheet.ko.html" not in out["entryEn"],
           "entry: the EN robot page links worksheet.html?id=…", out["entryEn"])
        ok('href="worksheet.ko.html?id=agibot-x2"' in out["entryKo"],
           "entry: the KO robot page links worksheet.ko.html?id=…", out["entryKo"])
        ok("{" not in out["entryEn"] and "{" not in out["entryKo"], "entry: no unresolved placeholder")

        # KO render
        kl = out["koLines"]
        ok("보유 기간 총비용" in kl and "연평균 비용" in kl and "구매 가격(일시불)" in kl,
           "KO: the line labels are Korean")
        ok("{" not in kl and "{" not in out["koCat"] and "{" not in out["koCatNone"],
           "KO: no unresolved placeholder in the Korean render")
        ok("가격 미공개" in out["koCatNone"], "KO: no dated price reads 가격 미공개")
        ok("레코드에 날짜 없음" in out["koCat"], "KO: an undated record field says 레코드에 날짜 없음")
        ok("₩" in kl, "KO: KRW amounts are shown")

        # engine i18n tables
        ok(set(out["keys"]["en"]) == set(out["keys"]["ko"]), "i18n (in JS): EN and KO key sets are equal")
        ok(len(out["wsEn"]) == len(out["wsKo"]) and len(out["wsEn"]) >= len(REQUIRED_KEYS),
           "i18n: ws_* + nav_worksheet are in both tables", "%d / %d" % (len(out["wsEn"]), len(out["wsKo"])))

        # sweep over every record: dated price rule matches python
        dated = [x for x in robots if any(o.get("date") and o.get("currency") and o.get("kind") != "rental"
                                           and isinstance(o.get("amount"), (int, float))
                                           for o in (x.get("price_observations") or []))]
        ok(out["dated"] == len(dated) and out["undated"] == len(robots) - len(dated),
           "sweep: wsPriceObs matches the dated-purchase rule for every record",
           "%d/%d vs %d/%d" % (out["dated"], out["undated"], len(dated), len(robots) - len(dated)))
        info["dated_price_records"] = len(dated)
        ok(not out["datedMissing"], "sweep: every record with a dated price renders it with date and provenance badge",
           ", ".join(out["datedMissing"][:5]))
        ok(not out["undatedMissing"], "sweep: every record without a dated price renders 'price not published'",
           ", ".join(out["undatedMissing"][:5]))

    # ---- 4. accessibility on the two new pages
    try:
        import check_a11y  # noqa: E402
        found = [f for f in check_a11y.scan(root) if f["page"] in ("worksheet.html", "worksheet.ko.html")]
        ok(not found, "check_a11y.py: no finding on worksheet.html / worksheet.ko.html",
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
