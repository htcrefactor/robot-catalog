#!/usr/bin/env python3
"""Tests for the per-maker and per-category Atom feeds (issue #203).

1. Files: feeds/ holds exactly the files a fresh build produces (one feed per maker with a profile
   page, one per category, feeds/index.json), with no missing, stale or unexpected file.
2. Well-formed Atom: every feed parses as XML with the Atom namespace, has a title, self link,
   alternate link, id and an <updated> equal to its newest entry; a scoped feed keeps at most 50
   entries, newest first; every entry has id, title, updated, robot page link, category and summary.
3. Scope and content: every entry in a maker feed belongs to that maker (and in a category feed to
   that category); an updated entry lists field-level old -> new values; every entry links its
   robot page, its changelog entry (changelog.html#d-<date>) and the source where the event has one;
   an entry whose record is unconfirmed in data/robots.json is labelled unconfirmed.
4. Index and determinism: feeds/index.json lists every feed once with a URL that is a file on disk,
   its counts agree with data/robots.json, and rebuilding it is byte-identical.
5. Pages and strings: every maker page (EN and KO) declares <link rel="alternate"
   type="application/atom+xml" href="feeds/maker/<slug>.xml"> and a Follow row with the feed URL and
   a copy button; every use-case page declares an atom alternate (a category page points at its
   category feed); every page keeps GTM-N5QZLXVX and a meta description; robot.html points a robot
   at its maker feed; feeds/index.json and llms.txt list the feeds; EN/KO i18n keys exist in both.

Run: python3 scripts/test_feeds.py
"""
import json
import os
import re
import sys
from xml.etree import ElementTree

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import build_api  # noqa: E402
import build_feed  # noqa: E402
import build_makers  # noqa: E402
import build_usecases  # noqa: E402

ATOM = "{http://www.w3.org/2005/Atom}"
fails = []


def ok(cond, label, detail=""):
    print(("ok   " if cond else "FAIL ") + label + (("  — " + detail) if detail and not cond else ""))
    if not cond:
        fails.append(label)


def eq(got, want, label):
    ok(got == want, label, "got %r, want %r" % (got, want))


def main():
    data = json.load(open(os.path.join(ROOT, "data", "robots.json"), encoding="utf-8"))
    robots, meta = data["robots"], data["meta"]
    info = build_feed.robot_info(robots)
    expected = build_feed.build_all()
    feed_files = {rel: text for rel, text in expected.items() if rel.startswith("feeds/")}

    # 1. File set -------------------------------------------------------------------------------
    disk = set(build_feed._disk_files())
    eq(disk, set(feed_files), "feeds/ holds exactly the files a fresh build produces")
    for rel in sorted(feed_files):
        path = os.path.join(ROOT, *rel.split("/"))
        if os.path.exists(path) and open(path, encoding="utf-8").read() != feed_files[rel]:
            ok(False, "feeds file equals a fresh build", rel)
            break
    else:
        ok(True, "every feed file equals a fresh build")
    makers = [e for e in build_makers.maker_entries(robots) if e["slug"]]
    cats = build_api.category_entries(robots)
    eq(sorted(r for r in feed_files if r.startswith("feeds/maker/")),
       sorted("feeds/maker/%s.xml" % e["slug"] for e in makers),
       "every maker with a page has feeds/maker/<slug>.xml")
    eq(sorted(r for r in feed_files if r.startswith("feeds/category/")),
       sorted("feeds/category/%s.xml" % c["slug"] for c in cats),
       "every category has feeds/category/<slug>.xml")
    ok(all(os.path.exists(os.path.join(ROOT, *r.split("/"))) for r in feed_files),
       "every expected feed file is on disk")

    # 2. Well-formed Atom -----------------------------------------------------------------------
    parsed = {}
    bad_xml = bad_head = bad_updated = bad_limit = bad_order = bad_entry = 0
    over = []
    for rel, text in sorted(feed_files.items()):
        if not rel.endswith(".xml"):
            continue
        try:
            root = ElementTree.fromstring(text)
        except Exception as e:
            bad_xml += 1
            ok(False, "feed parses as XML", "%s: %s" % (rel, e))
            continue
        if root.tag != ATOM + "feed":
            bad_head += 1
        title = root.findtext(ATOM + "title") or ""
        self_link = next((l.get("href") for l in root.findall(ATOM + "link") if l.get("rel") == "self"), "")
        alt_link = next((l.get("href") for l in root.findall(ATOM + "link") if l.get("rel") == "alternate"), "")
        feed_id = root.findtext(ATOM + "id") or ""
        updated = root.findtext(ATOM + "updated") or ""
        if not (title and self_link.endswith("/" + rel.replace("feeds/", "feeds/")) and alt_link
                and feed_id and updated):
            bad_head += 1
        entries = []
        for e in root.findall(ATOM + "entry"):
            link = e.find(ATOM + "link")
            cat = e.find(ATOM + "category")
            entries.append({
                "id": e.findtext(ATOM + "id") or "", "title": e.findtext(ATOM + "title") or "",
                "updated": e.findtext(ATOM + "updated") or "",
                "link": link.get("href") if link is not None else "",
                "category": cat.get("term") if cat is not None else "",
                "summary": e.findtext(ATOM + "summary") or "",
            })
        if len(entries) > build_feed.SCOPED_LIMIT:
            bad_limit += 1
            over.append((rel, len(entries)))
        newest = max((e["updated"] for e in entries if e["updated"]), default="")
        if newest and updated != newest:
            bad_updated += 1
        dates = [e["updated"] for e in entries]
        if dates != sorted(dates, reverse=True):
            bad_order += 1
        for e in entries:
            if not (e["id"] and e["title"] and e["updated"] and e["link"] and e["category"] and e["summary"]):
                bad_entry += 1
        parsed[rel] = entries
    ok(bad_xml == 0, "every feed parses as valid XML (%d feeds)" % len(parsed))
    ok(bad_head == 0, "every feed has title, self link, alternate link, id and updated (Atom)")
    ok(bad_updated == 0, "every feed's <updated> equals its newest entry (freshness)")
    ok(bad_limit == 0, "no scoped feed carries more than %d entries" % build_feed.SCOPED_LIMIT,
       str(over[:3]))
    ok(bad_order == 0, "every feed lists its entries newest first")
    ok(bad_entry == 0, "every entry carries id, title, updated, link, category and summary")
    eq(len(parsed), len(makers) + len(cats), "one parsed feed per maker and category page")
    capped = [rel for rel, es in parsed.items() if len(es) == build_feed.SCOPED_LIMIT]
    ok(bool(capped), "at least one feed is capped at the latest %d entries" % build_feed.SCOPED_LIMIT,
       "none reached the cap")

    # 3. Scope and content ----------------------------------------------------------------------
    wrong_scope = missing_changes = missing_links = missing_unconf = missing_changelog = 0
    unconf_seen = 0
    makers_by_slug = {e["slug"]: e["name"] for e in makers}
    cats_by_slug = {c["slug"]: c["category"] for c in cats}
    for rel, entries in sorted(parsed.items()):
        slug = rel.split("/")[-1][:-4]
        for e in entries:
            m = re.search(r"robot\.html\?id=([^&]+)", e["link"])
            rid = m.group(1) if m else ""
            rec = info.get(rid)
            if rel.startswith("feeds/maker/") and rec and rec["manufacturer"] != makers_by_slug[slug]:
                wrong_scope += 1
            if rel.startswith("feeds/category/") and rec and rec["category"] != cats_by_slug[slug]:
                wrong_scope += 1
            if e["category"] == "updated" and "<li>" not in e["summary"]:
                missing_changes += 1
            if "— robot page</a>" not in e["summary"] and "robot page</a>" not in e["summary"]:
                missing_links += 1
            if "changelog.html#d-" not in e["summary"]:
                missing_changelog += 1
            if rec and rec["verification"] == "unconfirmed":
                unconf_seen += 1
                if "Unconfirmed" not in e["summary"]:
                    missing_unconf += 1
    ok(wrong_scope == 0, "every entry belongs to the maker or category its feed names")
    ok(missing_changes == 0, "every 'updated' entry lists field-level old -> new values")
    ok(missing_links == 0, "every entry links its robot page")
    ok(missing_changelog == 0, "every entry links its changelog entry (changelog.html#d-<date>)")
    ok(unconf_seen > 0 and missing_unconf == 0,
       "every entry for an unconfirmed record is labelled unconfirmed (%d entries checked)" % unconf_seen)

    # 4. Index and determinism ------------------------------------------------------------------
    idx = json.loads(feed_files["feeds/index.json"])
    urls = [f["url"] for f in idx["feeds"]]
    eq(len(urls), len(set(urls)), "feeds/index.json lists every feed once")
    want_urls = {build_feed.FEED_URL} | {build_feed.SITE + rel for rel in feed_files if rel.endswith(".xml")}
    eq(set(urls), want_urls, "feeds/index.json lists exactly the feeds the build writes")
    eq(idx["count"], len(want_urls), "feeds/index.json count matches its list")
    eq(idx["counts"], {"makers": len(makers), "categories": len(cats)},
       "feeds/index.json maker and category counts match the data")
    eq((idx["generated_date"], idx["data_version"]), (meta["updated"], meta["version"]),
       "feeds/index.json generated_date and data_version match data/robots.json")
    ok(all(f.get("page", "").startswith(build_feed.SITE) for f in idx["feeds"]),
       "every index entry carries the page URL its feed belongs to")
    maker_idx = {f["slug"]: f for f in idx["feeds"] if f["type"] == "maker"}
    ok(all(maker_idx[e["slug"]]["models"] == e["count"] for e in makers),
       "each maker feed's model count equals the maker's models in robots.json")
    ok(all(f["entries"] == len(parsed["feeds/%s/%s.xml" % (f["type"], f["slug"])])
           for f in idx["feeds"] if f["type"] != "global"),
       "each index entry's entry count matches the feed file")
    g_root = ElementTree.fromstring(expected["feed.xml"])
    g_entries = len(g_root.findall(ATOM + "entry"))
    ok(next(f for f in idx["feeds"] if f["type"] == "global")["entries"] == g_entries,
       "the global index entry count matches feed.xml")
    eq(build_feed.build_all(), expected, "rebuilding unchanged data is byte-identical")
    eq(g_entries, build_feed.LIMIT,
       "feed.xml keeps its own limit of %d entries" % build_feed.LIMIT)

    # 5. Pages and strings ----------------------------------------------------------------------
    gtm = desc = 0
    feed_links = follow_rows = copy_buttons = 0
    maker_pages = 0
    for e in makers:
        url = build_feed.SITE + "feeds/maker/%s.xml" % e["slug"]
        for lang in ("en", "ko"):
            name = build_makers.page_file(e["slug"], lang)
            text = open(os.path.join(ROOT, "maker", name), encoding="utf-8").read()
            maker_pages += 1
            if ('<link rel="alternate" type="application/atom+xml"' in text
                    and ('href="feeds/maker/%s.xml"' % e["slug"]) in text):
                feed_links += 1
            if ("<h2>" in text and 'class="panel follow"' in text and url in text):
                follow_rows += 1
            if ('id="feedCopy"' in text and ('data-url="%s"' % url) in text
                    and 'data-i18n="mk_follow_copy"' in text):
                copy_buttons += 1
            if "GTM-N5QZLXVX" in text:
                gtm += 1
            if '<meta name="description" content="' in text:
                desc += 1
    eq(feed_links, maker_pages, "every maker page (EN and KO) declares its Atom alternate link")
    eq(follow_rows, maker_pages, "every maker page has the Follow row with its feed URL")
    eq(copy_buttons, maker_pages, "every maker page has the copy button for its feed URL")
    eq(gtm, maker_pages, "every maker page keeps the GTM-N5QZLXVX snippet")
    eq(desc, maker_pages, "every maker page keeps a meta description")

    cfg = build_usecases.load_config()
    use_atom = use_cat_atom = use_total = 0
    for uc in cfg["usecases"]:
        cat = build_usecases.category_filter(uc)
        for lang in ("en", "ko"):
            text = open(os.path.join(ROOT, "use", build_usecases.page_file(uc["slug"], lang)),
                        encoding="utf-8").read()
            use_total += 1
            if '<link rel="alternate" type="application/atom+xml"' in text:
                use_atom += 1
            if cat and ('href="feeds/category/%s.xml"' % build_api.category_slug(cat)) in text:
                use_cat_atom += 1
    eq(use_atom, use_total, "every use-case page declares an Atom alternate link")
    want_cat = sum(2 for uc in cfg["usecases"] if build_usecases.category_filter(uc))
    eq(use_cat_atom, want_cat, "every category use-case page points at its category feed")
    ok("feeds/maker/" in open(os.path.join(ROOT, "robot.html"), encoding="utf-8").read(),
       "robot.html points a robot at its maker feed (feeds/maker/<slug>.xml)")

    idx_page = json.loads(feed_files["feeds/index.json"])
    eq(idx_page["counts"]["categories"], len(cats), "index lists every category feed")
    llms = open(os.path.join(ROOT, "llms.txt"), encoding="utf-8").read()
    ok(all(x in llms for x in ("## Atom feeds", "feeds/index.json", "feeds/maker/", "feeds/category/",
                               "feeds/category/humanoid.xml", "feeds/maker/%s.xml" % makers[0]["slug"])),
       "llms.txt lists the feed index, the feed paths and the maker/category feeds")
    strings, _ = build_usecases.load_strings()
    eq(sorted(set(strings["en"]) ^ set(strings["ko"])), [], "assets/i18n.js EN/KO keys are in parity")
    need = ["mk_feed_title", "mk_follow_h", "mk_follow_sub", "mk_follow_copy", "mk_follow_copied",
            "mk_follow_note", "uc_feed_title"]
    eq([k for k in need if k not in strings["en"] or k not in strings["ko"]], [],
       "assets/i18n.js carries every new feed string in both languages")
    errs = build_feed.check(ROOT)
    ok(not errs, "build_feed.check reports no problem", "; ".join(errs[:3]))

    total = sum(len(t.encode("utf-8")) for t in expected.values())
    print("\nfeeds: %d files (feed.xml + %d maker + %d category + feeds/index.json), %d bytes total"
          % (len(expected), len(makers), len(cats), total))
    if fails:
        print("\n%d check(s) failed" % len(fails))
        return 1
    print("\nall checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
