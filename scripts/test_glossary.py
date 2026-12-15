#!/usr/bin/env python3
"""Tests for the spec glossary (issue #179), in the style of scripts/test_makers.py: they check the
things validate.py cannot see from the data alone — that the pages and the code agree.

  python3 scripts/test_glossary.py

Checked:
  1. data/glossary.json covers every key in data/spec_keys.json with an EN and a KO definition, and
     no entry is left over from a key the catalog dropped.
  2. Every key has an anchor on both pages, no anchor is used twice, and the two languages carry the
     same anchors.
  3. robot.html links exactly the record fields the glossary defines (GLF vs FIELDS), builds the
     anchor as glossary pages do (<lang>#k-<key> / #f-<field>), and the full-spec table prints the
     label through that link.
  4. The search script targets the classes and ids the pages actually carry.
  5. Group caveats exist for every group in the spec data (so a section never appears bare).
"""
import html
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_glossary as G

ROOT = G.ROOT
fails = []


def ok(cond, msg):
    if not cond:
        fails.append(msg)


def text_only(source):
    return html.unescape(re.sub(r"<[^>]+>", "", source))


def main():
    sk, gl = G.spec_keys()
    spec = {k["key"]: k for k in sk["keys"]}
    keys = gl.get("keys") or {}

    # 1. coverage
    ok(set(keys) == set(spec), "glossary keys and spec_keys keys differ: %s"
       % sorted(set(keys) ^ set(spec))[:6])
    empty = [k for k, e in keys.items()
             if not G.entry_text(e, "en", "definition") or not G.entry_text(e, "ko", "definition")]
    ok(not empty, "keys without an EN or KO definition: %s" % empty[:6])

    # 2. anchors
    anchors = {}
    for lang in ("en", "ko"):
        path = os.path.join(ROOT, G.page_file(lang))
        ok(os.path.exists(path), "missing page %s — run scripts/build_glossary.py" % G.page_file(lang))
        if not os.path.exists(path):
            continue
        page = open(path, encoding="utf-8").read()
        ids = re.findall(r'id="([a-z0-9_-]+)"', page)
        dupes = sorted({i for i in ids if ids.count(i) > 1})
        ok(not dupes, "%s repeats anchors: %s" % (G.page_file(lang), dupes[:6]))
        anchors[lang] = set(ids)
        missing = ["k-" + k for k in spec if "k-" + k not in ids]
        ok(not missing, "%s has no anchor for %d spec keys, e.g. %s"
           % (G.page_file(lang), len(missing), missing[:5]))
        missing_f = ["f-" + f for f, _, _ in G.FIELDS if "f-" + f not in ids]
        ok(not missing_f, "%s has no anchor for record fields %s" % (G.page_file(lang), missing_f[:5]))
        # every entry keeps its definition text on the page
        for key in list(spec)[:50]:
            d = G.entry_text(keys.get(key) or {}, lang, "definition")
            if d and d not in text_only(page):
                fails.append("%s does not print the %s definition of %s" % (G.page_file(lang), lang, key))
                break
    if "en" in anchors and "ko" in anchors:
        ok(anchors["en"] == anchors["ko"], "the two languages carry different anchors: %s"
           % sorted(anchors["en"] ^ anchors["ko"])[:6])

    # 3. robot.html
    robot = open(os.path.join(ROOT, "robot.html"), encoding="utf-8").read()
    m = re.search(r"const GLF=new Set\(\[([^\]]*)\]\)", robot)
    ok(bool(m), "robot.html has no GLF list")
    if m:
        linked = re.findall(r'"([a-z0-9_]+)"', m.group(1))
        ok(linked == [f for f, _, _ in G.FIELDS],
           "robot.html GLF and build_glossary.FIELDS differ: %s" % (set(linked) ^ {f for f, _, _ in G.FIELDS}))
    ok('const GLBASE=LANG==="ko"?"glossary.ko.html":"glossary.html";' in robot,
       "robot.html does not pick the page by language")
    ok('glossary.ko.html#"'.replace('"', "") and "#${id}" in robot, "robot.html does not build an anchor from the id")
    ok('glLink(x.label,"k-"+x.key)' in robot, "the full-spec table does not link its labels")
    ok('fieldLabel(k,f)' in robot, "the core panels do not link their labels")

    # 4. search script
    js = open(os.path.join(ROOT, "assets", "glossary.js"), encoding="utf-8").read()
    for sel in ('getElementById("glq")', '".glrow"', '".glgroup"'):
        ok(sel in js, "assets/glossary.js does not use %s" % sel)
    page = open(os.path.join(ROOT, G.page_file("en")), encoding="utf-8").read()
    ok('id="glq"' in page, "glossary.html has no search box the script binds to")
    ok('class="glrow"' in page and 'class="glgroup"' in page, "glossary.html has no row/group classes")

    # 5. group caveats
    groups = gl.get("groups") or {}
    for name in {k["group"] for k in spec.values()}:
        g = groups.get(name)
        ok(bool(g), "no group entry for %r" % (name,))
        if g:
            ok(bool(G.entry_text(g, "en", "ambiguity") or G.entry_text(g, "en", "qualifier")),
               "group %r has no EN caveat" % (name,))
            ok(bool(G.entry_text(g, "ko", "ambiguity") or G.entry_text(g, "ko", "qualifier")),
               "group %r has no KO caveat" % (name,))

    # 6. the i18n table stays symmetric for the keys the page uses
    strings, _ = G.uc.load_strings()
    for k in G.REQUIRED_I18N:
        ok(k in strings["en"] and k in strings["ko"], "assets/i18n.js lacks %r in both languages" % k)

    if fails:
        print("test_glossary: %d failure(s)" % len(fails))
        for f in fails:
            print("  FAIL:", f)
        sys.exit(1)
    print("test_glossary: OK — %d spec keys, %d record fields, %d groups, 2 pages"
          % (len(spec), len(G.FIELDS), len(groups)))


if __name__ == "__main__":
    main()
