#!/usr/bin/env python3
"""Build the Launch calendar pages, ICS feeds and Atom feed (issue #259).

Buyers and researchers cannot see which robots are about to ship: pre-order and in-development
records carried no dated milestones. Each record may now carry four optional fields — each with
its own maker source URL (where the maker states the date or the window):

  announced_date        YYYY-MM-DD   the day the maker announced / unveiled the robot
  preorder_open_date    YYYY-MM-DD   the day the maker opened orders or reservations
  first_delivery_date   YYYY-MM-DD   the day the maker states first customer deliveries
  ship_window           text         the maker's own words when only a period is given ("Q1 2027")

This script writes, deterministically from data/robots.json (its meta.updated is the reference
date — no clock of its own) and assets/i18n.js:

  launches.html, launches.ko.html     records with a future or recent milestone, grouped by month
  data/launches.ics                   one all-day VEVENT per dated milestone (RFC 5545)
  data/launches/<id>.ics              the same events for one robot (the "Add to calendar" link)
  launches.xml                        Atom 1.0 feed, one entry per robot with a launch milestone

"Future or recent" is the window from WINDOW_DAYS (180) days before the reference date to any
future date. Only milestones the maker states are listed: nothing is filled in, estimated,
scored or ranked, and a ship_window written in words is kept as text — it is never turned into
a date and has no calendar event. Records are ordered by date and then by name.

Run after scripts/merge.py (merge.py calls write_all() itself), then scripts/build_sitemap.py and
scripts/build_llms.py (which list these pages). scripts/validate.py runs check().
"""
import datetime
import html
import json
import os
import re
import sys
from urllib.parse import quote, urlsplit
from xml.etree import ElementTree as ET

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_usecases as uc  # shared helpers: the i18n table, escaping, T()

ROOT = uc.ROOT
BASE = uc.BASE

LAUNCH_DATE_FIELDS = ("announced_date", "preorder_open_date", "first_delivery_date")
LAUNCH_TEXT_FIELDS = ("ship_window",)
LAUNCH_FIELDS = LAUNCH_DATE_FIELDS + LAUNCH_TEXT_FIELDS
SOURCE_SUFFIX = "_source"
WINDOW_DAYS = 180

ICS_FILE = "data/launches.ics"
ICS_DIR = "data/launches"
ATOM_FILE = "launches.xml"
ATOM_NS = "http://www.w3.org/2005/Atom"
ATOM = "{%s}" % ATOM_NS

KIND_KEY = {"announced_date": "launches_m_announced",
            "preorder_open_date": "launches_m_preorder",
            "first_delivery_date": "launches_m_delivery"}
KIND_EN = {"announced_date": "Announced",
           "preorder_open_date": "Pre-order opened",
           "first_delivery_date": "First delivery"}
FIELD_ORDER = {f: i for i, f in enumerate(LAUNCH_DATE_FIELDS)}
MONTHS_EN = ("January", "February", "March", "April", "May", "June", "July", "August",
             "September", "October", "November", "December")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")

# Keys the pages need from assets/i18n.js, in both languages.
REQUIRED_I18N = [
    "nav_launches", "launches_title", "launches_meta", "launches_sub", "launches_window",
    "launches_data_version", "launches_stat_records", "launches_stat_dated", "launches_stat_windows",
    "launches_stat_months", "launches_by_month_h", "launches_by_month_sub", "launches_col_date",
    "launches_col_milestone", "launches_col_window", "launches_col_source", "launches_col_calendar",
    "launches_m_announced", "launches_m_preorder", "launches_m_delivery", "launches_add_cal",
    "launches_add_cal_t", "launches_windows_h", "launches_windows_sub", "launches_feeds_h",
    "launches_feeds_sub", "launches_ics", "launches_atom", "launches_none", "launches_none_windows",
    "launches_method_h", "launches_method_1", "launches_method_2", "launches_method_3",
    "launches_method_4", "launches_method_5", "launches_note", "launches_source", "launches_open",
    "launches_month_n", "launches_month_n1", "pv_unconfirmed", "pv_unconfirmed_t", "pv_unchecked_t",
    "col_maker", "col_status", "category", "robot", "brand", "footer", "updated",
]

# <meta> values scripts/validate.py reads to check the page against the current data version.
FRESHNESS_META = ("data-version", "launches-window-start", "launches-reference-date",
                  "launches-record-count")

esc = uc.esc


def page_file(lang):
    return "launches" + (".ko" if lang == "ko" else "") + ".html"


def page_url(lang):
    return BASE + page_file(lang)


def load_catalog(root=None):
    data = json.load(open(os.path.join(root or ROOT, "data", "robots.json"), encoding="utf-8"))
    return data.get("robots") or [], data.get("meta") or {}


def reference_date(meta):
    """The data date (robots.json meta.updated) is the calendar's reference day — no clock."""
    raw = str(meta.get("updated") or "")
    if DATE_RE.match(raw):
        try:
            return datetime.date.fromisoformat(raw)
        except ValueError:
            pass
    return datetime.date.today()


def window_start(ref):
    return ref - datetime.timedelta(days=WINDOW_DAYS)


def robot_title(rec, lang, value_ko=None):
    if lang == "ko":
        mk = rec.get("manufacturer_ko") or value_ko.get(rec.get("manufacturer"), rec.get("manufacturer")) or ""
        nm = rec.get("name_ko") or rec.get("name") or ""
    else:
        mk = rec.get("manufacturer") or ""
        nm = rec.get("name") or ""
    return " ".join(x for x in (mk, nm) if x) or rec.get("id") or ""


def _host(url):
    try:
        return urlsplit(url).netloc.replace("www.", "")
    except Exception:
        return url


def collect(robots, meta, value_ko=None):
    """The launch calendar model: dated milestones in the window, month groups and windows-only."""
    ref = reference_date(meta)
    start = window_start(ref)
    months = {}
    windows = []
    ids = set()
    for r in robots:
        rid = r.get("id") or ""
        rec = {k: r.get(k) for k in ("id", "name", "name_ko", "manufacturer", "manufacturer_ko",
                                     "category", "status", "country", "verification",
                                     "ship_window", "ship_window_source")}
        dated = []
        for field in LAUNCH_DATE_FIELDS:
            v = r.get(field)
            if not (isinstance(v, str) and DATE_RE.match(v)):
                continue
            try:
                d = datetime.date.fromisoformat(v)
            except ValueError:
                continue
            if d < start:
                continue
            dated.append({"id": rid, "field": field, "date": d.isoformat(), "source": r.get(field + SOURCE_SUFFIX),
                          "record": rec})
        if dated:
            ids.add(rid)
            for m in dated:
                months.setdefault(m["date"][:7], []).append(m)
        if isinstance(r.get("ship_window"), str) and r["ship_window"].strip() and not dated:
            ids.add(rid)
            windows.append(rec)
    for ym in months:
        months[ym].sort(key=lambda m: (m["date"], robot_title(m["record"], "en", value_ko).lower(),
                                       m["id"], FIELD_ORDER[m["field"]]))
    month_list = [(ym, months[ym]) for ym in sorted(months)]
    windows.sort(key=lambda rec: ((rec.get("manufacturer") or "").lower(), (rec.get("name") or "").lower(),
                                   rec.get("id") or ""))
    stats = {"records": len(ids), "dated": sum(len(ms) for _, ms in month_list),
             "windows": len(windows), "months": len(month_list)}
    return {"ref": ref, "start": start, "months": month_list, "windows": windows, "stats": stats}


def month_label(ym, lang):
    y, m = ym.split("-")
    if lang == "ko":
        return "%s년 %d월" % (y, int(m))
    return "%s %s" % (MONTHS_EN[int(m) - 1], y)


def freshness_meta(model, meta):
    return {"data-version": str(meta.get("version") or ""),
            "launches-window-start": model["start"].isoformat(),
            "launches-reference-date": model["ref"].isoformat(),
            "launches-record-count": str(model["stats"]["records"])}


# -------------------------------------------------------------------------------------------
# HTML pages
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
        '<link rel="alternate" type="application/atom+xml" title="Robot Catalog launch calendar" href="launches.xml">'
        "%s"
        '<script src="assets/i18n.js"></script><script src="assets/specs-i18n.js"></script>'
        '<script src="assets/app.js"></script>'
        '<meta name="description" content="%s"><title>%s</title>'
        '<link rel="canonical" href="%s">'
        "%s"
        '<meta property="og:type" content="website"><meta property="og:site_name" content="Robot Catalog">'
        '<meta property="og:title" content="%s"><meta property="og:description" content="%s">'
        '<meta property="og:url" content="%s"><meta name="twitter:card" content="summary">'
        "</head>\n" % (lang, alt, esc(desc), esc(title), esc(canonical), extra, esc(title),
                       esc(desc), esc(canonical))
    )


def _source_cell(url, T_):
    if not url:
        return "—"
    return '<a href="%s" target="_blank" rel="noopener" title="%s">%s ↗</a>' % (
        esc(url), esc(url), esc(_host(url)))


def _unconf(rec, T_):
    if rec.get("verification") == "official":
        return ""
    why = T_("pv_unconfirmed_t") if rec.get("verification") == "unconfirmed" else T_("pv_unchecked_t")
    return ' <span class="tag plain" title="%s">%s</span>' % (esc(why), esc(T_("pv_unconfirmed")))


def _cat_tag(rec, T_, value_ko):
    cat = rec.get("category") or ""
    label = value_ko.get(cat, cat) if T_.lang == "ko" else cat
    return '<span class="tag plain">%s</span>' % esc(label)


def _maker_name(rec, lang, value_ko):
    if lang == "ko":
        return rec.get("manufacturer_ko") or value_ko.get(rec.get("manufacturer"), rec.get("manufacturer")) or rec.get("manufacturer") or ""
    return rec.get("manufacturer") or ""


def _name(rec, lang):
    if lang == "ko":
        return rec.get("name_ko") or rec.get("name") or rec.get("id") or ""
    return rec.get("name") or rec.get("id") or ""


def _status_label(rec, T_, value_ko):
    st = rec.get("status") or ""
    return value_ko.get(st, st) if T_.lang == "ko" else st


def _milestone_row(m, lang, T_, value_ko):
    rec = m["record"]
    rid = rec["id"]
    win = rec.get("ship_window")
    cal = ('<a href="data/launches/%s.ics" download title="%s">%s</a>'
           % (esc(quote(rid, safe="")), esc(T_("launches_add_cal_t")), esc(T_("launches_add_cal"))))
    return (
        '<tr><td class="small"><time datetime="%s">%s</time></td>'
        '<td><a href="robot.html?id=%s">%s</a>%s</td>'
        '<td class="small">%s</td>'
        '<td><span class="tag plain">%s</span></td>'
        '<td class="small">%s</td>'
        '<td class="small">%s</td>'
        '<td class="small">%s</td></tr>'
        % (esc(m["date"]), esc(m["date"]), esc(quote(rid, safe="")),
           esc(_name(rec, lang)), _unconf(rec, T_),
           esc(_maker_name(rec, lang, value_ko)),
           esc(T_(KIND_KEY[m["field"]])),
           esc(win) if win else "—",
           _source_cell(m.get("source"), T_),
           cal)
    )


def _window_row(rec, lang, T_, value_ko):
    rid = rec["id"]
    return (
        '<tr><td><a href="robot.html?id=%s">%s</a>%s</td>'
        '<td class="small">%s</td>'
        '<td><span class="tag plain">%s</span></td>'
        '<td><b>%s</b></td>'
        '<td class="small">%s</td></tr>'
        % (esc(quote(rid, safe="")), esc(_name(rec, lang)), _unconf(rec, T_),
           esc(_maker_name(rec, lang, value_ko)),
           esc(_status_label(rec, T_, value_ko) or "—"),
           esc(rec.get("ship_window") or ""),
           _source_cell(rec.get("ship_window_source"), T_))
    )


def render_page(lang, model, meta, strings, value_ko, fresh):
    T_ = uc.T(strings, lang)
    title = T_("launches_title") + " — " + T_("brand")
    desc = T_("launches_meta")
    url = page_url(lang)
    alternates = [("en", page_url("en")), ("ko", page_url("ko")), ("x-default", page_url("en"))]
    extra = [(k, fresh.get(k, "")) for k in FRESHNESS_META]
    out = [head_html(lang, title, desc, url, alternates, extra)]
    out.append('<body><script>LANG="%s";document.documentElement.lang="%s";'
               'function setLang(l){location.href=l==="ko"?"launches.ko.html":"launches.html";}'
               'nav("launches.html");</script>\n' % (lang, lang))
    out.append("<main>\n")
    out.append("<h1>%s</h1>\n" % esc(T_("launches_title")))
    out.append('<p class="muted">%s</p>\n' % esc(T_("launches_sub")))
    out.append('<p class="small muted">%s · %s</p>\n' % (
        esc(T_("launches_window", {"start": model["start"].isoformat(), "ref": model["ref"].isoformat()})),
        esc(T_("launches_data_version", {"v": meta.get("version") or "—", "d": meta.get("updated") or "—"}))))

    st = model["stats"]
    out.append('<div class="stats">%s</div>\n' % "".join(
        '<div class="stat"><b>%d</b>%s</div>' % (st[k], esc(T_(label))) for k, label in (
            ("records", "launches_stat_records"), ("dated", "launches_stat_dated"),
            ("windows", "launches_stat_windows"), ("months", "launches_stat_months"))))

    out.append('<div class="panel"><h2>%s</h2>\n<p class="small muted">%s</p>\n'
               '<p class="small"><a href="data/launches.ics">%s</a> · <a href="launches.xml">%s</a></p></div>\n'
               % (esc(T_("launches_feeds_h")), esc(T_("launches_feeds_sub")),
                  esc(T_("launches_ics")), esc(T_("launches_atom"))))

    out.append("<h2>%s</h2>\n" % esc(T_("launches_by_month_h")))
    out.append('<p class="small muted">%s</p>\n' % esc(T_("launches_by_month_sub")))
    if not model["months"]:
        out.append('<p class="muted">%s</p>\n' % esc(T_("launches_none")))
    for ym, entries in model["months"]:
        n = len(entries)
        out.append('<section class="panel" id="m-%s">\n' % esc(ym))
        out.append('<h2>%s <span class="muted small">· %s</span></h2>\n'
                   % (esc(month_label(ym, lang)), esc(T_("launches_month_n1") if n == 1 else T_("launches_month_n", {"n": n}))))
        out.append('<div class="tablewrap"><table class="mega"><thead><tr>'
                   '<th>%s</th><th>%s</th><th>%s</th><th>%s</th><th>%s</th><th>%s</th><th>%s</th>'
                   "</tr></thead><tbody>\n" % (
                       esc(T_("launches_col_date")), esc(T_("robot")), esc(T_("col_maker")),
                       esc(T_("launches_col_milestone")), esc(T_("launches_col_window")),
                       esc(T_("launches_col_source")), esc(T_("launches_col_calendar"))))
        for m in entries:
            out.append(_milestone_row(m, lang, T_, value_ko) + "\n")
        out.append("</tbody></table></div>\n</section>\n")

    out.append('<section class="panel" id="windows">\n<h2>%s <span class="muted small">· %d</span></h2>\n'
               % (esc(T_("launches_windows_h")), len(model["windows"])))
    out.append('<p class="small muted">%s</p>\n' % esc(T_("launches_windows_sub")))
    if model["windows"]:
        out.append('<div class="tablewrap"><table class="mega"><thead><tr>'
                   '<th>%s</th><th>%s</th><th>%s</th><th>%s</th><th>%s</th></tr></thead><tbody>\n' % (
                       esc(T_("robot")), esc(T_("col_maker")), esc(T_("col_status")),
                       esc(T_("launches_col_window")), esc(T_("launches_col_source"))))
        for rec in model["windows"]:
            out.append(_window_row(rec, lang, T_, value_ko) + "\n")
        out.append("</tbody></table></div>\n")
    else:
        out.append('<p class="muted">%s</p>\n' % esc(T_("launches_none_windows")))
    out.append("</section>\n")

    out.append('<div class="panel"><h2>%s</h2>\n<ul class="small">%s</ul>\n</div>\n'
               % (esc(T_("launches_method_h")),
                  "".join("<li>%s</li>" % esc(T_("launches_method_%d" % n)) for n in range(1, 6))))

    out.append('</main><div id="foot"></div>\n')
    out.append('<script>document.getElementById("foot").innerHTML=footer({updated:"%s"});</script>\n'
               % esc(meta.get("updated") or ""))
    out.append("</body></html>\n")
    return "".join(out)


# -------------------------------------------------------------------------------------------
# ICS (RFC 5545)
def ics_escape(s):
    s = "" if s is None else str(s)
    s = s.replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,")
    return s.replace("\r\n", "\\n").replace("\n", "\\n").replace("\r", "\\n")


def ics_fold(line):
    """Fold one content line to at most 75 octets per physical line (RFC 5545 §3.1)."""
    raw = line.encode("utf-8")
    if len(raw) <= 75:
        return line
    parts, cur, n = [], "", 0
    limit = 75
    for ch in line:
        b = len(ch.encode("utf-8"))
        if n + b > limit:
            parts.append(cur)
            cur, n = " ", 1
            limit = 75
        cur += ch
        n += b
    parts.append(cur)
    return "\r\n".join(parts)


def ics_calendar(events, calname, caldesc):
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Robot Catalog//Launch calendar//EN",
             "CALSCALE:GREGORIAN", "METHOD:PUBLISH",
             "X-WR-CALNAME:" + ics_escape(calname), "X-WR-CALDESC:" + ics_escape(caldesc),
             "REFRESH-INTERVAL;VALUE=DURATION:P1D", "X-PUBLISHED-TTL:P1D"]
    for ev in events:
        lines += ["BEGIN:VEVENT", "UID:" + ev["uid"], "DTSTAMP:" + ev["dtstamp"],
                  "DTSTART;VALUE=DATE:" + ev["start"], "DTEND;VALUE=DATE:" + ev["end"],
                  "SUMMARY:" + ics_escape(ev["summary"]), "DESCRIPTION:" + ics_escape(ev["description"]),
                  "URL:" + ev["url"], "TRANSP:TRANSPARENT", "END:VEVENT"]
    lines.append("END:VCALENDAR")
    return "\r\n".join(ics_fold(l) for l in lines) + "\r\n"


def ics_event(m, ref):
    d = datetime.date.fromisoformat(m["date"])
    rec = m["record"]
    rid = m["id"]
    dtstamp = ref.strftime("%Y%m%dT000000Z")
    title = robot_title(rec, "en")
    page = BASE + "robot.html?id=" + quote(rid, safe="")
    desc = ["%s: %s" % (KIND_EN[m["field"]], m["date"])]
    if rec.get("ship_window"):
        desc.append("Maker-stated ship window: %s" % rec["ship_window"])
    if m.get("source"):
        desc.append("Maker source: %s" % m["source"])
    desc.append("Robot page: %s" % page)
    desc.append("Date stated by the maker only; Robot Catalog does not estimate or rank.")
    return {"uid": "%s-%s@robot-catalog.htcrefactor.github.io" % (rid, m["field"]),
            "dtstamp": dtstamp, "start": d.strftime("%Y%m%d"),
            "end": (d + datetime.timedelta(days=1)).strftime("%Y%m%d"),
            "summary": "%s — %s" % (title, KIND_EN[m["field"]]),
            "description": "\n".join(desc), "url": page, "record": rec, "id": rid}


def all_events(model):
    return [ics_event(m, model["ref"]) for _, entries in model["months"] for m in entries]


def full_ics(model):
    caldesc = ("Robot Catalog launch calendar: maker-stated launch milestones (announced, "
               "pre-order opened, first delivery) for mobile robots. Dates come only from the "
               "maker's own page or press release, each with its source URL. No estimates.")
    return ics_calendar(all_events(model), "Robot Catalog — Launch calendar", caldesc)


def per_record_ics(rid, rec, events, model):
    caldesc = ("Robot Catalog launch milestones for %s, as the maker states them, with sources."
               % robot_title(rec, "en"))
    return ics_calendar(events, "Robot Catalog — %s" % robot_title(rec, "en"), caldesc)


def build_feeds(model):
    """{relative path: ICS text} for the full feed and one file per robot with a dated milestone."""
    out = {ICS_FILE: full_ics(model)}
    by_id = {}
    for ev in all_events(model):
        by_id.setdefault(ev["id"], (ev["record"], []))[1].append(ev)
    for rid in sorted(by_id):
        rec, evs = by_id[rid]
        out["%s/%s.ics" % (ICS_DIR, rid)] = per_record_ics(rid, rec, evs, model)
    return out


# -------------------------------------------------------------------------------------------
# Atom feed (launches.xml)
def _atom_html(rec, dated, meta):
    bits = ["<ul>"]
    for m in dated:
        bits.append('<li>%s: %s — <a href="%s">%s</a> — <a href="%s">%s</a></li>' % (
            html.escape(KIND_EN[m["field"]]), html.escape(m["date"]),
            html.escape(m.get("source") or ""), html.escape(_host(m.get("source") or "")),
            html.escape(BASE + "robot.html?id=" + quote(rec["id"], safe="")), html.escape(rec["id"])))
    if rec.get("ship_window"):
        bits.append('<li>Ship window: %s — <a href="%s">%s</a></li>' % (
            html.escape(rec["ship_window"]), html.escape(rec.get("ship_window_source") or ""),
            html.escape(_host(rec.get("ship_window_source") or ""))))
    bits.append("</ul>")
    return "".join(bits)


def build_atom(model, meta):
    ref = model["ref"]
    stamp = ref.isoformat() + "T00:00:00Z"
    feed = ET.Element(ATOM + "feed")
    ET.SubElement(feed, ATOM + "title").text = "Robot Catalog — Launch calendar"
    ET.SubElement(feed, ATOM + "subtitle").text = (
        "Maker-stated robot launch milestones — announced date, pre-order open date, first "
        "delivery date and ship windows — with their maker source. Nothing is estimated or ranked.")
    ET.SubElement(feed, ATOM + "id").text = BASE + ATOM_FILE
    link = ET.SubElement(feed, ATOM + "link")
    link.set("rel", "self")
    link.set("type", "application/atom+xml")
    link.set("href", BASE + ATOM_FILE)
    link = ET.SubElement(feed, ATOM + "link")
    link.set("rel", "alternate")
    link.set("type", "text/html")
    link.set("href", BASE + "launches.html")
    ET.SubElement(feed, ATOM + "updated").text = stamp
    author = ET.SubElement(feed, ATOM + "author")
    ET.SubElement(author, ATOM + "name").text = "Robot Catalog"

    # one entry per record: dated records first by earliest milestone date, windows-only after
    by_id = {}
    for _, entries in model["months"]:
        for m in entries:
            by_id.setdefault(m["id"], {"record": m["record"], "dated": []})["dated"].append(m)
    items = []
    for rid, item in by_id.items():
        item["dated"].sort(key=lambda m: (m["date"], FIELD_ORDER[m["field"]]))
        items.append((item["dated"][0]["date"], robot_title(item["record"], "en").lower(), rid, item))
    for rec in model["windows"]:
        items.append(("9999", robot_title(rec, "en").lower(), rec["id"], {"record": rec, "dated": []}))
    items.sort(key=lambda x: (x[0], x[1], x[2]))

    for _, _, rid, item in items:
        rec, dated = item["record"], item["dated"]
        name = robot_title(rec, "en")
        parts = ["%s %s" % (KIND_EN[m["field"]], m["date"]) for m in dated]
        if rec.get("ship_window"):
            parts.append("ship window %s" % rec["ship_window"])
        e = ET.SubElement(feed, ATOM + "entry")
        ET.SubElement(e, ATOM + "title").text = "%s: %s" % (name, "; ".join(parts))
        ET.SubElement(e, ATOM + "id").text = "%s%s#%s" % (BASE, ATOM_FILE, quote(rid, safe=""))
        link = ET.SubElement(e, ATOM + "link")
        link.set("rel", "alternate")
        link.set("type", "text/html")
        link.set("href", BASE + "robot.html?id=" + quote(rid, safe=""))
        ET.SubElement(e, ATOM + "updated").text = stamp
        ET.SubElement(e, ATOM + "summary").text = "%s — %s" % (name, "; ".join(parts))
        content = ET.SubElement(e, ATOM + "content")
        content.set("type", "html")
        content.text = _atom_html(rec, dated, meta)
    ET.register_namespace("", ATOM_NS)
    if hasattr(ET, "indent"):
        ET.indent(feed, space=" ")
    body = ET.tostring(feed, encoding="unicode")
    return '<?xml version="1.0" encoding="utf-8"?>\n' + body + "\n"


# -------------------------------------------------------------------------------------------
# build / write
def build_all(root=None, robots=None, meta=None, strings=None, value_ko=None):
    """Every launch artifact as {relative path: text}. Deterministic — no clock of its own."""
    if robots is None or meta is None:
        robots, meta = load_catalog(root)
    if strings is None or value_ko is None:
        s, v = uc.load_strings()
        strings = strings if strings is not None else s
        value_ko = value_ko if value_ko is not None else v
    model = collect(robots, meta, value_ko)
    fresh = freshness_meta(model, meta)
    files = {}
    for lang in ("en", "ko"):
        files[page_file(lang)] = render_page(lang, model, meta, strings, value_ko, fresh)
    files.update(build_feeds(model))
    files[ATOM_FILE] = build_atom(model, meta)
    return files, model, fresh


def write_all(root=None, robots=None, meta=None, strings=None, value_ko=None):
    """Write the two pages, data/launches.ics, data/launches/<id>.ics and launches.xml."""
    root = root or ROOT
    files, model, fresh = build_all(root, robots, meta, strings, value_ko)
    for rel, text in files.items():
        path = os.path.join(root, rel)
        os.makedirs(os.path.dirname(path) or root, exist_ok=True)
        with open(path, "w", encoding="utf-8", newline="") as f:
            f.write(text)
    # remove stale per-robot calendar files
    ics_dir = os.path.join(root, ICS_DIR)
    removed = 0
    if os.path.isdir(ics_dir):
        for name in sorted(os.listdir(ics_dir)):
            rel = "%s/%s" % (ICS_DIR, name)
            if name.endswith(".ics") and rel not in files:
                os.remove(os.path.join(ics_dir, name))
                removed += 1
    return {"model": model, "fresh": fresh, "files": len(files), "removed": removed,
            "per_record": sum(1 for k in files if k.startswith(ICS_DIR + "/"))}


# -------------------------------------------------------------------------------------------
# validation
def parse_ics(text, where):
    """A small RFC 5545 reader: unfolds lines, parses properties, returns the VCALENDAR dict."""
    problems = []
    if "\r\n" not in text:
        problems.append("%s: ICS must use CRLF line endings (RFC 5545)" % where)
    if not text.endswith("\r\n"):
        problems.append("%s: ICS must end with CRLF" % where)
    raw_lines = text.split("\r\n")
    if raw_lines and raw_lines[-1] == "":
        raw_lines = raw_lines[:-1]
    lines = []
    for n, line in enumerate(raw_lines):
        if len(line.encode("utf-8")) > 75:
            problems.append("%s: line %d is longer than 75 octets (not folded)" % (where, n + 1))
        if line.startswith((" ", "\t")):
            if not lines:
                problems.append("%s: continuation line without a property at line %d" % (where, n + 1))
            else:
                lines[-1] += line[1:]
        else:
            lines.append(line)
    stack, cal = [], {"props": {}, "events": [], "props_all": []}
    cur = None
    for line in lines:
        if line == "BEGIN:VCALENDAR":
            stack.append("VCALENDAR")
        elif line == "END:VCALENDAR":
            if stack != ["VCALENDAR"]:
                problems.append("%s: END:VCALENDAR does not close the calendar" % where)
            stack.pop()
        elif line == "BEGIN:VEVENT":
            if stack != ["VCALENDAR"]:
                problems.append("%s: VEVENT outside VCALENDAR" % where)
            stack.append("VEVENT")
            cur = {}
        elif line == "END:VEVENT":
            if stack != ["VCALENDAR", "VEVENT"]:
                problems.append("%s: END:VEVENT does not close a VEVENT" % where)
            else:
                cal["events"].append(cur)
            cur = None
            stack.pop()
        elif ":" not in line:
            problems.append("%s: malformed content line %r" % (where, line[:60]))
        else:
            name_part, value = line.split(":", 1)
            name = name_part.split(";", 1)[0].upper()
            if cur is not None:
                cur[name] = value
            elif stack == ["VCALENDAR"]:
                if name in cal["props"]:
                    problems.append("%s: duplicate calendar property %s" % (where, name))
                cal["props"][name] = value
            else:
                problems.append("%s: property %s outside a component" % (where, name))
    if stack:
        problems.append("%s: unclosed component(s) %s" % (where, "/".join(stack)))
    if cal["props"].get("VERSION") != "2.0":
        problems.append("%s: VERSION must be 2.0" % where)
    if not cal["props"].get("PRODID"):
        problems.append("%s: PRODID is missing" % where)
    seen = set()
    for i, ev in enumerate(cal["events"]):
        at = "%s VEVENT %d" % (where, i + 1)
        for key in ("UID", "DTSTAMP", "DTSTART", "DTEND", "SUMMARY"):
            if not ev.get(key):
                problems.append("%s: %s is missing" % (at, key))
        uid = ev.get("UID")
        if uid in seen:
            problems.append("%s: duplicate UID %s" % (at, uid))
        seen.add(uid)
        ds = ev.get("DTSTART", "")
        if not re.fullmatch(r"\d{8}", ds):
            problems.append("%s: DTSTART must be a DATE value YYYYMMDD, got %r" % (at, ds))
        else:
            try:
                d1 = datetime.date(int(ds[:4]), int(ds[4:6]), int(ds[6:8]))
                de = ev.get("DTEND", "")
                d2 = datetime.date(int(de[:4]), int(de[4:6]), int(de[6:8]))
                if d2 <= d1:
                    problems.append("%s: DTEND must be after DTSTART" % at)
            except (ValueError, IndexError):
                problems.append("%s: DTSTART/DTEND is not a real date" % at)
        if not re.fullmatch(r"\d{8}T\d{6}Z", ev.get("DTSTAMP", "")):
            problems.append("%s: DTSTAMP must be a UTC date-time" % at)
    return cal, problems


def check(root=None):
    """Everything wrong with the launch calendar artifacts, as a list of messages."""
    root = root or ROOT
    err = []
    try:
        robots, meta = load_catalog(root)
    except Exception as e:
        return ["data/robots.json: could not read for the launch calendar (%s)" % e]
    try:
        strings, value_ko = uc.load_strings()
    except Exception as e:
        return ["assets/i18n.js: could not read the launch calendar strings (%s)" % e]
    for lang in ("en", "ko"):
        missing = [k for k in REQUIRED_I18N if k not in strings[lang]]
        if missing:
            err.append("assets/i18n.js: %s is missing %s" % (lang, ", ".join(missing)))
    extra = sorted(k for k in set(strings["en"]) | set(strings["ko"])
                   if (k == "nav_launches" or k.startswith("launches_"))
                   and k not in (set(strings["en"]) & set(strings["ko"])))
    if extra:
        err.append("assets/i18n.js: launch-calendar keys not in both languages: %s" % ", ".join(extra))
    if err:
        return err

    try:
        files, model, fresh = build_all(root, robots, meta, strings, value_ko)
    except Exception as e:
        return err + ["launch calendar could not be built from data/robots.json (%s)" % e]

    sitemap = open(os.path.join(root, "sitemap.xml"), encoding="utf-8").read() \
        if os.path.exists(os.path.join(root, "sitemap.xml")) else ""
    llms = open(os.path.join(root, "llms.txt"), encoding="utf-8").read() \
        if os.path.exists(os.path.join(root, "llms.txt")) else ""
    for lang in ("en", "ko"):
        name = page_file(lang)
        path = os.path.join(root, name)
        if not os.path.exists(path):
            err.append("%s is missing: run python3 scripts/build_launches.py" % name)
            continue
        page = open(path, encoding="utf-8").read()
        for needle, why in (("GTM-N5QZLXVX", "the GTM snippet"),
                            ('<meta name="description"', "a meta description"),
                            ('rel="canonical"', "a canonical link"),
                            ('hreflang="en"', "the en alternate"),
                            ('hreflang="ko"', "the ko alternate"),
                            ('hreflang="x-default"', "the x-default alternate"),
                            ('nav("launches.html")', "the shared nav"),
                            ('<script src="assets/i18n.js">', "the string table"),
                            ("data/launches.ics", "the calendar feed link"),
                            ("launches.xml", "the Atom feed link")):
            if needle not in page:
                err.append("%s has no %s" % (name, why))
        for key in FRESHNESS_META:
            m = re.search(r'<meta name="%s" content="([^"]*)">' % re.escape(key), page)
            got = m.group(1) if m else ""
            if got != fresh.get(key, ""):
                err.append("%s is stale against the data version: %s is %r, catalog has %r — "
                           "run python3 scripts/build_launches.py" % (name, key, got, fresh.get(key, "")))
        if page != files[name]:
            err.append("%s does not match data/robots.json: run python3 scripts/build_launches.py" % name)
        if name not in sitemap:
            err.append("sitemap.xml does not list %s: run python3 scripts/build_sitemap.py" % name)
        if name not in llms:
            err.append("llms.txt does not list %s: run python3 scripts/build_llms.py" % name)

    app_path = os.path.join(root, "assets", "app.js")
    app_js = open(app_path, encoding="utf-8").read() if os.path.exists(app_path) else ""
    if '["launches.html","nav_launches"]' not in app_js:
        err.append("assets/app.js: the nav does not link launches.html with nav_launches")

    # data/launches.ics and the per-robot files: exact fresh build, and parse as ICS.
    for rel in sorted(k for k in files if k.endswith(".ics")):
        path = os.path.join(root, rel)
        if not os.path.exists(path):
            err.append("%s is missing: run python3 scripts/build_launches.py" % rel)
            continue
        text = open(path, encoding="utf-8", newline="").read()
        cal, problems = parse_ics(text, rel)
        err += problems
        if rel == ICS_FILE and not cal["events"]:
            err.append("%s holds no VEVENT" % rel)
        if text != files[rel]:
            err.append("%s does not match data/robots.json: run python3 scripts/build_launches.py" % rel)
    ics_dir = os.path.join(root, ICS_DIR)
    if os.path.isdir(ics_dir):
        want = {os.path.basename(k) for k in files if k.startswith(ICS_DIR + "/")}
        got = {n for n in os.listdir(ics_dir) if n.endswith(".ics")}
        extra_files = sorted(got - want)
        if extra_files:
            err.append("data/launches/ holds %d stale calendar file(s): %s — run python3 scripts/build_launches.py"
                       % (len(extra_files), ", ".join(extra_files[:5])))

    # launches.xml: parses as Atom 1.0, equal to a fresh build, one entry per listed robot.
    atom_path = os.path.join(root, ATOM_FILE)
    if not os.path.exists(atom_path):
        err.append("%s is missing: run python3 scripts/build_launches.py" % ATOM_FILE)
    else:
        raw = open(atom_path, encoding="utf-8").read()
        try:
            feed = ET.fromstring(raw)
            if feed.tag != ATOM + "feed":
                err.append("%s: root element is not an Atom feed" % ATOM_FILE)
            for child in ("title", "id", "updated"):
                if not (feed.findtext(ATOM + child) or "").strip():
                    err.append("%s: feed %s is missing" % (ATOM_FILE, child))
            entries = feed.findall(ATOM + "entry")
            if len(entries) != model["stats"]["records"]:
                err.append("%s: %d entries, expected %d (one per listed robot)"
                           % (ATOM_FILE, len(entries), model["stats"]["records"]))
            for i, e in enumerate(entries):
                for child in ("id", "title", "updated"):
                    if not (e.findtext(ATOM + child) or "").strip():
                        err.append("%s: entry %d has no %s" % (ATOM_FILE, i + 1, child))
        except ET.ParseError as e:
            err.append("%s is not valid XML (%s)" % (ATOM_FILE, e))
        if raw != files[ATOM_FILE]:
            err.append("%s does not match data/robots.json: run python3 scripts/build_launches.py" % ATOM_FILE)
    return err


def main():
    result = write_all()
    err = check()
    if err:
        print("the launch calendar has %d problem(s):" % len(err))
        for e in err[:40]:
            print("ERROR:", e)
        sys.exit(1)
    m = result["model"]
    st = m["stats"]
    print("launches.html + launches.ko.html: %d robots, %d dated milestone(s) in %d month(s), "
          "%d ship window(s); data/launches.ics + %d per-robot .ics; launches.xml (%d entries)"
          % (st["records"], st["dated"], st["months"], st["windows"], result["per_record"], st["records"]))


if __name__ == "__main__":
    main()
