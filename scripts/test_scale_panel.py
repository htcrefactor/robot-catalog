#!/usr/bin/env python3
"""Tests for the Scale panel (issue #264): schematic size silhouette vs a 1.7 m human reference
on a 1 m grid, built client-side on robot.html from published length_mm / width_mm / height_mm.

1. Page wiring: robot.html loads assets/scale.js, builds the panel with scalePanelHTML(r) and
   renders it (${scalePanel}), keeps the GTM-N5QZLXVX snippet, the meta description and UTF-8.
   assets/scale.js draws inline SVG only (no <img>, no data: image, no fetch) and reads only the
   three recorded dimension fields — no new data, no second robot overlay.
2. Stylesheet: assets/style.css carries the .scalegrid/.scalefig/.scalesvg rules and colours the
   figure from the theme tokens (var(--…)), so light and dark mode both work.
3. i18n: every scale_* key exists in EN and KO, the two tables carry the same key set, every key
   assets/scale.js uses exists in both, and the strings say "not a photo" / "사진이 아닙니다" and
   label 1.7 m and the 1 m grid.
4. Helpers (the shipped assets/scale.js run through quickjs, else Node.js over the real records):
   - scaleHasPanel() is true exactly when height_mm exists or both length_mm and width_mm exist;
     a missing / zero / negative / non-numeric dimension is not a dimension.
   - all three dimensions: side view (length × height) + top view (length × width), each with a
     role="img" SVG and an aria-label; dimension label in mm; 1.7 m human bar and 1 m grid labels.
   - height + length only: side view only; height + width only: front view only;
     height only: dashed height bar (no invented width); length + width only: top view only;
     length only / width only / nothing: no panel at all (empty string).
   - geometry: robot box and human bar use the same scale (box / 1 m grid = recorded mm / 1000,
     box height / human bar = recorded height / 1700); the 1 m grid always has a visible cell
     even for tiny robots.
   - Korean: KO strings render with no unresolved {placeholder}, and the note says not a photo.

Usage: python3 scripts/test_scale_panel.py
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
QUIET = False  # scripts/validate.py sets this so the check runs without printing its ok lines

REQUIRED_KEYS = [
    "scale_title", "scale_sub", "scale_side", "scale_front", "scale_top",
    "scale_height_only", "scale_human", "scale_human_short", "scale_grid", "scale_meter",
    "scale_dims", "scale_height_dims", "scale_note", "scale_aria_side", "scale_aria_front",
    "scale_aria_top", "scale_aria_height",
]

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
var location={href:"https://htcrefactor.github.io/robot-catalog/robot.html?id=x"};
"""

JS_TEST = r"""
function __run(slim, samples) {
  var has = {};
  for (var i = 0; i < slim.length; i++) has[slim[i].id] = scaleHasPanel(slim[i]);
  var html = {};
  LANG = "en";
  for (var j = 0; j < samples.length; j++) html[samples[j].id + "|en"] = scalePanelHTML(samples[j]);
  LANG = "ko";
  for (var k = 0; k < samples.length; k++) html[samples[k].id + "|ko"] = scalePanelHTML(samples[k]);
  LANG = "en";
  var sc = { en: {}, ko: {} };
  Object.keys(I18N.en).forEach(function (k) { if (k.indexOf("scale_") === 0) sc.en[k] = I18N.en[k]; });
  Object.keys(I18N.ko).forEach(function (k) { if (k.indexOf("scale_") === 0) sc.ko[k] = I18N.ko[k]; });
  return { has: has, html: html, keys: { en: Object.keys(I18N.en), ko: Object.keys(I18N.ko) }, scale: sc };
}
"""


def run_js(root, slim, samples):
    files = ["assets/i18n.js", "assets/specs-i18n.js", "assets/app.js", "assets/scale.js"]
    src = STUB + "\n".join(open(os.path.join(root, f), encoding="utf-8").read() for f in files)
    body = (src + "\nvar __SLIM=" + json.dumps(slim, ensure_ascii=False)
            + ";\nvar __S=" + json.dumps(samples, ensure_ascii=False) + ";\n" + JS_TEST + "\n")
    try:
        import quickjs  # type: ignore
    except ImportError:  # no quickjs installed — try Node.js (present on CI runners)
        quickjs = None
    if quickjs is not None:
        try:
            return json.loads(quickjs.Context().eval(body + "JSON.stringify(__run(__SLIM, __S));")), "quickjs"
        except Exception as e:
            return None, "quickjs failed: %s" % e
    node = shutil.which("node")
    if not node:
        return None, "no JS engine (quickjs not installed, node not found)"
    fd, path = tempfile.mkstemp(suffix=".js", prefix="scale_panel_")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(body + "console.log(JSON.stringify(__run(__SLIM, __S)));\n")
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


# ---------------------------------------------------------------- geometry helpers
def num(v):
    """A dimension the panel accepts: a positive finite number (bool is not a number)."""
    return isinstance(v, (int, float)) and not isinstance(v, bool) and v > 0


def expect_shown(r):
    h, l, w = r.get("height_mm"), r.get("length_mm"), r.get("width_mm")
    return num(h) or (num(l) and num(w))


def mm(v):
    return "{:,} mm".format(int(round(v)))


def svgs_of(html):
    return re.findall(r"<svg\b.*?</svg>", html, re.S)


def attrs(tag):
    return dict(re.findall(r'([A-Za-z0-9-]+)="([^"]*)"', tag))


def rects(svg):
    return [attrs(t) for t in re.findall(r"<rect\b[^>]*>", svg)]


def lines(svg, cls):
    out = []
    for t in re.findall(r"<line\b[^>]*>", svg):
        a = attrs(t)
        if cls in a.get("class", "").split():
            out.append(a)
    return out


def grid_spacing(svg):
    xs = sorted(float(a["x1"]) for a in lines(svg, "sgrid") if a.get("x1") == a.get("x2"))
    return xs[1] - xs[0] if len(xs) >= 2 else 0.0


def close(a, b, tol):
    return abs(a - b) <= tol


def check(root):
    """Return (errors, info). Used by scripts/validate.py (CI) and main()."""
    errors, info = [], {}
    del fails[:]
    robots_doc = json.load(open(os.path.join(root, "data", "robots.json"), encoding="utf-8"))
    robots = robots_doc["robots"]
    counts = {}
    info["robots"] = len(robots)

    # ---- 1. page wiring and the script's own constraints
    robot_html = open(os.path.join(root, "robot.html"), encoding="utf-8").read()
    for needle, why in (("assets/scale.js", "loads assets/scale.js"),
                        ("scalePanelHTML(r)", "calls scalePanelHTML(r)"),
                        ("${scalePanel}", "renders the ${scalePanel} block on the page"),
                        ("GTM-N5QZLXVX", "keeps the GTM-N5QZLXVX snippet"),
                        ('<meta name="description"', "keeps the meta description"),
                        ('<meta charset="utf-8">', "keeps the UTF-8 charset")):
        ok(needle in robot_html, "robot.html: " + why)
    scale_path = os.path.join(root, "assets", "scale.js")
    scale_js = open(scale_path, encoding="utf-8").read() if os.path.exists(scale_path) else ""
    ok(bool(scale_js), "assets/scale.js exists")
    if scale_js:
        for needle, why in (("SCALE_HUMAN_MM=1700", "uses a 1.7 m (1700 mm) human reference"),
                            ("SCALE_GRID_MM=1000", "uses a 1 m (1000 mm) grid"),
                            ("function scalePanelHTML(", "exposes scalePanelHTML()"),
                            ("function scaleHasPanel(", "exposes scaleHasPanel()"),
                            ("<svg", "draws an inline SVG"),
                            ('role="img"', "marks the SVG as an image"),
                            ("aria-label=", "carries an aria-label")):
            ok(needle in scale_js, "assets/scale.js: " + why)
        for banned, why in (("<img", "no raster image"), ("data:image", "no embedded image"),
                            ("fetch(", "no data fetch"), ("XMLHttpRequest", "no network request")):
            ok(banned not in scale_js, "assets/scale.js: " + why)
        fields = set(re.findall(r"\br\.([A-Za-z0-9_]+)", scale_js))
        ok(fields == {"length_mm", "width_mm", "height_mm"},
           "assets/scale.js: reads only the recorded length_mm/width_mm/height_mm fields", str(fields))
        ok("d.robots" not in scale_js and "scalePanelHTML(r)" in scale_js and "scalePanelHTML(r," not in scale_js,
           "assets/scale.js: no second robot overlay (takes one record only)")

    # ---- 2. stylesheet (dark mode through the theme tokens)
    css = open(os.path.join(root, "assets", "style.css"), encoding="utf-8").read()
    m = re.search(r"/\* Scale panel \(issue #264\).*", css, re.S)
    block = m.group(0) if m else ""
    ok(bool(block), "style.css: has the Scale panel block (issue #264)")
    for needle, why in ((".scalegrid{", "the .scalegrid layout"),
                        (".scalefig{", "the .scalefig card"),
                        (".scalesvg{", "the .scalesvg rule"),
                        (".scalesvg .sgrid{", "the grid line colour"),
                        (".scalesvg .srobot{", "the robot silhouette colour"),
                        (".scalesvg .shuman{", "the human reference bar colour"),
                        (".scalesvg .slbl{", "the label colour")):
        ok(needle in block, "style.css: " + why)
    block_css = re.sub(r"/\*.*?\*/", "", block, flags=re.S)
    ok(bool(block) and "#" not in block_css,
       "style.css: Scale panel colours come from theme tokens (no hex, dark mode follows)")

    # ---- 3. static i18n check (before the JS run)
    i18n_text = open(os.path.join(root, "assets", "i18n.js"), encoding="utf-8").read()
    ko_at = i18n_text.find("\nko:{")
    en_text, ko_text = (i18n_text[:ko_at], i18n_text[ko_at:]) if ko_at > 0 else (i18n_text, "")
    miss = [k for k in REQUIRED_KEYS
            if not re.search(r"[{,\s]%s:\"" % re.escape(k), en_text)
            or not re.search(r"[{,\s]%s:\"" % re.escape(k), ko_text)]
    ok(not miss, "i18n: every required scale_* string exists in EN and KO", ", ".join(miss))
    js_used = set(re.findall(r't\("([A-Za-z0-9_]+)"', scale_js)) if scale_js else set()
    miss2 = [k for k in sorted(js_used)
             if not re.search(r"[{,\s]%s:\"" % re.escape(k), en_text)
             or not re.search(r"[{,\s]%s:\"" % re.escape(k), ko_text)]
    ok(not miss2, "i18n: every key assets/scale.js uses exists in EN and KO", ", ".join(miss2))

    # ---- 4. helpers over the real records and synthetic edge cases
    def first(cond):
        for r in robots:
            if cond(r):
                return r
        return None

    combos = {
        "all3": first(lambda r: num(r.get("length_mm")) and num(r.get("width_mm")) and num(r.get("height_mm"))),
        "honly": first(lambda r: num(r.get("height_mm")) and not num(r.get("length_mm")) and not num(r.get("width_mm"))),
        "hl": first(lambda r: num(r.get("height_mm")) and num(r.get("length_mm")) and not num(r.get("width_mm"))),
        "hw": first(lambda r: num(r.get("height_mm")) and not num(r.get("length_mm")) and num(r.get("width_mm"))),
        "lw": first(lambda r: not num(r.get("height_mm")) and num(r.get("length_mm")) and num(r.get("width_mm"))),
        "lonly": first(lambda r: not num(r.get("height_mm")) and num(r.get("length_mm")) and not num(r.get("width_mm"))),
        "wonly": first(lambda r: not num(r.get("height_mm")) and not num(r.get("length_mm")) and num(r.get("width_mm"))),
        "none": first(lambda r: not any(num(r.get(k)) for k in ("length_mm", "width_mm", "height_mm"))),
    }
    info["combos"] = {k: (v["id"] if v else None) for k, v in combos.items()}
    for k, v in combos.items():
        ok(v is not None, "data: a record exists for the %s dimension combination" % k)

    syn = [
        {"id": "syn-zero", "length_mm": 0, "width_mm": 0, "height_mm": 0},
        {"id": "syn-negative", "length_mm": -10, "width_mm": -5, "height_mm": -100},
        {"id": "syn-strings", "length_mm": "1500", "width_mm": "900", "height_mm": "1200"},
        {"id": "syn-float", "length_mm": 1234.6, "width_mm": 800.2, "height_mm": 1500.4},
        {"id": "syn-tall", "length_mm": 2000, "width_mm": 1000, "height_mm": 6000},
    ]
    samples = [v for v in combos.values() if v] + syn
    slim = [{"id": r["id"], "length_mm": r.get("length_mm"), "width_mm": r.get("width_mm"),
             "height_mm": r.get("height_mm")} for r in robots]
    slim += [{"id": s["id"], "length_mm": s.get("length_mm"), "width_mm": s.get("width_mm"),
              "height_mm": s.get("height_mm")} for s in syn]

    out, engine = run_js(root, slim, samples)
    info["js_engine"] = engine
    if out is None:
        errors.append("assets/scale.js could not be executed: %s" % engine)
        return errors + fails, info

    # EN/KO key parity and scale_* strings
    en_keys, ko_keys = set(out["keys"]["en"]), set(out["keys"]["ko"])
    ok(en_keys == ko_keys, "i18n: EN and KO carry the same key set (%d/%d)" % (len(en_keys), len(ko_keys)),
       ", ".join(sorted(en_keys ^ ko_keys)[:10]))
    sc_en, sc_ko = out["scale"]["en"], out["scale"]["ko"]
    ok(set(sc_en) == set(sc_ko) and set(sc_en) == set(REQUIRED_KEYS),
       "i18n: the scale_* keys match exactly between EN and KO (%d keys)" % len(sc_en),
       "en=%s ko=%s" % (sorted(sc_en), sorted(sc_ko)))
    ok("not a photo" in sc_en.get("scale_note", "").lower()
       and "사진이 아닙니다" in sc_ko.get("scale_note", ""),
       "i18n: the note states the figure is a schematic bounding box, not a photo (EN+KO)")
    ok("1.7 m" in sc_en.get("scale_human", "") and "1 m" in sc_en.get("scale_grid", "")
       and "1.7 m" in sc_ko.get("scale_human", "") and "1 m" in sc_ko.get("scale_grid", ""),
       "i18n: the human reference (1.7 m) and grid (1 m) labels exist in EN and KO")

    # every record: shown exactly under the acceptance rule
    wrong = []
    for rec in robots + syn:
        got = out["has"].get(rec["id"])
        want = bool(expect_shown(rec))
        if got != want:
            wrong.append("%s(got=%s want=%s)" % (rec["id"], got, want))
    ok(not wrong, "scaleHasPanel(): panel appears exactly when height_mm or both length_mm and width_mm exist (all %d records + synthetic)" % len(robots), ", ".join(wrong[:5]))
    shown_n = sum(1 for r in robots if expect_shown(r))
    counts = {"shown": shown_n, "hidden": len(robots) - shown_n}
    info.update(counts)

    def html(rid, lang="en"):
        return out["html"].get(rid + "|" + lang, "")

    def unresolved(h):
        return re.findall(r"\{[A-Za-z]+\}", h)

    # -- all three: side + top
    r = combos["all3"]
    if r:
        h_en, h_ko = html(r["id"]), html(r["id"], "ko")
        L, W, H = r["length_mm"], r["width_mm"], r["height_mm"]
        svgs = svgs_of(h_en)
        ok(h_en.startswith('<div class="panel" id="scale">'), "all3: panel markup with id=\"scale\"")
        ok(len(svgs) == 2, "all3: side and top views are both rendered (2 SVGs)", str(len(svgs)))
        ok("Side view" in h_en and "Top view" in h_en, "all3: side and top view titles present")
        ok(mm(L) in h_en and mm(H) in h_en and mm(W) in h_en,
           "all3: dimensions labelled in mm (%s, %s, %s)" % (mm(L), mm(W), mm(H)))
        ok("1 m" in h_en and "1.7 m" in h_en, "all3: 1 m grid and 1.7 m human reference labelled")
        ok(sc_en["scale_note"] in h_en and sc_ko["scale_note"] in h_ko,
           "all3: schematic-not-a-photo note rendered in EN and KO")
        ok(sc_en["scale_title"] in h_en and sc_ko["scale_title"] in h_ko and "크기 비교" in h_ko,
           "all3: title rendered in EN and KO")
        ok("측면" in h_ko and "평면" in h_ko and "사람 기준" in h_ko, "all3: KO view and human labels rendered")
        ok(not unresolved(h_en) and not unresolved(h_ko), "all3: no unresolved {placeholder} in EN or KO")
        ok("<img" not in h_en and "http" not in h_en, "all3: inline SVG only (no <img>, no external URL)")
        if len(svgs) == 2:
            side, top = svgs
            ok(side.count('role="img"') == 1 and top.count('role="img"') == 1
               and 'aria-label="' in side and 'aria-label="' in top,
               "all3: each SVG has role=\"img\" and an aria-label")
            want_side_aria = sc_en["scale_aria_side"].replace("{l}", mm(L)).replace("{h}", mm(H))
            want_top_aria = sc_en["scale_aria_top"].replace("{l}", mm(L)).replace("{w}", mm(W))
            ok(attrs(side.split(">", 1)[0]).get("aria-label") == want_side_aria,
               "all3: side SVG aria-label names the dimensions and the human reference",
               attrs(side.split(">", 1)[0]).get("aria-label", ""))
            ok(attrs(top.split(">", 1)[0]).get("aria-label") == want_top_aria,
               "all3: top SVG aria-label names the dimensions",
               attrs(top.split(">", 1)[0]).get("aria-label", ""))
            # geometry: same scale for the box, grid and human bar
            gs = grid_spacing(side)
            rb = [x for x in rects(side) if "srobot" in x.get("class", "")]
            hb = [x for x in rects(side) if "shuman" in x.get("class", "")]
            ok(len(rb) == 1 and len(hb) == 1 and gs > 0, "all3 side: robot box, human bar and grid lines exist")
            if rb and hb and gs > 0:
                bw, bh = float(rb[0]["width"]), float(rb[0]["height"])
                hh = float(hb[0]["height"])
                ok(close(bw / gs, L / 1000.0, 0.01) and close(bh / gs, H / 1000.0, 0.01),
                   "all3 side: robot box proportions match length_mm × height_mm on the 1 m grid",
                   "bw/gs=%.3f vs %.3f, bh/gs=%.3f vs %.3f" % (bw / gs, L / 1000.0, bh / gs, H / 1000.0))
                ok(close(hh / gs, 1.7, 0.01) and close(bh / hh, H / 1700.0, 0.01),
                   "all3 side: human bar is 1.7 m and the box height matches against it",
                   "hh/gs=%.3f, bh/hh=%.3f vs %.3f" % (hh / gs, bh / hh, H / 1700.0))
            gst = grid_spacing(top)
            rbt = [x for x in rects(top) if "srobot" in x.get("class", "")]
            ok(gst > 0 and len(rbt) == 1 and close(float(rbt[0]["width"]) / gst, L / 1000.0, 0.01)
               and close(float(rbt[0]["height"]) / gst, W / 1000.0, 0.01),
               "all3 top: top view box proportions match length_mm × width_mm on the 1 m grid")
            ok(not any("shuman" in x.get("class", "") for x in rects(top)),
               "all3 top: top view has no human bar")
            ok(">1 m<" in side and ">1 m<" in top, "all3: 1 m grid tick labels in metres")

    # -- height + length only: side view only
    r = combos["hl"]
    if r:
        h = html(r["id"])
        ok(len(svgs_of(h)) == 1 and "Side view" in h and "Top view" not in h,
           "hl: height + length shows the side view only (no top view)")
    # -- height + width only: front view only (no invented length)
    r = combos["hw"]
    if r:
        h = html(r["id"])
        ok(len(svgs_of(h)) == 1 and "Front view" in h and "Top view" not in h and "Side view" not in h,
           "hw: height + width shows the front view only (length not invented)")
        ok(mm(r["width_mm"]) in h and mm(r["height_mm"]) in h,
           "hw: front view labels width and height in mm")
    # -- height only: dashed height bar, no invented width
    r = combos["honly"]
    if r:
        h = html(r["id"])
        svgs = svgs_of(h)
        ok(len(svgs) == 1 and "Height — length and width not published" in h,
           "honly: height only shows the height view (length/width not published)")
        ok(mm(r["height_mm"]) in h and "height " + mm(r["height_mm"]) in h,
           "honly: height labelled in mm")
        ok(len(svgs) == 1 and any("sbar" in x.get("class", "") for x in rects(svgs[0])),
           "honly: drawn as a dashed height bar, not a fabricated box width")
        if svgs:
            bar = [x for x in rects(svgs[0]) if "sbar" in x.get("class", "")]
            hb = [x for x in rects(svgs[0]) if "shuman" in x.get("class", "")]
            gs = grid_spacing(svgs[0])
            if bar and hb and gs > 0:
                ok(close(float(bar[0]["height"]) / float(hb[0]["height"]), r["height_mm"] / 1700.0, 0.01),
                   "honly: height bar matches height_mm against the 1.7 m human bar")
                ok("1.7 m" in h and "1 m" in h, "honly: human and grid references labelled")
        ok('aria-label="' in svgs[0] and "1.7 m" in attrs(svgs[0].split(">", 1)[0]).get("aria-label", ""),
           "honly: aria-label names the height and the human reference")
    # -- length + width only (no height): top view only
    r = combos["lw"]
    if r:
        h = html(r["id"])
        svgs = svgs_of(h)
        ok(len(svgs) == 1 and "Top view" in h and "Side view" not in h,
           "lw: length + width without height shows the top view only")
        if svgs:
            ok(not any("shuman" in x.get("class", "") for x in rects(svgs[0])),
               "lw: top view has no human bar")
            ok(mm(r["length_mm"]) in h and mm(r["width_mm"]) in h,
               "lw: top view labels length and width in mm")
    # -- length only / width only / nothing: no panel
    for k in ("lonly", "wonly", "none"):
        r = combos[k]
        if r:
            ok(html(r["id"]) == "" and out["has"].get(r["id"]) is False,
               "%s: no panel (empty string, scaleHasPanel false)" % k)

    # -- synthetic edge cases
    ok(html("syn-zero") == "" and html("syn-negative") == "" and html("syn-strings") == "",
       "synthetic: zero, negative and string dimensions are not treated as dimensions (no panel)")
    f = html("syn-float")
    ok(mm(1234.6) in f and mm(800.2) in f and mm(1500.4) in f,
       "synthetic: decimal mm values are shown rounded with thousands separators",
       "want %s / %s / %s" % (mm(1234.6), mm(800.2), mm(1500.4)))
    t = html("syn-tall")
    svgs = svgs_of(t)
    ok(len(svgs) == 2 and ">6 m<" in svgs[0] and ">2 m<" in svgs[0],
       "synthetic: a 6,000 mm tall robot gets grid labels up to 6 m")

    ok(not errors and not fails, "scale panel: wiring, stylesheet, i18n, views and geometry",
       "; ".join(errors[:5] or fails[:5]))
    return errors + [f for f in fails if f not in errors], info


def main():
    errors, info = check(ROOT)
    print("\n%s  (%s)" % ("all checks passed" if not errors else "%d problem(s)" % len(errors),
                          ", ".join("%s=%s" % kv for kv in sorted(info.items()))))
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
