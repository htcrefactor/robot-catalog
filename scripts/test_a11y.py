#!/usr/bin/env python3
"""Self-test for the accessibility and i18n checker (issue #182).

A QA script that never fires is worse than no script, so this builds a small site in a temporary
directory, breaks one thing at a time, and asserts that scripts/check_a11y.py reports it under the
right rule and the right level. It then runs the checker over this repository and asserts that the
published pages carry no rule-1 or rule-2 finding, so a regression shows up here and not on the site.

What is covered:
1. Rule 1 — a page pair that passes, then a wrong `lang`, a missing alternate, an x-default pointing
   at the Korean page, an alternate to a file that does not exist, a head without the GTM snippet and
   a head without a meta description.
2. Rule 2 — an image without alt, and one whose alt is only spaces.
3. Rule 3 — a clickable `<div>` with no role, a role without tabindex, a control with no name, a
   control named from a key in both languages (passes), one whose key is missing in Korean, and the
   same control with the naming mechanism removed from assets/app.js.
4. Rule 4 — a theme pair under 4.5:1 in each theme, and a variable the dark theme does not define.
5. The live site: no error-level finding, and the summary counts add up.

Run: python3 scripts/test_a11y.py
"""
import os
import shutil
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_a11y  # noqa: E402

SITE = check_a11y.SITE
fails = []


def ok(cond, label, detail=""):
    if cond:
        print(f"ok   {label}")
    else:
        print(f"FAIL {label}{' — ' + str(detail) if detail else ''}")
        fails.append(label)


def page(lang, alternates=(), head=None, body="<main></main>"):
    """One page as the site writes it: a GTM snippet, a meta description and the alternates."""
    head = check_a11y_head if head is None else head
    alts = "".join(f'<link rel="alternate" hreflang="{h}" href="{u}">' for h, u in alternates)
    return (f'<!doctype html><html lang="{lang}"><head>{head}{alts}</head>'
            f'<body>{body}</body></html>')


check_a11y_head = ('<script async src="https://www.googletagmanager.com/gtm.js?id=GTM-N5QZLXVX">'
                   '</script><meta name="description" content="A page of the test site.">')


def pair(extra_en="", extra_ko="", path="maker/x"):
    """The English page, its Korean twin and each one's reciprocal alternates."""
    en_url, ko_url = SITE + path + ".html", SITE + path + ".ko.html"
    alts = [("en", en_url), ("ko", ko_url), ("x-default", en_url)]
    return {path + ".html": page("en", alts, body="<main>" + extra_en + "</main>"),
            path + ".ko.html": page("ko", alts, body="<main>" + extra_ko + "</main>")}


def run(pages, name, runtime_names=True, keys=None):
    """Write these pages into a temporary site and return the findings for `name`."""
    tmp = tempfile.mkdtemp()
    try:
        for rel, text in pages.items():
            full = os.path.join(tmp, rel)
            os.makedirs(os.path.dirname(full), exist_ok=True)
            with open(full, "w", encoding="utf-8") as fh:
                fh.write(text)
        saved = check_a11y.ROOT
        check_a11y.ROOT = tmp
        try:
            return check_a11y.check(name, pages[name], runtime_names,
                                    keys if keys is not None else {"en": {"search"}, "ko": {"search"}})
        finally:
            check_a11y.ROOT = saved
    finally:
        shutil.rmtree(tmp)


def rules_of(findings, rule=None):
    return [f for f in findings if rule is None or f["rule"] == rule]


def main():
    print("rule 1 — language declaration and alternates")
    ok(rules_of(run(pair(), "maker/x.html")) == [], "a correct English/Korean pair passes")
    ok(rules_of(run(pair(), "maker/x.ko.html")) == [], "the Korean twin passes on its own")

    bad = pair()
    bad["maker/x.html"] = bad["maker/x.html"].replace('<html lang="en">', '<html lang="ko">')
    f = rules_of(run(bad, "maker/x.html"), 1)
    ok(any("written in English" in x["message"] for x in f), "a wrong html lang is reported", f)
    ok(all(x["level"] == "error" for x in f), "rule 1 findings are errors", f)

    bad = pair()
    bad["maker/x.html"] = bad["maker/x.html"].replace('hreflang="ko"', 'hreflang="de"')
    f = rules_of(run(bad, "maker/x.html"), 1)
    ok(any('hreflang="ko"' in x["message"] for x in f), "a missing Korean alternate is reported", f)

    bad = pair()
    bad["maker/x.html"] = bad["maker/x.html"].replace(
        'hreflang="x-default" href="' + SITE + 'maker/x.html"',
        'hreflang="x-default" href="' + SITE + 'maker/x.ko.html"')
    f = rules_of(run(bad, "maker/x.html"), 1)
    ok(any("x-default" in x["message"] for x in f), "an x-default pointing at the Korean page is reported", f)

    bad = pair()
    bad["maker/x.html"] = bad["maker/x.html"].replace(
        'hreflang="ko" href="' + SITE + 'maker/x.ko.html"',
        'hreflang="ko" href="' + SITE + 'maker/gone.ko.html"')
    f = rules_of(run(bad, "maker/x.html"), 1)
    ok(any("not a file in the site" in x["message"] for x in f), "an alternate to a missing file is reported", f)

    bad = pair()
    bad["maker/x.html"] = bad["maker/x.html"].replace(check_a11y_head.split("<meta")[0], "")
    f = rules_of(run(bad, "maker/x.html"), 1)
    ok(any("GTM" in x["message"] for x in f), "a head without the GTM snippet is reported", f)

    bad = pair()
    bad["maker/x.html"] = bad["maker/x.html"].replace(check_a11y_head.split("<meta")[1], "")
    f = rules_of(run(bad, "maker/x.html"), 1)
    ok(any("meta description" in x["message"] for x in f), "a head without a meta description is reported", f)

    print("\nrule 2 — image alt text")
    f = rules_of(run(pair(extra_en='<img src="photo.jpg">'), "maker/x.html"), 2)
    ok(any("has no alt" in x["message"] for x in f), "an image without alt is reported", f)
    ok(all(x["level"] == "error" for x in f), "rule 2 findings are errors", f)
    f = rules_of(run(pair(extra_en='<img src="photo.jpg" alt="  ">'), "maker/x.html"), 2)
    ok(any("only spaces" in x["message"] for x in f), "an alt of only spaces is reported", f)
    ok(rules_of(run(pair(extra_en='<img src="photo.jpg" alt="AgiBot A2">'), "maker/x.html"), 2) == [],
       "a named photo passes")
    ok(rules_of(run(pair(extra_en='<img src="rule.svg" alt="">'), "maker/x.html"), 2) == [],
       'a decorative alt="" passes')

    print("\nrule 3 — keyboard and form labels")
    f = rules_of(run(pair(extra_en='<div onclick="go()">Open</div>'), "maker/x.html"), 3)
    ok(any("only reacts to a click" in x["message"] for x in f), "a clickable div is reported", f)
    ok(all(x["level"] == "warning" for x in f), "rule 3 findings are warnings", f)
    f = rules_of(run(pair(extra_en='<span role="button" onclick="go()">Open</span>'), "maker/x.html"), 3)
    ok(any("no tabindex" in x["message"] for x in f), "a role without tabindex is reported", f)
    ok(rules_of(run(pair(extra_en='<span role="button" tabindex="0" onclick="go()">Open</span>'),
                    "maker/x.html"), 3) == [], "a keyboard reachable role passes")
    f = rules_of(run(pair(extra_en='<input id="q">'), "maker/x.html"), 3)
    ok(any("no accessible name" in x["message"] for x in f), "a control with no name is reported", f)
    ok(rules_of(run(pair(extra_en='<label>Search <input id="s"></label>'), "maker/x.html"), 3) == [],
       "a wrapping label names a control")
    ok(rules_of(run(pair(extra_en='<input id="f" aria-label="Filter">'), "maker/x.html"), 3) == [],
       "an aria-label names a control")

    named = pair(extra_en='<input id="q" data-i18n-ph="search"><select id="c" data-i18n-aria="search"></select>')
    ok(rules_of(run(named, "maker/x.html"), 3) == [],
       "a control named from a key that exists in both languages passes")
    f = rules_of(run(named, "maker/x.html", runtime_names=False), 3)
    ok(any("applyI18n()" in x["message"] for x in f),
       "the same control fails once app.js stops naming controls", f)
    f = rules_of(run(named, "maker/x.html", keys={"en": {"search"}, "ko": set()}), 3)
    ok(any("no KO string" in x["message"] for x in f), "a key missing in Korean is reported", f)
    f = rules_of(run(pair(extra_en='<iframe src="x.html"></iframe>'), "maker/x.html"), 3)
    ok(any("no title" in x["message"] for x in f), "an iframe without a title is reported", f)

    print("\nrule 4 — colour contrast")
    tmp = tempfile.mkdtemp()
    try:
        css = os.path.join(tmp, "style.css")
        good = ("/* a comment */\n:root{--bg:#fff;--ink:#16181d;--muted:#5f6878;--th:#f2f2ef;}\n"
                "[data-theme=dark]{--bg:#0f1115;--ink:#e6e8ec;--muted:#98a2b3;--th:#1f2430;}\n")
        with open(css, "w", encoding="utf-8") as fh:
            fh.write(good)
        saved = check_a11y.CSS_PATH
        check_a11y.CSS_PATH = css
        ok([f for f in check_a11y.check_contrast() if f["where"] == "--ink on --bg"] == [],
           "a readable pair passes")
        with open(css, "w", encoding="utf-8") as fh:
            fh.write(good.replace("--ink:#e6e8ec", "--ink:#6b7280"))
        f = [x for x in check_a11y.check_contrast() if x["where"] == "--ink on --bg"]
        ok([x for x in f if x["message"].startswith("dark")], "a dark-theme pair under 4.5:1 is reported", f)
        ok(all(x["level"] == "warning" for x in f), "rule 4 findings are warnings", f)
        with open(css, "w", encoding="utf-8") as fh:
            fh.write(good.replace("--muted:#98a2b3;", ""))
        f = check_a11y.check_contrast()
        ok(any("defines no --muted" in x["message"] for x in f),
           "a variable the dark theme does not define is reported", f)
        ok(any("no --muted or --th to measure" in x["message"] for x in f),
           "a pair that cannot be measured is reported", f)
        check_a11y.CSS_PATH = saved
    finally:
        shutil.rmtree(tmp)

    print("\nthe live site")
    findings = check_a11y.scan()
    pages = len(check_a11y.html_pages(check_a11y.ROOT))
    errors = [f for f in findings if f["level"] == "error"]
    ok(pages > 400, "the published pages are found", pages)
    ok(errors == [], "no rule-1 or rule-2 finding on the published pages", errors[:3])
    ok(all(f["level"] == "warning" for f in findings), "every remaining finding is a warning")
    ok(len({f["rule"] for f in findings}) <= 4, "findings stay inside the four rules")

    print()
    if fails:
        print(f"{len(fails)} failure(s):")
        for label in fails:
            print(" -", label)
        return 1
    print(f"check_a11y: all checks passed ({pages} pages)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
