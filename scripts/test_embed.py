#!/usr/bin/env python3
"""Tests for the embeddable spec card and static oEmbed responses (issue #254, extending #159).

1. Page wiring: embed.html exists, draws the card through assets/embed.js, reads ?id, ?lang (en|ko)
   and ?theme (light|dark), keeps the GTM-N5QZLXVX snippet, the meta description and a noindex
   meta, and carries no frame-busting; robot.html has the Copy embed button (#copyEmbedBtn) that
   copies the iframe snippet built by embedIframe(); embed.html is not in sitemap.xml.
2. i18n: the embed_* strings exist in EN and KO, the two tables stay symmetric, and the Korean
   labels differ from the English ones.
3. Stylesheet: the embed card rules (photo, header layout, body) are present, and the dark theme
   tokens are defined for ?theme=dark.
4. Helpers (assets/embed.js through quickjs over every record in data/robots.json): at most six
   headline specs, units kept, empty specs omitted (never 0 or a dash), a stored value stays;
   the card carries the photo with alt text only when image_url exists, maker, category, status,
   verification label, official source link, "Open in Robot Catalog" backlink and checked date;
   EN and KO render (Korean name/maker/category/status); embedIframe matches
   scripts/build_oembed.py byte-for-byte for every record, and lang=ko&theme=dark is encoded.
5. oEmbed: data/oembed/<id>.json exists for every record, equals a fresh build, is an oEmbed 1.0
   rich response with provider, width/height and an iframe pointing at embed.html?id=<id>;
   author_url / thumbnail_url appear only when the record carries official_url / image_url.

Run: python3 scripts/test_embed.py   (helper checks need quickjs: python3 -m pip install quickjs)
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROBOTS = os.path.join(ROOT, "data", "robots.json")
EMBED_HTML = os.path.join(ROOT, "embed.html")
EMBED_JS = os.path.join(ROOT, "assets", "embed.js")
ROBOT_HTML = os.path.join(ROOT, "robot.html")
I18N_JS = os.path.join(ROOT, "assets", "i18n.js")
STYLE_CSS = os.path.join(ROOT, "assets", "style.css")
SITEMAP = os.path.join(ROOT, "sitemap.xml")
OEMBED_DIR = os.path.join(ROOT, "data", "oembed")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_oembed  # noqa: E402

# Records the helper checks cover: full specs with a photo, a Korean name, a quote in the name,
# an ampersand in the maker, a nearly empty unconfirmed record, a record with no specs at all,
# a partial-dimensions record, and a plain AMR.
SAMPLES = ["mirrorme-apollo", "unitree-h2-x", "aeirobot-aimy", "ti5-yao-guang",
           "aset-manav", "microrobotech-movenew-p3-air", "anseboo-fd05", "geekplus-p800r"]
EMBED_I18N = ["embed_title", "embed_not_found", "embed_no_id", "embed_official", "embed_open",
              "embed_oembed_link", "embed_checked", "embed_copy_btn", "embed_copied", "embed_copy_fail"]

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
var location={href:"https://htcrefactor.github.io/robot-catalog/embed.html"};
"""
JS_FILES = ["assets/i18n.js", "assets/specs-i18n.js", "assets/app.js", "assets/price.js",
            "assets/safety.js", "assets/compute.js", "assets/embed.js"]


def run_embed(robots):
    import quickjs
    src = STUB + "\n".join(open(os.path.join(ROOT, f), encoding="utf-8").read() for f in JS_FILES)
    src += "\nvar R=%s;\n" % json.dumps(robots, ensure_ascii=False, separators=(",", ":"))
    src += """
var OUT={specs:{},cards:{},iframes:{}};
for(var i=0;i<R.length;i++){var r=R[i];
 LANG="en";OUT.specs[r.id]=embedHeadlineSpecs(r);
 LANG="en";OUT.cards[r.id+"|en"]=embedCardHTML(r,{site:"https://htcrefactor.github.io/robot-catalog/",checked:"2026-12-27"});
 OUT.iframes[r.id]=embedIframe(r,{site:"https://htcrefactor.github.io/robot-catalog/",lang:"en",theme:"light"});
 LANG="ko";OUT.cards[r.id+"|ko"]=embedCardHTML(r,{site:"https://htcrefactor.github.io/robot-catalog/",checked:"2026-12-27"});
 OUT.iframes[r.id+"|ko|dark"]=embedIframe(r,{site:"https://htcrefactor.github.io/robot-catalog/",lang:"ko",theme:"dark"});
}
var S=R.find(function(x){return x.id==="anseboo-fd05";});
LANG="en";OUT.emptyCard=embedCardHTML(S,{site:"https://htcrefactor.github.io/robot-catalog/"});
LANG="en";OUT.noPhotoCard=embedCardHTML(R.find(function(x){return x.id==="geekplus-p800r";}),{site:"https://htcrefactor.github.io/robot-catalog/"});
JSON.stringify(OUT);
"""
    ctx = quickjs.Context()
    return json.loads(ctx.eval(src))


def run_i18n():
    import quickjs
    src = open(I18N_JS, encoding="utf-8").read()
    src += "\nJSON.stringify({en:Object.keys(I18N.en),ko:Object.keys(I18N.ko),env:I18N.en,kov:I18N.ko});"
    return json.loads(quickjs.Context().eval(src))


def main():
    robots_doc = json.load(open(ROBOTS, encoding="utf-8"))
    robots = robots_doc["robots"]
    by_id = {r["id"]: r for r in robots}
    missing = [s for s in SAMPLES if s not in by_id]
    if missing:
        print("FAIL sample record(s) missing from data/robots.json: " + ", ".join(missing))
        return 1

    # 1. page wiring
    html = open(EMBED_HTML, encoding="utf-8").read()
    for needle, why in (('assets/embed.js', "loads assets/embed.js"),
                        ('GTM-N5QZLXVX', "keeps the GTM-N5QZLXVX snippet"),
                        ('<meta name="description"', "keeps the meta description"),
                        ('content="noindex', "keeps a noindex robots meta"),
                        ('<meta charset="utf-8">', "keeps the UTF-8 charset"),
                        ('P.get("id")', "reads the ?id parameter"),
                        ('P.get("lang")', "reads the ?lang parameter"),
                        ('P.get("theme")', "reads the ?theme parameter"),
                        ("embedCardHTML(", "draws the card with embedCardHTML()")):
        ok(needle in html, "embed.html: " + why)
    for needle in ("top.location", "window.top", "self !== top", "top !== self", "frameElement"):
        ok(needle not in html, "embed.html: no frame-busting (%s)" % needle)
    rhtml = open(ROBOT_HTML, encoding="utf-8").read()
    for needle, why in (("assets/embed.js", "loads assets/embed.js"),
                        ('id="copyEmbedBtn"', "has the Copy embed button (#copyEmbedBtn)"),
                        ('t("embed_copy_btn")', "labels the Copy embed button from the string table"),
                        ("embedIframe(", "builds the iframe snippet with embedIframe()"),
                        ('t("embed_oembed_link")', "links the per-robot oEmbed JSON")):
        ok(needle in rhtml, "robot.html: " + why)
    sitemap = open(SITEMAP, encoding="utf-8").read() if os.path.exists(SITEMAP) else ""
    ok("embed.html" not in sitemap, "sitemap.xml: embed.html is excluded (the card is noindex)")

    # 2. i18n
    i18n = run_i18n()
    en_keys, ko_keys = set(i18n["en"]), set(i18n["ko"])
    ok(en_keys == ko_keys, "i18n: the EN and KO tables have the same keys",
       "en only: %s; ko only: %s" % (sorted(en_keys - ko_keys)[:5], sorted(ko_keys - en_keys)[:5]))
    for k in EMBED_I18N:
        ok(bool(str(i18n["env"].get(k, "")).strip()) and bool(str(i18n["kov"].get(k, "")).strip()),
           "i18n: %s is in EN and KO" % k)
    ok("embed_data_link" not in en_keys and "embed_data_link" not in ko_keys,
       "i18n: the old embed_data_link string is replaced by embed_open")
    ok(i18n["env"].get("embed_copy_btn") == "Copy embed", "i18n: the Copy embed label is 'Copy embed'")
    ok(i18n["env"].get("embed_open") == "Open in Robot Catalog", "i18n: the backlink label is 'Open in Robot Catalog'")

    # 3. stylesheet
    css = open(STYLE_CSS, encoding="utf-8").read()
    for needle, why in ((".card.embedcard .embedphoto", "a rule for the embed photo"),
                        (".card.embedcard .embedtop", "a rule for the embed header layout"),
                        ("body.embedbody", "the embed body rule"),
                        ("[data-theme=dark]", "dark theme tokens for ?theme=dark")):
        ok(needle in css, "style.css: " + why)

    # 4. helpers over every record
    out = run_embed(robots)
    ok(all(len(out["specs"][r["id"]]) <= 6 for r in robots),
       "embed: every record shows at most six headline specs")
    ok(len(out["specs"]["mirrorme-apollo"]) == 6, "embed: a full record fills the six headline specs")
    ok(all(all(v and not any(x in v for x in ("—", "?", "null", "undefined"))
               for _, v in out["specs"][r["id"]]) for r in robots),
       "embed: no headline spec value is a dash, a question mark or empty (empty specs are omitted)")
    ok(out["specs"]["anseboo-fd05"] == [], "embed: a record with no recorded specs shows no spec rows")
    ok(out["specs"]["microrobotech-movenew-p3-air"] == [["released", "2026"]],
       "embed: only the recorded value (release year) is shown for a nearly empty record")
    ok(["weight", "65 kg"] in out["specs"]["mirrorme-apollo"]
       and ["payload", "50 kg"] in out["specs"]["mirrorme-apollo"]
       and ["max_speed", "5 m/s"] in out["specs"]["mirrorme-apollo"]
       and ["runtime", "6 h"] in out["specs"]["mirrorme-apollo"]
       and ["battery", "2310 Wh"] in out["specs"]["mirrorme-apollo"],
       "embed: headline specs keep their units (kg, kg, m/s, h, Wh)")
    ok(["dims", "1083 × 507 × 730 mm"] in out["specs"]["mirrorme-apollo"],
       "embed: full L × W × H dimensions are shown with mm")
    ok(["dims", "Height 1500 mm"] in out["specs"]["aeirobot-aimy"],
       "embed: partial dimensions show only the recorded part (height)")
    ok(all("—" not in out["cards"][r["id"] + "|en"] and "—" not in out["cards"][r["id"] + "|ko"]
           for r in robots),
       "embed: the card never prints a dash for an empty value")

    me = out["cards"]["mirrorme-apollo|en"]
    img = by_id["mirrorme-apollo"]["image_url"]
    ok(('<img src="' + img + '" alt="Apollo"') in me, "embed: the photo is drawn with the robot name as alt")
    ok("<img" not in out["noPhotoCard"] and "<img" not in out["emptyCard"],
       "embed: a record with no image_url draws no photo")
    ok("MirrorMe Technology" in me and "China" in me and "Quadruped" in me,
       "embed: the card carries maker, country and category")
    ok('class="tag plain">Commercial' in me and 'class="pv official"' in me,
       "embed: the card carries the status and the verification label")
    ok(("Open in Robot Catalog" in me
        and "robot.html?id=mirrorme-apollo" in me), "embed: the Open in Robot Catalog backlink points at the record")
    ok("Embed / cite" not in me and "Official source" in me
       and by_id["mirrorme-apollo"]["official_url"] in me, "embed: the official source link points at official_url")
    ok("Checked 2026-12-27" in me, "embed: the checked date is shown when the spec file carries one")
    ok("Official source" not in out["cards"]["microrobotech-movenew-p3-air|en"],
       "embed: a record without official_url shows no official source link")
    ok('class="pv unconfirmed"' in out["cards"]["microrobotech-movenew-p3-air|en"],
       "embed: an unconfirmed record keeps its Unconfirmed label")

    ko = out["cards"]["aeirobot-aimy|ko"]
    ok("에이로봇" in ko and "AeiROBOT" in ko and "에이미" in ko and "AIMY" in ko,
       "embed (KO): Korean name and maker with the original names beside them")
    ok("휴머노이드" in ko and "상용" in ko and "공식 출처" in ko and "로봇 카탈로그에서 열기" in ko
       and "확인일 2026-12-27" in ko and "무게" in ko,
       "embed (KO): category, status, official link, backlink, checked date and labels are Korean")
    ko_empty = out["cards"]["anseboo-fd05|ko"]
    ok("미확인" in ko_empty and '<div class="kv">' not in ko_empty,
       "embed (KO): an unchecked record is marked 미확인 and has no spec block")

    ok(all(re.search(r"\b(score|score[sd]?|rank|ranked|ranking|best|recommended)\b",
                     re.sub(r"<[^>]*>", " ", out["cards"][r["id"] + "|en"]), re.I) is None for r in robots),
       "embed: the card carries no score, ranking or recommendation wording")
    ok(all(out["iframes"][r["id"]] == build_oembed.iframe_snippet(r) for r in robots),
       "embed: embedIframe() matches scripts/build_oembed.py byte-for-byte for every record")
    kd = out["iframes"]["mirrorme-apollo|ko|dark"]
    ok("lang=ko&amp;theme=dark" in kd and "embed.html?id=mirrorme-apollo" in kd
       and "width=\"360\" height=\"420\"" in kd,
       "embed: the iframe snippet carries id, lang=ko, theme=dark and the card size")
    ok("&amp;lang=en&amp;theme=light" in out["iframes"]["mirrorme-apollo"],
       "embed: the default snippet spells & as &amp; and sets lang=en, theme=light")
    quoted = out["iframes"]["ti5-yao-guang"]
    ok("&quot;Yao Guang&quot;" in quoted,
       "embed: a quote in the robot name is escaped in the iframe title")

    # 5. oEmbed files
    files = sorted(f for f in os.listdir(OEMBED_DIR) if f.endswith(".json")) if os.path.isdir(OEMBED_DIR) else []
    ok(len(files) == len(robots) and set(files) == {r["id"] + ".json" for r in robots},
       "oembed: one data/oembed/<id>.json per record", "%d files vs %d records" % (len(files), len(robots)))
    for rid in SAMPLES:
        r = by_id[rid]
        raw = open(os.path.join(OEMBED_DIR, rid + ".json"), encoding="utf-8").read()
        ok(raw == build_oembed.dumps(build_oembed.oembed_doc(r)), "oembed: %s equals a fresh build" % rid)
        doc = json.loads(raw)
        ok(doc.get("version") == "1.0" and doc.get("type") == "rich"
           and doc.get("provider_name") == "Robot Catalog"
           and doc.get("provider_url") == build_oembed.BASE,
           "oembed: %s is an oEmbed 1.0 rich response with provider info" % rid)
        ok(doc.get("width") == 360 and doc.get("height") == 420
           and ("embed.html?id=" + rid + "&amp;lang=en&amp;theme=light") in doc.get("html", "")
           and doc.get("html") == out["iframes"][rid],
           "oembed: %s html is the same iframe snippet the robot page copies" % rid)
        ok(doc.get("title") == (r["manufacturer"] + " " + r["name"]),
           "oembed: %s title is maker + name" % rid)
        ok(("author_url" in doc) == bool(r.get("official_url")),
           "oembed: %s author_url only when official_url exists" % rid)
        ok(("thumbnail_url" in doc) == bool(r.get("image_url")),
           "oembed: %s thumbnail_url only when image_url exists" % rid)
    ok(build_oembed.check(ROOT) == [], "oembed: scripts/build_oembed.py check reports no problem",
       "; ".join(build_oembed.check(ROOT)[:3]))

    print("")
    if fails:
        print("embed: %d check(s) failed" % len(fails))
        return 1
    print("embed: all checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
