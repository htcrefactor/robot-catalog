#!/usr/bin/env python3
"""Build the robotics data flywheel page (issue #234).

Two static pages, generated from data/flywheel.json:

  flywheel.html      English
  flywheel.ko.html   Korean

The page describes seven approaches to building a robotics data flywheel with one template each
(definition, how it differs, key characteristics, flywheel construction, pros, cons, sourced facts
and industry examples), a comparison table built from the same entries, a composed-flywheel
diagram, an industry player map, open questions and references.

Nothing on the page scores or ranks a company or a robot. Every player entry and fact links to a
primary source; figures a company states about itself are marked as its claim in the data.

The output is deterministic, so scripts/validate.py can compare the pages with a fresh build.
Run after editing data/flywheel.json, then scripts/build_sitemap.py and scripts/build_llms.py.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_usecases as uc  # shared helpers: the i18n table and escaping

ROOT = uc.ROOT
BASE = uc.BASE
DATA = os.path.join(ROOT, "data", "flywheel.json")
esc = uc.esc

TEMPLATE = ["definition", "differs", "characteristics", "flywheel", "pros", "cons", "facts"]
FLY_KEYS = ["source", "labeling", "training", "deployment", "metrics"]
REQUIRED_I18N = ["nav_flywheel", "fw_toc", "fw_compare_h", "fw_compare_sub", "fw_approach", "fw_def",
                 "fw_differs", "fw_chars", "fw_fly", "fw_fly_source", "fw_fly_labeling", "fw_fly_training",
                 "fw_fly_deployment", "fw_fly_metrics", "fw_pros", "fw_cons", "fw_facts", "fw_examples",
                 "fw_compose_h", "fw_players_h", "fw_players_sub", "fw_company", "fw_approaches",
                 "fw_evidence", "fw_date", "fw_source", "fw_paper", "fw_company_stated", "fw_open_h",
                 "fw_refs_h", "fw_checked", "fw_en_only", "fw_diagram_alt", "fw_loop_deploy",
                 "fw_loop_data", "fw_loop_model", "fw_loop_better"]


def page_file(lang):
    return "flywheel.ko.html" if lang == "ko" else "flywheel.html"


def page_url(lang):
    return BASE + page_file(lang)


def load():
    return json.load(open(DATA, encoding="utf-8"))


def tx(v, lang):
    return v[lang] if isinstance(v, dict) and lang in v else v


def head_html(lang, title, desc, jsonld):
    alt = "".join('<link rel="alternate" hreflang="%s" href="%s">' % (c, esc(u)) for c, u in
                  (("en", page_url("en")), ("ko", page_url("ko")), ("x-default", page_url("en"))))
    return (
        '<!doctype html><html lang="%s"><head>'
        '<script async src="https://www.googletagmanager.com/gtm.js?id=GTM-N5QZLXVX"></script>'
        '<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}'
        "gtag('js',new Date());</script>"
        '<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        '<link rel="stylesheet" href="assets/style.css">'
        '<link rel="alternate" type="application/atom+xml" title="Robot Catalog changes" href="feed.xml">'
        '%s<script src="assets/i18n.js"></script><script src="assets/app.js"></script>'
        '<meta name="description" content="%s"><title>%s — Robot Catalog</title>'
        '<link rel="canonical" href="%s">'
        '<meta property="og:type" content="article"><meta property="og:site_name" content="Robot Catalog">'
        '<meta property="og:title" content="%s — Robot Catalog"><meta property="og:description" content="%s">'
        '<meta property="og:url" content="%s"><meta name="twitter:card" content="summary">'
        '<script type="application/ld+json">%s</script>'
        '<style>.fwtbl{width:100%%;border-collapse:collapse}.fwtbl th,.fwtbl td{border-bottom:1px solid var(--line,#ddd);'
        'padding:6px 8px;text-align:left;vertical-align:top}.fwwrap{overflow-x:auto}.fwsec{margin:28px 0}'
        '.fwgrid{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:12px}'
        '.fwtag{display:inline-block;padding:1px 6px;margin:1px;border-radius:8px;border:1px solid var(--line,#ccc);font-size:12px}'
        '.fwsvg{max-width:720px;width:100%%;height:auto}.fwsvg text{fill:currentColor;font:13px sans-serif}'
        '.fwsvg rect{fill:none;stroke:currentColor;stroke-width:1.2}.fwsvg path{fill:none;stroke:currentColor;stroke-width:1.2}</style>'
        "</head>\n" % (lang, alt, esc(desc), esc(title), esc(page_url(lang)), esc(title), esc(desc),
                       esc(page_url(lang)), json.dumps(jsonld, ensure_ascii=False, separators=(",", ":"))))


def ul(items, lang):
    return "<ul>%s</ul>" % "".join("<li>%s</li>" % esc(tx(i, lang)) for i in items)


def link(url, text):
    return '<a href="%s" target="_blank" rel="noopener">%s</a>' % (esc(url), esc(text))


def diagram(d, T_, lang):
    names = {a["id"]: tx(a["name"], lang) for a in d["approaches"]}
    loop = [T_("fw_loop_deploy"), T_("fw_loop_data"), T_("fw_loop_model"), T_("fw_loop_better")]
    # The loop: deploy -> collect -> train -> better robot -> deploy, clockwise, with arrowheads.
    # Each approach is a label joined by a dashed line to the step it feeds.
    W, H = 200, 44
    pos = [(330, 40), (570, 170), (330, 300), (90, 170)]
    out = ['<svg class="fwsvg" viewBox="0 0 1000 420" role="img" aria-label="%s">' % esc(T_("fw_diagram_alt")),
           '<defs><marker id="fwa" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
           'orient="auto"><path d="M0 0L10 5L0 10z" style="fill:currentColor;stroke:none"/></marker></defs>']
    for (x, y), lab in zip(pos, loop):
        out.append('<rect x="%d" y="%d" width="%d" height="%d" rx="10"/>'
                   '<text x="%d" y="%d" text-anchor="middle">%s</text>' % (x, y, W, H, x + W // 2, y + 27, esc(lab)))
    for a in ('M530 62 Q650 80 670 166', 'M670 214 Q650 300 534 322', 'M330 322 Q210 300 190 218',
              'M190 166 Q210 80 326 62'):
        out.append('<path d="%s" marker-end="url(#fwa)"/>' % a)
    # (approach, label x, label y, anchor, line from (x1, y1) to (x2, y2))
    feeds = [("teleop", 784, 158, "start", 780, 154, 770, 184), ("human_demo", 784, 196, "start", 780, 192, 770, 192),
             ("shadow", 784, 234, "start", 780, 230, 770, 200), ("active", 640, 26, "middle", 640, 32, 640, 96),
             ("foundation", 430, 252, "middle", 430, 258, 430, 296), ("sim2real", 250, 392, "middle", 270, 378, 380, 344),
             ("web_pretrain", 620, 392, "middle", 600, 378, 480, 344)]
    for k, x, y, anchor, x1, y1, x2, y2 in feeds:
        out.append('<path d="M%d %d L%d %d" stroke-dasharray="4 3"/>' % (x1, y1, x2, y2))
        out.append('<text x="%d" y="%d" text-anchor="%s" font-size="12">%s</text>' % (x, y, anchor, esc(names[k])))
    out.append("</svg>")
    return "".join(out)


def render_page(lang, d, strings):
    T_ = uc.T(strings, lang)
    P = d["page"]
    title, desc = tx(P["title"], lang), tx(P["meta"], lang)
    names = {a["id"]: tx(a["name"], lang) for a in d["approaches"]}
    jsonld = {"@context": "https://schema.org", "@type": "TechArticle", "@id": page_url(lang) + "#article",
              "headline": title, "description": desc, "url": page_url(lang), "inLanguage": lang,
              "dateModified": d["checked"],
              "isPartOf": {"@type": "WebSite", "name": "Robot Catalog", "url": BASE}}
    o = [head_html(lang, title, desc, jsonld)]
    o.append('<body><script>LANG="%s";document.documentElement.lang="%s";function setLang(l){location.href=l==="ko"?'
             '"flywheel.ko.html":"flywheel.html";}nav("flywheel.html");</script>\n<main>\n' % (lang, lang))
    o.append("<h1>%s</h1>\n<p>%s</p>\n<p class=\"small muted\">%s %s</p>\n"
             % (esc(title), esc(tx(P["intro"], lang)), esc(tx(P["note"], lang)),
                esc(T_("fw_checked", {"d": d["checked"]}))))
    # Contents
    toc = [("compare", T_("fw_compare_h"))] + [(a["id"], names[a["id"]]) for a in d["approaches"]] + \
          [("compose", T_("fw_compose_h")), ("players", T_("fw_players_h")), ("open", T_("fw_open_h")),
           ("refs", T_("fw_refs_h"))]
    o.append('<nav class="panel small"><b>%s</b> %s</nav>\n' % (esc(T_("fw_toc")), " · ".join(
        '<a href="%s#%s">%s</a>' % (page_file(lang), k, esc(v)) for k, v in toc)))
    # Comparison table
    o.append('<section class="fwsec" id="compare"><h2>%s</h2><p class="small muted">%s</p><div class="fwwrap">'
             '<table class="fwtbl small"><thead><tr><th>%s</th>%s</tr></thead><tbody>'
             % (esc(T_("fw_compare_h")), esc(T_("fw_compare_sub")), esc(T_("fw_approach")),
                "".join("<th>%s</th>" % esc(tx(x["label"], lang)) for x in d["dimensions"])))
    for a in d["approaches"]:
        o.append('<tr><th><a href="%s#%s">%s</a></th>%s</tr>' % (page_file(lang), a["id"], esc(names[a["id"]]), "".join(
            "<td>%s</td>" % esc(tx(a["compare"][x["id"]], lang)) for x in d["dimensions"])))
    o.append("</tbody></table></div></section>\n")
    # Approach sections
    for i, a in enumerate(d["approaches"], 1):
        f = a["flywheel"]
        ex = [p for p in d["players"] if a["id"] in p["approaches"]]
        o.append('<section class="fwsec panel" id="%s"><h2>%d. %s</h2>' % (a["id"], i, esc(names[a["id"]])))
        o.append("<p><b>%s</b> %s</p>" % (esc(T_("fw_def")), esc(tx(a["definition"], lang))))
        o.append("<p><b>%s</b> %s</p>" % (esc(T_("fw_differs")), esc(tx(a["differs"], lang))))
        o.append("<h3>%s</h3>%s" % (esc(T_("fw_chars")), ul(a["characteristics"], lang)))
        o.append('<h3>%s</h3><table class="fwtbl small"><tbody>%s</tbody></table>' % (esc(T_("fw_fly")), "".join(
            "<tr><th>%s</th><td>%s</td></tr>" % (esc(T_("fw_fly_" + k)), esc(tx(f[k], lang))) for k in FLY_KEYS)))
        o.append('<div class="fwgrid"><div><h3>%s</h3>%s</div><div><h3>%s</h3>%s</div></div>'
                 % (esc(T_("fw_pros")), ul(a["pros"], lang), esc(T_("fw_cons")), ul(a["cons"], lang)))
        o.append("<h3>%s</h3>%s<ul class=\"small\">%s</ul>" % (
            esc(T_("fw_facts")), ('<p class="small muted">%s</p>' % esc(T_("fw_en_only"))) if lang != "en" else "",
            "".join("<li>%s %s%s</li>" % (esc(x["fact"]), link(x["url"], T_("fw_source")),
                                         (" · " + link(x["url_2"], T_("fw_source"))) if x.get("url_2") else "")
                    for x in a["facts"])))
        o.append("<h3>%s</h3><p class=\"small\">%s</p></section>\n" % (esc(T_("fw_examples")), " · ".join(
            link(p["url"], p["company"]) for p in ex)))
    # Composed flywheel
    o.append('<section class="fwsec" id="compose"><h2>%s</h2><p>%s</p>%s</section>\n'
             % (esc(T_("fw_compose_h")), esc(tx(P["compose"], lang)), diagram(d, T_, lang)))
    # Player map
    o.append('<section class="fwsec" id="players"><h2>%s</h2><p class="small muted">%s</p>%s<div class="fwwrap">'
             '<table class="fwtbl small"><thead><tr><th>%s</th><th>%s</th><th>%s</th><th>%s</th></tr></thead><tbody>'
             % (esc(T_("fw_players_h")), esc(T_("fw_players_sub")),
                ('<p class="small muted">%s</p>' % esc(T_("fw_en_only"))) if lang != "en" else "",
                esc(T_("fw_company")), esc(T_("fw_approaches")), esc(T_("fw_evidence")), esc(T_("fw_date"))))
    for p in sorted(d["players"], key=lambda p: p["company"].lower()):
        kind = T_("fw_paper") if p["claim_type"] == "paper" else T_("fw_company_stated")
        o.append("<tr><td>%s</td><td>%s</td><td>%s %s <span class=\"muted\">(%s)</span></td><td>%s</td></tr>" % (
            esc(p["company"]), "".join('<span class="fwtag">%s</span>' % esc(names[k]) for k in p["approaches"]),
            esc(p["evidence"]), link(p["url"], T_("fw_source")), esc(kind), esc(p["date"])))
    o.append("</tbody></table></div></section>\n")
    o.append('<section class="fwsec" id="open"><h2>%s</h2>%s</section>\n' % (esc(T_("fw_open_h")), ul(P["open"], lang)))
    o.append('<section class="fwsec" id="refs"><h2>%s</h2><ol class="small">%s</ol></section>\n' % (
        esc(T_("fw_refs_h")), "".join("<li>%s, %s (%s). %s</li>" % (
            esc(r["authors_or_org"]), link(r["url"], r["title"]), esc(r["year"]),
            "".join('<span class="fwtag">%s</span>' % esc(names[k]) for k in r["approaches"]))
            for r in d["references"])))
    o.append('</main>\n<script>document.write(footer({}))</script>\n</body></html>\n')
    return "".join(o)


def check(d, strings=None):
    err = []
    ids = [a["id"] for a in d.get("approaches", [])]
    dims = [x["id"] for x in d.get("dimensions", [])]
    for a in d.get("approaches", []):
        for k in TEMPLATE + ["name", "compare"]:
            if not a.get(k):
                err.append("data/flywheel.json: approach %s has no %s" % (a.get("id"), k))
        for k in FLY_KEYS:
            if not (a.get("flywheel") or {}).get(k):
                err.append("data/flywheel.json: approach %s flywheel has no %s" % (a.get("id"), k))
        for k in dims:
            if not (a.get("compare") or {}).get(k):
                err.append("data/flywheel.json: approach %s has no comparison cell %s" % (a.get("id"), k))
        for x in a.get("facts", []):
            if not str(x.get("url", "")).startswith(("https://", "http://")):
                err.append("data/flywheel.json: a fact of %s has no source URL" % a.get("id"))

        def walk(v, path):
            if isinstance(v, dict) and set(v) & {"en", "ko"}:
                if not v.get("en") or not v.get("ko"):
                    err.append("data/flywheel.json: %s lacks EN or KO text" % path)
            elif isinstance(v, dict):
                for kk, vv in v.items():
                    walk(vv, path + "." + kk)
            elif isinstance(v, list):
                for n, vv in enumerate(v):
                    walk(vv, "%s[%d]" % (path, n))
        walk({k: v for k, v in a.items() if k != "facts"}, a.get("id", "?"))
    for p in d.get("players", []):
        if not str(p.get("url", "")).startswith(("https://", "http://")) or not p.get("date"):
            err.append("data/flywheel.json: player %s lacks a source URL or date" % p.get("company"))
        for k in p.get("approaches", []):
            if k not in ids:
                err.append("data/flywheel.json: player %s names unknown approach %s" % (p.get("company"), k))
    for a in ids:
        if not any(a in p.get("approaches", []) for p in d.get("players", [])):
            err.append("data/flywheel.json: approach %s has no industry example" % a)
    if strings:
        for lang in ("en", "ko"):
            for k in REQUIRED_I18N:
                if k not in strings[lang]:
                    err.append("assets/i18n.js: %s is missing %s" % (lang, k))
    return err


def main():
    d = load()
    strings, _ = uc.load_strings()
    err = check(d, strings)
    if err:
        print("\n".join(err))
        sys.exit(1)
    for lang in ("en", "ko"):
        with open(os.path.join(ROOT, page_file(lang)), "w", encoding="utf-8") as fh:
            fh.write(render_page(lang, d, strings))
        print("wrote", page_file(lang))


if __name__ == "__main__":
    main()
