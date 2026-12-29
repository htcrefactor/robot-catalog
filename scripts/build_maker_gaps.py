#!/usr/bin/env python3
"""Build the maker spec-gap report (issue #260).

Three generated outputs, all from data/robots.json and assets/i18n.js only:

  makers-gaps.html                     English report page
  makers-gaps.ko.html                  Korean report page
  data/api/maker-gaps/<slug>.json      one file per manufacturer, alphabetical by maker
  data/api/maker-gaps/index.json       the endpoint list: makers, tracked fields, counts

For each maker the report lists the 10 core buyer fields that are still empty across the maker's
records, the models missing each value, and an EN and KO prefilled confirmation request a community
member can send to the maker. The 10 tracked fields are record keys from the catalog schema:

  length_mm, width_mm, height_mm, weight_kg, payload_kg, max_speed_mps, runtime_h, battery_wh,
  ip_rating, price

`price` is a group of the catalog's own price fields and counts as published when any one of
price_usd, price_note or price_observations is recorded (the same rule assets/app.js uses); every
other field is one record key whose value must be present. A field that has a value is never
listed: empty means the maker does not publish the value, or the catalog has not recorded it yet.
Nothing is estimated, derived or inferred from another field, a photo, a competitor or an
aggregator. A record's field is filled only when the maker states it publicly in an official source
(the maker's own page, datasheet, manual or press release) and that link is added to the record.
No private correspondence is stored.

Gaps are listed only: makers are sorted alphabetically by name, never by how many values they
publish, and no maker is scored or ranked. The page's <meta> has the catalog count so validate.py
can flag a stale report; the output is deterministic (no clock of its own — the dates come from
robots.json meta), so re-running on unchanged input produces byte-identical files, which is what
scripts/validate.py compares against.

Run after scripts/merge.py (merge.py calls write_all()), then scripts/build_sitemap.py and
scripts/build_llms.py (which list these pages), whenever data/robots.json changes.
"""
import json
import os
import re
import sys
from urllib.parse import quote

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_usecases as uc  # noqa: E402  (shared helpers: i18n table, escaping, T)
import build_api  # noqa: E402  (maker slugs, API file metadata: _file, API_BASE)
import build_makers  # noqa: E402  (maker page links and the maker's display name)

ROOT = uc.ROOT
BASE = uc.BASE
API_BASE = build_api.API_BASE
REPO = "https://github.com/htcrefactor/robot-catalog"
ISSUES_NEW = REPO + "/issues/new"
MAKER_FORM = ISSUES_NEW + "?template=maker_update.yml"

# The 10 core buyer fields (record keys in data/SCHEMA.md / data/robots.json), in report order.
# `rule` is "all" (the key has a value) or "any" (at least one of the listed keys has a value).
FIELDS = [
    {"key": "length_mm", "keys": ["length_mm"], "rule": "all", "unit": "mm"},
    {"key": "width_mm", "keys": ["width_mm"], "rule": "all", "unit": "mm"},
    {"key": "height_mm", "keys": ["height_mm"], "rule": "all", "unit": "mm"},
    {"key": "weight_kg", "keys": ["weight_kg"], "rule": "all", "unit": "kg"},
    {"key": "payload_kg", "keys": ["payload_kg"], "rule": "all", "unit": "kg"},
    {"key": "max_speed_mps", "keys": ["max_speed_mps"], "rule": "all", "unit": "m/s"},
    {"key": "runtime_h", "keys": ["runtime_h"], "rule": "all", "unit": "h"},
    {"key": "battery_wh", "keys": ["battery_wh"], "rule": "all", "unit": "Wh"},
    {"key": "ip_rating", "keys": ["ip_rating"], "rule": "all", "unit": ""},
    {"key": "price", "keys": ["price_usd", "price_note", "price_observations"], "rule": "any", "unit": ""},
]
FIELD_KEYS = [f["key"] for f in FIELDS]
FIELD_DEF = {f["key"]: f for f in FIELDS}
# assets/i18n.js keys of the field labels (already used on robot.html).
FIELD_LABEL = {
    "length_mm": "f_length", "width_mm": "f_width", "height_mm": "f_height",
    "weight_kg": "weight", "payload_kg": "payload", "max_speed_mps": "max_speed",
    "runtime_h": "runtime", "battery_wh": "battery", "ip_rating": "ip", "price": "price",
}

PAGE_FILES = {"en": "makers-gaps.html", "ko": "makers-gaps.ko.html"}
OUT_DIRNAME = os.path.join("data", "api", "maker-gaps")

# Keys the report needs from assets/i18n.js, in both languages.
REQUIRED_I18N = ["mg_title", "mg_meta", "mg_sub", "mg_stat_makers", "mg_stat_robots", "mg_stat_fields",
                 "mg_how_h", "mg_how_1", "mg_how_2", "mg_how_3", "mg_how_4", "mg_how_5",
                 "mg_fields_h", "mg_fields_sub", "mg_req_h", "mg_req_sub", "mg_tpl_en_label",
                 "mg_tpl_ko_label", "mg_req_copy", "mg_req_copied", "mg_req_fail", "mg_req_form",
                 "mg_copy_en", "mg_copy_ko", "mg_tpl_subject", "mg_tpl_body", "mg_col_field",
                 "mg_col_empty", "mg_col_models", "mg_empty_of", "mg_gap_none", "mg_n", "mg_nomatch",
                 "mg_maker_link", "mg_robot_link", "mg_note",
                 "f_length", "f_width", "f_height", "weight", "payload", "max_speed", "runtime",
                 "battery", "ip", "price", "search", "mk_n", "updated", "footer", "brand"]

esc = uc.esc

NOTE = ("Empty means no value is recorded: the maker does not publish it, or the catalog has not "
        "recorded it yet. Nothing is estimated, derived or inferred from another field. A field is "
        "filled only when the maker states it publicly in an official source (the maker's own page, "
        "datasheet, manual or press release) and that link is added to the record. No private "
        "correspondence is stored. Only the 10 tracked buyer fields are listed; makers are listed "
        "alphabetically and are not scored or ranked by how many values they publish.")


# ---------------------------------------------------------------- gap model
def has_val(v):
    """The site's hasVal() rule (assets/app.js): null/undefined, an empty list/dict and a blank
    string are empty; a stored 0 counts as a value."""
    if v is None:
        return False
    if isinstance(v, bool):
        return True
    if isinstance(v, (int, float)):
        return True
    if isinstance(v, str):
        return bool(v.strip())
    if isinstance(v, (list, dict)):
        return len(v) > 0
    return True


def field_filled(record, fdef):
    """True when the record has a value for the tracked field: the key itself, or — for a grouped
    field such as price — any one of its keys."""
    if fdef["rule"] == "any":
        return any(has_val(record.get(k)) for k in fdef["keys"])
    return all(has_val(record.get(k)) for k in fdef["keys"])


def gap_model(entry):
    """One maker's gaps: the tracked fields empty on at least one record, with the ids of the
    records missing each (sorted by id), and each record's own missing-field list."""
    rows = entry["robots"]  # sorted by id (build_api.maker_entries)
    fields = []
    missing_by = {r["id"]: [] for r in rows}
    for f in FIELDS:
        missing = [r["id"] for r in rows if not field_filled(r, f)]
        if not missing:
            continue
        fields.append({"key": f["key"], "keys": list(f["keys"]), "rule": f["rule"], "unit": f["unit"],
                       "empty_count": len(missing), "missing": missing})
        for rid in missing:
            missing_by[rid].append(f["key"])
    robots = [{"id": r["id"], "name": r.get("name") or r["id"], "missing": missing_by[r["id"]]}
              for r in rows]
    return {"fields": fields, "robots": robots, "missing_by": missing_by}


# ---------------------------------------------------------------- prefilled request
def field_label(key, T_):
    label = T_(FIELD_LABEL[key])
    unit = FIELD_DEF[key]["unit"]
    return "%s (%s)" % (label, unit) if unit else label


def request_text(entry, model, strings):
    """The prefilled confirmation request for one maker in EN and KO: subject and body. The body
    names each model with a gap and the fields it lacks; nothing private is added."""
    rows = sorted(entry["robots"], key=lambda r: ((r.get("name") or "").casefold(), r["id"]))
    out = {}
    for lang in ("en", "ko"):
        T_ = uc.T(strings, lang)
        lines = []
        for r in rows:
            keys = model["missing_by"][r["id"]]
            if not keys:
                continue
            nm = r.get("name_ko") if lang == "ko" and r.get("name_ko") else r.get("name")
            lines.append("- %s: %s" % (nm or r["id"], ", ".join(field_label(k, T_) for k in keys)))
        maker = entry.get("manufacturer_ko") if lang == "ko" and entry.get("manufacturer_ko") else entry["manufacturer"]
        vals = {"maker": maker, "fields": "\n".join(lines),
                "link": BASE + PAGE_FILES[lang] + "#" + entry["slug"]}
        out[lang] = {"subject": T_("mg_tpl_subject", vals), "body": T_("mg_tpl_body", vals)}
    return out


# ---------------------------------------------------------------- data/api/maker-gaps/
def build_api_files(robots_data, strings):
    """Every file under data/api/maker-gaps/: index.json and one <slug>.json per maker."""
    robots = robots_data["robots"]
    meta = robots_data["meta"]
    entries = build_api.maker_entries(robots)
    T_en, T_ko = uc.T(strings, "en"), uc.T(strings, "ko")
    files = {}
    models = {}
    items = []
    for e in entries:
        model = gap_model(e)
        models[e["slug"]] = model
        endpoint = API_BASE + "maker-gaps/" + e["slug"] + ".json"
        content = {"slug": e["slug"], "manufacturer": e["manufacturer"]}
        if e.get("manufacturer_ko"):
            content["manufacturer_ko"] = e["manufacturer_ko"]
        content.update({
            "count": e["count"],
            "endpoint": endpoint,
            "page": BASE + PAGE_FILES["en"] + "#" + e["slug"],
            "page_ko": BASE + PAGE_FILES["ko"] + "#" + e["slug"],
            "fields": model["fields"],
            "robots": model["robots"],
            "request": request_text(e, model, strings) if model["fields"] else None,
            "note": NOTE,
        })
        files[e["slug"] + ".json"] = build_api._file(meta, content)
        item = {"slug": e["slug"], "manufacturer": e["manufacturer"], "count": e["count"],
                "gap_fields": [f["key"] for f in model["fields"]], "endpoint": endpoint}
        if e.get("manufacturer_ko"):
            item["manufacturer_ko"] = e["manufacturer_ko"]
        items.append(item)
    index = {
        "name": "Robot Catalog maker spec gaps (issue #260)",
        "description": ("Per manufacturer, the 10 tracked buyer fields still empty across its records, "
                        "the models missing each value, and an EN/KO prefilled confirmation request. "
                        "Gaps only — no maker is scored or ranked, and empty means the maker does not "
                        "publish the value."),
        "page": BASE + PAGE_FILES["en"],
        "page_ko": BASE + PAGE_FILES["ko"],
        "base_url": API_BASE + "maker-gaps/",
        "counts": {"makers": len(items), "robots": len(robots), "fields": len(FIELDS)},
        "fields": [{"key": f["key"], "keys": list(f["keys"]), "rule": f["rule"], "unit": f["unit"],
                    "label_en": field_label(f["key"], T_en), "label_ko": field_label(f["key"], T_ko)}
                   for f in FIELDS],
        "makers": items,
        "note": NOTE,
    }
    files["index.json"] = build_api._file(meta, index)
    return files, entries, models


def write_all(root=ROOT):
    """Write the API files and the two report pages; remove stale files. Returns stats."""
    robots_data = json.load(open(os.path.join(root, "data", "robots.json"), encoding="utf-8"))
    strings, _value_ko = uc.load_strings()
    files, entries, models = build_api_files(robots_data, strings)
    out_dir = os.path.join(root, OUT_DIRNAME)
    os.makedirs(out_dir, exist_ok=True)
    removed = 0
    for name in sorted(set(os.listdir(out_dir)) - set(files)):
        path = os.path.join(out_dir, name)
        if os.path.isfile(path):
            os.remove(path)
            removed += 1
    for name, text in files.items():
        with open(os.path.join(out_dir, name), "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
    for lang in ("en", "ko"):
        with open(os.path.join(root, PAGE_FILES[lang]), "w", encoding="utf-8", newline="\n") as f:
            f.write(render_page(lang, robots_data, strings, entries, models))
    gaps = sum(len(m["fields"]) for m in models.values())
    return {"files": len(files), "makers": len(entries), "robots": len(robots_data["robots"]),
            "gap_fields": gaps, "removed": removed,
            "largest_bytes": max(len(t.encode("utf-8")) for t in files.values()),
            "page_bytes": max(os.path.getsize(os.path.join(root, PAGE_FILES[lang])) for lang in ("en", "ko"))}


# ---------------------------------------------------------------- pages
def page_url(lang):
    return BASE + PAGE_FILES[lang]


def head_html(lang, title, desc, canonical, alternates):
    alt = "".join('<link rel="alternate" hreflang="%s" href="%s">' % (code, esc(url))
                  for code, url in alternates)
    return (
        '<!doctype html><html lang="%s"><head>'
        '<script async src="https://www.googletagmanager.com/gtm.js?id=GTM-N5QZLXVX"></script>'
        '<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}'
        "gtag('js',new Date());</script>"
        '<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        '<link rel="stylesheet" href="assets/style.css">'
        '<link rel="alternate" type="application/atom+xml" title="Robot Catalog changes" href="feed.xml">'
        "%s"
        '<script src="assets/i18n.js"></script><script src="assets/app.js"></script>'
        '<meta name="description" content="%s"><title>%s</title>'
        '<link rel="canonical" href="%s">'
        '<meta property="og:type" content="website"><meta property="og:site_name" content="Robot Catalog">'
        '<meta property="og:title" content="%s"><meta property="og:description" content="%s">'
        '<meta property="og:url" content="%s"><meta name="twitter:card" content="summary">'
        "</head>\n" % (lang, alt, esc(desc), esc(title), esc(canonical), esc(title), esc(desc),
                       esc(canonical))
    )


def form_url(manufacturer):
    return MAKER_FORM + "&maker=" + quote(manufacturer, safe="")


def maker_section(api_e, model, mk_e, T_, lang, strings):
    """One maker's panel: the name (linking to its maker page), the models missing each empty field,
    and the links to its JSON and its prefilled EN/KO request."""
    name = build_makers.maker_name(mk_e, lang)
    sub = build_makers.name_sub(mk_e, lang)
    link = build_makers.entry_link(mk_e, lang)
    other_ko = build_makers.maker_name(mk_e, "ko")
    search_key = " ".join(dict.fromkeys([mk_e["name"], other_ko, api_e["slug"]])).lower()
    out = ['<section class="panel mg" id="%s" data-mg-name="%s">\n'
           % (esc(api_e["slug"]), esc(search_key))]
    out.append('<h2><a href="%s">%s</a> <span class="muted small">%s</span></h2>\n'
               % (esc(link), esc(name), esc(T_("mk_n", {"n": api_e["count"]}))))
    if sub:
        out.append('<p class="small muted" style="margin:-6px 0 8px">%s</p>\n' % esc(sub))
    if not model["fields"]:
        out.append('<p class="small muted">%s</p>\n' % esc(T_("mg_gap_none")))
    else:
        rows = {r["id"]: r for r in api_e["robots"]}
        out.append('<ul class="small">\n')
        for f in model["fields"]:
            names = []
            for rid in f["missing"]:
                r = rows[rid]
                nm = (r.get("name_ko") if lang == "ko" and r.get("name_ko") else r.get("name")) or rid
                names.append(esc(nm))
            out.append('<li><b>%s</b> <span class="muted">· %s</span> %s</li>\n'
                       % (esc(field_label(f["key"], T_)),
                          esc(T_("mg_empty_of", {"n": f["empty_count"], "m": api_e["count"]})),
                          ", ".join(names)))
        out.append('</ul>\n')
    out.append('<p class="small"><a href="data/api/maker-gaps/%s.json">JSON</a> · '
               '<button class="btn inline" type="button" data-mg="%s" data-lang="en">%s</button> · '
               '<button class="btn inline" type="button" data-mg="%s" data-lang="ko">%s</button> · '
               '<a href="%s" target="_blank" rel="noopener">%s</a></p>\n'
               % (esc(api_e["slug"]), esc(api_e["slug"]), esc(T_("mg_copy_en")),
                  esc(api_e["slug"]), esc(T_("mg_copy_ko")),
                  esc(form_url(api_e["manufacturer"])), esc(T_("mg_req_form"))))
    out.append('</section>\n')
    return "".join(out)


def page_script(T_):
    """The page's small script: template copy buttons, per-maker prefilled request copy (fetched
    from data/api/maker-gaps/<slug>.json) and the maker search filter."""
    strings = json.dumps({"copied": T_("mg_req_copied"), "fail": T_("mg_req_fail"),
                          "n": T_("mg_n"), "nomatch": T_("mg_nomatch")}, ensure_ascii=False)
    return (
        "<script>\n(function(){\nvar S=%s;\n"
        "function copyText(text,btn){var old=btn.dataset.old||btn.textContent;btn.dataset.old=old;\n"
        " function done(){btn.textContent=S.copied;setTimeout(function(){btn.textContent=old;},1600);}\n"
        " function fail(){btn.textContent=S.fail;setTimeout(function(){btn.textContent=old;},1800);}\n"
        " if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(text).then(done,fail);}else{fail();}}\n"
        "document.querySelectorAll('[data-copy-tpl]').forEach(function(b){b.addEventListener('click',function(){\n"
        " var el=document.getElementById(b.getAttribute('data-copy-tpl'));if(el)copyText(el.textContent,b);});});\n"
        "document.addEventListener('click',function(e){var b=e.target.closest&&e.target.closest('button[data-mg]');if(!b)return;\n"
        " var slug=b.getAttribute('data-mg'),lang=b.getAttribute('data-lang')||'en';\n"
        " fetch('data/api/maker-gaps/'+encodeURIComponent(slug)+'.json',{cache:'no-cache'}).then(function(r){return r.json();}).then(function(d){\n"
        "  var rq=(d.request||{})[lang]||{};var text=(rq.subject?'Subject: '+rq.subject+'\\n\\n':'')+(rq.body||'');\n"
        "  if(text)copyText(text,b);\n"
        " }).catch(function(){var old=b.textContent;b.textContent=S.fail;setTimeout(function(){b.textContent=old;},1800);});});\n"
        "var q=document.getElementById('mgq'),n=document.getElementById('mgn'),secs=document.querySelectorAll('section.mg');\n"
        "function upd(){var v=(q&&q.value||'').trim().toLowerCase(),c=0;secs.forEach(function(s){var hit=!v||(s.getAttribute('data-mg-name')||'').indexOf(v)>=0;s.style.display=hit?'':'none';if(hit)c++;});\n"
        " if(n)n.textContent=S.n.replace('{n}',c)+(c?'':' · '+S.nomatch);}\n"
        "if(q){q.addEventListener('input',upd);upd();}\n})();\n</script>\n" % strings
    )


def render_page(lang, robots_data, strings, entries, models):
    robots, meta = robots_data["robots"], robots_data["meta"]
    T_ = uc.T(strings, lang)
    title, desc = T_("mg_title"), T_("mg_meta")
    url = page_url(lang)
    alternates = [("en", page_url("en")), ("ko", page_url("ko")), ("x-default", page_url("en"))]
    out = [head_html(lang, title + " — Robot Catalog", desc, url, alternates)]
    out.append('<body><script>LANG="%s";document.documentElement.lang="%s";'
               'function setLang(l){location.href=l==="ko"?"makers-gaps.ko.html":"makers-gaps.html";}'
               'nav("makers-gaps.html");</script>\n' % (lang, lang))
    out.append("<main>\n")
    out.append("<h1>%s</h1>\n" % esc(title))
    out.append('<p class="muted">%s</p>\n' % esc(T_("mg_sub")))
    out.append('<div class="stats"><div><b>%d</b><span>%s</span></div><div><b>%d</b><span>%s</span></div>'
               '<div><b>%d</b><span>%s</span></div></div>\n'
               % (len(entries), esc(T_("mg_stat_makers")), len(robots), esc(T_("mg_stat_robots")),
                  len(FIELDS), esc(T_("mg_stat_fields"))))
    out.append('<div class="panel"><h2>%s</h2><ul class="small">%s</ul>\n'
               % (esc(T_("mg_how_h")),
                  "".join("<li>%s</li>" % esc(T_("mg_how_%d" % n)) for n in range(1, 6))))
    out.append('<h3>%s</h3><p class="small muted">%s</p><p class="small">%s</p>\n'
               % (esc(T_("mg_fields_h")), esc(T_("mg_fields_sub")),
                  " · ".join(esc(field_label(k, T_)) for k in FIELD_KEYS)))
    out.append('<p class="small muted">%s</p></div>\n' % esc(T_("mg_note")))
    # Confirmation request templates: both languages on every page, with the placeholders shown.
    out.append('<div class="panel" id="request"><h2>%s</h2>\n<p class="small muted">%s</p>\n'
               % (esc(T_("mg_req_h")), esc(T_("mg_req_sub"))))
    for code in ("en", "ko"):
        Ti = uc.T(strings, code)
        subject = Ti("mg_tpl_subject", {"maker": "{maker}"})
        body = Ti("mg_tpl_body", {"maker": "{maker}", "fields": "{fields}", "link": "{link}"})
        tid = "mgTpl" + code.capitalize()
        label = T_("mg_tpl_%s_label" % code)
        out.append('<h3>%s</h3>\n<pre class="mgreq" id="%s">Subject: %s\n\n%s</pre>\n'
                   '<p><button class="btn" type="button" data-copy-tpl="%s">%s</button></p>\n'
                   % (esc(label), tid, esc(subject), esc(body), tid, esc(T_("mg_req_copy"))))
    out.append('<p class="small"><a href="%s?template=maker_update.yml" target="_blank" rel="noopener">%s</a></p>\n</div>\n'
               % (esc(ISSUES_NEW), esc(T_("mg_req_form"))))
    out.append('<p class="small"><a href="data/api/maker-gaps/index.json">data/api/maker-gaps/index.json</a> · '
               '<a href="maker/index%s.html">%s</a></p>\n'
               % (".ko" if lang == "ko" else "", esc(T_("nav_makers"))))
    out.append('<div class="controls"><input type="search" id="mgq" placeholder="%s" aria-label="%s">'
               '<span class="small muted" id="mgn"></span></div>\n'
               % (esc(T_("search")), esc(T_("search"))))
    out.append('<div id="mglist">\n')
    mk_by = {e["name"]: e for e in build_makers.maker_entries(robots)}
    for e in entries:
        out.append(maker_section(e, models[e["slug"]], mk_by[e["manufacturer"]], T_, lang, strings))
    out.append('</div>\n')
    out.append('<p class="small muted">%s</p>\n' % esc(T_("updated", {"d": meta.get("updated") or "—"})))
    out.append("</main><div id=\"foot\"></div>\n")
    out.append(page_script(T_))
    out.append('<script>document.getElementById("foot").innerHTML=footer({updated:"%s"});</script>\n'
               % esc(meta.get("updated") or ""))
    out.append("</body></html>\n")
    return "".join(out)


# ---------------------------------------------------------------- validation
def check(root=ROOT):
    """Everything wrong with the maker spec-gap report, as a list of messages. Used by
    scripts/validate.py: the API files and both pages must equal a fresh build, no field listed may
    actually have a value, the pages keep the house head and are in sitemap.xml and llms.txt, the
    mg_* strings exist in EN and KO, and the maker pages and robot.html link to the report."""
    err = []
    try:
        robots_data = json.load(open(os.path.join(root, "data", "robots.json"), encoding="utf-8"))
        strings, _value_ko = uc.load_strings()
    except Exception as e:
        return ["build_maker_gaps: could not read data/robots.json or assets/i18n.js (%s)" % e]
    robots, meta = robots_data["robots"], robots_data["meta"]
    ids = {r["id"]: r for r in robots}
    files, entries, models = build_api_files(robots_data, strings)

    # 1. data/api/maker-gaps/: every file equals a fresh build; no missing, stale or orphan file.
    out_dir = os.path.join(root, OUT_DIRNAME)
    if not os.path.isdir(out_dir):
        err.append("data/api/maker-gaps/ is missing: run python3 scripts/build_maker_gaps.py")
        disk = set()
    else:
        disk = {n for n in os.listdir(out_dir) if os.path.isfile(os.path.join(out_dir, n))}
    for rel in sorted(set(files) - disk):
        err.append("data/api/maker-gaps/%s is missing: run python3 scripts/build_maker_gaps.py" % rel)
    for rel in sorted(disk - set(files)):
        err.append("data/api/maker-gaps/%s is not produced by the data: run python3 scripts/build_maker_gaps.py" % rel)
    for rel in sorted(disk & set(files)):
        raw = open(os.path.join(out_dir, rel), encoding="utf-8").read()
        if raw != files[rel]:
            err.append("data/api/maker-gaps/%s does not match data/robots.json: "
                       "run python3 scripts/build_maker_gaps.py" % rel)

    # 2. The files on disk, read directly: a field listed as empty must really have no value.
    for e in entries:
        slug = e["slug"]
        path = os.path.join(out_dir, slug + ".json")
        if not os.path.exists(path):
            continue
        try:
            doc = json.load(open(path, encoding="utf-8"))
        except Exception as ex:
            err.append("data/api/maker-gaps/%s.json is not valid JSON (%s)" % (slug, ex))
            continue
        if doc.get("manufacturer") != e["manufacturer"] or doc.get("count") != e["count"]:
            err.append("data/api/maker-gaps/%s.json: manufacturer/count do not match data/robots.json" % slug)
            continue
        owned = {r["id"] for r in e["robots"]}
        listed = set()
        per_field = {}
        for fe in doc.get("fields") or []:
            key = fe.get("key")
            fdef = FIELD_DEF.get(key)
            if fdef is None:
                err.append("data/api/maker-gaps/%s.json: %r is not one of the 10 tracked fields" % (slug, key))
                continue
            listed.add(key)
            miss = fe.get("missing") or []
            per_field[key] = set(miss)
            if fe.get("empty_count") != len(miss):
                err.append("data/api/maker-gaps/%s.json: %s empty_count %r does not match its %d missing ids"
                           % (slug, key, fe.get("empty_count"), len(miss)))
            if not miss:
                err.append("data/api/maker-gaps/%s.json: %s is listed with no missing record" % (slug, key))
            for rid in miss:
                r = ids.get(rid)
                if r is None or rid not in owned:
                    err.append("data/api/maker-gaps/%s.json: %s lists %r, which is not one of this maker's records"
                               % (slug, key, rid))
                elif field_filled(r, fdef):
                    err.append("data/api/maker-gaps/%s.json: %s is listed as empty for %s, but the record has "
                               "a value — a field listed must actually be empty" % (slug, key, rid))
        for r in e["robots"]:
            for f in FIELDS:
                if not field_filled(r, f) and f["key"] not in listed:
                    err.append("data/api/maker-gaps/%s.json: %s is empty on %s but not listed"
                               % (slug, f["key"], r["id"]))
        for rb in doc.get("robots") or []:
            rid = rb.get("id")
            want = [k for k in FIELD_KEYS if rid in per_field.get(k, set())]
            if rb.get("missing") != want:
                err.append("data/api/maker-gaps/%s.json: robots[] missing list for %r disagrees with fields[]"
                           % (slug, rid))
            if rid not in owned:
                err.append("data/api/maker-gaps/%s.json: robots[] names %r, not a record of this maker"
                           % (slug, rid))

    # 3. Both report pages: fresh build, house head, native search, listed in sitemap and llms.txt.
    sitemap_path = os.path.join(root, "sitemap.xml")
    sitemap_text = open(sitemap_path, encoding="utf-8").read() if os.path.exists(sitemap_path) else ""
    llms_path = os.path.join(root, "llms.txt")
    llms_text = open(llms_path, encoding="utf-8").read() if os.path.exists(llms_path) else ""
    for lang in ("en", "ko"):
        name = PAGE_FILES[lang]
        path = os.path.join(root, name)
        if not os.path.exists(path):
            err.append("%s is missing: run python3 scripts/build_maker_gaps.py" % name)
            continue
        page = open(path, encoding="utf-8").read()
        if page != render_page(lang, robots_data, strings, entries, models):
            err.append("%s does not match data/robots.json: run python3 scripts/build_maker_gaps.py" % name)
        for needle, why in (("GTM-N5QZLXVX", "the GTM snippet"), ('<meta name="description"', "a meta description"),
                            ('rel="canonical"', "a canonical link"), ('hreflang="en"', "an EN alternate"),
                            ('hreflang="ko"', "a KO alternate"), ("data/api/maker-gaps/index.json", "the API index link"),
                            ('id="mgq"', "the maker search box"), ("data-copy-tpl", "a template copy button"),
                            ("data-mg=", "a per-maker request copy button")):
            if needle not in page:
                err.append("%s has no %s (issue #260)" % (name, why))
        if name not in sitemap_text:
            err.append("sitemap.xml does not list %s: run python3 scripts/build_sitemap.py" % name)
        if name not in llms_text:
            err.append("llms.txt does not list %s: run python3 scripts/build_llms.py" % name)

    # 4. i18n: every string the report uses exists in both languages, with key parity.
    for k in REQUIRED_I18N:
        for lang in ("en", "ko"):
            if not str(strings[lang].get(k, "")).strip():
                err.append("assets/i18n.js: no %s string for %r, which makers-gaps.html uses (issue #260)"
                           % (lang.upper(), k))
    extra = set(strings["en"]) ^ set(strings["ko"])
    if extra:
        err.append("assets/i18n.js: keys that are not in both languages: %s" % ", ".join(sorted(extra)))

    # 5. Links: each maker profile page and the robot page Report-error area point at the report.
    api_slug = {e["manufacturer"]: e["slug"] for e in entries}
    mk_dir = os.path.join(root, "maker")
    if os.path.isdir(mk_dir):
        for e in build_makers.maker_entries(robots):
            if not e["slug"]:
                continue
            for lang in ("en", "ko"):
                name = build_makers.page_file(e["slug"], lang)
                path = os.path.join(mk_dir, name)
                if not os.path.exists(path):
                    err.append("maker/%s is missing: run python3 scripts/build_makers.py" % name)
                    continue
                want = "makers-gaps%s.html#%s" % (".ko" if lang == "ko" else "",
                                                  api_slug.get(e["name"], e["slug"]))
                if want not in open(path, encoding="utf-8").read():
                    err.append("maker/%s does not link %s: run python3 scripts/build_makers.py" % (name, want))
    robot_html = open(os.path.join(root, "robot.html"), encoding="utf-8").read()
    for needle, why in (("mg_robot_link", "the maker spec-gap link label (mg_robot_link)"),
                        ("makers-gaps", "a link to makers-gaps.html"),
                        ("apiMakerSlug(", "the API maker slug helper apiMakerSlug()")):
        if needle not in robot_html:
            err.append("robot.html has no %s (issue #260)" % why)
    app_js_path = os.path.join(root, "assets", "app.js")
    app_js = open(app_js_path, encoding="utf-8").read() if os.path.exists(app_js_path) else ""
    if "function apiMakerSlug(" not in app_js:
        err.append("assets/app.js: no apiMakerSlug() helper for the makers-gaps anchor (issue #260)")
    if not meta.get("updated"):
        err.append("data/robots.json: meta.updated is missing, so the report dates cannot be checked")
    return err


def main():
    stats = write_all(ROOT)
    print("makers-gaps: %d makers, %d robots, %d gap field entries -> data/api/maker-gaps/ (%d files, largest %d bytes), %s + %s (%d bytes)"
          % (stats["makers"], stats["robots"], stats["gap_fields"], stats["files"],
             stats["largest_bytes"], PAGE_FILES["en"], PAGE_FILES["ko"], stats["page_bytes"]))
    errs = check(ROOT)
    if errs:
        print("the maker spec-gap report has %d problem(s):" % len(errs))
        for e in errs[:60]:
            print("ERROR:", e)
        sys.exit(1)


if __name__ == "__main__":
    main()
