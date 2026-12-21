#!/usr/bin/env python3
"""Build the use-case landing pages (issue #171).

One entry in data/usecases.json becomes two static pages:

  use/<slug>.html      English
  use/<slug>.ko.html   Korean

plus the two index pages use/index.html and use/index.ko.html that list them.

A page lists the robots whose published values match one plain-language rule: the rule is
written from the same filter objects the page filters with, so the words on the page and the
list can never disagree. A filter only reads a field a record carries from a maker source;
a robot whose maker publishes no value for a field in the rule is not listed, and no value is
ever filled in. The robot list is alphabetical by name — an order, never a score or a ranking.

Every UI string comes from assets/i18n.js in both languages, and every page text from
data/usecases.json in both languages, so the two languages stay symmetric.

Run after scripts/merge.py (and before scripts/build_sitemap.py and scripts/build_llms.py, which
list these pages), whenever the data or data/usecases.json changes. The output is deterministic:
re-running on unchanged input produces byte-identical files, which is what scripts/validate.py
compares against.
"""
import html
import json
import os
import re
import sys
from urllib.parse import quote

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_api  # noqa: E402  (category_slug: the rule feeds/category/<slug>.xml uses, issue #203)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://htcrefactor.github.io/robot-catalog/"
REPO = "https://github.com/htcrefactor/robot-catalog"
OUT_DIR = os.path.join(ROOT, "use")
CONFIG = os.path.join(ROOT, "data", "usecases.json")

# A filter field, and the i18n key of its label. Only fields the catalog keeps from a maker
# source are here (data/SCHEMA.md) — never a summary, a note or a derived value.
TEXT_FIELDS = {"category": "category", "locomotion": "col_loco", "status": "col_status",
               "country": "col_country"}
STAIRS_FIELDS = {"stairs": "t_stairs"}
IP_FIELDS = {"ip_rating": "ip"}
BOOL_FIELDS = {"sdk_available": "sdk", "ros_support": "ros", "api_support": "api",
               "onboard_compute": "onboard"}
NUM_FIELDS = {"payload_kg": ("payload", "kg"), "weight_kg": ("weight", "kg"),
              "runtime_h": ("runtime", "h"), "battery_wh": ("battery", "Wh"),
              "max_speed_mps": ("max_speed", "m/s"), "release_year": ("released", ""),
              "max_slope_deg": ("t_max_slope", "°"), "max_step_height_mm": ("t_max_step", "mm"),
              "stairs_max_riser_mm": ("t_stairs_riser", "mm"),
              "min_turning_radius_mm": ("t_turn", "mm"),
              "ground_clearance_mm": ("t_clearance", "mm"),
              "min_door_width_mm": ("t_door", "mm")}
# A price ceiling on the record's published USD purchase price (see usd_price). The field is not
# stored: it is read here and in table.html from price_usd or a USD price observation, and no
# amount is ever converted.
PRICE_FIELD = "price_max_usd"
ALL_FIELDS = set(TEXT_FIELDS) | set(STAIRS_FIELDS) | set(IP_FIELDS) | set(BOOL_FIELDS) | set(NUM_FIELDS) | {PRICE_FIELD}
STAIRS_VALUES = {"yes", "no", "unspecified"}

# Keys the pages need from assets/i18n.js, in both languages.
REQUIRED_I18N = ["nav_use", "uc_n", "uc_rule", "uc_rule_sub", "uc_cond_eq", "uc_cond_gte",
                 "uc_cond_lte", "uc_cond_ip", "uc_cond_price", "uc_table", "uc_table_sub",
                 "uc_col_price", "uc_pmax", "uc_order", "uc_unconf", "uc_empty", "uc_more",
                 "uc_index_title", "uc_index_sub", "uc_feed_title", "robots", "manufacturers", "categories",
                 "robot", "col_maker", "category", "payload", "ip", "t_stairs", "yes", "no",
                 "pv_unconfirmed", "pv_unconfirmed_t", "pv_unchecked_t", "price_legacy",
                 "kind_list", "kind_from", "kind_rental", "kind_edu", "stairs_yes", "stairs_no",
                 "stairs_unspecified", "updated", "footer", "all"]

CUR_SIGN = {"USD": "$", "KRW": "₩", "EUR": "€", "CNY": "CN¥", "JPY": "¥", "GBP": "£",
            "CHF": "CHF ", "TWD": "NT$", "HKD": "HK$", "SGD": "S$", "AUD": "A$", "CAD": "C$",
            "SEK": "SEK ", "NOK": "NOK ", "DKK": "DKK ", "PLN": "PLN ", "INR": "₹",
            "BRL": "R$", "ILS": "₪"}
KIND_ORDER = {"from": 0, "list": 1, "rental": 2, "edu": 3}


def esc(v):
    return html.escape(str(v if v is not None else ""), quote=True)


def num_text(v):
    """A number as the site prints it: thousands separated, no trailing zeros."""
    if isinstance(v, bool):
        return str(v)
    if isinstance(v, float) and v.is_integer():
        v = int(v)
    if isinstance(v, int):
        return "{:,}".format(v)
    return ("%.4f" % float(v)).rstrip("0").rstrip(".")


def raw_num(v):
    """A number as a URL parameter or a machine value: no thousands separator."""
    if isinstance(v, float) and v.is_integer():
        v = int(v)
    return str(v)


# ---------------------------------------------------------------- strings (i18n.js)
def _js_map(src, start, end="\n}"):
    """The flat `key:"value"` pairs of one JavaScript object literal in assets/i18n.js."""
    i = src.index(start)
    j = src.index(end, i)
    body = src[i:j]
    rx = re.compile(r'(?:"([^"\\]+)"|([A-Za-z_][A-Za-z0-9_]*))\s*:\s*"((?:[^"\\]|\\.)*)"')
    return {(m.group(1) or m.group(2)): json.loads('"%s"' % m.group(3)) for m in rx.finditer(body)}


def load_strings():
    """UI strings, from the site's single string table: {lang: {key: text}} and the KO data values."""
    path = os.path.join(ROOT, "assets", "i18n.js")
    src = open(path, encoding="utf-8").read()
    strings = {"en": _js_map(src, "\nen:{"), "ko": _js_map(src, "\nko:{")}
    value_ko = _js_map(src, "const VALUE_KO={", "};")
    return strings, value_ko


class T:
    """t() for one language, with the site's {placeholder} substitution."""

    def __init__(self, strings, lang):
        self.lang = lang
        self.s = strings[lang]
        self.fallback = strings["en"]

    def __call__(self, key, vals=None):
        s = self.s.get(key)
        if s is None:
            s = self.fallback.get(key)
        if s is None:
            raise KeyError("missing i18n key: %s" % key)
        for k, v in (vals or {}).items():
            s = s.replace("{" + k + "}", str(v))
        return s


# ---------------------------------------------------------------- filters
def ip_parts(v):
    m = re.fullmatch(r"ip\s*([0-9x])\s*([0-9x])", str(v or "").strip(), re.I)
    if not m:
        return None
    def d(c):
        return None if c.lower() == "x" else int(c)
    s, w = d(m.group(1)), d(m.group(2))
    return None if s is None and w is None else (s, w)


def ip_at_least(v, need):
    """True/False, or None when a digit the rule asks for is not stated (so it cannot be confirmed)."""
    a, b = ip_parts(v), ip_parts(need)
    if not a or not b:
        return None
    if (b[0] is not None and a[0] is None) or (b[1] is not None and a[1] is None):
        return None
    return (b[0] is None or a[0] >= b[0]) and (b[1] is None or a[1] >= b[1])


def headline_obs(r):
    """The record's headline price observation, exactly as assets/price.js picks it: the latest
    date, then 'from' before list before rental before edu, then the lowest amount."""
    obs = [o for o in (r.get("price_observations") or []) if isinstance(o, dict)]
    if not obs:
        return None
    latest = max(str(o.get("date") or "") for o in obs)
    same = [o for o in obs if str(o.get("date") or "") == latest]
    same.sort(key=lambda o: (KIND_ORDER.get(o.get("kind"), 9), o.get("amount") or 0))
    return same[0]


def usd_price(r):
    """The record's published USD purchase price: price_usd where the record still carries it,
    otherwise the headline observation's amount when it is in USD and is not a rental rate.
    An amount in another currency is never converted."""
    if r.get("price_usd") is not None:
        return r["price_usd"]
    o = headline_obs(r)
    if o and o.get("currency") == "USD" and o.get("kind") != "rental":
        return o.get("amount")
    return None


def match_one(r, flt):
    field, op, want = flt["field"], flt["op"], flt["value"]
    if field == PRICE_FIELD:
        p = usd_price(r)
        return p is not None and p <= want
    if field in IP_FIELDS:
        return ip_at_least(r.get(field), want) is True
    v = r.get(field)
    if op == "eq":
        return v == want
    if v is None or isinstance(v, bool):
        return False
    try:
        v = float(v)
    except (TypeError, ValueError):
        return False
    if op == "gte":
        return v >= want
    if op == "lte":
        return v <= want
    return False


def matches(r, filters):
    return all(match_one(r, f) for f in filters)


def matched(robots, uc):
    """The robots a use case lists, in alphabetical order by name (then maker, then id)."""
    rows = [r for r in robots if matches(r, uc["filters"])]
    return sorted(rows, key=lambda r: ((r.get("name") or "").casefold(),
                                       (r.get("manufacturer") or "").casefold(), r.get("id") or ""))


# ---------------------------------------------------------------- the mega-table equivalent
def table_params(filters):
    """The mega-table (table.html) query parameters that reproduce these filters, or None when a
    filter has no table control — in which case the page's link would not be equivalent, so the
    config is rejected."""
    out = []
    for f in filters:
        field, op, v = f["field"], f["op"], f["value"]
        if op == "eq" and field in ("category", "status", "country", "stairs"):
            out.append(("cat" if field == "category" else field, v))
        elif field in IP_FIELDS and op == "ip_at_least":
            out.append(("ip_min", v))
        elif op == "gte" and field in ("payload_kg", "runtime_h", "max_speed_mps",
                                       "max_slope_deg", "max_step_height_mm"):
            out.append(({"payload_kg": "payload_min", "runtime_h": "runtime_min",
                         "max_speed_mps": "speed_min", "max_slope_deg": "slope_min",
                         "max_step_height_mm": "step_min"}[field], raw_num(v)))
        elif field == PRICE_FIELD:
            out.append(("pmax", raw_num(v)))
        else:
            return None
    return out


def table_query(filters):
    params = table_params(filters)
    if params is None:
        raise ValueError("filter has no mega-table control: %r" % (filters,))
    return "&".join("%s=%s" % (k, quote(str(v), safe="")) for k, v in params)


# ---------------------------------------------------------------- page text
def show_value(field, value, T_, value_ko):
    if field in TEXT_FIELDS:
        return value_ko.get(value, value) if T_.lang == "ko" else value
    if field in STAIRS_FIELDS:
        return T_("stairs_" + value)
    if field in BOOL_FIELDS:
        return T_("yes") if value else T_("no")
    return num_text(value)


def cond_text(flt, T_, value_ko):
    """One filter as a plain sentence. Written from the filter object itself, so the rule on the
    page is the rule the list was built with."""
    field, op, v = flt["field"], flt["op"], flt["value"]
    if field == PRICE_FIELD:
        return T_("uc_cond_price", {"value": num_text(v)})
    if field in IP_FIELDS:
        return T_("uc_cond_ip", {"value": v})
    label = T_(TEXT_FIELDS.get(field) or STAIRS_FIELDS.get(field) or BOOL_FIELDS.get(field) or NUM_FIELDS[field][0])
    if op in ("gte", "lte"):
        unit = NUM_FIELDS[field][1]
        val = num_text(v) + (" " + unit if unit else "")
        return T_("uc_cond_" + op, {"label": label, "value": val})
    return T_("uc_cond_eq", {"label": label, "value": show_value(field, v, T_, value_ko)})


def money(amount, currency):
    sign = CUR_SIGN.get(currency)
    n = num_text(amount)
    return (sign + n) if sign else ("%s %s" % (n, currency or ""))


def price_text(r, T_):
    """A price as the record publishes it — the native amount, never a converted figure."""
    if r.get("price_observations"):
        o = headline_obs(r)
        if not o:
            return "—"
        parts = [money(o.get("amount"), o.get("currency"))]
        if o.get("kind") in KIND_ORDER:
            parts.append(T_("kind_" + o["kind"]))
        if o.get("date"):
            parts.append(str(o["date"]))
        return " · ".join(parts)
    if r.get("price_usd") is not None:
        return money(r["price_usd"], "USD") + " · " + T_("price_legacy")
    return "—"


def meta_description(uc, lang, n, conds, T_):
    head = "%s — %s" % (uc["title"][lang].strip(), T_("uc_n", {"n": n}))
    text = "%s. %s. Robot Catalog" % (head, " · ".join(conds))
    if len(text) > 158:
        cut = text[:157].rsplit(" ", 1)[0].rstrip(",;·")
        text = cut + "…"
    return text


def page_url(slug, lang):
    return BASE + "use/" + slug + (".ko" if lang == "ko" else "") + ".html"


def page_file(slug, lang):
    return slug + (".ko" if lang == "ko" else "") + ".html"


def category_filter(uc):
    """The category a use-case page's rule is, when the rule is one category filter; else None.
    Such a page points its Atom alternate at feeds/category/<slug>.xml (issue #203); every other
    use-case page keeps the global feed.xml."""
    f = uc.get("filters") or []
    if len(f) == 1 and f[0].get("field") == "category" and f[0].get("op") == "eq":
        return f[0].get("value")
    return None


def head_html(lang, title, desc, canonical, alternates, jsonld, atom="feed.xml",
              atom_title="Robot Catalog changes"):
    alt = "".join('<link rel="alternate" hreflang="%s" href="%s">' % (code, esc(url))
                  for code, url in alternates)
    ld = ('<script type="application/ld+json">%s</script>'
          % json.dumps(jsonld, ensure_ascii=False, separators=(",", ":"))) if jsonld else ""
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
        "%s</head>\n" % (lang, esc(atom_title), atom, alt, esc(desc), esc(title), esc(canonical),
                         esc(title), esc(desc), esc(canonical), ld))


def body_open(lang, nav_on, sibling):
    """Switch the site header's language to this page's language, and make its language toggle
    open the sibling page instead of reloading this one."""
    return ('<body><script>LANG="%s";document.documentElement.lang="%s";'
            'function setLang(l){location.href=l==="ko"?"use/%s.ko.html":"use/%s.html";}nav("%s");</script>\n'
            % (lang, lang, sibling, sibling, nav_on))


def row_html(r, T_, value_ko):
    name = esc(r.get("name") or r.get("id"))
    cell = '<a href="robot.html?id=%s">%s</a>' % (esc(quote(r.get("id") or "")), name)
    if r.get("name_ko"):
        cell += '<div class="small muted">%s</div>' % esc(r["name_ko"])
    if r.get("verification") != "official":
        why = T_("pv_unconfirmed_t") if r.get("verification") == "unconfirmed" else T_("pv_unchecked_t")
        cell += ' <span class="pv unconfirmed" title="%s">%s</span>' % (esc(why), esc(T_("pv_unconfirmed")))
    maker = esc(r.get("manufacturer") or "—")
    if r.get("manufacturer_ko"):
        maker += '<div class="small muted">%s</div>' % esc(r["manufacturer_ko"])
    cat = esc(value_ko.get(r.get("category"), r.get("category") or "—")) if T_.lang == "ko" else esc(r.get("category") or "—")
    payload = ('<td class="num">%s kg</td>' % num_text(r["payload_kg"])) if r.get("payload_kg") is not None else '<td class="num">—</td>'
    ip = esc(r["ip_rating"]) if r.get("ip_rating") else "—"
    stairs = esc(T_("stairs_" + r["stairs"])) if r.get("stairs") in STAIRS_VALUES else "—"
    return ("<tr><td>%s</td><td>%s</td><td>%s</td>%s<td>%s</td><td>%s</td><td>%s</td></tr>"
            % (cell, maker, cat, payload, ip, stairs, esc(price_text(r, T_))))


def render_page(uc, lang, robots, meta, strings, value_ko):
    T_ = T(strings, lang)
    title = uc["title"][lang].strip()
    intro = uc["intro"][lang].strip()
    rows = matched(robots, uc)
    n = len(rows)
    conds = [cond_text(f, T_, value_ko) for f in uc["filters"]]
    q = table_query(uc["filters"])
    slug = uc["slug"]
    url = page_url(slug, lang)
    other_lang = "ko" if lang == "en" else "en"
    alternates = [("en", page_url(slug, "en")), ("ko", page_url(slug, "ko")),
                  ("x-default", page_url(slug, "en"))]
    desc = meta_description(uc, lang, n, conds, T_)
    jsonld = {
        "@context": "https://schema.org", "@type": "ItemList", "name": title,
        "description": desc, "url": url, "numberOfItems": n,
        "itemListOrder": "https://schema.org/ItemListOrderAscending",
        "itemListElement": [{"@type": "ListItem", "position": i + 1,
                             "url": BASE + "robot.html?id=" + quote(r.get("id") or ""),
                             "name": (r.get("name") or r.get("id")) + " — " + (r.get("manufacturer") or "")}
                            for i, r in enumerate(rows)],
    }
    makers = len({r.get("manufacturer") for r in rows if r.get("manufacturer")})
    cats = len({r.get("category") for r in rows if r.get("category")})
    # Atom alternate (issue #203): a page whose rule is one category points at that category's feed;
    # every other use-case page keeps the global feed.xml.
    cat = category_filter(uc)
    if cat:
        atom = "feeds/category/%s.xml" % build_api.category_slug(cat)
        atom_title = T_("uc_feed_title", {"category": value_ko.get(cat, cat) if lang == "ko" else cat})
    else:
        atom, atom_title = "feed.xml", "Robot Catalog changes"

    out = [head_html(lang, title + " — Robot Catalog", desc, url, alternates, jsonld,
                     atom=atom, atom_title=atom_title),
           body_open(lang, "use/" + slug + ".html", slug)]
    out.append("<main>\n")
    out.append("<h1>%s</h1>\n<p class=\"muted\">%s</p>\n" % (esc(title), esc(intro)))
    out.append('<div class="stats"><div><b>%d</b><span>%s</span></div><div><b>%d</b><span>%s</span></div>'
               '<div><b>%d</b><span>%s</span></div></div>\n'
               % (n, esc(T_("robots")), makers, esc(T_("manufacturers")), cats, esc(T_("categories"))))
    out.append("<h2>%s</h2>\n<p class=\"small muted\">%s</p>\n" % (esc(T_("uc_rule")), esc(T_("uc_rule_sub"))))
    out.append('<ul class="useconds small">%s</ul>\n' % "".join("<li>%s</li>" % esc(c) for c in conds))
    out.append('<p><a class="btn" href="table.html?%s">%s</a> <span class="small muted">%s</span></p>\n'
               % (esc(q), esc(T_("uc_table")), esc(T_("uc_table_sub"))))
    out.append('<p class="small muted">%s · %s</p>\n' % (esc(T_("uc_n", {"n": n})), esc(T_("uc_order"))))
    if rows:
        out.append('<div class="tablewrap"><table class="use"><thead><tr><th>%s</th><th>%s</th><th>%s</th>'
                   '<th>%s</th><th>%s</th><th>%s</th><th>%s</th></tr></thead><tbody>%s</tbody></table></div>\n'
                   % (esc(T_("robot")), esc(T_("col_maker")), esc(T_("category")), esc(T_("payload")),
                      esc(T_("ip")), esc(T_("t_stairs")), esc(T_("uc_col_price")),
                      "".join(row_html(r, T_, value_ko) + "\n" for r in rows)))
    else:
        out.append('<p class="small">%s</p>\n' % esc(T_("uc_empty")))
    out.append('<p class="small muted">%s</p>\n' % esc(T_("uc_unconf")))
    out.append('<p class="small muted">%s</p>\n' % esc(T_("updated", {"d": meta.get("updated") or "—"})))
    out.append('<h2>%s</h2>\n<ul class="small"><li><a href="use/index%s.html">%s</a></li><li>'
               '<a href="use/%s">%s</a></li></ul>\n'
               % (esc(T_("uc_more")), ".ko" if lang == "ko" else "", esc(T_("uc_index_title")),
                  esc(page_file(slug, other_lang)), esc(uc["title"][other_lang].strip())))
    out.append("</main><div id=\"foot\"></div>\n")
    out.append("<script>document.getElementById(\"foot\").innerHTML=footer({updated:\"%s\"});</script>\n"
               % esc(meta.get("updated") or ""))
    out.append("</body></html>\n")
    return "".join(out)


def render_index(lang, cfg, robots, meta, strings, value_ko):
    T_ = T(strings, lang)
    title = T_("uc_index_title")
    desc = ("%s — %s. %s" % (title, T_("brand"), T_("uc_index_sub")))[:158]
    url = BASE + "use/index" + (".ko" if lang == "ko" else "") + ".html"
    alternates = [("en", BASE + "use/index.html"), ("ko", BASE + "use/index.ko.html"),
                  ("x-default", BASE + "use/index.html")]
    jsonld = {"@context": "https://schema.org", "@type": "CollectionPage", "name": title,
              "description": T_("uc_index_sub"), "url": url,
              "hasPart": [{"@type": "WebPage", "name": u["title"][lang].strip(),
                           "url": page_url(u["slug"], lang)} for u in cfg["usecases"]]}
    out = [head_html(lang, title + " — Robot Catalog", desc, url, alternates, jsonld),
           body_open(lang, "use/index.html", "index")]
    out.append("<main>\n<h1>%s</h1>\n<p class=\"muted\">%s</p>\n" % (esc(title), esc(T_("uc_index_sub"))))
    out.append('<div class="ucgrid">\n')
    for u in cfg["usecases"]:
        n = len(matched(robots, u))
        out.append('<a class="card" href="%s"><div class="mk">%s</div><div class="nm">%s</div>'
                   '<div class="small muted">%s</div></a>\n'
                   % (esc("use/" + page_file(u["slug"], lang)), esc(T_("uc_n", {"n": n})),
                      esc(u["title"][lang].strip()), esc(u["intro"][lang].strip())))
    out.append("</div>\n</main><div id=\"foot\"></div>\n")
    out.append("<script>document.getElementById(\"foot\").innerHTML=footer({updated:\"%s\"});</script>\n"
               % esc(meta.get("updated") or ""))
    out.append("</body></html>\n")
    return "".join(out)


# ---------------------------------------------------------------- config checks
def load_config():
    return json.load(open(CONFIG, encoding="utf-8"))


def check_config(cfg, robots, strings=None):
    """Everything wrong with data/usecases.json, as a list of messages. Used by
    scripts/validate.py so CI fails on a broken rule, an unknown field, or a page with no robots."""
    err = []
    if not isinstance(cfg, dict) or not isinstance(cfg.get("usecases"), list):
        return ["data/usecases.json: no usecases list"]
    if not isinstance(cfg.get("meta"), dict):
        err.append("data/usecases.json: no meta block")
    seen = set()
    for i, uc in enumerate(cfg["usecases"]):
        where = "data/usecases.json[%d]" % i
        if not isinstance(uc, dict):
            err.append("%s: must be an object" % where)
            continue
        unknown = set(uc) - {"slug", "title", "intro", "filters"}
        if unknown:
            err.append("%s: unknown key(s) %s" % (where, ", ".join(sorted(unknown))))
        slug = uc.get("slug")
        where = "data/usecases.json %r" % (slug,)
        if not isinstance(slug, str) or not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", slug or ""):
            err.append("%s: slug must be lowercase words separated by hyphens" % where)
            continue
        if slug in seen:
            err.append("%s: duplicate slug" % where)
        seen.add(slug)
        for key in ("title", "intro"):
            val = uc.get(key)
            if not isinstance(val, dict) or set(val) != {"en", "ko"}:
                err.append("%s: %s needs exactly an en and a ko string" % (where, key))
            elif not all(isinstance(val[k], str) and val[k].strip() for k in ("en", "ko")):
                err.append("%s: %s text is empty in one language" % (where, key))
        filters = uc.get("filters")
        if not isinstance(filters, list) or not filters:
            err.append("%s: filters must be a non-empty list" % where)
            continue
        for f in filters:
            if not isinstance(f, dict) or set(f) != {"field", "op", "value"}:
                err.append("%s: every filter needs exactly field, op and value" % where)
                continue
            field, op, val = f["field"], f["op"], f["value"]
            if field not in ALL_FIELDS:
                err.append("%s: %r is not a filterable field" % (where, field))
                continue
            allowed = ({"eq"} if field in TEXT_FIELDS or field in STAIRS_FIELDS or field in BOOL_FIELDS
                       else {"ip_at_least"} if field in IP_FIELDS
                       else {"price_max_usd"} if field == PRICE_FIELD
                       else {"gte", "lte"})
            if op not in allowed:
                err.append("%s: op %r is not allowed on %r (allowed: %s)"
                           % (where, op, field, ", ".join(sorted(allowed))))
                continue
            if field in TEXT_FIELDS and not (isinstance(val, str) and val.strip()):
                err.append("%s: %s needs a non-empty text value" % (where, field))
            if field in STAIRS_FIELDS and val not in STAIRS_VALUES:
                err.append("%s: stairs must be one of %s" % (where, ", ".join(sorted(STAIRS_VALUES))))
            if field in BOOL_FIELDS and not isinstance(val, bool):
                err.append("%s: %s needs true or false" % (where, field))
            if field in IP_FIELDS and not re.fullmatch(r"IP[0-9X]{2}", str(val)):
                err.append("%s: %s needs an IP rating such as IP54" % (where, field))
            if field in NUM_FIELDS or field == PRICE_FIELD:
                if isinstance(val, bool) or not isinstance(val, (int, float)):
                    err.append("%s: %s needs a number" % (where, field))
                elif field == PRICE_FIELD and val <= 0:
                    err.append("%s: %s must be positive" % (where, field))
            if robots is not None:
                if table_params([f]) is None:
                    err.append("%s: %s %s has no mega-table control, so the page's table link "
                               "would not be equivalent" % (where, field, op))
                elif not any(matches(r, [f]) for r in robots):
                    err.append("%s: no robot matches %s %s %r, so the filter field is probably wrong"
                               % (where, field, op, val))
        if robots is not None and not matched(robots, uc):
            err.append("%s: the rule matches 0 robots — a use-case page may not be empty" % where)
    if strings:
        for lang in ("en", "ko"):
            missing = [k for k in REQUIRED_I18N if k not in strings[lang]]
            if missing:
                err.append("assets/i18n.js: %s is missing %s" % (lang, ", ".join(missing)))
    return err


# ---------------------------------------------------------------- main
def main():
    data = json.load(open(os.path.join(ROOT, "data", "robots.json"), encoding="utf-8"))
    robots, meta = data["robots"], data["meta"]
    cfg = load_config()
    strings, value_ko = load_strings()
    errs = check_config(cfg, robots, strings)
    if errs:
        print("data/usecases.json has %d problem(s):" % len(errs))
        for e in errs:
            print("ERROR:", e)
        sys.exit(1)

    os.makedirs(OUT_DIR, exist_ok=True)
    written = set()
    for uc in cfg["usecases"]:
        for lang in ("en", "ko"):
            name = page_file(uc["slug"], lang)
            text = render_page(uc, lang, robots, meta, strings, value_ko)
            with open(os.path.join(OUT_DIR, name), "w", encoding="utf-8") as f:
                f.write(text)
            written.add(name)
        print("%-24s %3d robots" % (uc["slug"], len(matched(robots, uc))))
    for lang in ("en", "ko"):
        name = "index" + (".ko" if lang == "ko" else "") + ".html"
        text = render_index(lang, cfg, robots, meta, strings, value_ko)
        with open(os.path.join(OUT_DIR, name), "w", encoding="utf-8") as f:
            f.write(text)
        written.add(name)
    for name in os.listdir(OUT_DIR):
        if name.endswith(".html") and name not in written:
            os.remove(os.path.join(OUT_DIR, name))
            print("removed stale page use/%s" % name)
    print("use/: %d pages (%d use cases)" % (len(written), len(cfg["usecases"])))


if __name__ == "__main__":
    main()
