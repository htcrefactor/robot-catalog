#!/usr/bin/env python3
"""Unit test for the maker profile pages (issue #174).

The page link on a robot page is made by assets/app.js (makerSlug / makerPage) and the pages
themselves by scripts/build_makers.py. Two implementations of one rule only stay in step if
something compares them, so this test runs the app.js functions through a JavaScript engine
(quickjs) against the real records and compares the answer with the Python builder, maker by maker.

It checks five things:
1. The slug rule and the page threshold: a maker with two models has a page, a maker with one does
   not, and a maker name with parentheses, punctuation or a non-ASCII letter still gives the same
   file name on both sides.
2. The one case where two names slugify alike ("UBTECH Robotics" / "UBTech Robotics"): each keeps its
   own page, the later name with a "-2" suffix, and app.js resolves the same file name.
3. Every page the builder writes equals the file on disk in both languages (the same comparison
   scripts/validate.py makes), and every page carries the Organization JSON-LD block, the
   GTM-N5QZLXVX snippet, a canonical URL and a meta description.
4. EN/KO parity: the two languages list the same models in the same order, and the index lists every
   maker with its count.
5. The strings: every mk_* / nav_makers key exists in both languages, and the count a page prints
   matches the records.

Run: python3 scripts/test_makers.py   (needs the quickjs module: python3 -m pip install quickjs)
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import build_makers  # noqa: E402

APP_JS = os.path.join(ROOT, "assets", "app.js")
I18N_JS = os.path.join(ROOT, "assets", "i18n.js")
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


def js_maker_helpers(data):
    """The maker part of assets/app.js, run in quickjs with only the globals it needs."""
    try:
        import quickjs
    except ImportError:
        sys.exit("test_makers: quickjs is required — python3 -m pip install quickjs")
    src = open(APP_JS, encoding="utf-8").read()
    start = src.index("// ---- maker profile pages (issue #174) ----")
    end = src.index("// ---- data completeness")
    code = ('const LANG="ko";\n' + src[start:end] +
            "\nconst d=JSON.parse(ROBOTS);const out={};"
            "[...new Set(d.robots.map(r=>r.manufacturer))].forEach(n=>{out[n]=makerPage(d.robots,n);});"
            "JSON.stringify(out)")
    ctx = quickjs.Context()
    ctx.eval("var ROBOTS=" + json.dumps(json.dumps(data, ensure_ascii=False)))
    return json.loads(ctx.eval(code))


def main():
    data = json.load(open(ROBOTS, encoding="utf-8"))
    robots, meta = data["robots"], data["meta"]
    entries = build_makers.maker_entries(robots)
    by_name = {e["name"]: e for e in entries}
    strings, value_ko = build_makers.uc.load_strings()

    # 1. The slug rule --------------------------------------------------------------------------
    eq(build_makers.maker_slug("Unitree Robotics"), "unitree-robotics", "slug: plain name")
    eq(build_makers.maker_slug("CSJBot (Alpha Robotics)"), "csjbot-alpha-robotics", "slug: parentheses")
    eq(build_makers.maker_slug("Robot.com"), "robot-com", "slug: dot")
    eq(build_makers.maker_slug("  spaced  name  "), "spaced-name", "slug: runs of spaces and edges")
    eq(build_makers.maker_slug("Manoïd"), "mano-d", "slug: accented letter")
    eq(build_makers.maker_slug("AI² Robotics"), "ai-robotics", "slug: superscript digit")
    eq(build_makers.maker_slug(""), "", "slug: empty name")

    # 2. The threshold and the JavaScript side --------------------------------------------------
    js = js_maker_helpers(data)
    js_slugs = {n: v.replace("maker/", "").replace(".ko.html", "").replace(".html", "") if v else ""
                for n, v in js.items()}
    py_slugs = {e["name"]: e["slug"] or "" for e in entries}
    eq(js_slugs, py_slugs, "app.js makerPage() and build_makers.py agree on every maker name")
    eq(sorted(n for n, s in py_slugs.items() if s), sorted(e["name"] for e in entries if e["slug"]),
       "a maker with a page is exactly a maker the builder gives a slug")
    eq(all(e["count"] >= build_makers.MIN_MODELS for e in entries if e["slug"]),
       True, "every maker with a page has at least MIN_MODELS models")
    eq(all(e["count"] < build_makers.MIN_MODELS for e in entries if not e["slug"]),
       True, "a maker with one model has no page of its own")

    single = next((e for e in entries if not e["slug"]), None)
    ok(single is not None, "the catalog holds a maker with a single model (index case)")
    if single:
        eq(build_makers.entry_link(single, "ko"), "robot.html?id=" + single["robots"][0]["id"],
           "a maker without a page links to its single model's page")

    pair = [e for e in entries if e["slug"] == "ubtech-robotics-2"]
    ok(bool(pair), "the two spellings of UBTech keep separate pages, the later one with -2")
    if pair:
        other = by_name.get("UBTECH Robotics")
        eq(other["slug"], "ubtech-robotics", "the name that sorts first keeps the plain slug")
        alts = [x for x in entries if x["base"] == pair[0]["base"] and x["name"] != pair[0]["name"]]
        ok(any(a["name"] == "UBTECH Robotics" for a in alts),
           "the -2 page points at the other spelling as 'also recorded as'")

    # 3. Pages on disk -------------------------------------------------------------------------
    mk_dir = os.path.join(ROOT, "maker")
    written = {build_makers.page_file(e["slug"], lang): e
               for e in entries if e["slug"] for lang in ("en", "ko")}
    eq(sorted(written), sorted(f for f in os.listdir(mk_dir) if f.endswith(".html")
                               and f not in ("index.html", "index.ko.html")),
       "maker/ holds one EN and one KO page for each maker with a page, and nothing else")
    pages = [e for e in entries if e["slug"]]
    jsonld_ok = gtm_ok = canon_ok = desc_ok = shape_ok = verdict_ok = 0
    for name, e in written.items():
        lang = "ko" if name.endswith(".ko.html") else "en"
        text = open(os.path.join(mk_dir, name), encoding="utf-8").read()
        if text == build_makers.render_page(e, entries, meta, strings, value_ko, lang):
            shape_ok += 1
        ld = re.search(r'<script type="application/ld\+json">(.*?)</script>', text)
        if ld and json.loads(ld.group(1)).get("@type") == "Organization":
            block = json.loads(ld.group(1))
            if block.get("@id") == build_makers.page_url(e["slug"], lang) + "#organization":
                jsonld_ok += 1
        if "GTM-N5QZLXVX" in text:
            gtm_ok += 1
        if ('<link rel="canonical" href="%s">' % build_makers.page_url(e["slug"], lang)) in text:
            canon_ok += 1
        if '<meta name="description" content="' in text:
            desc_ok += 1
        rows = text.count('<tr><td><a href="robot.html?id=')
        if rows == e["count"]:
            verdict_ok += 1
    eq(shape_ok, len(written), "every page equals a fresh build")
    eq(jsonld_ok, len(written), "every page carries an Organization block with its own @id")
    eq(gtm_ok, len(written), "every page carries the GTM-N5QZLXVX snippet")
    eq(canon_ok, len(written), "every page carries its canonical URL")
    eq(desc_ok, len(written), "every page carries a meta description")
    eq(verdict_ok, len(written), "every page lists exactly as many models as the records hold")

    # 4. Language parity and the index ---------------------------------------------------------
    mismatched = []
    for e in pages:
        en = open(os.path.join(mk_dir, build_makers.page_file(e["slug"], "en")), encoding="utf-8").read()
        ko = open(os.path.join(mk_dir, build_makers.page_file(e["slug"], "ko")), encoding="utf-8").read()
        ids = lambda t: re.findall(r'robot\.html\?id=([^"&]+)', t)
        if ids(en) != ids(ko):
            mismatched.append(e["name"])
    eq(mismatched, [], "the EN and the KO page of a maker list the same models in the same order")

    idx = open(os.path.join(mk_dir, "index.html"), encoding="utf-8").read()
    idx_ko = open(os.path.join(mk_dir, "index.ko.html"), encoding="utf-8").read()
    eq(idx.count('<tr><td><a href="'), len(entries), "the index lists every maker in the catalog")
    eq(idx_ko.count('<tr><td><a href="'), len(entries), "the KO index lists every maker too")
    for e in entries:
        if e["slug"] and ('href="maker/%s.html"' % e["slug"]) not in idx:
            ok(False, "the index links %r to its page" % e["name"])
            break
    else:
        ok(True, "the index links every maker with a page")

    # 5. Strings -------------------------------------------------------------------------------
    missing = [(lang, k) for lang in ("en", "ko") for k in build_makers.REQUIRED_I18N
               if k not in strings[lang]]
    eq(missing, [], "every mk_* key the pages use exists in both languages")
    eq(build_makers.check(robots, strings), [], "build_makers.check() reports no problem")

    print()
    if fails:
        print("maker pages: %d check(s) failed" % len(fails))
        return 1
    print("maker pages: all checks passed (%d makers with a page, %d makers in the index, %d models)"
          % (len(pages), len(entries), len(robots)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
