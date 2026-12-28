#!/usr/bin/env python3
"""Write static oEmbed responses for every robot (issue #254).

GitHub Pages has no server, so there is no live `/oembed.json?url=` endpoint. Instead one small
oEmbed 1.0 response per robot sits at `data/oembed/<id>.json`, keyed by the record's id:

  {"version":"1.0","type":"rich","provider_name":"Robot Catalog","provider_url":"…",
   "title":"<maker> <name>","author_name":"<maker>","author_url":"<official page>",
   "thumbnail_url":"<photo>","width":360,"height":420,
   "html":"<iframe src=\"…/embed.html?id=<id>&amp;lang=en&amp;theme=light\" …></iframe>"}

The `html` snippet is the same iframe snippet robot.html copies (`embedIframe()` in
`assets/embed.js`), and `author_url` / `thumbnail_url` appear only when the record carries an
absolute `official_url` / `image_url` — nothing is filled in, guessed, scored or ranked, and the
embed card itself reads the record live from data/robots.json. The output is deterministic (built
from data/robots.json with no clock), so re-running on unchanged input gives byte-identical files,
which is what scripts/validate.py compares against.

Run after scripts/merge.py (merge.py calls it itself), or on its own:
  python3 scripts/build_oembed.py
"""
import json
import os
import sys
from urllib.parse import quote

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://htcrefactor.github.io/robot-catalog/"
OUT_DIR = os.path.join(ROOT, "data", "oembed")
WIDTH, HEIGHT = 360, 420


def esc(value):
    """Escape text for an HTML attribute exactly as assets/app.js `esc()` does."""
    table = {"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;"}
    return "".join(table.get(c, c) for c in str(value if value is not None else ""))


def embed_url(rid, lang="en", theme="light"):
    """The embed.html address for a record (assets/embed.js `embedUrl()`)."""
    q = ["id=" + quote(rid or "", safe="")]
    if lang in ("en", "ko"):
        q.append("lang=" + lang)
    if theme in ("light", "dark"):
        q.append("theme=" + theme)
    return BASE + "embed.html?" + "&".join(q)


def iframe_snippet(robot, lang="en", theme="light"):
    """The iframe snippet for a record, byte-for-byte what assets/embed.js `embedIframe()` builds."""
    url = embed_url(robot.get("id"), lang, theme).replace("&", "&amp;")
    title = esc("Robot Catalog — " + str(robot.get("manufacturer") or "") + " " + str(robot.get("name") or ""))
    return ('<iframe src="%s" width="%d" height="%d" title="%s" loading="lazy" '
            'style="border:1px solid #e4e4e0;border-radius:12px;max-width:100%%"></iframe>'
            % (url, WIDTH, HEIGHT, title))


def _abs_http(url):
    return isinstance(url, str) and url.startswith(("http://", "https://"))


def oembed_doc(robot):
    """One oEmbed 1.0 rich response for a record: only fields the record already carries."""
    doc = {
        "version": "1.0",
        "type": "rich",
        "provider_name": "Robot Catalog",
        "provider_url": BASE,
        "title": " ".join(x for x in (robot.get("manufacturer"), robot.get("name")) if x),
    }
    if robot.get("manufacturer"):
        doc["author_name"] = robot["manufacturer"]
    if _abs_http(robot.get("official_url")):
        doc["author_url"] = robot["official_url"]
    if _abs_http(robot.get("image_url")):
        doc["thumbnail_url"] = robot["image_url"]
    doc["width"] = WIDTH
    doc["height"] = HEIGHT
    doc["html"] = iframe_snippet(robot)
    return doc


def dumps(doc):
    return json.dumps(doc, ensure_ascii=False, separators=(",", ":")) + "\n"


def write_all(root=ROOT, robots=None):
    """Write data/oembed/<id>.json for every robot and remove files for ids no longer present."""
    if robots is None:
        robots = json.load(open(os.path.join(root, "data", "robots.json"), encoding="utf-8"))["robots"]
    out_dir = os.path.join(root, "data", "oembed")
    os.makedirs(out_dir, exist_ok=True)
    written = set()
    for r in robots:
        name = r["id"] + ".json"
        with open(os.path.join(out_dir, name), "w", encoding="utf-8", newline="\n") as f:
            f.write(dumps(oembed_doc(r)))
        written.add(name)
    removed = 0
    for name in os.listdir(out_dir):
        if name.endswith(".json") and name not in written:
            os.remove(os.path.join(out_dir, name))
            removed += 1
    return {"files": len(written), "removed": removed}


def check(root=ROOT):
    """Everything wrong with data/oembed/, as a list of messages (scripts/validate.py)."""
    err = []
    out_dir = os.path.join(root, "data", "oembed")
    try:
        robots = json.load(open(os.path.join(root, "data", "robots.json"), encoding="utf-8"))["robots"]
    except Exception as e:
        return ["data/oembed/: could not read data/robots.json (%s)" % e]
    if not os.path.isdir(out_dir):
        return ["data/oembed/ is missing: run python3 scripts/build_oembed.py"]
    want = {r["id"] + ".json" for r in robots}
    have = {name for name in os.listdir(out_dir) if name.endswith(".json")}
    for rid in sorted(r["id"] for r in robots):
        name = rid + ".json"
        if name not in have:
            err.append("data/oembed/%s is missing: run python3 scripts/build_oembed.py" % name)
    for name in sorted(have - want):
        err.append("data/oembed/%s has no robot id: run python3 scripts/build_oembed.py" % name)
    for r in robots:
        path = os.path.join(out_dir, r["id"] + ".json")
        if not os.path.exists(path):
            continue
        raw = open(path, encoding="utf-8").read()
        try:
            doc = json.loads(raw)
        except Exception as e:
            err.append("data/oembed/%s is not valid JSON (%s)" % (r["id"] + ".json", e))
            continue
        if raw != dumps(oembed_doc(r)):
            err.append("data/oembed/%s does not match data/robots.json: run python3 scripts/build_oembed.py" % (r["id"] + ".json"))
            continue
        where = "data/oembed/%s" % (r["id"] + ".json")
        if doc.get("version") != "1.0" or doc.get("type") != "rich":
            err.append("%s: must be an oEmbed 1.0 rich response" % where)
        if not doc.get("provider_name") or not _abs_http(doc.get("provider_url")):
            err.append("%s: needs provider_name and an absolute provider_url" % where)
        if doc.get("width") != WIDTH or doc.get("height") != HEIGHT:
            err.append("%s: width/height must be %d x %d" % (where, WIDTH, HEIGHT))
        html = doc.get("html") or ""
        if ("embed.html?id=" + quote(r["id"], safe="")) not in html or "<iframe " not in html:
            err.append("%s: html must be an iframe pointing at embed.html?id=%s" % (where, r["id"]))
        for key in ("author_url", "thumbnail_url"):
            if key in doc and not _abs_http(doc[key]):
                err.append("%s: %s must be an absolute http(s) URL" % (where, key))
        if "thumbnail_url" in doc and not r.get("image_url"):
            err.append("%s: thumbnail_url without an image_url on the record" % where)
    return err


def main():
    result = write_all()
    print("data/oembed/: %d oEmbed files%s" % (
        result["files"], ", %d removed" % result["removed"] if result["removed"] else ""))
    errs = check()
    if errs:
        print("data/oembed/ has %d problem(s):" % len(errs))
        for e in errs[:40]:
            print("ERROR:", e)
        sys.exit(1)


if __name__ == "__main__":
    main()
