#!/usr/bin/env python3
"""Focused tests for the Brands & companies layer (issue #215).

1. Schema validation (scripts/brand_profiles.py): a valid profile passes; each rule fails with a
   clear message — slug mismatch / unknown slug, missing or empty overview in either language,
   in_catalog_id not in data/parts/, non-https URL (website, product url, source), empty sources,
   unknown kind, a scoring field, a bad checked date, a product summary missing a language. The
   check reads a temp directory so no fake profile is ever written into the repository.
2. Zero-profile generation: with no data/makers/*.json the site still builds — every maker has an
   EN and a KO brand page (461 x 2), each shows "Profile not written yet" (EN) / its KO equivalent
   and still lists its catalog models; every page is a fresh build with GTM, meta description,
   canonical, hreflang alternates and Organization + ItemList JSON-LD; sitemap.xml, llms.txt and
   the maker Atom feed list every page. The index carries the search box (data-i18n-ph), A–Z jump
   links, and country + model count per row. (When data batches later add profiles, the same checks
   follow the files on disk: placeholder iff no profile, overview text iff profile.)
3. A sample profile held only in memory: the Overview and Products & services sections render in
   both languages (grouped by kind; catalog products link to robot.html?id=<in_catalog_id>, other
   products to the company's own page), the Organization JSON-LD gains foundingDate, address, url,
   description and sameAs, data/api/makers/<slug>.json gains the profile object (and only that
   maker's file changes), and llms-full.txt includes the overview under "Brands & companies".
4. EN/KO parity: the i18n keys are the same in both languages, both pages list the same models in
   the same order, and the brand-page strings exist in both languages.

Run: python3 scripts/test_brand_profiles.py
"""
import copy
import json
import os
import re
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import brand_profiles as bp  # noqa: E402
import build_api  # noqa: E402
import build_llms  # noqa: E402
import build_makers  # noqa: E402

fails = []


def ok(cond, label, detail=""):
    if cond:
        print("ok   " + label)
    else:
        fails.append(label + ((" — " + detail) if detail else ""))
        print("FAIL " + label + ((" — " + detail) if detail else ""))


def eq(got, want, label):
    ok(got == want, label, "got %r, want %r" % (got, want))


def sample_profile(slug, catalog_id):
    """A profile held only in memory (never written to the repository)."""
    return {
        "slug": slug,
        "name": "1X Technologies",
        "name_ko": "1X 테크놀로지",
        "legal_name": "1X Technologies AS",
        "parent": None,
        "founded": 2014,
        "hq_city": "Moss",
        "hq_country": "Norway",
        "website": "https://www.1x.tech/",
        "overview": {
            "en": "1X Technologies develops humanoid robots for home and workplace tasks.",
            "ko": "1X 테크놀로지는 가정과 일터의 작업을 위한 휴머노이드 로봇을 개발합니다.",
        },
        "products_services": [
            {"name": "NEO", "kind": "robot", "in_catalog_id": catalog_id,
             "summary": {"en": "A humanoid for home tasks.", "ko": "가정 작업용 휴머노이드."},
             "url": "https://www.1x.tech/neo"},
            {"name": "Redwood AI", "kind": "software", "in_catalog_id": None,
             "summary": {"en": "A vision-language model for robot control.", "ko": "로봇 제어용 비전-언어 모델."},
             "url": "https://www.1x.tech/ai"},
            {"name": "Fleet support", "kind": "service", "in_catalog_id": None,
             "summary": {"en": "Deployment support for early customers.", "ko": "초기 고객을 위한 도입 지원."},
             "url": None},
        ],
        "sources": ["https://www.1x.tech/"],
        "checked": "2026-12-23",
    }


def main():
    data = json.load(open(os.path.join(ROOT, "data", "robots.json"), encoding="utf-8"))
    robots, meta = data["robots"], data["meta"]
    strings, value_ko = build_makers.uc.load_strings()
    entries = build_makers.maker_entries(robots)
    by_slug = {e["slug"]: e for e in entries}
    known = set(by_slug)
    catalog_ids = {r["id"] for r in robots}
    profiles = bp.load_profiles(ROOT)

    # 1. Schema validation ----------------------------------------------------------------------
    slug = "1x-technologies"
    e = by_slug[slug]
    cid = e["robots"][0]["id"]
    good = sample_profile(slug, cid)
    eq(bp.validate_profile(slug, good, known, catalog_ids), [], "schema: a valid profile passes")

    def mutated(fn):
        doc = copy.deepcopy(good)
        fn(doc)
        return doc

    cases = [
        ("slug mismatch", mutated(lambda d: d.update(slug="other")), "slug"),
        ("unknown slug", mutated(lambda d: d.update(slug="not-a-known-maker")), "not a known maker",
         "not-a-known-maker"),
        ("missing overview.ko", mutated(lambda d: d["overview"].pop("ko")), "overview.ko"),
        ("empty overview.en", mutated(lambda d: d["overview"].update(en="  ")), "overview.en"),
        ("unknown in_catalog_id", mutated(lambda d: d["products_services"][0].update(in_catalog_id="no-such-robot")),
         "in_catalog_id"),
        ("http website", mutated(lambda d: d.update(website="http://www.1x.tech/")), "website"),
        ("http product url", mutated(lambda d: d["products_services"][1].update(url="http://www.1x.tech/ai")), "url"),
        ("http source", mutated(lambda d: d.update(sources=["http://www.1x.tech/"])), "sources[0]"),
        ("empty sources", mutated(lambda d: d.update(sources=[])), "sources"),
        ("unknown kind", mutated(lambda d: d["products_services"][0].update(kind="factory")), "kind"),
        ("scoring field", mutated(lambda d: d.update(score=9)), "unknown field 'score'"),
        ("bad checked date", mutated(lambda d: d.update(checked="2026/12/23")), "checked"),
        ("summary missing ko", mutated(lambda d: d["products_services"][1]["summary"].pop("ko")), "summary.ko"),
        ("founded out of range", mutated(lambda d: d.update(founded=99)), "founded"),
        ("missing required field", mutated(lambda d: d.pop("checked")), "missing required field 'checked'"),
    ]
    for c in cases:
        label, doc, needle = c[0], c[1], c[2]
        test_slug = c[3] if len(c) > 3 else slug
        errs = bp.validate_profile(test_slug, doc, known, catalog_ids)
        ok(any(needle in x for x in errs), "schema rejects: " + label,
           "errors=%r" % (errs[:2],))

    # The check reads a temp directory; nothing is written into the repository.
    with tempfile.TemporaryDirectory() as td:
        mk = os.path.join(td, "data", "makers")
        os.makedirs(mk)
        with open(os.path.join(mk, "SCHEMA.md"), "w", encoding="utf-8") as f:
            f.write("# temp schema\n")
        with open(os.path.join(mk, slug + ".json"), "w", encoding="utf-8") as f:
            json.dump(good, f)
        eq(bp.check(td, known_slugs=known, catalog_ids=catalog_ids), [],
           "temp dir: check() passes one valid profile file")
        eq(sorted(bp.load_profiles(td)), [slug], "temp dir: load_profiles reads the JSON and ignores SCHEMA.md")
        with open(os.path.join(mk, slug + ".json"), "w", encoding="utf-8") as f:
            json.dump(mutated(lambda d: d.update(sources=[])), f)
        errs = bp.check(td, known_slugs=known, catalog_ids=catalog_ids)
        ok(any("sources" in x for x in errs), "temp dir: check() fails a profile with empty sources")
        with open(os.path.join(mk, slug + ".json"), "w", encoding="utf-8") as f:
            f.write("{not json")
        errs = bp.check(td, known_slugs=known, catalog_ids=catalog_ids)
        ok(any("not valid JSON" in x for x in errs), "temp dir: check() fails a broken JSON file")
        eq(bp.load_profiles(td), {slug: None}, "temp dir: broken JSON maps to None so a build still renders")
    # zero-profile directory is valid too
    with tempfile.TemporaryDirectory() as td:
        eq(bp.check(td, known_slugs=known, catalog_ids=catalog_ids), [],
           "temp dir: check() passes with zero profile files present")

    # 2. Zero-profile generation / current repository state ------------------------------------
    eq(bp.check(ROOT), [], "brand_profiles.check() reports no problem on the repository data")
    eq(all(bool(x["slug"]) for x in entries), True,
       "every maker in the catalog has a slug and a brand page (issue #215: all %d)" % len(entries))
    mk_dir = os.path.join(ROOT, "maker")
    disk = sorted(f for f in os.listdir(mk_dir)
                  if f.endswith(".html") and f not in ("index.html", "index.ko.html"))
    want = sorted(build_makers.page_file(x["slug"], lang) for x in entries for lang in ("en", "ko"))
    eq(disk, want, "maker/ holds one EN and one KO brand page for every maker and nothing else")
    n_profiles = sum(1 for x in entries if bp.profile_of(profiles, x["slug"]))
    print("     (%d makers, %d with a profile file on disk)" % (len(entries), n_profiles))

    sitemap = open(os.path.join(ROOT, "sitemap.xml"), encoding="utf-8").read()
    llms = open(os.path.join(ROOT, "llms.txt"), encoding="utf-8").read()
    feeds_index = json.load(open(os.path.join(ROOT, "feeds", "index.json"), encoding="utf-8"))
    feed_urls = {f.get("url") for f in feeds_index.get("feeds") or []}
    placeholder = {"en": strings["en"]["mk_profile_none"], "ko": strings["ko"]["mk_profile_none"]}
    esc = build_makers.esc
    problems, parity = [], []
    for x in entries:
        prof = bp.profile_of(profiles, x["slug"])
        for lang in ("en", "ko"):
            name = build_makers.page_file(x["slug"], lang)
            text = open(os.path.join(mk_dir, name), encoding="utf-8").read()
            if text != build_makers.render_page(x, entries, meta, strings, value_ko, lang, prof):
                problems.append(name + ": not a fresh build")
            for needle, why in (("GTM-N5QZLXVX", "the GTM snippet"), ('<meta name="description"', "a meta description"),
                                ('<link rel="canonical"', "a canonical link"),
                                ('hreflang="en"', "an en alternate"), ('hreflang="ko"', "a ko alternate"),
                                ('hreflang="x-default"', "an x-default alternate"),
                                ('"@type":"Organization"', "the Organization block"),
                                ('"@type":"ItemList"', "the ItemList block"),
                                ('href="feeds/maker/%s.xml"' % x["slug"], "its Atom feed link"),
                                (esc(strings[lang]["mk_ov_h"]), "the Overview heading"),
                                (esc(strings[lang]["mk_ps_h"]), "the Products & services heading")):
                if needle not in text:
                    problems.append("%s: missing %s" % (name, why))
            if prof is None:
                if placeholder[lang] not in text:
                    problems.append("%s: no 'Profile not written yet' placeholder" % name)
            else:
                ov = (prof.get("overview") or {}).get(lang) or ""
                if ov and esc(ov) not in text:
                    problems.append("%s: profile overview text not rendered" % name)
                if placeholder[lang] in text:
                    problems.append("%s: placeholder shown although a profile exists" % name)
            if ("maker/" + name) not in sitemap:
                problems.append("%s: missing from sitemap.xml" % name)
            if ("maker/" + name) not in llms:
                problems.append("%s: missing from llms.txt" % name)
            if not any(u.endswith("/feeds/maker/%s.xml" % x["slug"]) for u in feed_urls):
                problems.append("%s: maker Atom feed missing from feeds/index.json" % name)
            # every catalog model is listed on the page with a link to its robot page
            for r in x["robots"]:
                if ('robot.html?id=' + r["id"]) not in text:
                    problems.append("%s: model %s not linked" % (name, r["id"]))
        # 4. EN/KO parity: the model table lists the same ids in the same order
        table_ids = lambda t: re.findall(
            r'<tr><td><a href="robot\.html\?id=([^"&]+)"', t)
        en_ids = table_ids(open(os.path.join(mk_dir, build_makers.page_file(x["slug"], "en")),
                                encoding="utf-8").read())
        ko_ids = table_ids(open(os.path.join(mk_dir, build_makers.page_file(x["slug"], "ko")),
                                encoding="utf-8").read())
        if en_ids != ko_ids or en_ids != [r["id"] for r in x["robots"]]:
            parity.append(x["slug"])
    eq(problems, [], "every brand page is a fresh build with head, JSON-LD, sections, placeholder/profile, sitemap, llms.txt and feed link")
    eq(parity, [], "the EN and KO page of every brand list the same models in the same order")

    # Index: search box, A–Z jump links, country and model count per row
    idx = open(os.path.join(mk_dir, "index.html"), encoding="utf-8").read()
    idx_ko = open(os.path.join(mk_dir, "index.ko.html"), encoding="utf-8").read()
    for text, lang in ((idx, "en"), (idx_ko, "ko")):
        ok('id="brandSearch"' in text and 'data-i18n-ph="mk_index_search"' in text,
           "index (%s): has the search box named from mk_index_search" % lang)
        ok('<nav class="aznav' in text and ('href="maker/index%s#az-A"' % (".ko.html" if lang == "ko" else ".html")) in text,
           "index (%s): has A–Z jump links to its own anchors" % lang)
        ok(text.count('<tr data-search="') == len(entries),
           "index (%s): lists every brand" % lang)
        ok(text.count('<td class="num">') == len(entries),
           "index (%s): shows a model count per row" % lang)
        ok('<th>%s</th>' % esc(strings[lang]["mk_index_country"]) in text,
           "index (%s): has a Country column" % lang)
        ok(esc(strings[lang]["mk_index_title"]) in text,
           "index (%s): heading uses the Brands & companies name" % lang)
        missing_links = [x["slug"] for x in entries if ('href="maker/%s%s"' % (
            x["slug"], ".ko.html" if lang == "ko" else ".html")) not in text]
        eq(missing_links[:5], [], "index (%s): links every brand to its page" % lang)
    rows = re.findall(r'<tr data-search="([^"]*)"><td>(.*?)</td><td>(.*?)</td><td class="num">(\d+)</td></tr>', idx)
    ok(len(rows) == len(entries) and all(c.strip() for _, _, c, _ in rows),
       "index (en): every row carries a country and a count")
    ok(all(int(n) >= 1 for *_, n in rows), "index (en): every model count is at least 1")

    # 3. A sample profile held in memory -------------------------------------------------------
    sp = sample_profile(slug, cid)
    en = build_makers.render_page(e, entries, meta, strings, value_ko, "en", sp)
    ko = build_makers.render_page(e, entries, meta, strings, value_ko, "ko", sp)
    ok(esc(sp["overview"]["en"]) in en and esc(sp["overview"]["ko"]) in ko,
       "sample profile: the overview text renders in EN and KO")
    for needle, label in (("2014", "founded"), ("Moss, Norway", "headquarters"), ("1X Technologies AS", "legal name"),
                          (esc(sp["website"]), "website link"), (esc(sp["sources"][0]), "source link"),
                          ("robot.html?id=%s" % cid, "catalog product link"),
                          ('href="%s"' % sp["products_services"][1]["url"], "out-of-catalog product link"),
                          ("Redwood AI", "software product"), ("Fleet support", "service product")):
        ok(needle in en, "sample profile: renders %s" % label)
    ok(placeholder["en"] not in en and placeholder["ko"] not in ko,
       "sample profile: no placeholder when a profile exists")
    blocks = [json.loads(b) for b in re.findall(
        r'<script type="application/ld\+json">(.*?)</script>', en)]
    org = next(b for b in blocks if b.get("@type") == "Organization")
    eq(org.get("foundingDate"), "2014", "sample profile: JSON-LD foundingDate")
    eq(org.get("address"), {"@type": "PostalAddress", "addressLocality": "Moss", "addressCountry": "Norway"},
       "sample profile: JSON-LD address")
    eq(org.get("url"), sp["website"], "sample profile: JSON-LD url")
    eq(org.get("sameAs"), sp["website"], "sample profile: JSON-LD sameAs = website")
    eq(org.get("description"), sp["overview"]["en"], "sample profile: JSON-LD description (EN)")
    blocks_ko = [json.loads(b) for b in re.findall(
        r'<script type="application/ld\+json">(.*?)</script>', ko)]
    org_ko = next(b for b in blocks_ko if b.get("@type") == "Organization")
    eq(org_ko.get("description"), sp["overview"]["ko"], "sample profile: JSON-LD description (KO)")
    items = next(b for b in blocks if b.get("@type") == "ItemList")
    eq(items.get("numberOfItems"), e["count"], "sample profile: ItemList still lists every catalog model")

    # API: profile object only on the profiled maker's file
    robots_data, specs, spec_keys, aliases = build_api.load_inputs(ROOT)
    out_no = build_api.build_all(robots_data, specs, spec_keys, aliases, profiles={})
    out_yes = build_api.build_all(robots_data, specs, spec_keys, aliases, profiles={slug: sp})
    doc_no = json.loads(out_no["makers/%s.json" % slug])
    doc_yes = json.loads(out_yes["makers/%s.json" % slug])
    ok("profile" not in doc_no, "API: no profile object when no profile file exists")
    eq(doc_yes.get("profile"), sp, "API: data/api/makers/<slug>.json carries the profile object")
    ok(doc_yes.get("version") != doc_no.get("version"), "API: the profile changes that endpoint's content hash")
    other = next(x["slug"] for x in entries if x["slug"] != slug)
    eq(out_no["makers/%s.json" % other], out_yes["makers/%s.json" % other],
       "API: another maker's file is unchanged by the profile")

    # llms-full.txt: overview only when a profile exists
    full_no = build_llms.build_llms_full(data, specs, profiles={})
    full_yes = build_llms.build_llms_full(data, specs, profiles={slug: sp})
    ok("## Brands & companies" not in full_no, "llms-full: no company section with zero profiles")
    ok("## Brands & companies (1)" in full_yes, "llms-full: brands section appears when a profile exists")
    ok(sp["overview"]["en"] in full_yes and sp["overview"]["ko"] in full_yes,
       "llms-full: carries the company overview in EN and KO")
    ok("Redwood AI" in full_yes and ("robot id: %s" % cid) in full_yes,
       "llms-full: carries products and services with the catalog robot id")
    repo_full = open(os.path.join(ROOT, "llms-full.txt"), encoding="utf-8").read()
    if n_profiles == 0:
        ok("## Brands & companies" not in repo_full, "llms-full on disk: no brands section with zero profiles")
    else:
        ok("## Brands & companies" in repo_full, "llms-full on disk: carries the brands section")

    # Robot page link: every maker has a brand page, so makerPage() resolves for all (MAKER_MIN=1)
    # and robot.html renders the maker name through makerHref.
    app_js = open(os.path.join(ROOT, "assets", "app.js"), encoding="utf-8").read()
    ok("const MAKER_MIN=1;" in app_js, "assets/app.js: MAKER_MIN is 1 (every maker has a brand page)")
    robot_page = open(os.path.join(ROOT, "robot.html"), encoding="utf-8").read()
    ok("const makerHref=makerPage(d.robots,r.manufacturer);" in robot_page
       and '<a href="${esc(makerHref)}" data-lt="maker">${esc(makerName)}</a>' in robot_page,
       "robot.html: the maker name links to its brand page (makerHref)")

    # 4. Strings -------------------------------------------------------------------------------
    eq(set(strings["en"]) ^ set(strings["ko"]), set(), "assets/i18n.js: EN and KO carry the same keys")
    missing = [(lang, k) for lang in ("en", "ko") for k in build_makers.REQUIRED_I18N if k not in strings[lang]]
    eq(missing, [], "every key the brand pages use exists in both languages")
    eq(strings["en"]["nav_makers"], "Brands & companies", "nav label EN is Brands & companies")
    eq(strings["ko"]["nav_makers"], "브랜드·기업", "nav label KO is 브랜드·기업")
    eq(strings["en"]["mk_index_title"], "Brands & companies", "index heading EN is Brands & companies")
    eq(strings["ko"]["mk_index_title"], "브랜드·기업", "index heading KO is 브랜드·기업")

    print()
    if fails:
        print("brand profiles: %d check(s) failed" % len(fails))
        return 1
    print("brand profiles: all checks passed (%d brands, %d profiles on disk, %d models)"
          % (len(entries), n_profiles, len(robots)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
