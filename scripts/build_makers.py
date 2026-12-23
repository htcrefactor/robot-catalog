#!/usr/bin/env python3
"""Build the maker profile pages (issue #174).

Every manufacturer in the catalog becomes one static page per language, like the use-case pages:

  maker/<slug>.html      English
  maker/<slug>.ko.html   Korean

plus the two index pages maker/index.html and maker/index.ko.html, which list every maker with its
model count.

A maker page holds only what the records already carry: the maker name (and manufacturer_ko), the
countries its records state, the number of models, the models themselves with their category,
status, release year and published price, the Korean sales channels the records list, and the
official page URL each record states. No field is filled in, no site URL is invented, and makers are
never scored or ranked: the model list is alphabetical by name and the maker index is alphabetical
by maker name (a count is printed beside each name, never used as an order).

Every maker gets its own page (issue #215: all brands and companies, not only those with 2+
models). When `data/makers/<slug>.json` exists (see data/makers/SCHEMA.md) the page opens with the
company's **Overview** and **Products & services** sections, and the Organization JSON-LD is
enriched from it; a maker without a profile shows "Profile not written yet" and still lists its
catalog models. The index (`maker/index.html`) offers a search box, A-Z jump links and shows
country and model count per row.

Every UI string comes from assets/i18n.js in both languages, so the two languages stay symmetric.
The output is deterministic: re-running on unchanged input produces byte-identical files, which is
what scripts/validate.py compares against.

Run after scripts/merge.py and before scripts/build_sitemap.py and scripts/build_llms.py (which list
these pages), whenever data/robots.json changes.
"""
import html
import json
import os
import re
import sys
from urllib.parse import quote

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_usecases as uc  # shared helpers: i18n table, number/price formatting, escaping
import brand_profiles as bp

ROOT = uc.ROOT
BASE = uc.BASE
OUT_DIR = os.path.join(ROOT, "maker")

# Every maker gets a brand page (issue #215; issue #174 had kept pages to makers with 2+ models).
MIN_MODELS = 1

# Keys the pages need from assets/i18n.js, in both languages.
REQUIRED_I18N = ["nav_makers", "mk_n", "mk_models_word", "mk_models_h", "mk_models_sub",
                 "mk_official_col", "mk_kr_h", "mk_kr_sub", "mk_also_label", "mk_index_title",
                 "mk_index_sub", "mk_index_col", "mk_all",
                 "mk_note", "mk_kr_none", "robot", "category", "col_status", "released",
                 "uc_col_price", "col_maker", "robots", "categories", "pv_unconfirmed",
                 "pv_unconfirmed_t", "pv_unchecked_t", "kr_channel_direct",
                 "kr_channel_distributor", "kr_channel_reseller", "uc_unconf", "updated",
                 "footer", "brand", "col_country",
                 "mk_feed_title", "mk_follow_h", "mk_follow_sub", "mk_follow_copy",
                 "mk_follow_copied", "mk_follow_note",
                 # brand profile + index (issue #215)
                 "mk_ov_h", "mk_founded", "mk_hq", "mk_parent", "mk_website", "mk_legal_name",
                 "mk_profile_none", "mk_profile_none_sub", "mk_ps_h", "mk_ps_sub", "mk_ps_none", "mk_ps_catalog",
                 "mk_sources", "mk_checked", "mk_kind_robot", "mk_kind_software", "mk_kind_service",
                 "mk_kind_component", "mk_kind_other", "mk_index_search", "mk_index_az",
                 "mk_index_nomatch", "mk_index_shown", "mk_index_brand", "mk_index_country",
                 "mk_index_other"]

esc = uc.esc
num_text = uc.num_text


def maker_slug(name):
    """The maker name as a file name: lowercased, every run of other characters turned into one
    hyphen. assets/app.js uses the same rule (makerSlug) to link a robot page to this page."""
    return re.sub(r"^-+|-+$", "", re.sub(r"[^a-z0-9]+", "-", str(name or "").lower()))


def maker_entries(robots):
    """One entry per manufacturer name, in alphabetical order, with the models it holds.

    `slug` is set for every maker (issue #215). Two names that slugify the same (a spelling
    difference such as "UBTECH Robotics" / "UBTech Robotics") keep their own page: the name that
    sorts later gets a "-2" suffix, in the same order assets/app.js and build_api.py use.
    """
    groups = {}
    for r in robots:
        name = r.get("manufacturer")
        if not name:
            continue
        groups.setdefault(name, []).append(r)
    entries = []
    for name in sorted(groups):
        rows = sorted(groups[name], key=lambda r: ((r.get("name") or "").casefold(),
                                                   r.get("id") or ""))
        entries.append({"name": name, "robots": rows, "count": len(rows),
                        "base": maker_slug(name), "slug": None})
    used = set()
    for e in entries:
        if e["count"] < MIN_MODELS:
            continue
        slug = e["base"]
        if slug in used:
            n = 2
            while "%s-%d" % (slug, n) in used:
                n += 1
            slug = "%s-%d" % (slug, n)
        used.add(slug)
        e["slug"] = slug
    return entries


def page_file(slug, lang):
    return slug + (".ko" if lang == "ko" else "") + ".html"


def page_url(slug, lang):
    return BASE + "maker/" + page_file(slug, lang)


def entry_link(e, lang):
    """Where a maker's name links to: its profile page, or the page of its one model."""
    if e["slug"]:
        return "maker/" + page_file(e["slug"], lang)
    return "robot.html?id=" + quote(e["robots"][0].get("id") or "")


def maker_name(e, lang):
    """The name a page shows: the maker name, or its Korean name on the KO page when recorded."""
    if lang == "ko":
        for r in e["robots"]:
            if r.get("manufacturer_ko"):
                return r["manufacturer_ko"]
    return e["name"]


def name_sub(e, lang):
    """The other name, printed small beside the title (the Korean name on the EN page, and the maker
    name itself on the KO page only when a Korean name is shown as the title)."""
    sub = e["name"] if lang == "ko" else ""
    if lang == "en":
        for r in e["robots"]:
            if r.get("manufacturer_ko"):
                sub = r["manufacturer_ko"]
                break
    return "" if sub == maker_name(e, lang) else sub


def countries(rows):
    """The countries the maker's records state, most often recorded first (a count order, never a
    ranking), with ties alphabetical. Nothing is inferred when a record states none."""
    seen = {}
    for r in rows:
        c = r.get("country")
        if c:
            seen[c] = seen.get(c, 0) + 1
    return [c for c in sorted(seen, key=lambda c: (-seen[c], c))]


def distributors(rows):
    """The Korean sales channels the maker's records list, deduplicated by name and URL."""
    out, seen = [], set()
    for r in rows:
        for d in (r.get("kr_distributors") or []):
            if not isinstance(d, dict):
                continue
            key = (d.get("name") or "", d.get("url") or "")
            if key in seen:
                continue
            seen.add(key)
            out.append(d)
    return sorted(out, key=lambda d: ((d.get("name") or "").casefold(), d.get("url") or ""))


def categories(rows, value_ko, lang):
    cats = []
    for r in rows:
        c = r.get("category")
        if c and c not in cats:
            cats.append(c)
    cats.sort()
    return [value_ko.get(c, c) if lang == "ko" else c for c in cats]


def short_url(u):
    s = re.sub(r"^https?://(www\.)?", "", str(u or ""))
    return s if len(s) <= 58 else s[:55] + "…"


def head_html(lang, title, desc, canonical, alternates, jsonld, atom="feed.xml",
              atom_title="Robot Catalog changes"):
    """The page head. `jsonld` is one block or a list of them (a maker page carries an Organization
    and an ItemList, issue #183); each becomes its own <script type="application/ld+json">.
    `atom` is the page's Atom alternate: the maker's own feed on a maker page (issue #203)."""
    alt = "".join('<link rel="alternate" hreflang="%s" href="%s">' % (code, esc(url))
                  for code, url in alternates)
    nodes = jsonld if isinstance(jsonld, list) else ([jsonld] if jsonld else [])
    ld = "".join('<script type="application/ld+json">%s</script>'
                 % json.dumps(node, ensure_ascii=False, separators=(",", ":")) for node in nodes)
    return (
        '<!doctype html><html lang="%s"><head>'
        '<script async src="https://www.googletagmanager.com/gtm.js?id=GTM-N5QZLXVX"></script>'
        '<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}'
        "gtag('js',new Date());</script>"
        '<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        '<base href="../">'
        '<link rel="stylesheet" href="assets/style.css">'
        '<link rel="alternate" type="application/atom+xml" title="%s" href="%s">'
        "%s"
        '<script src="assets/i18n.js"></script><script src="assets/app.js"></script>'
        '<script src="assets/price.js"></script>'
        '<meta name="description" content="%s"><title>%s</title>'
        '<link rel="canonical" href="%s">'
        '<meta property="og:type" content="website"><meta property="og:site_name" content="Robot Catalog">'
        '<meta property="og:title" content="%s"><meta property="og:description" content="%s">'
        '<meta property="og:url" content="%s"><meta name="twitter:card" content="summary">'
        "%s</head>\n" % (lang, esc(atom_title), esc(atom), alt, esc(desc), esc(title), esc(canonical),
                         esc(title), esc(desc), esc(canonical), ld))


def body_open(lang, sibling):
    """Switch the header to this page's language, and make its language toggle open the sibling."""
    return ('<body><script>LANG="%s";document.documentElement.lang="%s";'
            'function setLang(l){location.href=l==="ko"?"maker/%s.ko.html":"maker/%s.html";}'
            'nav("maker/index.html");</script>\n' % (lang, lang, sibling, sibling))


def foot_html(meta):
    return ('</main><div id="foot"></div>\n'
            '<script>document.getElementById("foot").innerHTML=footer({updated:"%s"});</script>\n'
            '</body></html>\n' % esc(meta.get("updated") or ""))


def row_html(r, T_, value_ko):
    name = esc(r.get("name") or r.get("id"))
    cell = '<a href="robot.html?id=%s">%s</a>' % (esc(quote(r.get("id") or "")), name)
    if r.get("name_ko"):
        cell += '<div class="small muted">%s</div>' % esc(r["name_ko"])
    if r.get("verification") != "official":
        why = T_("pv_unconfirmed_t") if r.get("verification") == "unconfirmed" else T_("pv_unchecked_t")
        cell += ' <span class="pv unconfirmed" title="%s">%s</span>' % (esc(why), esc(T_("pv_unconfirmed")))
    cat = r.get("category") or ""
    cat = value_ko.get(cat, cat) if T_.lang == "ko" else cat
    status = r.get("status") or ""
    status = value_ko.get(status, status) if T_.lang == "ko" else status
    year = str(int(r["release_year"])) if r.get("release_year") is not None else "—"
    official = r.get("official_url")
    link = ('<a href="%s" target="_blank" rel="noopener" title="%s">%s</a>'
            % (esc(official), esc(official), esc(short_url(official)))) if official else "—"
    return ('<tr><td>%s</td><td>%s</td><td>%s</td><td class="num">%s</td><td>%s</td><td>%s</td></tr>'
            % (cell, esc(cat or "—"), esc(status or "—"), year, esc(uc.price_text(r, T_)), link))


def meta_description(e, lang, T_, value_ko, cats):
    name = maker_name(e, lang)
    head = "%s — %s" % (name, T_("mk_n", {"n": e["count"]}))
    text = "%s. %s" % (head, " · ".join(cats)) if cats else head
    text += " — Robot Catalog"
    if len(text) > 158:
        text = text[:157].rsplit(" ", 1)[0].rstrip(",;·") + "…"
    return text


KIND_KEYS = {"robot": "mk_kind_robot", "software": "mk_kind_software", "service": "mk_kind_service",
             "component": "mk_kind_component", "other": "mk_kind_other"}


def letter_of(name):
    """The A-Z jump heading a brand belongs under (anything not starting with a Latin letter is
    'other'). An index grouping, never an order of preference."""
    c = (name or "").strip()[:1].upper()
    return c if "A" <= c <= "Z" else "other"


def org_jsonld(e, sub, cols, url, lang, profile=None):
    """The Organization node. With a brand profile it is enriched with foundingDate, address
    (city/country), url, description (the overview in this language) and sameAs (the website)."""
    jsonld = {"@context": "https://schema.org", "@type": "Organization",
              "@id": url + "#organization", "name": e["name"], "mainEntityOfPage": url,
              "inLanguage": lang}
    if sub and sub != e["name"]:
        jsonld["alternateName"] = sub
    if profile:
        if profile.get("founded"):
            jsonld["foundingDate"] = str(profile["founded"])
        addr = {}
        if profile.get("hq_city"):
            addr["addressLocality"] = profile["hq_city"]
        country = profile.get("hq_country") or (cols[0] if len(cols) == 1 else None)
        if country:
            addr["addressCountry"] = country
        if addr:
            node = {"@type": "PostalAddress"}
            node.update(addr)
            jsonld["address"] = node
        if profile.get("website"):
            jsonld["url"] = profile["website"]
            jsonld["sameAs"] = profile["website"]
        ov = (profile.get("overview") or {}).get(lang)
        if ov:
            jsonld["description"] = ov
    elif len(cols) == 1:
        jsonld["address"] = {"@type": "PostalAddress", "addressCountry": cols[0]}
    return jsonld


def overview_html(profile, lang, T_):
    """The Overview panel: company facts and overview text from the profile, or the placeholder
    for a maker whose profile has not been written yet (issue #215)."""
    out = ['<div class="panel"><h2>%s</h2>\n' % esc(T_("mk_ov_h"))]
    if not profile:
        out.append('<p class="muted"><b>%s</b> %s</p>\n</div>\n'
                   % (esc(T_("mk_profile_none")), esc(T_("mk_profile_none_sub"))))
        return "".join(out)
    facts = []
    if profile.get("legal_name"):
        facts.append((T_("mk_legal_name"), esc(profile["legal_name"])))
    if profile.get("founded"):
        facts.append((T_("mk_founded"), esc(str(profile["founded"]))))
    hq = ", ".join(x for x in (profile.get("hq_city"), profile.get("hq_country")) if x)
    if hq:
        facts.append((T_("mk_hq"), esc(hq)))
    if profile.get("parent"):
        facts.append((T_("mk_parent"), esc(profile["parent"])))
    if profile.get("website"):
        w = profile["website"]
        facts.append((T_("mk_website"),
                      '<a href="%s" target="_blank" rel="noopener">%s</a>' % (esc(w), esc(short_url(w)))))
    if facts:
        out.append('<ul class="small">%s</ul>\n'
                   % "".join('<li><span class="muted">%s:</span> %s</li>' % (esc(k), v) for k, v in facts))
    ov = (profile.get("overview") or {}).get(lang)
    if ov:
        out.append('<p>%s</p>\n' % esc(ov))
    srcs = profile.get("sources") or []
    if srcs:
        links = " · ".join('<a href="%s" target="_blank" rel="noopener">%s</a>' % (esc(u), esc(short_url(u)))
                           for u in srcs)
        out.append('<p class="small muted">%s: %s</p>\n' % (esc(T_("mk_sources")), links))
    if profile.get("checked"):
        out.append('<p class="small muted">%s</p>\n' % esc(T_("mk_checked", {"d": profile["checked"]})))
    out.append('</div>\n')
    return "".join(out)


def products_html(profile, lang, T_):
    """The Products & services panel, grouped by kind in the schema's vocabulary order (an order,
    never a ranking). A catalog item links to robot.html?id=<in_catalog_id>."""
    out = ['<div class="panel"><h2>%s</h2>\n<p class="small muted">%s</p>\n'
           % (esc(T_("mk_ps_h")), esc(T_("mk_ps_sub")))]
    items = (profile or {}).get("products_services") or []
    if not items:
        out.append('<p class="small muted">%s</p>\n</div>\n' % esc(T_("mk_ps_none")))
        return "".join(out)
    for kind in bp.KINDS:
        group = [p for p in items if isinstance(p, dict) and p.get("kind") == kind]
        if not group:
            continue
        out.append('<h3>%s <span class="muted small">%d</span></h3>\n<ul class="small">\n'
                   % (esc(T_(KIND_KEYS[kind])), len(group)))
        for p in group:
            name = esc(p.get("name") or "")
            cid = p.get("in_catalog_id")
            extra = ""
            if cid:
                link = '<a href="robot.html?id=%s">%s</a>' % (esc(quote(cid)), name)
                extra = ' <span class="muted small">· %s</span>' % esc(T_("mk_ps_catalog"))
                if p.get("url"):
                    extra += ' <a class="small" href="%s" target="_blank" rel="noopener">↗</a>' % esc(p["url"])
            elif p.get("url"):
                link = '<a href="%s" target="_blank" rel="noopener">%s ↗</a>' % (esc(p["url"]), name)
            else:
                link = name
            summary = (p.get("summary") or {}).get(lang) or ""
            out.append('<li>%s%s<div class="small muted">%s</div></li>\n' % (link, extra, esc(summary)))
        out.append('</ul>\n')
    out.append('</div>\n')
    return "".join(out)


def render_page(e, entries, meta, strings, value_ko, lang, profile=None):
    T_ = uc.T(strings, lang)
    if not isinstance(profile, dict):
        profile = None
    name = maker_name(e, lang)
    sub = name_sub(e, lang)
    rows = e["robots"]
    cats = categories(rows, value_ko, lang)
    cols = countries(rows)
    dists = distributors(rows)
    url = page_url(e["slug"], lang)
    alternates = [("en", page_url(e["slug"], "en")), ("ko", page_url(e["slug"], "ko")),
                  ("x-default", page_url(e["slug"], "en"))]
    desc = meta_description(e, lang, T_, value_ko, cats)

    jsonld = org_jsonld(e, sub, cols, url, lang, profile)

    # The maker's models as one ItemList (issue #183): the same models the table below lists, in the
    # same alphabetical order, each linking to its robot page. A position here is list order, never a
    # ranking: no model is scored, and the page says the order is alphabetical.
    models = {"@context": "https://schema.org", "@type": "ItemList", "@id": url + "#models",
              "name": "%s — %s" % (name, T_("mk_n", {"n": e["count"]})), "url": url,
              "inLanguage": lang,
              "numberOfItems": e["count"],
              "itemListOrder": "https://schema.org/ItemListOrderAscending",
              "itemListElement": [
                  {"@type": "ListItem", "position": i + 1,
                   "url": BASE + "robot.html?id=" + quote(r.get("id") or ""),
                   "name": "%s — %s" % ((r.get("name_ko") or r.get("name") or r.get("id"))
                                        if lang == "ko" else (r.get("name") or r.get("id")),
                                        maker_name(e, lang))}
                  for i, r in enumerate(rows)]}

    out = [head_html(lang, name + " — Robot Catalog", desc, url, alternates, [jsonld, models],
                     atom="feeds/maker/%s.xml" % e["slug"],
                     atom_title=T_("mk_feed_title", {"maker": name})),
           body_open(lang, e["slug"])]
    out.append("<main>\n")
    out.append('<p class="small"><a href="maker/index%s.html">%s</a></p>\n'
               % (".ko" if lang == "ko" else "", esc(T_("mk_all"))))
    out.append("<h1>%s%s</h1>\n" % (esc(name),
                                   (' <span class="muted" style="font-size:.6em;letter-spacing:0">%s</span>'
                                    % esc(sub)) if sub else ""))
    if cols:
        shown = [value_ko.get(c, c) if lang == "ko" else c for c in cols]
        out.append('<p class="muted">%s</p>\n' % esc(" · ".join(shown)))
    out.append('<div class="stats"><div><b>%d</b><span>%s</span></div><div><b>%d</b><span>%s</span></div>%s</div>\n'
               % (e["count"], esc(T_("mk_models_word")), len(cats), esc(T_("categories")),
                  ('<div><b>%d</b><span>%s</span></div>' % (len(dists), esc(T_("mk_kr_h")))) if dists else ""))
    alts = [x for x in entries if x["base"] == e["base"] and x["name"] != e["name"]]
    if alts:
        links = ", ".join('<a href="%s">%s</a> (%d)' % (esc(entry_link(x, lang)), esc(maker_name(x, lang)), x["count"])
                          for x in alts)
        out.append('<p class="small muted">%s %s</p>\n' % (esc(T_("mk_also_label")), links))
    # Brand profile sections first (issue #215): Overview, then Products & services.
    out.append(overview_html(profile, lang, T_))
    out.append(products_html(profile, lang, T_))
    # Follow row (issue #203): the maker's Atom feed URL with a copy button.
    feed_url = BASE + "feeds/maker/%s.xml" % e["slug"]
    out.append('<div class="panel follow"><h2>%s</h2><p class="small muted">%s</p>'
               '<p class="followrow"><a href="%s" type="application/atom+xml">%s</a>'
               '<button type="button" class="btn" id="feedCopy" data-url="%s" data-i18n="mk_follow_copy">'
               '%s</button></p><p class="small muted">%s</p></div>\n'
               % (esc(T_("mk_follow_h")), esc(T_("mk_follow_sub")), esc(feed_url), esc(feed_url),
                  esc(feed_url), esc(T_("mk_follow_copy")), esc(T_("mk_follow_note"))))
    out.append("<h2>%s</h2>\n<p class=\"small muted\">%s</p>\n"
               % (esc(T_("mk_models_h")), esc(T_("mk_models_sub"))))
    out.append('<div class="tablewrap"><table class="use"><thead><tr><th>%s</th><th>%s</th><th>%s</th>'
               "<th>%s</th><th>%s</th><th>%s</th></tr></thead><tbody>%s</tbody></table></div>\n"
               % (esc(T_("robot")), esc(T_("category")), esc(T_("col_status")), esc(T_("released")),
                  esc(T_("uc_col_price")), esc(T_("mk_official_col")),
                  "".join(row_html(r, T_, value_ko) + "\n" for r in rows)))
    out.append('<p class="small muted">%s</p>\n' % esc(T_("mk_note")))
    out.append('<p class="small muted">%s</p>\n' % esc(T_("uc_unconf")))
    out.append("<h2>%s</h2>\n<p class=\"small muted\">%s</p>\n"
               % (esc(T_("mk_kr_h")), esc(T_("mk_kr_sub"))))
    if dists:
        kind = {"direct": "kr_channel_direct", "distributor": "kr_channel_distributor",
                "reseller": "kr_channel_reseller"}
        out.append('<ul class="small">%s</ul>\n'
                   % "".join('<li><a href="%s" target="_blank" rel="noopener">%s</a>%s</li>'
                             % (esc(d.get("url") or ""), esc(d.get("name") or ""),
                                (' <span class="muted">· %s</span>' % esc(T_(kind[d["kind"]])))
                                if d.get("kind") in kind else "")
                             for d in dists))
    else:
        out.append('<p class="small muted">%s</p>\n' % esc(T_("mk_kr_none")))
    out.append('<p class="small muted">%s</p>\n' % esc(T_("updated", {"d": meta.get("updated") or "—"})))
    out.append('<h2>%s</h2>\n<ul class="small"><li><a href="maker/index%s.html">%s</a></li></ul>\n'
               % (esc(T_("mk_all")), ".ko" if lang == "ko" else "", esc(T_("mk_index_title"))))
    out.append('<script>(function(){var b=document.getElementById("feedCopy");if(!b)return;'
               'b.addEventListener("click",async function(){var u=b.getAttribute("data-url");'
               'try{await navigator.clipboard.writeText(u);b.textContent=t("mk_follow_copied");'
               'setTimeout(function(){b.textContent=t("mk_follow_copy");},1500);}'
               'catch(e){window.prompt(t("mk_follow_copy"),u);}});})();</script>\n')
    out.append(foot_html(meta))
    return "".join(out)


def render_index(lang, entries, meta, strings, value_ko):
    T_ = uc.T(strings, lang)
    title = T_("mk_index_title")
    desc = "%s — %s. %s" % (title, T_("brand"), T_("mk_index_sub"))
    desc = desc[:157].rsplit(" ", 1)[0].rstrip(",;·") + "…" if len(desc) > 158 else desc
    url = BASE + "maker/index" + (".ko" if lang == "ko" else "") + ".html"
    self_name = "index" + (".ko" if lang == "ko" else "") + ".html"
    alternates = [("en", BASE + "maker/index.html"), ("ko", BASE + "maker/index.ko.html"),
                  ("x-default", BASE + "maker/index.html")]
    jsonld = {"@context": "https://schema.org", "@type": "CollectionPage", "name": title,
              "description": T_("mk_index_sub"), "url": url, "numberOfItems": len(entries)}
    out = [head_html(lang, title + " — Robot Catalog", desc, url, alternates, jsonld),
           body_open(lang, "index")]
    out.append("<main>\n<h1>%s</h1>\n<p class=\"muted\">%s</p>\n" % (esc(title), esc(T_("mk_index_sub"))))

    groups = {}
    for e in entries:
        groups.setdefault(letter_of(e["name"]), []).append(e)
    letters = sorted(k for k in groups if k != "other") + (["other"] if "other" in groups else [])

    # A-Z jump links (links carry maker/index...html so <base href="../"> resolves them to this page).
    az = "".join('<a href="maker/%s#az-%s">%s</a>'
                 % (self_name, k, esc(k if k != "other" else T_("mk_index_other"))) for k in letters)
    out.append('<nav class="aznav small" aria-label="%s">%s</nav>\n' % (esc(T_("mk_index_az")), az))
    # Search box: its placeholder string is its name (data-i18n-ph, issue #182).
    out.append('<p class="small"><input type="search" id="brandSearch" data-i18n-ph="mk_index_search" '
               'autocomplete="off"></p>\n')
    out.append('<p class="small muted" id="brandCount" aria-live="polite">%s</p>\n'
               % esc(T_("mk_index_shown", {"a": len(entries), "t": len(entries)})))

    for k in letters:
        group = groups[k]
        body = []
        for e in group:
            sub = name_sub(e, lang)
            where = countries(e["robots"])
            shown = [value_ko.get(c, c) if lang == "ko" else c for c in where]
            hay = " ".join(x for x in [e["name"], sub] + where + shown if x).lower()
            cell = '<a href="%s">%s</a>' % (esc(entry_link(e, lang)), esc(maker_name(e, lang)))
            if sub:
                cell += '<div class="small muted">%s</div>' % esc(sub)
            body.append('<tr data-search="%s"><td>%s</td><td>%s</td><td class="num">%d</td></tr>'
                        % (esc(hay), cell, esc(" · ".join(shown) or "—"), e["count"]))
        out.append('<section id="az-%s" data-letter="%s"><h2>%s <span class="muted small">%d</span></h2>\n'
                   '<div class="tablewrap"><table class="use"><thead><tr><th>%s</th><th>%s</th><th>%s</th></tr></thead>'
                   '<tbody>%s</tbody></table></div></section>\n'
                   % (k, k, esc(k if k != "other" else T_("mk_index_other")), len(group),
                      esc(T_("mk_index_brand")), esc(T_("mk_index_country")), esc(T_("mk_index_col")),
                      "".join(body)))
    out.append('<p class="small muted" id="brandNone" hidden>%s</p>\n' % esc(T_("mk_index_nomatch")))
    out.append('<p class="small muted">%s</p>\n' % esc(T_("mk_note")))
    out.append('<p class="small muted">%s</p>\n' % esc(T_("updated", {"d": meta.get("updated") or "—"})))
    other = "ko" if lang == "en" else "en"
    out.append('<h2>%s</h2>\n<ul class="small"><li><a href="%s">%s</a></li></ul>\n'
               % (esc(T_("mk_all")), esc("index" + (".ko" if other == "ko" else "") + ".html"),
                  esc(strings[other]["mk_index_title"])))
    out.append('<script>(function(){var q=document.getElementById("brandSearch");if(!q)return;'
               'var rows=[].slice.call(document.querySelectorAll("tr[data-search]"));'
               'var secs=[].slice.call(document.querySelectorAll("section[data-letter]"));'
               'var none=document.getElementById("brandNone");var cnt=document.getElementById("brandCount");'
               'function run(){var s=q.value.trim().toLowerCase(),shown=0;'
               'rows.forEach(function(r){var hit=!s||r.getAttribute("data-search").indexOf(s)>=0;'
               'r.style.display=hit?"":"none";if(hit)shown++;});'
               'secs.forEach(function(sec){var any=sec.querySelector("tr[data-search]:not([style*=\'none\'])");'
               'sec.style.display=any?"":"none";});'
               'if(none)none.hidden=shown>0;'
               'if(cnt)cnt.textContent=t("mk_index_shown",{a:shown,t:rows.length});}'
               'q.addEventListener("input",run);})();</script>\n')
    out.append(foot_html(meta))
    return "".join(out)


def check(robots, strings=None):
    """Everything wrong with the maker layer as data, as a list of messages. Used by
    scripts/validate.py so CI fails on a broken slug, a maker page that cannot be built, or an
    i18n key missing in one language."""
    err = []
    entries = maker_entries(robots)
    slugs = {}
    for e in entries:
        if not e["base"]:
            err.append("maker %r: the name gives an empty slug" % (e["name"],))
        if not e["slug"]:
            continue
        other = slugs.get(e["slug"])
        if other:
            err.append("maker %r and %r share the slug %r" % (other, e["name"], e["slug"]))
        slugs[e["slug"]] = e["name"]
        if not e["robots"]:
            err.append("maker %r: page with no models" % (e["name"],))
    if strings:
        for lang in ("en", "ko"):
            missing = [k for k in dict.fromkeys(REQUIRED_I18N) if k not in strings[lang]]
            if missing:
                err.append("assets/i18n.js: %s is missing %s" % (lang, ", ".join(missing)))
        extra = set(strings["en"]) ^ set(strings["ko"])
        if extra:
            err.append("assets/i18n.js: keys that are not in both languages: %s" % ", ".join(sorted(extra)))
    return err


def main():
    data = json.load(open(os.path.join(ROOT, "data", "robots.json"), encoding="utf-8"))
    robots, meta = data["robots"], data["meta"]
    strings, value_ko = uc.load_strings()
    errs = check(robots, strings)
    if errs:
        print("the maker layer has %d problem(s):" % len(errs))
        for e in errs:
            print("ERROR:", e)
        sys.exit(1)

    entries = maker_entries(robots)
    pages = [e for e in entries if e["slug"]]
    profiles = bp.load_profiles(ROOT)
    n_profiles = sum(1 for e in pages if bp.profile_of(profiles, e["slug"]))
    os.makedirs(OUT_DIR, exist_ok=True)
    written = set()
    for e in pages:
        for lang in ("en", "ko"):
            name = page_file(e["slug"], lang)
            with open(os.path.join(OUT_DIR, name), "w", encoding="utf-8") as f:
                f.write(render_page(e, entries, meta, strings, value_ko, lang,
                                    bp.profile_of(profiles, e["slug"])))
            written.add(name)
    for lang in ("en", "ko"):
        name = "index" + (".ko" if lang == "ko" else "") + ".html"
        with open(os.path.join(OUT_DIR, name), "w", encoding="utf-8") as f:
            f.write(render_index(lang, entries, meta, strings, value_ko))
        written.add(name)
    for name in os.listdir(OUT_DIR):
        if name.endswith(".html") and name not in written:
            os.remove(os.path.join(OUT_DIR, name))
            print("removed stale page maker/%s" % name)
    print("maker/: %d pages (%d makers with a page of %d makers, %d with a profile, %d models)"
          % (len(written), len(pages), len(entries), n_profiles, len(robots)))


if __name__ == "__main__":
    main()
