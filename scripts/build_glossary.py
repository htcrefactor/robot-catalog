#!/usr/bin/env python3
"""Build the spec glossary and methodology pages (issue #179).

Two static pages, generated from data/spec_keys.json and data/glossary.json:

  glossary.html      English
  glossary.ko.html   Korean

Every spec key in data/spec_keys.json gets an entry: the definition of the field, the unit the
catalog displays it in, the usual measurement ambiguities (per key, or the group's own text when
the key does not override it), and the maker-stated qualifiers the record keeps in its note. The
record's core fields — the payload, runtime, speed and IP figures a robot page shows at the top —
have entries of their own, so every label on a robot page can link here.

Nothing on the page scores, ranks or recommends: definitions are descriptive, a maker's claim is
reported as a claim, and standards are cited by name and edition with a link to the publisher.
Keys published by a single model are listed apart, because a cross-maker definition does not apply
to them: the catalog records the maker's own figure and note.

The output is deterministic: re-running on unchanged input produces byte-identical files, which is
what scripts/validate.py compares against.

Run after scripts/merge.py, then scripts/build_sitemap.py and scripts/build_llms.py (which list
these pages), whenever the data or data/glossary.json changes.
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_usecases as uc  # shared helpers: the i18n table, escaping, phase-safe rendering

ROOT = uc.ROOT
BASE = uc.BASE
SPEC_KEYS = os.path.join(ROOT, "data", "spec_keys.json")
GLOSSARY = os.path.join(ROOT, "data", "glossary.json")

# The full-spec group order the site uses (assets/specs-i18n.js GROUPS). A group in the data that
# is not listed here is appended after these, so a new group never drops off the page.
GROUPS = ["Identity", "Dimensions & Mass", "Mobility & Performance", "Terrain & Navigation Limits",
          "Power & Battery", "Charging & Docking", "Environment & Protection", "Sensors & Perception",
          "Compute & Software", "Connectivity & Interfaces", "Payload & Mounting", "Manipulation",
          "Actuation & Joints", "Safety & Compliance", "Controls & Operation", "Audio, Lights & HMI",
          "Transport & Storage", "Commercial", "Support & warranty"]

# Record fields whose labels a robot page shows, with the i18n key of the label and the unit the
# record stores. scripts/validate.py checks that this map and assets/app.js agree, and that every
# field here has an entry in data/glossary.json.
FIELDS = [
    ("payload_kg", "payload", "kg"), ("weight_kg", "weight", "kg"),
    ("max_speed_mps", "max_speed", "m/s"), ("min_speed_mps", "min_speed", "m/s"),
    ("runtime_h", "runtime", "h"), ("battery_wh", "battery", "Wh"),
    ("ip_rating", "ip", ""), ("release_year", "released", ""), ("dof", "dof", ""),
    ("wheel_diameter_mm", "wheel_d", "mm"), ("wheel_count", "wheels", ""),
    ("max_slope_deg", "t_max_slope", "°"), ("max_step_height_mm", "t_max_step", "mm"),
    ("stairs", "t_stairs", ""), ("stairs_max_riser_mm", "t_stairs_riser", "mm"),
    ("min_turning_radius_mm", "t_turn", "mm"), ("ground_clearance_mm", "t_clearance", "mm"),
    ("min_door_width_mm", "t_door", "mm"),
    ("certifications", "certifications", ""), ("safety_standards", "standards", ""),
    ("safety_pl", "perf_level", ""),
    ("api_support", "api", ""), ("api_access", "api_access", ""), ("sdk_available", "sdk", ""),
    ("ros_support", "ros", ""), ("ros2_support", "ros2", ""), ("ros_distros", "ros_distros", ""),
    ("onboard_compute", "onboard", ""),
    ("compute_detail", "compute", ""), ("compute_soc", "compute_soc", ""),
    ("compute_tops", "compute_tops", "TOPS"), ("compute_memory_gb", "compute_memory", "GB"),
    ("battery_capacity_wh", "batt_capacity", "Wh"), ("battery_chemistry", "batt_chemistry", ""),
    ("battery_swappable", "batt_swappable", ""), ("charge_time_full_min", "batt_charge_time", "min"),
    ("auto_dock", "batt_auto_dock", ""), ("dock_type", "batt_dock_type", ""),
    ("opportunity_charging", "batt_opp_charging", ""), ("battery_certs", "batt_certs", ""),
    ("downloads", "dl_title", ""),
    ("product_family", "lin_family", ""), ("predecessor_ids", "lin_prev", ""),
    ("successor_ids", "lin_next", ""),
    ("warranty_period", "sup_warranty_period", ""), ("warranty_scope", "sup_warranty_scope", ""),
    ("service_model", "sup_service_model", ""), ("software_support_policy", "sup_software_support", ""),
    ("spare_parts_availability", "sup_spare_parts", ""),
]
FIELD_UNIT = {f: u for f, _, u in FIELDS}

# Keys the pages need from assets/i18n.js, in both languages.
REQUIRED_I18N = ["nav_glossary", "gl_title", "gl_meta", "gl_sub", "gl_method_h", "gl_method_1", "gl_method_2",
                 "gl_method_3", "gl_method_4", "gl_method_5", "gl_method_6", "gl_std_h",
                 "gl_std_sub", "gl_std_note", "gl_fields_h", "gl_fields_sub",
                 "gl_group_h", "gl_group_n", "gl_unit", "gl_amb", "gl_qual",
                 "gl_published", "gl_single_h", "gl_single_sub", "gl_single_n", "gl_search",
                 "gl_nomatch", "gl_shown", "gl_jump", "gl_note", "gl_links", "gl_updated",
                 "gl_open", "updated", "footer", "brand"]

esc = uc.esc
BASE_URL = BASE


def spec_keys():
    return json.load(open(SPEC_KEYS, encoding="utf-8")), json.load(open(GLOSSARY, encoding="utf-8"))


def group_slug(name):
    return re.sub(r"^-+|-+$", "", re.sub(r"[^a-z0-9]+", "-", str(name).lower()))


def page_file(lang):
    return "glossary" + (".ko" if lang == "ko" else "") + ".html"


def page_url(lang):
    return BASE_URL + page_file(lang)


def entry_text(entry, lang, what):
    """One language's field of an entry, or '' when the entry does not override the group text."""
    part = (entry or {}).get(lang) or {}
    v = part.get(what)
    return (v or "").strip()


def merged(entry, group, lang, what):
    """The key's own text, else the group's; '' when neither is set."""
    return entry_text(entry, lang, what) or entry_text(group, lang, what)


def head_html(lang, title, desc, canonical, alternates, jsonld):
    alt = "".join('<link rel="alternate" hreflang="%s" href="%s">' % (code, esc(url))
                  for code, url in alternates)
    ld = ('<script type="application/ld+json">%s</script>'
          % json.dumps(jsonld, ensure_ascii=False, separators=(",", ":")))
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
        '<meta property="og:type" content="article"><meta property="og:site_name" content="Robot Catalog">'
        '<meta property="og:title" content="%s"><meta property="og:description" content="%s">'
        '<meta property="og:url" content="%s"><meta name="twitter:card" content="summary">'
        "%s</head>\n" % (lang, alt, esc(desc), esc(title), esc(canonical), esc(title), esc(desc),
                         esc(canonical), ld))


def meta_description(T_, nkeys, nrobots):
    return T_("gl_meta")


def entry_html(anchor, title, unit, robots, T_, defn, amb, qual, n_label):
    bits = ['<div class="glrow" id="%s">' % esc(anchor),
            '<h3>%s%s%s</h3>' % (esc(title),
                                 (' <span class="glunit">%s</span>' % esc(unit)) if unit else "",
                                 (' <span class="small muted">%s</span>' % esc(n_label)) if n_label else ""),
            '<p>%s</p>' % esc(defn)]
    if amb:
        bits.append('<p class="small"><b>%s</b> %s</p>' % (esc(T_("gl_amb")), esc(amb)))
    if qual:
        bits.append('<p class="small"><b>%s</b> %s</p>' % (esc(T_("gl_qual")), esc(qual)))
    bits.append("</div>\n")
    return "".join(bits)


def render_page(lang, sk, gl, meta, strings, value_ko, group_ko):
    T_ = uc.T(strings, lang)
    groups = gl.get("groups") or {}
    keys = gl.get("keys") or {}
    fields = gl.get("fields") or {}
    by_group = {}
    for k in sk["keys"]:
        by_group.setdefault(k["group"], []).append(k)
    order = [g for g in GROUPS if g in by_group] + [g for g in sorted(by_group) if g not in GROUPS]
    title = T_("gl_title")
    desc = meta_description(T_, len(sk["keys"]), sk.get("robots_with_specs") or len(gl["keys"]))
    url = page_url(lang)
    alternates = [("en", page_url("en")), ("ko", page_url("ko")), ("x-default", page_url("en"))]
    jsonld = {"@context": "https://schema.org", "@type": "DefinedTermSet",
              "@id": url + "#glossary", "name": title, "description": desc, "url": url,
              "inLanguage": "en" if lang == "en" else "ko",
              "isPartOf": {"@type": "WebSite", "name": "Robot Catalog", "url": BASE_URL}}

    out = [head_html(lang, title + " — Robot Catalog", desc, url, alternates, jsonld)]
    out.append('<body><script>LANG="%s";document.documentElement.lang="%s";'
               'function setLang(l){location.href=l==="ko"?"glossary.ko.html":"glossary.html";}'
               'nav("glossary.html");</script>\n' % (lang, lang))
    out.append("<main>\n")
    out.append("<h1>%s</h1>\n" % esc(title))
    out.append('<p class="muted">%s</p>\n' % esc(T_("gl_sub")))
    out.append('<p class="small">%s</p>\n' % esc(T_("gl_links")))

    # How the catalog records a value.
    out.append('<div class="panel"><h2>%s</h2>\n<ul class="small">%s</ul>\n'
               % (esc(T_("gl_method_h")),
                  "".join("<li>%s</li>" % esc(T_("gl_method_%d" % n)) for n in range(1, 7))))
    out.append("</div>\n")

    # Standards cited by name only.
    stds = gl.get("standards") or []
    out.append('<div class="panel"><h2>%s</h2>\n<p class="small muted">%s</p>\n<ul class="small">'
               % (esc(T_("gl_std_h")), esc(T_("gl_std_sub"))))
    for s in stds:
        t = (s.get("title") or {}).get(lang) or (s.get("title") or {}).get("en") or ""
        note = (s.get("note") or {}).get(lang) or (s.get("note") or {}).get("en") or ""
        out.append('<li><a href="%s" target="_blank" rel="noopener">%s</a> — %s%s</li>'
                   % (esc(s.get("url") or ""), esc(s.get("name") or ""), esc(t),
                      (" <span class=\"muted\">%s</span>" % esc(note)) if note else ""))
    out.append('</ul>\n<p class="small muted">%s</p>\n</div>\n' % esc(T_("gl_std_note")))

    # Core record fields (payload, runtime, speed, IP …).
    out.append('<h2 id="fields">%s</h2>\n<p class="small muted">%s</p>\n'
               % (esc(T_("gl_fields_h")), esc(T_("gl_fields_sub"))))
    rows = []
    for field, key, unit in FIELDS:
        e = fields.get(field) or {}
        label = T_(key)
        rows.append(entry_html("f-" + field, label, unit, None, T_,
                               entry_text(e, lang, "definition"),
                               entry_text(e, lang, "ambiguity"),
                               entry_text(e, lang, "qualifier"), ""))
    out.append('<div class="glbox small">%s</div>\n' % "".join(rows))

    # Jump list.
    out.append('<div class="panel"><h2>%s</h2>\n<p class="small">%s</p>\n'
               % (esc(T_("gl_jump")),
                  " · ".join('<a href="#g-%s">%s</a> <span class="muted">%d</span>'
                             % (group_slug(g), esc(group_ko.get(g, g) if lang == "ko" else g),
                                len(by_group[g])) for g in order)))
    out.append('<p><input type="search" id="glq" data-i18n-ph="gl_search" style="min-width:280px"> '
               '<span class="small muted" id="glcount"></span></p>\n</div>\n')

    # One section per spec group: fields two or more models publish, then the single-model ones.
    for g in order:
        ent = groups.get(g) or {}
        amb = entry_text(ent, lang, "ambiguity")
        qual = entry_text(ent, lang, "qualifier")
        multi = [k for k in by_group[g] if k["robots"] >= 2]
        single = [k for k in by_group[g] if k["robots"] < 2]
        out.append('<section class="glgroup"><h2 id="g-%s">%s <span class="muted small">%d</span></h2>\n'
                   % (group_slug(g), esc(group_ko.get(g, g) if lang == "ko" else g), len(by_group[g])))
        if amb or qual:
            caveat = []
            if amb:
                caveat.append("<b>%s</b> %s" % (esc(T_("gl_amb")), esc(amb)))
            if qual:
                caveat.append("<b>%s</b> %s" % (esc(T_("gl_qual")), esc(qual)))
            out.append('<p class="small glcaveat">%s</p>\n' % " ".join(caveat))
        out.append('<div class="glbox">\n')
        for k in multi:
            e = keys.get(k["key"]) or {}
            out.append(entry_html("k-" + k["key"], k["label"], k["unit"], k["robots"], T_,
                                  entry_text(e, lang, "definition"),
                                  entry_text(e, lang, "ambiguity"),
                                  entry_text(e, lang, "qualifier"),
                                  T_("gl_published", {"n": k["robots"]})))
        out.append("</div>\n")
        if single:
            out.append('<details class="glsingle"><summary>%s <span class="muted small">%d</span></summary>\n'
                       '<p class="small muted">%s</p>\n<div class="glbox small">\n'
                       % (esc(T_("gl_single_h")), len(single), esc(T_("gl_single_sub"))))
            for k in single:
                e = keys.get(k["key"]) or {}
                out.append(entry_html("k-" + k["key"], k["label"], k["unit"], k["robots"], T_,
                                      entry_text(e, lang, "definition"), "", "",
                                      T_("gl_single_n", {"n": k["robots"]})))
            out.append("</div>\n</details>\n")
        out.append("</section>\n")

    out.append('<p class="small muted">%s</p>\n' % esc(T_("gl_note")))
    out.append('<p class="small muted">%s</p>\n' % esc(T_("gl_updated", {"d": meta.get("updated") or "—"})))
    out.append('<p class="small"><a href="specs.html">%s</a></p>\n' % esc(T_("gl_open")))
    out.append('</main><div id="foot"></div>\n')
    out.append('<script>document.getElementById("foot").innerHTML=footer({updated:"%s"});</script>\n'
               % esc(meta.get("updated") or ""))
    out.append('<script src="assets/glossary.js"></script></body></html>\n')
    return "".join(out)


def group_labels(strings):
    """Korean names for the spec groups, from assets/specs-i18n.js GROUP_KO (read, never copied)."""
    path = os.path.join(ROOT, "assets", "specs-i18n.js")
    src = open(path, encoding="utf-8").read()
    i = src.find("const GROUP_KO={")
    j = src.find("};", i)
    body = src[i:j]
    return {m.group(1): json.loads('"%s"' % m.group(2))
            for m in re.finditer(r'"([^"]+)"\s*:\s*"((?:[^"\\]|\\.)*)"', body)}


def check(sk, gl, strings=None):
    """Everything wrong with the glossary as data, as a list of messages. Used by
    scripts/validate.py, so CI fails on a spec key with no entry, an entry with no KO text, or an
    i18n key missing in one language."""
    err = []
    groups = gl.get("groups") or {}
    keys = gl.get("keys") or {}
    fields = gl.get("fields") or {}
    spec = {k["key"]: k for k in sk.get("keys") or []}
    for key, k in sorted(spec.items()):
        e = keys.get(key)
        if not e:
            err.append("data/glossary.json: no entry for spec key %r (%s) — every key in "
                       "data/spec_keys.json needs one" % (key, k["group"]))
            continue
        for lang in ("en", "ko"):
            d = entry_text(e, lang, "definition")
            if not d:
                err.append("data/glossary.json: %r has no %s definition" % (key, lang.upper()))
            extra = set((e.get(lang) or {})) - {"definition", "ambiguity", "qualifier"}
            if extra:
                err.append("data/glossary.json: %r.%s has unknown fields %s"
                           % (key, lang, ", ".join(sorted(extra))))
        if k["group"] not in groups:
            err.append("data/glossary.json: group %r has no ambiguity/qualifier text" % (k["group"],))
    for key in sorted(set(keys) - set(spec)):
        err.append("data/glossary.json: entry %r matches no spec key in data/spec_keys.json — "
                   "run python3 scripts/build_specs.py or delete the entry" % (key,))
    for field, label_key, _ in FIELDS:
        if field not in fields:
            err.append("data/glossary.json: no entry for record field %r, which a robot page links"
                       % (field,))
        elif not entry_text(fields[field], "en", "definition") or not entry_text(fields[field], "ko", "definition"):
            err.append("data/glossary.json: record field %r needs an EN and a KO definition" % (field,))
    for group, g in groups.items():
        for lang in ("en", "ko"):
            if not entry_text(g, lang, "ambiguity") and not entry_text(g, lang, "qualifier"):
                err.append("data/glossary.json: group %r has no %s caveat" % (group, lang.upper()))
    for s in gl.get("standards") or []:
        if not str(s.get("url") or "").startswith("https://"):
            err.append("data/glossary.json: standard %r needs an official https page" % (s.get("name"),))
        if not s.get("name"):
            err.append("data/glossary.json: a standard entry has no name")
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
    sk, gl = spec_keys()
    strings, value_ko = uc.load_strings()
    errs = check(sk, gl, strings)
    if errs:
        print("the glossary has %d problem(s):" % len(errs))
        for e in errs:
            print("ERROR:", e)
        sys.exit(1)
    meta = {"updated": json.load(open(os.path.join(ROOT, "data", "robots.json"), encoding="utf-8"))["meta"].get("updated")}
    group_ko = group_labels(strings)
    for lang in ("en", "ko"):
        with open(os.path.join(ROOT, page_file(lang)), "w", encoding="utf-8") as f:
            f.write(render_page(lang, sk, gl, meta, strings, value_ko, group_ko))
    n = len(sk["keys"])
    print("glossary.html + glossary.ko.html: %d spec keys, %d record fields, %d groups in 2 languages"
          % (n, len(FIELDS), len(gl.get("groups") or {})))


if __name__ == "__main__":
    main()
