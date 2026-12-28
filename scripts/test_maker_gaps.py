#!/usr/bin/env python3
"""Tests for the maker spec-gap report (issue #260): makers-gaps.html / makers-gaps.ko.html and
data/api/maker-gaps/<slug>.json (+ index.json).

1. Data files: every maker in data/robots.json has one data/api/maker-gaps/<slug>.json (the slug
   scripts/build_api.py assigns), index.json lists every maker alphabetically by name, its
   gap_fields agree with the per-maker files, and the counts match data/robots.json.
2. No field listed that actually has a value: an independent read of every per-maker file on disk
   checks that every (field, robot) listed as empty really has no value for that field (price: none
   of price_usd, price_note, price_observations), and that every tracked field that is empty on a
   record is listed. No score/ranking field is stored.
3. Pages: both report pages list the makers alphabetically (same order in EN and KO), carry the
   GTM-N5QZLXVX snippet, meta description, canonical and EN/KO alternates, the maker search box,
   the template copy buttons and the per-maker EN/KO request copy buttons, and sit in sitemap.xml
   and llms.txt.
4. Request text: each maker file carries an EN and a KO prefilled request; it names the maker, at
   least one model and a missing field, points at the report anchor, and carries no e-mail address
   (no private correspondence is stored).
5. Links and the slug helper: every maker profile page links makers-gaps(.ko).html#<slug>, and the
   shipped apiMakerSlug() in assets/app.js (run through quickjs when installed, else Node.js)
   returns the same slug as scripts/build_api.py for all 465 makers.

Run: python3 scripts/test_maker_gaps.py
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAP_DIR = os.path.join(ROOT, "data", "api", "maker-gaps")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_api  # noqa: E402
import build_maker_gaps  # noqa: E402

fails = []
QUIET = False  # scripts/validate.py sets this so the check runs without printing its ok lines


def ok(cond, label, detail=""):
    if not QUIET:
        print(("ok   " if cond else "FAIL ") + label + (("  — " + detail) if detail and not cond else ""))
    if not cond:
        fails.append(label)


# ---------------------------------------------------------------- independent emptiness read
def value_present(v):
    """A value the record stores: not null, not a blank string, not an empty list/dict; 0 counts."""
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


def field_has_value(r, key, keys, rule):
    if rule == "any":
        return any(value_present(r.get(k)) for k in keys)
    return all(value_present(r.get(k)) for k in keys)


# ---------------------------------------------------------------- the shipped slug helper
JS_TEST = r"""
function __run(robots, names) {
  var out = {};
  for (var i = 0; i < names.length; i++) out[names[i]] = apiMakerSlug(robots, names[i]);
  return out;
}
"""

STUB = """
var localStorage={getItem:()=>null,setItem:()=>{}};
var matchMedia=()=>({matches:false});
var document={documentElement:{dataset:{},lang:""},addEventListener:()=>{},querySelectorAll:()=>[],getElementById:()=>null,write:()=>{}};
var navigator={language:"en"};
var location={href:"https://htcrefactor.github.io/robot-catalog/robot.html"};
"""


def run_slug_helper(robots, names):
    app = open(os.path.join(ROOT, "assets", "app.js"), encoding="utf-8").read()
    i18n = open(os.path.join(ROOT, "assets", "i18n.js"), encoding="utf-8").read()
    slim = [{"manufacturer": r.get("manufacturer")} for r in robots]
    body = (STUB + "\n" + i18n + "\n" + app + "\nvar __R=" + json.dumps(slim, ensure_ascii=False)
            + ";\nvar __N=" + json.dumps(names, ensure_ascii=False) + ";\n" + JS_TEST + "\n")
    try:
        import quickjs  # type: ignore
    except ImportError:
        quickjs = None
    if quickjs is not None:
        try:
            return json.loads(quickjs.Context().eval(body + "JSON.stringify(__run(__R, __N));")), "quickjs"
        except Exception as e:
            return None, "quickjs failed: %s" % e
    node = shutil.which("node")
    if not node:
        return None, "no JS engine (quickjs not installed, node not found)"
    fd, path = tempfile.mkstemp(suffix=".js", prefix="maker_gaps_")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(body + "console.log(JSON.stringify(__run(__R, __N)));\n")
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


def check(root):
    """Return (errors, info). Used by scripts/validate.py (CI) and main()."""
    errors, info = [], {}
    robots_doc = json.load(open(os.path.join(root, "data", "robots.json"), encoding="utf-8"))
    robots = robots_doc["robots"]
    records = {r["id"]: r for r in robots}
    entries = build_api.maker_entries(robots)
    slugs = [e["slug"] for e in entries]
    names = [e["manufacturer"] for e in entries]

    # ---- 1. data files and index
    index_path = os.path.join(GAP_DIR, "index.json")
    if not os.path.exists(index_path):
        return ["data/api/maker-gaps/index.json is missing: run python3 scripts/build_maker_gaps.py"], info
    index = json.load(open(index_path, encoding="utf-8"))
    for key in ("schema_version", "version", "generated_date", "data_version"):
        if not index.get(key):
            errors.append("data/api/maker-gaps/index.json has no %s" % key)
    for key in ("makers", "robots", "fields"):
        got = (index.get("counts") or {}).get(key)
        want = {"makers": len(entries), "robots": len(robots), "fields": len(build_maker_gaps.FIELDS)}[key]
        if got != want:
            errors.append("data/api/maker-gaps/index.json: counts.%s %r does not match %d" % (key, got, want))
    items = index.get("makers") or []
    if [it.get("manufacturer") for it in items] != sorted(names):
        errors.append("data/api/maker-gaps/index.json: makers are not listed alphabetically by name")
    if [it.get("slug") for it in items] != slugs:
        errors.append("data/api/maker-gaps/index.json: maker slugs do not match scripts/build_api.py")
    disk = sorted(n[:-5] for n in os.listdir(GAP_DIR) if n.endswith(".json") and n != "index.json")
    if disk != sorted(slugs):
        errors.append("data/api/maker-gaps/: the maker files do not match the makers in data/robots.json "
                      "(missing %s, extra %s)" % (sorted(set(slugs) - set(disk))[:3],
                                                  sorted(set(disk) - set(slugs))[:3]))
    fields_def = {f["key"]: f for f in build_maker_gaps.FIELDS}
    idx_fields = {f["key"]: f for f in index.get("fields") or []}
    if list(idx_fields) != [f["key"] for f in build_maker_gaps.FIELDS]:
        errors.append("data/api/maker-gaps/index.json: the fields list is not the 10 tracked fields in order")
    for k, f in fields_def.items():
        got = idx_fields.get(k) or {}
        if got.get("keys") != f["keys"] or got.get("rule") != f["rule"] or got.get("unit") != f["unit"]:
            errors.append("data/api/maker-gaps/index.json: field %s does not match the schema definition" % k)
        for lang in ("en", "ko"):
            if not str(got.get("label_%s" % lang) or "").strip():
                errors.append("data/api/maker-gaps/index.json: field %s has no label_%s" % (k, lang))

    # ---- 2. per-maker files read directly: no listed field has a value
    by_slug = {e["slug"]: e for e in entries}
    by_manu = {e["manufacturer"]: e for e in entries}
    bad_value, bad_missing, bad_shape, req_err = [], [], [], []
    email_rx = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+")
    for it in items:
        slug = it.get("slug")
        e = by_slug.get(slug)
        path = os.path.join(GAP_DIR, str(slug) + ".json")
        if e is None or not os.path.exists(path):
            continue
        doc = json.load(open(path, encoding="utf-8"))
        if doc.get("manufacturer") != e["manufacturer"] or doc.get("count") != e["count"]:
            bad_shape.append(slug)
            continue
        owned = {r["id"] for r in e["robots"]}
        listed = {}
        for fe in doc.get("fields") or []:
            key = fe.get("key")
            d = fields_def.get(key)
            if d is None:
                bad_shape.append("%s:%s" % (slug, key))
                continue
            listed[key] = set(fe.get("missing") or [])
            if fe.get("empty_count") != len(listed[key]):
                bad_shape.append("%s:%s empty_count" % (slug, key))
            for rid in listed[key]:
                r = records.get(rid)
                if r is None or rid not in owned:
                    bad_shape.append("%s:%s orphan %s" % (slug, key, rid))
                elif field_has_value(r, key, d["keys"], d["rule"]):
                    bad_value.append("%s/%s/%s" % (slug, key, rid))
        for r in e["robots"]:
            for key, d in fields_def.items():
                if not field_has_value(r, key, d["keys"], d["rule"]) and r["id"] not in listed.get(key, set()):
                    bad_missing.append("%s/%s/%s" % (slug, key, r["id"]))
        for rb in doc.get("robots") or []:
            want = [k for k in fields_def if rb.get("id") in listed.get(k, set())]
            if rb.get("missing") != want:
                bad_shape.append("%s:robots %s" % (slug, rb.get("id")))
        if it.get("gap_fields") != [k for k in fields_def if listed.get(k)]:
            bad_shape.append("%s:index gap_fields" % slug)
        # ---- 4. request text
        rq = doc.get("request")
        if listed:
            if not isinstance(rq, dict) or not (rq.get("en") or {}).get("body") or not (rq.get("ko") or {}).get("body"):
                req_err.append("%s: no EN/KO request" % slug)
                continue
            for lang in ("en", "ko"):
                subj = (rq[lang].get("subject") or "")
                body = rq[lang].get("body") or ""
                mname = e.get("manufacturer_ko") if lang == "ko" and e.get("manufacturer_ko") else e["manufacturer"]
                if not subj.strip():
                    req_err.append("%s: %s request has no subject" % (slug, lang))
                if mname not in body:
                    req_err.append("%s: %s request does not name the maker" % (slug, lang))
                if ("makers-gaps%s.html#%s" % (".ko" if lang == "ko" else "", slug)) not in body:
                    req_err.append("%s: %s request does not link the report anchor" % (slug, lang))
                if email_rx.search(subj + "\n" + body):
                    req_err.append("%s: %s request carries an e-mail address" % (slug, lang))
            if rq["en"].get("subject") == rq["ko"].get("subject"):
                req_err.append("%s: EN and KO request subjects are identical" % slug)
        elif rq is not None:
            req_err.append("%s: request present though no field is empty" % slug)

    ok(not bad_value, "no field listed as empty actually has a value",
       ", ".join(bad_value[:5]))
    ok(not bad_missing, "every tracked field empty on a record is listed",
       ", ".join(bad_missing[:5]))
    ok(not bad_shape, "maker files: count, keys and robots[] missing lists agree with index.json and robots.json",
       ", ".join(bad_shape[:5]))
    ok(not req_err, "every maker with a gap has an EN and a KO prefilled request (no e-mail address, report anchor linked)",
       "; ".join(req_err[:5]))
    info["makers"] = len(items)
    info["gap_field_entries"] = sum(len(d.get("fields") or []) for d in
                                    (json.load(open(os.path.join(GAP_DIR, s + ".json"), encoding="utf-8"))
                                     for s in slugs if os.path.exists(os.path.join(GAP_DIR, s + ".json"))))

    # ---- 3. pages
    sitemap = open(os.path.join(root, "sitemap.xml"), encoding="utf-8").read() \
        if os.path.exists(os.path.join(root, "sitemap.xml")) else ""
    llms = open(os.path.join(root, "llms.txt"), encoding="utf-8").read() \
        if os.path.exists(os.path.join(root, "llms.txt")) else ""
    orders = {}
    for lang, name in (("en", "makers-gaps.html"), ("ko", "makers-gaps.ko.html")):
        path = os.path.join(root, name)
        if not os.path.exists(path):
            errors.append("%s is missing: run python3 scripts/build_maker_gaps.py" % name)
            continue
        page = open(path, encoding="utf-8").read()
        for needle, why in (("GTM-N5QZLXVX", "the GTM-N5QZLXVX snippet"),
                            ('<meta name="description"', "a meta description"),
                            ('rel="canonical"', "a canonical link"),
                            ('<html lang="%s">' % lang, "the right <html lang>"),
                            ('hreflang="en"', "an EN alternate"), ('hreflang="ko"', "a KO alternate"),
                            ('id="mgq"', "the maker search box"),
                            ('data-copy-tpl="mgTplEn"', "the EN template copy button"),
                            ('data-copy-tpl="mgTplKo"', "the KO template copy button"),
                            ('data-mg=', "the per-maker request copy buttons"),
                            ("data/api/maker-gaps/index.json", "the API index link")):
            if needle not in page:
                errors.append("%s has no %s (issue #260)" % (name, why))
        for lang_key, anchor in (("en", 'data-lang="en"'), ("ko", 'data-lang="ko"')):
            if page.count(anchor) != len(entries):
                errors.append("%s: %d %s copy buttons, expected one per maker (%d)"
                              % (name, page.count(anchor), lang_key, len(entries)))
        orders[lang] = re.findall(r'<section class="panel mg" id="([^"]+)"', page)
        if orders[lang] != slugs:
            errors.append("%s: maker sections are not in alphabetical maker order" % name)
        if name not in sitemap:
            errors.append("sitemap.xml does not list %s" % name)
        if name not in llms:
            errors.append("llms.txt does not list %s" % name)
        body = page.split("<main>", 1)[-1].split("</main>", 1)[0]
        if email_rx.search(body):
            errors.append("%s carries an e-mail address in its text" % name)
    if orders.get("en") and orders.get("en") != orders.get("ko"):
        errors.append("makers-gaps.html and makers-gaps.ko.html list makers in a different order")

    # ---- 5. links and the slug helper
    mk_dir = os.path.join(root, "maker")
    import build_makers
    for e in build_makers.maker_entries(robots):
        if not e["slug"]:
            continue
        for lang in ("en", "ko"):
            name = build_makers.page_file(e["slug"], lang)
            path = os.path.join(mk_dir, name)
            if not os.path.exists(path):
                errors.append("maker/%s is missing: run python3 scripts/build_makers.py" % name)
                continue
            want = "makers-gaps%s.html#%s" % (".ko" if lang == "ko" else "",
                                              by_manu[e["name"]]["slug"])
            if want not in open(path, encoding="utf-8").read():
                errors.append("maker/%s does not link %s: run python3 scripts/build_makers.py" % (name, want))
    out, engine = run_slug_helper([{"manufacturer": r.get("manufacturer")} for r in robots], names)
    if out is None:
        errors.append("assets/app.js apiMakerSlug() could not run: %s" % engine)
    else:
        wrong = [n for n in names if out.get(n) != by_manu[n]["slug"]]
        ok(not wrong, "apiMakerSlug() matches the scripts/build_api.py maker slug for all %d makers (%s)"
           % (len(names), engine), ", ".join(wrong[:5]))
        info["js_engine"] = engine
    robot_html = open(os.path.join(root, "robot.html"), encoding="utf-8").read()
    if "apiMakerSlug(d.robots,r.manufacturer)" not in robot_html or 't("mg_robot_link")' not in robot_html:
        errors.append("robot.html: the Report-error row does not link makers-gaps#<slug> via apiMakerSlug()")

    ok(not errors, "maker spec-gap report: data, pages, links and i18n", "; ".join(errors[:5]))
    return errors, info


def main():
    errors, info = check(ROOT)
    print("\n%s  (%s)" % ("all checks passed" if not errors else "%d problem(s)" % len(errors),
                          ", ".join("%s=%s" % kv for kv in sorted(info.items()))))
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
