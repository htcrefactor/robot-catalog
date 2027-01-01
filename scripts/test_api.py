#!/usr/bin/env python3
"""Tests for the static JSON API (issue #197, #239).

1. Files: data/api/ holds exactly the files a fresh build produces (no missing, stale or orphan
   maker / category / page / field file), every file is valid JSON with the four metadata keys
   (`schema_version`, `version`, `generated_date`, `data_version`), each is under ~1 MB and each
   category page file is under ~600 KB.
2. Counts and ids: makers and categories partition data/robots.json (every id once, no orphan id),
   counts match robots.json, a paged category's pages add up to its index count and ids while
   small categories stay unpaged, and index.json counts and URLs match the files on disk.
3. Fields: every field file lists only robots whose spec sheet stores that key, and each row's
   value, unit and source equal the stored spec row (duplicates kept, nothing normalised).
4. Caching: `version` is a content hash — unchanged data rebuilds to the same hash, and changing
   one robot changes the hash of that robot's maker file and its category file (the page file
   when the category is paged) only; the paged category index keeps its version.
5. Docs: openapi.json describes every endpoint (including the category page), data.html has the
   curl and Python examples in EN/KO strings (assets/i18n.js parity), and llms.txt links the
   endpoints.

Run: python3 scripts/test_api.py
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import build_api  # noqa: E402

fails = []


def ok(cond, label, detail=""):
    print(("ok   " if cond else "FAIL ") + label + (("  — " + detail) if detail and not cond else ""))
    if not cond:
        fails.append(label)


def main():
    api_dir = os.path.join(ROOT, "data", "api")
    robots_data, specs, spec_keys, aliases = build_api.load_inputs(ROOT)
    robots = robots_data["robots"]
    ids = {r["id"] for r in robots}
    expected = build_api.build_all(robots_data, specs, spec_keys, aliases)

    # 1. File set and metadata -----------------------------------------------------------------
    disk = build_api._disk_files(api_dir)
    # data/api/maker-gaps/ is the maker spec-gap report (issue #260, scripts/build_maker_gaps.py),
    # checked by build_maker_gaps.check(); this API's own file set is everything else.
    ok(disk == set(expected) | {r for r in disk if r.startswith("maker-gaps/")},
       "data/api holds exactly the files a fresh build produces",
       "missing %s, extra %s" % (sorted(set(expected) - disk)[:3],
                                  sorted((disk - set(expected)) - {r for r in disk if r.startswith("maker-gaps/")})[:3]))
    disk = build_api.owned_files(api_dir)
    stale = [rel for rel in sorted(disk & set(expected))
             if open(os.path.join(api_dir, *rel.split("/")), encoding="utf-8").read() != expected[rel]]
    ok(not stale, "every data/api file equals a fresh build", ", ".join(stale[:3]))
    docs = {}
    for rel in sorted(expected):
        raw = expected[rel]
        docs[rel] = json.loads(raw)
        if rel != "openapi.json":
            for k in ("schema_version", "version", "generated_date", "data_version"):
                if not docs[rel].get(k):
                    ok(False, "metadata keys present", "%s missing %s" % (rel, k))
                    break
        if len(raw.encode("utf-8")) > build_api.MAX_BYTES:
            ok(False, "files under ~1 MB", "%s is %d bytes" % (rel, len(raw.encode("utf-8"))))
    over = [(rel, len(expected[rel].encode("utf-8"))) for rel in expected
            if len(expected[rel].encode("utf-8")) > build_api.MAX_BYTES]
    ok(not over, "every file is under ~1 MB (largest %s)" % max(
        ((len(t.encode("utf-8")), r) for r, t in expected.items()))[1])
    over_page = [rel for rel in expected if build_api.PAGE_FILE_RE.match(rel)
                 and len(expected[rel].encode("utf-8")) > build_api.PAGE_BYTES]
    ok(not over_page, "every category page file is under ~600 KB", ", ".join(over_page[:3]))
    ok(all(d.get("generated_date") == robots_data["meta"]["updated"] for rel, d in docs.items()
           if rel != "openapi.json" and isinstance(d, dict) and "generated_date" in d),
       "generated_date equals robots.json meta.updated")

    # 2. Counts and ids ------------------------------------------------------------------------
    cat_index_rels = sorted(rel for rel in expected
                            if rel.startswith("categories/") and not build_api.PAGE_FILE_RE.match(rel))
    cat_page_rels = sorted(rel for rel in expected if build_api.PAGE_FILE_RE.match(rel))

    def robots_of(rel):
        """All records of one category index: `robots`, or the page files' records when paged."""
        d = docs[rel]
        if not d.get("paged"):
            return d["robots"]
        out = []
        for p in d["pages"]:
            out += docs["categories/" + p["url"].rsplit("/", 1)[-1]]["robots"]
        return out

    got = []
    for rel in sorted(expected):
        if rel.startswith("makers/"):
            got += [r["id"] for r in docs[rel]["robots"]]
    ok(len(got) == len(ids) and set(got) == ids and len(set(got)) == len(got),
       "maker files partition robots.json: every id once, no orphan",
       "%d rows, %d ids" % (len(got), len(ids)))
    ok(all(docs[rel]["count"] == len(docs[rel]["robots"])
           for rel in sorted(expected) if rel.startswith("makers/")),
       "maker file counts match their record lists")

    got = []
    for rel in cat_index_rels:
        got += [r["id"] for r in robots_of(rel)]
    ok(len(got) == len(ids) and set(got) == ids and len(set(got)) == len(got),
       "category files and pages partition robots.json: every id once, no orphan",
       "%d rows, %d ids" % (len(got), len(ids)))
    bad_cat = []
    paged = []
    for rel in cat_index_rels:
        d = docs[rel]
        if d.get("paged"):
            paged.append(rel)
            pages = d.get("pages") or []
            if ("robots" in d or d.get("page_count") != len(pages) or not pages
                    or d.get("count") != sum(p["count"] for p in pages)):
                bad_cat.append(rel + " (index)")
            if [rid for p in pages for rid in p["ids"]] != [r["id"] for r in robots_of(rel)]:
                bad_cat.append(rel + " (pages ids)")
            for n, p in enumerate(pages, 1):
                prel = "categories/" + p["url"].rsplit("/", 1)[-1]
                if prel not in docs:
                    bad_cat.append(rel + " (missing %s)" % prel)
                    continue
                pd = docs[prel]
                if (p.get("page") != n or pd.get("page") != n or pd.get("page_count") != len(pages)
                        or not pd.get("paged") or pd.get("slug") != d.get("slug")
                        or pd.get("category") != d.get("category")
                        or pd.get("index") != d.get("endpoint")):
                    bad_cat.append(prel + " (header)")
                if (p.get("count") != len(pd["robots"])
                        or p.get("ids") != [r["id"] for r in pd["robots"]]
                        or pd.get("count") != len(pd["robots"])):
                    bad_cat.append(prel + " (count/ids)")
        else:
            if d.get("count") != len(d["robots"]) or "pages" in d:
                bad_cat.append(rel + " (unpaged)")
    ok(not bad_cat, "paged category pages add up to the index count and ids; small categories stay unpaged",
       ", ".join(bad_cat[:5]))
    ok(len(cat_page_rels) == sum(len(docs[rel].get("pages") or []) for rel in cat_index_rels),
       "every category page file belongs to an index (%d page file(s), paged: %s)"
       % (len(cat_page_rels), ", ".join(paged) or "none"))
    index = docs["index.json"]
    n_makers = len({r["manufacturer"] for r in robots})
    n_cats = len({r["category"] for r in robots})
    n_fields = sum(1 for rel in expected if rel.startswith("fields/"))
    n_aliases = len(build_api.load_id_aliases(ROOT))
    ok(index["count"] == len(robots) == robots_data["meta"]["count"],
       "index.json count equals robots.json", "%r vs %d" % (index["count"], len(robots)))
    ok(index["counts"] == {"makers": n_makers, "categories": n_cats, "fields": n_fields,
                           "aliases": n_aliases},
       "index.json counts match makers, categories, field files and aliases", repr(index["counts"]))
    ep = index["endpoints"]
    ok(ep["makers"]["count"] == len(ep["makers"]["items"]) == n_makers and
       len({i["slug"] for i in ep["makers"]["items"]}) == n_makers, "index lists every maker once")
    ok(ep["categories"]["count"] == len(ep["categories"]["items"]) == n_cats and
       len({i["slug"] for i in ep["categories"]["items"]}) == n_cats, "index lists every category once")
    ok(ep["fields"]["count"] == len(ep["fields"]["items"]) == n_fields and
       len({i["key"] for i in ep["fields"]["items"]}) == n_fields, "index lists every spec field once")
    ok(ep["aliases"]["count"] == len(ep["aliases"]["items"]) == n_aliases and
       ep["aliases"]["url"] == build_api.API_BASE + "aliases.json",
       "index lists the alias endpoint with its count and URL")
    ok("aliases.json" in docs and docs["aliases.json"]["count"] == n_aliases and
       docs["aliases.json"]["aliases"] == build_api.load_id_aliases(ROOT),
       "data/api/aliases.json carries the same old_id -> current_id map as data/aliases.json")
    listed = {i["url"] for i in ep["makers"]["items"]} | {i["url"] for i in ep["categories"]["items"]} | \
             {i["url"] for i in ep["fields"]["items"]} | \
             {u for i in ep["categories"]["items"] for u in (i.get("pages") or [])}
    on_disk = {build_api.API_BASE + rel for rel in expected
               if rel.startswith(("makers/", "categories/", "fields/"))}
    ok(listed == on_disk, "every indexed URL (including category pages) is a file the build writes")
    ok(all((i.get("paged") is True) == ("categories/%s.json" % i["slug"] in paged)
           and (not i.get("paged") or i.get("page_count") == len(i.get("pages") or []))
           for i in ep["categories"]["items"]),
       "index.json marks exactly the paged categories, with their page URLs")

    # 3. Fields --------------------------------------------------------------------------------
    want_rows = {}
    meta_keys = {k["key"] for k in spec_keys.get("keys") or []}
    for rid in sorted(specs):
        for s in specs[rid].get("specs") or []:
            k = aliases.get(s.get("key"), s.get("key"))
            want_rows.setdefault(k, []).append((rid, s.get("value"), s.get("unit", ""), s.get("source", "")))
    got_keys = {rel[len("fields/"):-len(".json")] for rel in expected if rel.startswith("fields/")}
    ok(got_keys == set(want_rows) and got_keys <= meta_keys,
       "one field file per spec key robots publish, and no empty key (%d keys)" % len(got_keys))
    bad = []
    for k in sorted(got_keys & set(want_rows)):
        doc = docs["fields/%s.json" % k]
        rows = [(v["id"], v["value"], v["unit"], v["source"]) for v in doc["values"]]
        if rows != want_rows[k]:
            bad.append(k)
        if not all(set(v) == {"id", "value", "unit", "source"} for v in doc["values"]):
            bad.append(k + " (shape)")
        if doc["count"] != len(doc["values"]) or doc["robot_count"] != len({v["id"] for v in doc["values"]}):
            bad.append(k + " (count)")
        if not all(v["id"] in ids for v in doc["values"]):
            bad.append(k + " (orphan id)")
    ok(not bad, "field rows equal the stored spec rows (value, unit, source) and name only real robots",
       ", ".join(bad[:5]))
    ok(all(v["source"].startswith(("http://", "https://")) for rel in expected if rel.startswith("fields/")
           for v in docs[rel]["values"]), "every field row carries its stored source URL")
    total_rows = sum(len(docs["fields/%s.json" % k]["values"]) for k in got_keys)
    ok(total_rows == sum(len(v) for v in want_rows.values()),
       "no stored spec value is dropped (%d rows)" % total_rows)

    # 4. Caching -------------------------------------------------------------------------------
    again = build_api.build_all(robots_data, specs, spec_keys, aliases)
    ok(again == expected, "rebuilding unchanged data is byte-identical")

    def category_files_for(slug, robot_id):
        rel = "categories/%s.json" % slug
        d = docs[rel]
        if not d.get("paged"):
            return [rel]
        out = [rel]
        for p in d["pages"]:
            if robot_id in p["ids"]:
                out.append("categories/" + p["url"].rsplit("/", 1)[-1])
        return out

    changed = json.loads(json.dumps(robots_data))
    target = changed["robots"][0]
    rid = target["id"]
    target["payload_kg"] = (target.get("payload_kg") or 0) + 1
    rebuilt = build_api.build_all(changed, specs, spec_keys, aliases)
    diff = sorted(rel for rel in expected if rebuilt[rel] != expected[rel])
    m_slug = next(e["slug"] for e in build_api.maker_entries(robots) if e["manufacturer"] == target["manufacturer"])
    c_slug = next(e["slug"] for e in build_api.category_entries(robots) if e["category"] == target["category"])
    maker_rel = "makers/%s.json" % m_slug
    want = sorted([maker_rel] + category_files_for(c_slug, rid))
    ok(diff == want,
       "changing one robot changes only its maker file and its category file (%s)" % rid, ", ".join(diff))
    old_v = docs[maker_rel]["version"]
    new_v = json.loads(rebuilt[maker_rel])["version"]
    ok(old_v != new_v, "the changed file's content-hash version changes")
    untouched = [rel for rel in expected if rel not in want and rel != "index.json"]
    ok(all(json.loads(rebuilt[rel])["version"] == docs[rel]["version"] for rel in untouched
           if rel != "openapi.json"), "every other endpoint keeps its version")

    if paged:
        p_rel = paged[0]
        p_doc = docs[p_rel]
        first_page = "categories/" + p_doc["pages"][0]["url"].rsplit("/", 1)[-1]
        p_rid = p_doc["pages"][0]["ids"][0]
        changed2 = json.loads(json.dumps(robots_data))
        t2 = next(r for r in changed2["robots"] if r["id"] == p_rid)
        t2["payload_kg"] = (t2.get("payload_kg") or 0) + 1
        rebuilt2 = build_api.build_all(changed2, specs, spec_keys, aliases)
        diff2 = sorted(rel for rel in expected if rebuilt2[rel] != expected[rel])
        m2 = next(e["slug"] for e in build_api.maker_entries(robots) if e["manufacturer"] == t2["manufacturer"])
        want2 = sorted(["makers/%s.json" % m2, first_page])
        ok(diff2 == want2,
           "in a paged category, changing one robot changes its maker file and its page only (%s)" % p_rid,
           ", ".join(diff2))
        ok(json.loads(rebuilt2[p_rel])["version"] == docs[p_rel]["version"],
           "the paged category index keeps its version when only a record changes (%s)" % p_rel)
        ok(sorted(k for k in expected if k.startswith("categories/") and k not in want2 and
                  json.loads(rebuilt2[k])["version"] == docs[k]["version"]) ==
           sorted(k for k in expected if k.startswith("categories/") and k not in want2),
           "the other page and other categories keep their version")

    # 5. Docs ----------------------------------------------------------------------------------
    oa = docs["openapi.json"]
    ok(str(oa.get("openapi", "")).startswith("3.") and oa.get("components", {}).get("schemas"),
       "openapi.json is an OpenAPI 3 document with component schemas")
    for p in ("/data/api/index.json", "/data/api/makers/{slug}.json", "/data/api/categories/{slug}.json",
              "/data/api/categories/{slug}-p{page}.json",
              "/data/api/fields/{key}.json", "/data/api/aliases.json", "/data/api/openapi.json"):
        ok(p in (oa.get("paths") or {}), "openapi.json describes %s" % p)
    schemas = (oa.get("components") or {}).get("schemas") or {}
    ok(all(k in schemas for k in ("CategoryFile", "CategoryIndexFile", "CategoryPageFile", "CategoryPageRef")),
       "openapi.json carries the unpaged, index and page category schemas")
    ok(oa.get("x-count") == len(robots) and oa.get("x-counts") == index["counts"],
       "openapi.json carries the catalog count and endpoint counts")
    page = open(os.path.join(ROOT, "data.html"), encoding="utf-8").read()
    ok("data/api/index.json" in page and "data/api/openapi.json" in page, "data.html links the API index and schema")
    ok("curl -sL https://htcrefactor.github.io/robot-catalog/data/api/" in page, "data.html has a curl example")
    ok("import json, urllib.request" in page, "data.html has a Python example")
    ok("data/api/categories/humanoid.json" in page and "data/api/categories/humanoid-p1.json" in page,
       "data.html shows the category index and a page file")
    ok(all(('data-i18n="%s"' % k) in page for k in ("data_api_h", "data_api_sub", "data_api_curl", "data_api_py")),
       "data.html uses the API string keys")
    import build_usecases
    strings, _ = build_usecases.load_strings()
    ok(set(strings["en"]) == set(strings["ko"]), "assets/i18n.js EN/KO keys are in parity")
    ok(all(k in strings["en"] and k in strings["ko"] for k in build_api.REQUIRED_I18N),
       "assets/i18n.js carries every data_api_* key in both languages")
    llms = open(os.path.join(ROOT, "llms.txt"), encoding="utf-8").read()
    ok(all(x in llms for x in ("## Static JSON API", "data/api/index.json", "data/api/openapi.json",
                               "data/api/makers/", "data/api/categories/", "data/api/fields/",
                               "data/api/aliases.json")),
       "llms.txt links every API endpoint")
    errs = build_api.check(ROOT)
    ok(not errs, "build_api.check reports no problem", "; ".join(errs[:3]))

    print("\n%d checks failed" % len(fails) if fails else "\nall checks passed")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
