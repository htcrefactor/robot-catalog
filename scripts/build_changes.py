#!/usr/bin/env python3
"""Build the Recent changes pages (issue #213).

Two static pages, generated from data/history/<id>.json only:

  changes.html      English
  changes.ko.html   Korean

The page is a weekly digest of the last 12 weeks (Monday-Sunday weeks, ending with the week that
contains the catalog's data version date): added robots, changed spec fields (old -> new, with the
source URL the history event carries), status changes, and removed or moved records. Every entry
links to the robot's page (robot.html?id=<id>).

Facts only: nothing is added to a value, nothing is estimated, and nothing is scored or ranked.
Weeks run newest first and records inside a week are alphabetical. Fields that record provenance or
upkeep (sources, note, summary, official_url, verification, *_source URLs) are in data/history but
are not spec changes and are left out of the field lists; a variant recorded on another record is
listed under removed or moved. The output is deterministic (no clock of its own), which is what
scripts/validate.py compares against, and the head carries the data version and window the page was
built for so validate.py can flag a page that is stale against data/robots.json.

Run after scripts/merge.py (merge.py calls write()), then scripts/build_sitemap.py and
scripts/build_llms.py (which list these pages).
"""
import datetime
import glob
import html
import json
import os
import re
import sys
from urllib.parse import quote

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_usecases as uc  # shared helpers: the i18n table, escaping, T()

ROOT = uc.ROOT
BASE = uc.BASE
WEEKS = 12

# Record fields that carry provenance or upkeep rather than a robot's own data. data/history
# records them when a source URL, note or check date is maintained; the digest lists only fields a
# robot page shows as robot data. `status` and `variants` are listed in their own sections.
BOOKKEEPING = {
    "sources", "note", "notes", "summary", "official_url", "verification", "last_verified",
    "terrain_source", "api_source", "safety_source", "compute_source", "ros_source", "image_source",
    "lineage_source",
    "announced_date_source", "preorder_open_date_source", "first_delivery_date_source",
    "ship_window_source",
    "wikidata_qid",
    "image_url", "data_source", "last_checked", "seen_on", "videos", "manufacturer_ko", "name_ko",
    "misc_reason", "original_category",
}

# Keys the pages need from assets/i18n.js, in both languages.
REQUIRED_I18N = ["nav_changes", "chg_title", "chg_meta", "chg_sub", "chg_method_h", "chg_method_1",
                 "chg_method_2", "chg_method_3", "chg_method_4", "chg_window", "chg_data_version",
                 "chg_earliest", "chg_stat_weeks", "chg_stat_added", "chg_stat_fields",
                 "chg_stat_status", "chg_stat_moved", "chg_added_h", "chg_fields_h", "chg_status_h",
                 "chg_moved_h", "chg_added_n", "chg_fields_n", "chg_status_n", "chg_moved_n",
                 "chg_none", "chg_no_changes", "chg_week_of", "chg_variant_of", "chg_moved",
                 "chg_jump", "ch_source", "cl_added", "cl_updated", "cl_removed", "pv_unconfirmed",
                 "yes", "no", "ch_feed", "ch_all", "brand"]

# The <meta> values scripts/validate.py reads to check the page against the current data version.
FRESHNESS_META = ("data-version", "changes-window-start", "changes-window-end",
                  "changes-latest-event", "changes-weeks")

esc = html.escape


def page_file(lang):
    return "changes" + (".ko" if lang == "ko" else "") + ".html"


def page_url(lang):
    return BASE + page_file(lang)


def parse_date(s):
    return datetime.date.fromisoformat(str(s))


def week_start(d):
    return d - datetime.timedelta(days=d.weekday())


def load_catalog(root=None):
    data = json.load(open(os.path.join(root or ROOT, "data", "robots.json"), encoding="utf-8"))
    return data.get("robots") or [], data.get("meta") or {}


def load_events(robots, root=None):
    """Every event in data/history/*.json, one dict per event, with the record's names.

    Events without a date (none are written that way) are skipped. Newest first is applied later;
    the records keep the name data/history stores so a removed record still has a title.
    """
    hist = os.path.join(root or ROOT, "data", "history")
    rec = {r["id"]: r for r in robots}
    events = []
    for path in sorted(glob.glob(os.path.join(hist, "*.json"))):
        try:
            h = json.load(open(path, encoding="utf-8"))
        except ValueError:
            continue
        rid = h.get("id") or os.path.basename(path)[:-5]
        r = rec.get(rid) or {}
        for e in h.get("events") or []:
            date = str(e.get("date") or "")
            if not date:
                continue
            try:
                d = parse_date(date)
            except ValueError:
                continue
            events.append({
                "id": rid,
                "date": date,
                "week": week_start(d),
                "type": e.get("type") or "",
                "source": e.get("source"),
                "changes": e.get("changes") or [],
                "name": r.get("name") or h.get("name") or "",
                "manufacturer": r.get("manufacturer") or h.get("manufacturer") or "",
                "name_ko": r.get("name_ko") or "",
                "manufacturer_ko": r.get("manufacturer_ko") or "",
                "verification": r.get("verification"),
            })
    return events


def title_of(ev, lang):
    if lang == "ko":
        mk = ev.get("manufacturer_ko") or ev.get("manufacturer") or ""
        nm = ev.get("name_ko") or ev.get("name") or ""
    else:
        mk = ev.get("manufacturer") or ""
        nm = ev.get("name") or ""
    return " ".join(x for x in (mk, nm) if x) or ev["id"]


def window(meta):
    """The 12 Monday-Sunday weeks ending with the week that contains the data version date."""
    ref = parse_date(meta.get("updated") or datetime.date.today().isoformat())
    end = week_start(ref)
    start = end - datetime.timedelta(days=7 * (WEEKS - 1))
    return start, end


def freshness_meta(robots, meta, root=None):
    """The values the page carries for validate.py's freshness check against data/robots.json."""
    events = load_events(robots, root)
    start, end = window(meta)
    in_win = [e for e in events if start <= e["week"] <= end]
    latest = max((e["date"] for e in in_win), default="")
    return {"data-version": str(meta.get("version") or ""),
            "changes-window-start": start.isoformat(),
            "changes-window-end": end.isoformat(),
            "changes-latest-event": latest,
            "changes-weeks": str(WEEKS)}


def variant_folds(events):
    """variant id -> the record it was newly added to as a variant, from `variants` changes.

    A change that adds a variant entry (an id not in the old list) is a recorded move: the variant
    id is now part of the target record. Read from data/history only; nothing is inferred.
    """
    out = {}
    for e in events:
        for c in e.get("changes") or []:
            if c.get("field") != "variants":
                continue
            before = {v.get("id") for v in (c.get("from") or []) if isinstance(v, dict)}
            for v in c.get("to") or []:
                if isinstance(v, dict) and v.get("id") and v.get("id") not in before:
                    out[v["id"]] = {"id": v["id"], "name": v.get("name") or v["id"],
                                    "target": e["id"], "target_title": title_of(e, "en"),
                                    "target_title_ko": title_of(e, "ko"),
                                    "date": e["date"], "source": e.get("source")}
    return out


def _key(ev, lang):
    return (title_of(ev, lang).lower(), ev["id"], ev["type"])


def build_model(robots, meta, root=None):
    """The weekly digest: 12 week buckets, newest first, each with added / fields / status / moved."""
    events = load_events(robots, root)
    start, end = window(meta)
    folds = variant_folds(events)
    removed_in_win = {e["id"] for e in events
                      if e["type"] == "removed" and start <= e["week"] <= end}
    buckets = {}
    d = start
    while d <= end:
        buckets[d] = {"start": d, "end": d + datetime.timedelta(days=6),
                      "added": [], "fields": [], "status": [], "moved": []}
        d += datetime.timedelta(days=7)
    for e in events:
        if not (start <= e["week"] <= end):
            continue
        b = buckets[e["week"]]
        if e["type"] == "added":
            b["added"].append(e)
        elif e["type"] == "removed":
            fold = folds.get(e["id"])
            if fold:
                b["moved"].append({"kind": "fold", "event": e, "fold": fold})
            else:
                b["moved"].append({"kind": "removed", "event": e})
        elif e["type"] == "updated":
            spec = sorted([c for c in e["changes"] if c.get("field") not in BOOKKEEPING
                           and c.get("field") not in ("status", "variants")],
                          key=lambda c: str(c.get("field")))
            stat = [c for c in e["changes"] if c.get("field") == "status"]
            if spec:
                b["fields"].append({"event": e, "changes": spec})
            if stat:
                b["status"].append({"event": e, "changes": stat})
            for c in e["changes"]:
                if c.get("field") != "variants":
                    continue
                before = {v.get("id") for v in (c.get("from") or []) if isinstance(v, dict)}
                for v in c.get("to") or []:
                    if isinstance(v, dict) and v.get("id") and v.get("id") not in before \
                            and v["id"] not in removed_in_win:
                        b["moved"].append({"kind": "variant", "event": e, "variant": v})
    weeks = [buckets[k] for k in sorted(buckets, reverse=True)]
    for b in weeks:
        b["added"].sort(key=lambda e: (-parse_date(e["date"]).toordinal(),) + _key(e, "en"))
        b["fields"].sort(key=lambda x: (-parse_date(x["event"]["date"]).toordinal(),
                                        ) + _key(x["event"], "en"))
        b["status"].sort(key=lambda x: (-parse_date(x["event"]["date"]).toordinal(),
                                        ) + _key(x["event"], "en"))
        b["moved"].sort(key=lambda x: (-parse_date(x["event"]["date"]).toordinal(),
                                       str((x.get("fold") or x.get("variant") or {}).get("id") or ""),
                                       str(x["event"]["id"])))
    all_events = events
    stats = {
        "weeks": sum(1 for b in weeks if b["added"] or b["fields"] or b["status"] or b["moved"]),
        "added": sum(len(b["added"]) for b in weeks),
        "fields": sum(len(x["changes"]) for b in weeks for x in b["fields"]),
        "status": sum(len(x["changes"]) for b in weeks for x in b["status"]),
        "moved": sum(len(b["moved"]) for b in weeks),
    }
    earliest = min((e["date"] for e in all_events), default="")
    return {"weeks": weeks, "stats": stats, "start": start, "end": end, "earliest": earliest,
            "events": all_events}


def field_labels_units():
    """FIELD_LABEL and FIELD_UNIT from assets/i18n.js — the labels and units a robot page uses."""
    src = open(os.path.join(ROOT, "assets", "i18n.js"), encoding="utf-8").read()
    return uc._js_map(src, "const FIELD_LABEL={", "};"), uc._js_map(src, "const FIELD_UNIT={", "};")


def _num(v):
    if isinstance(v, bool):
        return str(v)
    if isinstance(v, float) and v.is_integer():
        v = int(v)
    if isinstance(v, int):
        return "{:,}".format(v)
    return ("%.4f" % float(v)).rstrip("0").rstrip(".")


def _flat(v):
    if isinstance(v, list) and all(not isinstance(x, (dict, list)) for x in v):
        return "; ".join(str(x) for x in v)
    if isinstance(v, dict):
        return "; ".join("%s: %s" % (k, _flat(x)) for k, x in v.items())
    if isinstance(v, list):
        return "; ".join(_flat(x) for x in v)
    return str(v)


def value_html(v, field, T_, units):
    """A recorded value as the site prints it: escaped, with its unit; — for an empty value."""
    if v is None or v == "" or v == [] or v == {}:
        return "<em>—</em>"
    if isinstance(v, bool):
        return esc(T_("yes") if v else T_("no"))
    unit = units.get(field)
    if isinstance(v, (int, float)):
        s = esc(_num(v))
        return s + (" " + esc(unit) if unit else "")
    if isinstance(v, (list, dict)):
        text = _flat(v)
        if len(text) > 160:
            text = text[:157] + "…"
        return esc(text)
    return esc(str(v))


def head_html(lang, title, desc, canonical, alternates, extra_meta):
    alt = "".join('<link rel="alternate" hreflang="%s" href="%s">' % (code, esc(url))
                  for code, url in alternates)
    extra = "".join('<meta name="%s" content="%s">' % (esc(k), esc(v)) for k, v in extra_meta)
    return (
        '<!doctype html><html lang="%s"><head>'
        '<script async src="https://www.googletagmanager.com/gtm.js?id=GTM-N5QZLXVX"></script>'
        '<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}'
        "gtag('js',new Date());</script>"
        '<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        '<link rel="stylesheet" href="assets/style.css">'
        '<link rel="alternate" type="application/atom+xml" title="Robot Catalog changes" href="feed.xml">'
        "%s"
        '<script src="assets/i18n.js"></script><script src="assets/specs-i18n.js"></script>'
        '<script src="assets/app.js"></script>'
        '<meta name="description" content="%s"><title>%s</title>'
        '<link rel="canonical" href="%s">'
        "%s"
        '<meta property="og:type" content="article"><meta property="og:site_name" content="Robot Catalog">'
        '<meta property="og:title" content="%s"><meta property="og:description" content="%s">'
        '<meta property="og:url" content="%s"><meta name="twitter:card" content="summary">'
        "</head>\n" % (lang, alt, esc(desc), esc(title), esc(canonical), extra, esc(title),
                       esc(desc), esc(canonical))
    )


def _robot_link(ev, lang, T_):
    href = "robot.html?id=" + quote(ev["id"])
    link = '<a href="%s">%s</a>' % (esc(href), esc(title_of(ev, lang)))
    if ev.get("verification") == "unconfirmed":
        link += ' <span class="badge unk">%s</span>' % esc(T_("pv_unconfirmed"))
    return link


def _source_link(source, T_):
    if not source:
        return ""
    return ' <a class="small" href="%s" target="_blank" rel="noopener">%s ↗</a>' \
        % (esc(source), esc(T_("ch_source")))


def _label(field, T_, labels):
    key = labels.get(field)
    if key:
        return esc(T_(key))
    return esc(field)


def _row(ev, lang, T_, labels, units, changes, badge_key, badge_cls):
    """One line for a record event: robot page link, date, source and its old -> new changes."""
    bits = ['<li><span class="badge %s">%s</span> %s <span class="muted small">%s</span>%s'
            % (badge_cls, esc(T_(badge_key)), _robot_link(ev, lang, T_), esc(ev["date"]),
               _source_link(ev.get("source"), T_))]
    if changes:
        bits.append("<ul>" + "".join(
            "<li>%s: <span class=\"muted\">%s</span> → <b>%s</b></li>"
            % (_label(c.get("field"), T_, labels), value_html(c.get("from"), c.get("field"), T_, units),
               value_html(c.get("to"), c.get("field"), T_, units))
            for c in changes) + "</ul>")
    bits.append("</li>")
    return "".join(bits)


def _week_summary(b, T_):
    parts = []
    if b["added"]:
        parts.append(T_("chg_added_n", {"n": len(b["added"])}))
    for key, fld in (("chg_fields_n", "fields"), ("chg_status_n", "status")):
        n = sum(len(x["changes"]) for x in b[fld])
        if n:
            parts.append(T_(key, {"n": n}))
    if b["moved"]:
        parts.append(T_("chg_moved_n", {"n": len(b["moved"])}))
    return " · ".join(parts)


def render_page(lang, robots, meta, model, strings, labels, units, fresh):
    T_ = uc.T(strings, lang)
    title = T_("chg_title")
    desc = T_("chg_meta")
    url = page_url(lang)
    alternates = [("en", page_url("en")), ("ko", page_url("ko")), ("x-default", page_url("en"))]
    extra = [(k, fresh.get(k, "")) for k in FRESHNESS_META]
    out = [head_html(lang, title + " — Robot Catalog", desc, url, alternates, extra)]
    out.append('<body><script>LANG="%s";document.documentElement.lang="%s";'
               'function setLang(l){location.href=l==="ko"?"changes.ko.html":"changes.html";}'
               'nav("changes.html");</script>\n' % (lang, lang))
    out.append("<main>\n")
    out.append("<h1>%s</h1>\n" % esc(title))
    out.append('<p class="muted">%s</p>\n' % esc(T_("chg_sub")))
    out.append('<p class="small muted">%s · %s</p>\n' % (
        esc(T_("chg_window", {"start": model["start"].isoformat(), "end": (model["end"] + datetime.timedelta(days=6)).isoformat()})),
        esc(T_("chg_data_version", {"v": meta.get("version") or "—", "d": meta.get("updated") or "—"}))))
    if model.get("earliest"):
        out.append('<p class="small muted">%s</p>\n' % esc(T_("chg_earliest", {"d": model["earliest"]})))

    st = model["stats"]
    out.append('<div class="stats">%s</div>\n' % "".join(
        '<div class="stat"><b>%d</b>%s</div>' % (st[k], esc(T_(label))) for k, label in (
            ("weeks", "chg_stat_weeks"), ("added", "chg_stat_added"), ("fields", "chg_stat_fields"),
            ("status", "chg_stat_status"), ("moved", "chg_stat_moved"))))

    # How the page is built.
    out.append('<div class="panel"><h2>%s</h2>\n<ul class="small">%s</ul>\n'
               % (esc(T_("chg_method_h")),
                  "".join("<li>%s</li>" % esc(T_("chg_method_%d" % n)) for n in range(1, 5))))
    out.append('<p class="small"><a href="feed.xml">%s</a> · <a href="changelog.html">%s</a></p>\n</div>\n'
               % (esc(T_("ch_feed")), esc(T_("ch_all"))))

    # Jump list, newest week first.
    out.append('<div class="panel"><h2>%s</h2>\n<p class="small">%s</p>\n</div>\n'
               % (esc(T_("chg_jump")),
                  " · ".join('<a href="#w-%s">%s</a>' % (b["start"].isoformat(),
                                                         esc(T_("chg_week_of", {"d": b["start"].isoformat()})))
                             for b in model["weeks"])))

    if not any(b["added"] or b["fields"] or b["status"] or b["moved"] for b in model["weeks"]):
        out.append('<p class="muted">%s</p>\n' % esc(T_("chg_no_changes")))

    for b in model["weeks"]:
        ws, we = b["start"].isoformat(), b["end"].isoformat()
        out.append('<section class="panel" id="w-%s">\n' % ws)
        out.append('<h2>%s <span class="muted small">%s – %s</span></h2>\n'
                   % (esc(T_("chg_week_of", {"d": ws})), ws, we))
        summary = _week_summary(b, T_)
        if not summary:
            out.append('<p class="small muted">%s</p>\n</section>\n' % esc(T_("chg_none")))
            continue
        out.append('<p class="small muted">%s</p>\n' % esc(summary))

        if b["added"]:
            out.append('<h3>%s <span class="muted small">%d</span></h3>\n<ul class="small ch">\n'
                       % (esc(T_("chg_added_h")), len(b["added"])))
            for e in b["added"]:
                out.append(_row(e, lang, T_, labels, units, [], "cl_added", "yes") + "\n")
            out.append("</ul>\n")

        if b["fields"]:
            out.append('<h3>%s <span class="muted small">%d</span></h3>\n<ul class="small ch">\n'
                       % (esc(T_("chg_fields_h")), sum(len(x["changes"]) for x in b["fields"])))
            for x in b["fields"]:
                out.append(_row(x["event"], lang, T_, labels, units, x["changes"], "cl_updated", "unk") + "\n")
            out.append("</ul>\n")

        if b["status"]:
            out.append('<h3>%s <span class="muted small">%d</span></h3>\n<ul class="small ch">\n'
                       % (esc(T_("chg_status_h")), sum(len(x["changes"]) for x in b["status"])))
            for x in b["status"]:
                out.append(_row(x["event"], lang, T_, labels, units, x["changes"], "cl_updated", "unk") + "\n")
            out.append("</ul>\n")

        if b["moved"]:
            out.append('<h3>%s <span class="muted small">%d</span></h3>\n<ul class="small ch">\n'
                       % (esc(T_("chg_moved_h")), len(b["moved"])))
            for m in b["moved"]:
                e = m["event"]
                if m["kind"] == "removed":
                    nm = title_of(e, lang)
                    out.append('<li><span class="badge no">%s</span> <b>%s</b> <span class="muted small">%s · %s</span>%s</li>\n'
                               % (esc(T_("cl_removed")), esc(nm), esc(e["id"]), esc(e["date"]),
                                  _source_link(e.get("source"), T_)))
                elif m["kind"] == "fold":
                    fold = m["fold"]
                    target = "robot.html?id=" + quote(fold["target"])
                    tname = (fold.get("target_title_ko") if lang == "ko" else None) or fold.get("target_title") or fold["target"]
                    out.append('<li><span class="badge unk">%s</span> <b>%s</b> <span class="muted small">%s · %s</span> → %s %s</li>\n'
                               % (esc(T_("chg_moved")), esc(fold["name"]), esc(fold["id"]), esc(e["date"]),
                                  esc(T_("chg_variant_of", {"robot": tname})),
                                  '<a href="%s">%s ↗</a>' % (esc(target), esc(tname))))
                else:
                    v = m["variant"]
                    target = "robot.html?id=" + quote(e["id"])
                    out.append('<li><span class="badge unk">%s</span> <b>%s</b> <span class="muted small">%s</span> → %s %s</li>\n'
                               % (esc(T_("chg_moved")), esc(v.get("name") or v.get("id")),
                                  esc(e["date"]),
                                  esc(T_("chg_variant_of", {"robot": title_of(e, lang)})),
                                  '<a href="%s">%s ↗</a>' % (esc(target), esc(title_of(e, lang)))))
            out.append("</ul>\n")
        out.append("</section>\n")

    out.append('</main><div id="foot"></div>\n')
    out.append('<script>document.getElementById("foot").innerHTML=footer({updated:"%s"});</script>\n'
               % esc(meta.get("updated") or ""))
    out.append("</body></html>\n")
    return "".join(out)


def build_all(root=None, robots=None, meta=None, strings=None, labels=None, units=None):
    """Both pages as {file name: text}. Deterministic: no clock of its own."""
    if robots is None or meta is None:
        robots, meta = load_catalog(root)
    if strings is None:
        strings, _ = uc.load_strings()
    if labels is None or units is None:
        labels, units = field_labels_units()
    model = build_model(robots, meta, root)
    fresh = freshness_meta(robots, meta, root)
    return {page_file(lang): render_page(lang, robots, meta, model, strings, labels, units, fresh)
            for lang in ("en", "ko")}, model, fresh


def write():
    """Write changes.html and changes.ko.html. Returns a summary dict."""
    pages, model, fresh = build_all()
    for name, text in pages.items():
        with open(os.path.join(ROOT, name), "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
    st = model["stats"]
    return dict(st, latest=fresh.get("changes-latest-event", ""),
                bytes=len(pages["changes.html"]), pages=len(pages))


def check(root=None):
    """Everything wrong with the changes pages, as a list of messages. Used by validate.py.

    Fails on a missing page, a page that does not equal a fresh build from data/history, a page
    whose recorded data version / window is not the current data/robots.json meta (stale against
    the data version), a head that lost the GTM snippet, meta description, canonical or alternates,
    a page missing from sitemap.xml or llms.txt, a footer that does not link it, or an i18n key
    missing in one language.
    """
    root = root or ROOT
    err = []
    try:
        robots, meta = load_catalog(root)
    except Exception as e:
        return ["data/robots.json: could not read for the changes pages (%s)" % e]
    try:
        strings, _ = uc.load_strings()
    except Exception as e:
        return ["assets/i18n.js: could not read the changes strings (%s)" % e]
    for lang in ("en", "ko"):
        missing = [k for k in REQUIRED_I18N if k not in strings[lang]]
        if missing:
            err.append("assets/i18n.js: %s is missing %s" % (lang, ", ".join(missing)))
    extra = sorted(k for k in set(strings["en"]) | set(strings["ko"])
                   if (k == "nav_changes" or k.startswith("chg_"))
                   and k not in (set(strings["en"]) & set(strings["ko"])))
    if extra:
        err.append("assets/i18n.js: change-page keys not in both languages: %s" % ", ".join(extra))
    if any(e.startswith("assets/i18n.js") for e in err):
        return err

    try:
        pages, _, fresh = build_all(root, robots, meta, strings)
    except Exception as e:
        return err + ["changes pages could not be built from data/history (%s)" % e]
    sitemap = open(os.path.join(root, "sitemap.xml"), encoding="utf-8").read() \
        if os.path.exists(os.path.join(root, "sitemap.xml")) else ""
    llms = open(os.path.join(root, "llms.txt"), encoding="utf-8").read() \
        if os.path.exists(os.path.join(root, "llms.txt")) else ""
    for lang in ("en", "ko"):
        name = page_file(lang)
        path = os.path.join(root, name)
        if not os.path.exists(path):
            err.append("%s is missing: run python3 scripts/build_changes.py" % name)
            continue
        page = open(path, encoding="utf-8").read()
        for needle, why in (("GTM-N5QZLXVX", "the GTM snippet"),
                            ('<meta name="description"', "a meta description"),
                            ('rel="canonical"', "a canonical link"),
                            ('hreflang="en"', "the en alternate"),
                            ('hreflang="ko"', "the ko alternate"),
                            ('hreflang="x-default"', "the x-default alternate"),
                            ('nav("changes.html")', "the shared nav"),
                            ('<script src="assets/i18n.js">', "the string table")):
            if needle not in page:
                err.append("%s has no %s" % (name, why))
        # Freshness against the data version: the page states which data version and window it was
        # built for; both must be the current data/robots.json meta and history.
        for key in FRESHNESS_META:
            m = re.search(r'<meta name="%s" content="([^"]*)">' % re.escape(key), page)
            got = m.group(1) if m else ""
            if got != fresh.get(key, ""):
                err.append("%s is stale against the data version: %s is %r, catalog has %r — "
                           "run python3 scripts/build_changes.py" % (name, key, got, fresh.get(key, "")))
        if page != pages[name]:
            err.append("%s does not match data/history and data/robots.json: "
                       "run python3 scripts/build_changes.py" % name)
        if name not in sitemap:
            err.append("sitemap.xml does not list %s: run python3 scripts/build_sitemap.py" % name)
        if name not in llms:
            err.append("llms.txt does not list %s: run python3 scripts/build_llms.py" % name)

    app_path = os.path.join(root, "assets", "app.js")
    app_js = open(app_path, encoding="utf-8").read() if os.path.exists(app_path) else ""
    m = re.search(r"function footer\(meta\)\{.*?\n", app_js)
    foot = m.group(0) if m else ""
    if 'changes${ko?".ko":""}.html' not in foot or "nav_changes" not in foot:
        err.append("assets/app.js: the shared footer does not link changes.html (changes.ko.html in "
                   "Korean) with nav_changes")
    return err


def main():
    pages, model, fresh = build_all()
    for name, text in pages.items():
        with open(os.path.join(ROOT, name), "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
    err = check()
    if err:
        print("the changes pages have %d problem(s):" % len(err))
        for e in err:
            print("ERROR:", e)
        sys.exit(1)
    st = model["stats"]
    print("changes.html + changes.ko.html: %d week(s) with changes in the last %d weeks (%s – %s), "
          "%d added, %d field changes, %d status changes, %d removed or moved"
          % (st["weeks"], WEEKS, model["start"].isoformat(),
             (model["end"] + datetime.timedelta(days=6)).isoformat(),
             st["added"], st["fields"], st["status"], st["moved"]))


if __name__ == "__main__":
    main()
