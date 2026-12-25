#!/usr/bin/env python3
"""Tests for the print-ready spec sheet (issue #240).

1. Page wiring: robot.html loads assets/print.js, carries the "Print / save as PDF" button
   (#printBtn) and the #printSheet container, reads ?print=1, calls printSheetHTML() and opens
   window.print(); the head keeps the GTM-N5QZLXVX snippet, the meta description and UTF-8, and
   no pre-rendered PDF is shipped.
2. Stylesheet: assets/style.css has the @media print and @page rules that hide the top
   navigation, buttons, the footer and the other page blocks, the ?print=1 view, a light print
   palette that clears dark mode, and a Korean-capable font fallback.
3. i18n: every print_* string exists in EN and KO and the EN/KO tables stay symmetric.
4. Helpers (the shipped assets/print.js run through quickjs over real records): empty fields are
   omitted and never printed as zero or a dash, a stored 0 prints as 0, groups follow the glossary
   order, every value carries its source domain, an unconfirmed record keeps its Unconfirmed
   mark, the sheet carries last_verified, the catalog URL and the CC BY 4.0 line, the photo is
   printed only when the record has an image_url, Korean text renders with Korean group titles,
   and no row is scored or ranked.
5. Core and spec-sheet rows with the same label and value are printed once, not twice.

Run: python3 scripts/test_print_sheet.py   (helper checks need quickjs: python3 -m pip install quickjs)
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROBOTS = os.path.join(ROOT, "data", "robots.json")
I18N_JS = os.path.join(ROOT, "assets", "i18n.js")
PRINT_JS = os.path.join(ROOT, "assets", "print.js")
STYLE_CSS = os.path.join(ROOT, "assets", "style.css")
ROBOT_HTML = os.path.join(ROOT, "robot.html")

PRINT_I18N = ["print_btn", "print_doc_label", "print_field", "print_value", "print_source",
              "print_photo_credit", "print_catalog_url", "print_last_verified",
              "print_last_verified_none", "print_spec_checked", "print_license", "print_note",
              "print_no_values"]

# Sample records the helper checks cover: a spec-sheet record, a photo record, an unconfirmed
# record with a check date, a stored zero, and a record with a Korean name.
SAMPLES = ["geekplus-p800r", "unitree-h2-x", "microrobotech-movenew-p3-air",
           "linde-i-matic-core", "omron-hd-1500", "aeirobot-aimy", "hikrobot-tp6-50sch"]

fails = []


def ok(cond, label, detail=""):
    print(("ok   " if cond else "FAIL ") + label + (("  — " + detail) if detail and not cond else ""))
    if not cond:
        fails.append(label)


STUB = """
var localStorage={getItem:()=>null,setItem:()=>{}};
var matchMedia=()=>({matches:false});
var document={documentElement:{dataset:{},lang:""},addEventListener:()=>{},querySelectorAll:()=>[]};
var navigator={language:"en"};
var location={href:"https://htcrefactor.github.io/robot-catalog/robot.html?id=x"};
"""
JS_FILES = ["assets/i18n.js", "assets/specs-i18n.js", "assets/app.js", "assets/price.js",
            "assets/safety.js", "assets/compute.js", "assets/print.js"]


def run_sheets(samples, robots, meta):
    import quickjs
    src = STUB + "\n".join(open(os.path.join(ROOT, f), encoding="utf-8").read() for f in JS_FILES)
    sps = {}
    for rid in samples:
        p = os.path.join(ROOT, "data", "specs", rid + ".json")
        sps[rid] = json.load(open(p, encoding="utf-8")) if os.path.exists(p) else None
    picked = [r for r in robots if r["id"] in samples]
    src += ("\nvar __R=%s;var __SP=%s;var __META=%s;var __BY={};"
            "__R.forEach(function(r){__BY[r.id]=r;});\n"
            "function __sheet(rid,lang){LANG=lang;var R=__BY[rid];var SP=__SP[rid]||null;"
            "var D={robots:__R,meta:__META};"
            "return {html:printSheetHTML(R,SP,D),groups:printSheetGroups(R,SP,D).map(function(g){"
            "return {group:g.group,title:g.title,rows:g.rows.map(function(x){"
            "return {label:x.label,text:x.text,source:x.source,value:x.value};})};})};}\n"
            "var __OUT={};%s\n__OUT.__keys={en:Object.keys(I18N.en),ko:Object.keys(I18N.ko)};\nJSON.stringify(__OUT);" % (
                json.dumps(picked, ensure_ascii=False),
                json.dumps(sps, ensure_ascii=False),
                json.dumps(meta, ensure_ascii=False),
                "\n".join('__OUT["%s|en"]=__sheet("%s","en");__OUT["%s|ko"]=__sheet("%s","ko");'
                          % (rid, rid, rid, rid) for rid in samples)))
    ctx = quickjs.Context()
    return json.loads(ctx.eval(src))


def main():
    robots_doc = json.load(open(ROBOTS, encoding="utf-8"))
    robots = robots_doc["robots"]
    meta = robots_doc["meta"]
    by_id = {r["id"]: r for r in robots}
    missing = [s for s in SAMPLES if s not in by_id]
    if missing:
        print("FAIL sample record(s) missing from data/robots.json: " + ", ".join(missing))
        return 1

    # 1. page wiring
    html = open(ROBOT_HTML, encoding="utf-8").read()
    for needle, why in (('assets/print.js', "loads assets/print.js"),
                        ('id="printBtn"', "has the Print / save as PDF button"),
                        ('t("print_btn")', "labels the button from the string table"),
                        ('id="printSheet"', "has the #printSheet container"),
                        ('QS.get("print")', "reads the ?print=1 switch"),
                        ('classList.add("printview")', "adds the printview class for ?print=1"),
                        ("printSheetHTML(", "builds the sheet with printSheetHTML()"),
                        ("window.print()", "opens the print dialog"),
                        ("GTM-N5QZLXVX", "keeps the GTM-N5QZLXVX snippet"),
                        ('<meta name="description"', "keeps the meta description"),
                        ('<meta charset="utf-8">', "keeps the UTF-8 charset")):
        ok(needle in html, "robot.html: " + why)
    ok('id="printBtn"' in html and re.search(r'id="printBtn"[^>]*>\$\{t\("print_btn"\)\}</button>', html) is not None,
       "robot.html: the button sits on the robot page and opens the print dialog through the sheet")

    # 2. stylesheet
    css = open(STYLE_CSS, encoding="utf-8").read()
    m = re.search(r"@media print\s*\{(.*)\}\s*$", css, re.S)
    print_block = m.group(1) if m else ""
    ok(bool(m) and "@page" in print_block, "style.css: @media print with an @page size rule", )
    ok("display:none!important" in print_block and "header.top" in print_block and "#foot" in print_block,
       "style.css: @media print hides the top navigation and the page footer/header")
    ok(re.search(r"[,{]footer[,{]", print_block) is None,
       "style.css: @media print does not hide the sheet's own <footer class=psfoot>")
    ok(".noprint" in print_block and "button" in print_block,
       "style.css: @media print hides buttons and .noprint controls")
    ok("main>*:not(#printSheet)" in print_block and ".printsheet{display:block!important}" in print_block,
       "style.css: only the print sheet is printed")
    ok("data-theme=dark" in print_block and "background:#fff!important" in print_block,
       "style.css: dark mode is cleared to a light sheet in print")
    ok("color-scheme:light!important" in print_block,
       "style.css: @media print resets color-scheme to light so the page margin prints white")
    ok("html.printview" in css and ".printsheet" in css,
       "style.css: the ?print=1 view shows the print sheet on screen")
    ok(".printsheet{display:none}" in css, "style.css: the print sheet stays hidden on screen")
    ok(all(f in css for f in ('"Noto Sans KR"', '"Apple SD Gothic Neo"', '"Malgun Gothic"')),
       "style.css: the sheet has a Korean-capable font fallback")
    ok("size:A4" in css or "size:A4 portrait" in css, "style.css: @page targets A4")

    # 3. i18n parity
    i18n = open(I18N_JS, encoding="utf-8").read()
    ko_at = i18n.find("\nko:{")
    en_text, ko_text = (i18n[:ko_at], i18n[ko_at:]) if ko_at > 0 else (i18n, "")
    miss = [k for k in PRINT_I18N
            if not re.search(r"[{,\s]%s:\"" % re.escape(k), en_text)
            or not re.search(r"[{,\s]%s:\"" % re.escape(k), ko_text)]
    ok(not miss, "i18n: every print_* string exists in EN and KO", ", ".join(miss))
    js_used = set(re.findall(r't\("([A-Za-z0-9_]+)"(?!\s*\+)', open(PRINT_JS, encoding="utf-8").read()))
    miss2 = [k for k in sorted(js_used)
             if not re.search(r"[{,\s]%s:\"" % re.escape(k), en_text)
             or not re.search(r"[{,\s]%s:\"" % re.escape(k), ko_text)]
    ok(not miss2, "i18n: every literal key assets/print.js uses exists in EN and KO", ", ".join(miss2))
    en_keys, ko_keys = set(), set()
    try:
        import quickjs  # noqa: F401
    except ImportError:
        print("skip quickjs is not installed — the EN/KO key-set check is skipped")
    else:
        keys_src = (STUB + open(os.path.join(ROOT, "assets/i18n.js"), encoding="utf-8").read() + "\n"
                    + open(os.path.join(ROOT, "assets/specs-i18n.js"), encoding="utf-8").read()
                    + "\nJSON.stringify({en:Object.keys(I18N.en),ko:Object.keys(I18N.ko)});")
        kk = json.loads(quickjs.Context().eval(keys_src))
        en_keys, ko_keys = set(kk["en"]), set(kk["ko"])
        ok(en_keys == ko_keys, "i18n: EN and KO carry the same key set",
           ", ".join(sorted(en_keys ^ ko_keys)[:10]))

    # group order matches the glossary
    pjs = open(PRINT_JS, encoding="utf-8").read()
    gm = re.search(r"const PS_GROUPS=\[([^\]]*)\]", pjs)
    ps_groups = re.findall(r'"([^"]+)"', gm.group(1)) if gm else []
    sys.path.insert(0, os.path.join(ROOT, "scripts"))
    import build_glossary
    ok(ps_groups == build_glossary.GROUPS,
       "print.js: PS_GROUPS equals scripts/build_glossary.py GROUPS (glossary order)")
    sk = json.load(open(os.path.join(ROOT, "data", "spec_keys.json"), encoding="utf-8"))
    extra = sorted({k["group"] for k in sk["keys"]} - set(ps_groups))
    ok(extra in ([], ["Other"]), "data/spec_keys.json: every spec group is a glossary group (extras: %s)" % extra)

    # 4. helpers over real records (quickjs)
    try:
        import quickjs  # noqa: F401
        out = run_sheets(SAMPLES, robots, meta)
    except ImportError:
        print("skip quickjs is not installed — python3 -m pip install quickjs")
        out = None
    if out is not None:
        def sh(rid, lang="en"):
            return out[rid + "|" + lang]

        def labels(rid, lang="en"):
            return [row["label"] for g in sh(rid, lang)["groups"] for row in g["rows"]]

        def allrows(rid, lang="en"):
            return [row for g in sh(rid, lang)["groups"] for row in g["rows"]]

        # empty fields omitted (never shown as zero or a dash)
        rows = allrows("linde-i-matic-core")
        ok([r["label"] for r in rows] == ["Payload", "Released"],
           "sheet: only the non-empty fields of linde-i-matic-core are printed (Payload, Released)",
           str([r["label"] for r in rows]))
        vals = re.findall(r'<td class="psval">(.*?)</td>', sh("linde-i-matic-core")["html"])
        ok(all("—" not in v and v.strip() for v in vals),
           "sheet: empty values never print as a dash or zero")
        ok("Weight" not in labels("linde-i-matic-core") and "Runtime" not in labels("linde-i-matic-core"),
           "sheet: an empty field (weight, runtime) is left out entirely")
        empty_rows = allrows("hikrobot-tp6-50sch")
        eh = sh("hikrobot-tp6-50sch")["html"]
        ok(not empty_rows and "No published spec value is recorded" in eh,
           "sheet: a record with no stored spec values prints no table and says so")
        ok('<td class="psval">' not in eh, "sheet: no empty or zero placeholder row is printed")
        # a stored zero stays zero
        zeros = [r for r in allrows("omron-hd-1500") if r["label"] == "Min turning radius"]
        ok(len(zeros) == 1 and zeros[0]["text"] == "0 mm",
           "sheet: the stored 0 mm turning radius prints as 0 mm", str(zeros))
        # every value carries its source domain
        u_rows = allrows("unitree-h2-x")
        ok(all(r["source"].startswith("https://") for r in u_rows),
           "sheet: every unitree-h2-x row carries a source URL")
        u_html = sh("unitree-h2-x")["html"]
        ok(">unitree.com</a>" in u_html and "https://www.unitree.com" in u_html,
           "sheet: the source domain (unitree.com) is shown as a link on rows")
        g_html = sh("geekplus-p800r")["html"]
        ok(">geekplus.com</a>" in g_html and ">geekplus.jp</a>" in g_html,
           "sheet: both domains of geekplus-p800r's rows are shown")
        # groups in glossary order and spec groups kept
        gs = [g["group"] for g in sh("unitree-h2-x")["groups"]]
        order = {g: i for i, g in enumerate(ps_groups)}
        extras = [g for g in gs if g not in order]
        ok([g for g in gs if g in order] == sorted([g for g in gs if g in order], key=lambda x: order[x]),
           "sheet: groups follow the glossary order")
        ok(all(gs.index(e) > max(gs.index(x) for x in gs if x in order) for e in extras if extras),
           "sheet: extra groups (Downloads) come after the glossary groups", str(gs))
        ok("Dimensions & Mass" in gs and "Mobility & Performance" in gs and "Power & Battery" in gs,
           "sheet: spec-sheet groups are kept as in the glossary")
        ok(all(g["group"] in ps_groups for g in sh("unitree-h2-x")["groups"] if g["group"] != "Downloads"),
           "sheet: glossary fields (lineage, core, spec) are placed in glossary groups")
        # dedupe: Weight 142 kg is printed once
        gw = [r for r in allrows("geekplus-p800r") if r["label"] == "Weight"]
        ok(len(gw) == 1 and gw[0]["text"] == "142 kg",
           "sheet: a core row and the same spec-sheet row are printed once (Weight 142 kg)", str(gw))
        # unconfirmed mark
        un = sh("microrobotech-movenew-p3-air")
        ok(by_id["microrobotech-movenew-p3-air"].get("verification") == "unconfirmed"
           and 'class="pv unconfirmed"' in un["html"] and "Unconfirmed" in un["html"],
           "sheet: an unconfirmed record keeps its Unconfirmed mark")
        ok('class="pv unconfirmed"' not in sh("linde-i-matic-core")["html"]
           and 'class="pv official"' in sh("linde-i-matic-core")["html"],
           "sheet: an official record carries the Official mark instead")
        # last_verified, catalog URL, CC licence
        ok("Last verified 2026-12-24" in un["html"],
           "sheet: last_verified date is printed for microrobotech-movenew-p3-air")
        ok("Last verified: not yet dated against a maker source" in sh("linde-i-matic-core")["html"],
           "sheet: a record with no last_verified says so (not a zero or a pasted date)")
        ok("Spec sheet checked 2026-11-04" in sh("omron-hd-1500")["html"],
           "sheet: the spec-sheet check date is printed when the record has no last_verified")
        for rid in SAMPLES:
            h = sh(rid)["html"]
            url = "https://htcrefactor.github.io/robot-catalog/robot.html?id=" + rid
            ok(url in h and "CC BY 4.0" in h and "https://creativecommons.org/licenses/by/4.0/" in h,
               "sheet: %s carries the catalog URL and the CC BY 4.0 line" % rid)
        # photo only where image_url exists, with the robot name as alt
        lh = sh("linde-i-matic-core")["html"]
        img = by_id["linde-i-matic-core"]["image_url"]
        ok(('<img src="' + img + '" alt="I-MATIC core series (incl. I-MATIC AC core)"') in lh,
           "sheet: the photo is printed with the robot name as alt text")
        ok("<img" not in u_html and "<img" not in sh("microrobotech-movenew-p3-air")["html"],
           "sheet: a record with no image_url prints no photo")
        # header fields
        ok("Geek+" in g_html and "Humanoid" in sh("unitree-h2-x")["html"]
           and "Commercial" in sh("unitree-h2-x")["html"],
           "sheet: name, maker, category and status are in the header")
        ok('>2,026<' not in sh("unitree-h2-x")["html"] and '>2026<' in sh("unitree-h2-x")["html"],
           "sheet: the release year prints as 2026 (no thousands separator)")
        ok('<footer class="psfoot">' in g_html and "CC BY 4.0" in g_html,
           "sheet: the sheet footer (catalog URL, check date, CC licence) is part of the sheet")
        # Korean text
        ak = sh("aeirobot-aimy", "ko")
        ok("크기 및 무게" in ak["html"] and "이동 및 성능" in ak["html"],
           "sheet (KO): glossary group titles are Korean")
        ok("에이미" in ak["html"] and "AIMY" in ak["html"], "sheet (KO): Korean name with the original name")
        ok("마지막 확인일" in ak["html"] and "데이터: 로봇 카탈로그 — CC BY 4.0 라이선스" in ak["html"]
           and "카탈로그 페이지" in ak["html"],
           "sheet (KO): footer strings are Korean")
        ok("무게" in ak["html"], "sheet (KO): core field labels are Korean")
        uk = sh("microrobotech-movenew-p3-air", "ko")["html"]
        ok('class="pv unconfirmed"' in uk and "미확인" in uk,
           "sheet (KO): an unconfirmed record is marked 미확인")
        ok("인쇄 / PDF 저장" in uk, "sheet (KO): the sheet view button is Korean")
        # no score / ranking field
        bad_labels = [l for rid in SAMPLES for l in labels(rid)
                      if re.search(r"score|rank|점수|순위", l, re.I)]
        ok(not bad_labels, "sheet: no row is a score or a ranking", ", ".join(bad_labels[:5]))
        ok(all("data-score" not in sh(rid)["html"] for rid in SAMPLES),
           "sheet: the markup carries no score attribute")

    # 5. no pre-rendered PDF files
    pdfs = []
    for dp, dns, fns in os.walk(ROOT):
        dns[:] = [d for d in dns if not d.startswith(".")]
        for fn in fns:
            if fn.lower().endswith(".pdf"):
                pdfs.append(os.path.relpath(os.path.join(dp, fn), ROOT).replace(os.sep, "/"))
    ok(not pdfs, "no pre-rendered PDF is shipped (the sheet is made by the browser's print dialog)",
       ", ".join(pdfs[:5]))

    print("")
    if fails:
        print("print sheet: %d check(s) failed" % len(fails))
        return 1
    print("print sheet: all checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
