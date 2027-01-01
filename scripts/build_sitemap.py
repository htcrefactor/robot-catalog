#!/usr/bin/env python3
"""Build sitemap.xml for the Robot Catalog (GitHub Pages project site).
Run after scripts/merge.py whenever robots are added or updated."""
import json, os
from urllib.parse import quote
from xml.sax.saxutils import escape

BASE = "https://htcrefactor.github.io/robot-catalog/"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
data = json.load(open(os.path.join(ROOT, "data", "robots.json"), encoding="utf-8"))
updated = data["meta"].get("updated")


def load_usecases():
    """The use-case pages to list (issue #171), from data/usecases.json."""
    path = os.path.join(ROOT, "data", "usecases.json")
    if not os.path.exists(path):
        return []
    return json.load(open(path, encoding="utf-8")).get("usecases") or []


def maker_pages(robots):
    """The maker profile pages (issue #174), from the same rule scripts/build_makers.py builds."""
    import build_makers
    return [e["slug"] for e in build_makers.maker_entries(robots) if e["slug"]]

urls = [(BASE, "1.0"), (BASE + "chips.html", "0.8"), (BASE + "korea.html", "0.8"), (BASE + "table.html", "0.8"),
        (BASE + "changes.html", "0.7"), (BASE + "changes.ko.html", "0.5"),
        (BASE + "interop.html", "0.8"),
        (BASE + "specs.html", "0.8"), (BASE + "glossary.html", "0.8"), (BASE + "glossary.ko.html", "0.6"),
        (BASE + "flywheel.html", "0.8"), (BASE + "flywheel.ko.html", "0.6"),
        (BASE + "explore.html", "0.8"), (BASE + "explore.ko.html", "0.6"),
        (BASE + "sitefit.html", "0.8"), (BASE + "pipeline.html", "0.8"),
        (BASE + "launches.html", "0.8"), (BASE + "launches.ko.html", "0.6"),
        (BASE + "shortlist.html", "0.8"), (BASE + "shortlist.ko.html", "0.6"),
        (BASE + "worksheet.html", "0.8"), (BASE + "worksheet.ko.html", "0.6"),
        (BASE + "data.html", "0.8"), (BASE + "freshness.html", "0.6"),
        (BASE + "data/schema/robot.schema.json", "0.5"),
        (BASE + "makers-gaps.html", "0.8"), (BASE + "makers-gaps.ko.html", "0.6"),
        (BASE + "dashboard.html", "0.6"), (BASE + "changelog.html", "0.6")]
# Use-case landing pages (issue #171): built from data/usecases.json by scripts/build_usecases.py.
use_cases = load_usecases()
if use_cases:
    urls.append((BASE + "use/index.html", "0.8"))
    urls.append((BASE + "use/index.ko.html", "0.6"))
    for uc in use_cases:
        urls.append((BASE + "use/" + uc["slug"] + ".html", "0.8"))
        urls.append((BASE + "use/" + uc["slug"] + ".ko.html", "0.6"))
for r in sorted(data["robots"], key=lambda r: r["id"]):
    urls.append((BASE + "robot.html?id=" + quote(r["id"]), "0.7"))
# Maker profile pages (issue #174): built from data/robots.json by scripts/build_makers.py.
makers = maker_pages(data["robots"])
if makers:
    urls.append((BASE + "maker/index.html", "0.8"))
    urls.append((BASE + "maker/index.ko.html", "0.6"))
    for slug in makers:
        urls.append((BASE + "maker/" + slug + ".html", "0.7"))
        urls.append((BASE + "maker/" + slug + ".ko.html", "0.5"))

out = ['<?xml version="1.0" encoding="UTF-8"?>',
       '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
for loc, pri in urls:
    lm = f"<lastmod>{updated}</lastmod>" if updated else ""
    out.append(f"  <url><loc>{escape(loc)}</loc>{lm}<priority>{pri}</priority></url>")
out.append("</urlset>")
open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8").write("\n".join(out) + "\n")
print(f"sitemap.xml: {len(urls)} URLs")
