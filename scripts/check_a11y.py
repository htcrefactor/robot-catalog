#!/usr/bin/env python3
"""Accessibility and i18n QA for the static site (issue #182).

The catalog is bilingual, has a dark theme and hundreds of generated pages (maker, use-case,
glossary, pipeline). Nothing checked that each page declares the language it is written in, that an
English page and its Korean twin point at each other, that a photo carries an alt text, that a
control can be reached by keyboard, or that the two colour themes stay readable. This script checks
those five things with the standard library only (`html.parser`, no npm, no build step), prints a
summary table, and exits non-zero when a rule-1 or rule-2 finding exists.

  rule  what it checks                                                        level
  1a    every .html declares <html lang> for its own language                  error
        (.ko.html is Korean, every other page English)
  1b    every page with a twin declares reciprocal hreflang alternates          error
        (en, ko and x-default; x-default is the English page)
  1c    every head keeps the GTM-N5QZLXVX snippet and a meta description       error
  2     every <img> carries an alt text                                        error
        (a robot photo names the robot; a decorative image uses alt="")
  3     a clickable element is a real button/a, or carries role + tabindex,     warning
        and every form control has an accessible name
  4     the light and dark CSS variable blocks are parsed and every              warning
        text/background pair the stylesheet puts together is measured
        against WCAG AA 4.5:1
  5     a summary table is printed; the exit code is 1 when a rule-1 or rule-2
        finding is left

Rules 3 and 4 start as warnings on purpose: a static reader sees the markup and the variables, not
the computed page, and keyboard order or a contrast failure in one real combination needs a pair of
eyes. They are reported with the exact selector or page so a later issue can promote them.

Rule 1c is the head contract this repository already keeps (AGENTS.md 7-8: GTM snippet and meta
description on every generated page); checking it here means a new page cannot quietly drop it.

A control with no visible <label> names itself through the string table: `data-i18n-ph` (a search box
reuses its placeholder) or `data-i18n-aria="key"` (a select). `applyI18n()` in assets/app.js writes
that translated string into `aria-label`, and this script accepts the two attributes only while the key
exists in both languages and that mechanism is still in `applyI18n()`.

Usage:
  python3 scripts/check_a11y.py               # the whole site, summary table
  python3 scripts/check_a11y.py --rule 4      # one rule
  python3 scripts/check_a11y.py --verbose     # also list the pages that passed silently
  python3 scripts/check_a11y.py --json        # machine-readable findings

`scripts/validate.py` calls scan() for the rule-1 and rule-2 findings, so the CI job that already
runs on every PR enforces them; the workflow also runs this script for the warnings table.
"""
import argparse
import json
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://htcrefactor.github.io/robot-catalog/"
CSS_PATH = os.path.join(ROOT, "assets", "style.css")
APP_JS = os.path.join(ROOT, "assets", "app.js")
# Directories that hold no published page: archived copies of data parts, generated markdown and
# snapshots. `.git` and any other dot directory is skipped by prefix.
SKIP_DIRS = {"backups", "snapshots", "md", "node_modules"}

RULES = {
    1: ("error", "language declaration and hreflang alternates"),
    2: ("error", "image alt text"),
    3: ("warning", "keyboard and form labels"),
    4: ("warning", "colour contrast (light and dark)"),
}
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta",
        "param", "source", "track", "wbr"}
# Elements that are already a control or a link: a click handler on one of these is keyboard safe.
CONTROLS = {"a", "button", "input", "select", "textarea", "option", "summary", "label", "details"}
CLICK_ATTRS = ("onclick", "ondblclick", "onchange", "onkeydown", "onkeyup", "onkeypress")
# Input types whose own value is their name, and the one type that is never rendered.
NAMED_BY_VALUE = {"submit", "button", "reset"}
HIDDEN = "hidden"

# Text/background pairs the stylesheet actually puts together, by CSS variable name. `label` is what
# the report prints, so a finding reads as a place on the site and not as two colour names.
PAIRS = [
    ("ink", "bg", "body text"),
    ("ink", "card", "text on a card or panel"),
    ("ink", "input", "text typed into a field"),
    ("ink", "th", "text in a table header"),
    ("ink", "zebra", "text on a striped table row"),
    ("muted", "bg", "secondary text"),
    ("muted", "card", "secondary text on a card"),
    ("muted", "th", "group header in the field table"),
    ("accent", "bg", "a link"),
    ("accent", "card", "a link on a card"),
    ("headink", "head", "the top bar"),
    ("tagink", "tagbg", "a plain tag"),
    ("yes", "yesbg", "the yes badge"),
    ("no", "nobg", "the no badge"),
    ("unk", "unkbg", "the unknown badge"),
    ("chartink", "card", "a chart label"),
]
AA_TEXT = 4.5          # WCAG 2.1 AA for body text
AA_LARGE = 3.0         # WCAG 2.1 AA for text of 18.66px bold / 24px, reported separately


# ---------------------------------------------------------------------------------------------
# findings
# ---------------------------------------------------------------------------------------------
def finding(rule, page, message, where=""):
    level = RULES[rule][0]
    return {"rule": rule, "level": level, "page": page, "where": where, "message": message}


def page_lang(rel):
    """The language a page is written in, from its file name: `x.ko.html` is Korean, all else English."""
    return "ko" if rel.endswith(".ko.html") else "en"


def twin_of(rel):
    """The page in the other language, or None. Every page with a twin must declare both alternates."""
    if rel.endswith(".ko.html"):
        return rel[: -len(".ko.html")] + ".html"
    return rel[: -len(".html")] + ".ko.html"


def as_path(href):
    """A link or alternate target as a path inside the site, so an absolute URL and a relative one
    compare equal (`https://…/robot-catalog/maker/x.html`, `/robot-catalog/maker/x.html`, `maker/x.html`)."""
    href = (href or "").strip()
    if not href:
        return ""
    if href.startswith(SITE):
        href = href[len(SITE):]
    elif href.startswith("/robot-catalog/"):
        href = href[len("/robot-catalog/"):]
    return href[2:] if href.startswith("./") else href.lstrip("/")


def html_pages(root):
    pages = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames
                             if not d.startswith(".") and d not in SKIP_DIRS)
        for name in sorted(filenames):
            if name.endswith(".html"):
                pages.append(os.path.relpath(os.path.join(dirpath, name), root).replace(os.sep, "/"))
    return pages


# ---------------------------------------------------------------------------------------------
# rule 1 and 2: the markup itself
# ---------------------------------------------------------------------------------------------
class PageParser(HTMLParser):
    """Collects what rules 1-3 need from one page: the language, the alternates, the head contract,
    the images, the controls and the elements that only react to a click."""

    def __init__(self, source):
        super().__init__(convert_charrefs=True)
        self.source = source
        self.line_start = [0]
        for line in source.splitlines(keepends=True):
            self.line_start.append(self.line_start[-1] + len(line))
        self.lang = None
        self.alternates = []      # (hreflang, href, position)
        self.imgs = []            # (attrs, position)
        self.controls = []        # (tag, attrs, position)
        self.clickable = []       # (tag, attrs, position)
        self.iframes = []
        self.role_img = []
        self.labelled_for = set()
        self.description = None
        self.gtm = False
        self.in_head = False

    def pos(self):
        line, col = self.getpos()
        return self.line_start[line - 1] + col

    def handle_starttag(self, tag, attrs):
        a = {k: (v if v is not None else "") for k, v in attrs}
        at = self.pos()
        if tag == "head":
            self.in_head = True
            return
        if tag == "script":
            src = a.get("src") or ""
            if self.in_head and "GTM-N5QZLXVX" in src:
                self.gtm = True
            return
        if tag == "html":
            self.lang = a.get("lang")
            return
        if tag == "link":
            rel = (a.get("rel") or "").lower().split()
            if "alternate" in rel and a.get("hreflang"):
                self.alternates.append((a["hreflang"].strip().lower(), (a.get("href") or "").strip(), at))
            return
        if tag == "meta":
            if self.in_head and (a.get("name") or "").strip().lower() == "description" \
                    and (a.get("content") or "").strip():
                self.description = a["content"].strip()
            return
        if tag == "img":
            self.imgs.append((a, at))
        if tag == "iframe":
            self.iframes.append((a, at))
        if tag == "label" and a.get("for"):
            self.labelled_for.add(a["for"])
        if a.get("role") == "img" and tag not in ("img", "svg"):
            self.role_img.append((a, at))
        if tag in ("input", "select", "textarea"):
            self.controls.append((tag, a, at))
        if tag not in CONTROLS and any(k in a for k in CLICK_ATTRS):
            self.clickable.append((tag, a, at))

    def handle_endtag(self, tag):
        if tag == "head":
            self.in_head = False

    def wrapped_in_label(self, at):
        """True when the element sits inside an open <label>, which names it without a for/id pair."""
        before = self.source[:at]
        return before.rfind("<label") > before.rfind("</label>")


LANG_BLOCK = re.compile(r"Object\.assign\(I18N\.(en|ko)\s*,|\n\s*(en|ko)\s*:\s*\{")


def i18n_keys():
    """The keys each language's string table carries, so a control that names itself from a key can be
    checked in both languages. assets/i18n.js holds one block per language and the *-i18n.js files
    (specs-i18n.js, data-i18n.js) extend it with Object.assign(I18N.en, …)."""
    keys = {"en": set(), "ko": set()}
    directory = os.path.join(ROOT, "assets")
    if not os.path.isdir(directory):
        return keys
    for name in sorted(os.listdir(directory)):
        if not name.endswith("i18n.js"):
            continue
        text = open(os.path.join(directory, name), encoding="utf-8").read()
        blocks = [(m.start(), m.group(1) or m.group(2)) for m in LANG_BLOCK.finditer(text)]
        for i, (start, lang) in enumerate(blocks):
            end = blocks[i + 1][0] if i + 1 < len(blocks) else len(text)
            keys[lang].update(re.findall(r"(?<![A-Za-z0-9_$])([A-Za-z][A-Za-z0-9_]*)\s*:", text[start:end]))
    return keys


def check(page, source, runtime_names, keys):
    """Rules 1-3 for one page."""
    p = PageParser(source)
    p.feed(source)
    out = []
    lang = page_lang(page)

    # 1a — the declaration matches the file
    if p.lang is None:
        out.append(finding(1, page, "no <html lang> — every page declares the language it is written in"))
    elif p.lang.strip().lower() != lang:
        out.append(finding(1, page, f'<html lang="{p.lang}"> on a page written in '
                                    f'{"Korean" if lang == "ko" else "English"} ({lang})'))

    # 1b — reciprocal alternates with the twin, and no alternate to a page that does not exist
    twin = twin_of(page)
    if os.path.exists(os.path.join(ROOT, twin)):
        en_page = twin if lang == "ko" else page
        want = {"en": en_page, "ko": twin if lang == "en" else page, "x-default": en_page}
        seen = {}
        for hreflang, href, _ in p.alternates:
            seen.setdefault(hreflang, []).append(href)
        for hreflang in ("en", "ko", "x-default"):
            got = seen.get(hreflang, [])
            if not got:
                out.append(finding(1, page, f'no hreflang="{hreflang}" alternate, though {twin} is its '
                                            f'{"Korean" if lang == "en" else "English"} twin'))
            elif len(got) > 1:
                out.append(finding(1, page, f'hreflang="{hreflang}" is declared {len(got)} times'))
            elif as_path(got[0]) != want[hreflang]:
                out.append(finding(1, page, f'hreflang="{hreflang}" points at {got[0] or "nothing"}, '
                                            f'expected {SITE}{want[hreflang]}'))
    for hreflang, href, _ in p.alternates:
        target = as_path(href)
        if target and not os.path.exists(os.path.join(ROOT, target)):
            out.append(finding(1, page, f'hreflang="{hreflang}" points at {href}, which is not a file in the site'))

    # 1c — the head contract every page keeps
    if not p.gtm:
        out.append(finding(1, page, "the head has no GTM-N5QZLXVX snippet"))
    if not p.description:
        out.append(finding(1, page, "the head has no meta description"))

    # 2 — alt text
    for a, _ in p.imgs:
        if "alt" not in a:
            src = (a.get("src") or "?")[:70]
            out.append(finding(2, page, f'<img src="{src}"> has no alt — name the robot, or alt="" when '
                                        f"the image is decoration"))
        elif a["alt"] != a["alt"].strip() or (a["alt"] and not a["alt"].strip()):
            out.append(finding(2, page, 'an <img alt=" … "> holds only spaces — use alt="" or the name'))

    # 3 — keyboard and names
    for tag, a, _ in p.clickable:
        if not a.get("role"):
            out.append(finding(3, page, f'<{tag}> only reacts to a click — use <button>/<a>, or add '
                                        f'role="button" and tabindex="0"'))
        elif "tabindex" not in a:
            out.append(finding(3, page, f'<{tag} role="{a["role"]}"> has no tabindex, so it cannot be reached '
                                        f'by keyboard'))
    for tag, a, at in p.controls:
        kind = (a.get("type") or "").strip().lower()
        if tag == "input" and kind == HIDDEN:
            continue
        if a.get("aria-label") or a.get("aria-labelledby") or a.get("title"):
            continue
        if a.get("id") and a["id"] in p.labelled_for:
            continue
        if p.wrapped_in_label(at):
            continue
        if tag == "input" and kind in NAMED_BY_VALUE and a.get("value"):
            continue
        # The two declarative ways a control names itself in this site: a search box reuses its
        # placeholder string, a select or another control names itself from one key. Both are only a
        # name while applyI18n() in assets/app.js writes them into aria-label, so the key and the
        # mechanism are checked here rather than the rendered attribute.
        key = a.get("data-i18n-aria") or a.get("data-i18n-ph")
        if key:
            missing = [l for l in ("en", "ko") if l in keys and key not in keys[l]]
            if missing:
                out.append(finding(3, page, f'the name comes from the key "{key}", which assets/i18n.js '
                                            f'has no {missing[0].upper()} string for'))
            elif not runtime_names:
                out.append(finding(3, page, f'nothing turns the key "{key}" into an aria-label: '
                                            f'applyI18n() in assets/app.js no longer names controls'))
            else:
                continue
        out.append(finding(3, page, f'<{tag}{" id=" + chr(34) + a["id"] + chr(34) if a.get("id") else ""}> '
                                    f"has no accessible name — add a <label>, aria-label or title"))
    for a, _ in p.iframes:
        if not (a.get("title") or "").strip():
            out.append(finding(3, page, "an <iframe> has no title, so its purpose is not announced"))
    for a, _ in p.role_img:
        if not (a.get("aria-label") or "").strip():
            out.append(finding(3, page, f'role="img" without aria-label — say what the graphic shows'))
    return out


# ---------------------------------------------------------------------------------------------
# rule 4: contrast from the stylesheet's own variables
# ---------------------------------------------------------------------------------------------
def relative_luminance(colour):
    channels = []
    h = colour.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255
        channels.append(c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4)
    return 0.2126 * channels[0] + 0.7152 * channels[1] + 0.0722 * channels[2]


def contrast(fg, bg):
    a, b = relative_luminance(fg), relative_luminance(bg)
    hi, lo = max(a, b), min(a, b)
    return (hi + 0.05) / (lo + 0.05)


def css_rules(text):
    """Every `selector { declarations }` pair, comments removed. Nested blocks (@media) lose their
    wrapper, which is enough here: no colour is declared inside one."""
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
    return [(m.group(1).strip(), m.group(2)) for m in re.finditer(r"([^{}]+)\{([^{}]*)\}", text)]


def is_dark(selector):
    return "data-theme=dark" in selector.replace(" ", "") or "prefers-color-scheme:dark" in selector.replace(" ", "")


def check_contrast():
    """Rule 4: the light and dark variable blocks, and the literal colour pairs in single rules."""
    out = []
    if not os.path.exists(CSS_PATH):
        return [finding(4, "assets/style.css", "the stylesheet is missing, so the themes cannot be checked")]
    blocks = css_rules(open(CSS_PATH, encoding="utf-8").read())
    themes = {"light": {}, "dark": {}}
    for sel, decls in blocks:
        theme = "dark" if is_dark(sel) else "light"
        for name, value in re.findall(r"--([A-Za-z0-9_-]+)\s*:\s*([^;]+)", decls):
            value = value.strip()
            if re.fullmatch(r"#[0-9a-fA-F]{3,8}", value):
                themes[theme][name] = value
    if not themes["light"] or not themes["dark"]:
        out.append(finding(4, "assets/style.css", "the stylesheet has no light or no dark variable block"))
        return out
    for name in sorted(set(themes["light"]) - set(themes["dark"])):
        out.append(finding(4, "assets/style.css",
                           f"the dark theme defines no --{name}, so it keeps the light value"))
    for theme, tokens in themes.items():
        for fg, bg, label in PAIRS:
            if fg not in tokens or bg not in tokens:
                out.append(finding(4, "assets/style.css", f"{theme}: {label} — no --{fg} or --{bg} to measure"))
                continue
            ratio = contrast(tokens[fg], tokens[bg])
            if ratio < AA_TEXT:
                note = " (AA for large text only)" if ratio >= AA_LARGE else ""
                out.append(finding(4, "assets/style.css",
                                   f"{theme}: {label} — {tokens[fg]} on {tokens[bg]} is {ratio:.2f}:1, "
                                   f"below AA 4.5:1{note}",
                                   where=f"--{fg} on --{bg}"))
    # Literal pairs written out in one rule (a tag, a derived badge) are measured the same way.
    for sel, decls in blocks:
        fg = re.search(r"(?<![-\w])color\s*:\s*(#[0-9a-fA-F]{3,8})", decls)
        bg = re.search(r"background(?:-color)?\s*:\s*(#[0-9a-fA-F]{3,8})", decls)
        if not (fg and bg):
            continue
        ratio = contrast(fg.group(1), bg.group(1))
        if ratio < AA_TEXT:
            theme = "dark" if is_dark(sel) else "light"
            out.append(finding(4, "assets/style.css",
                               f"{theme}: {sel} — {fg.group(1)} on {bg.group(1)} is {ratio:.2f}:1, "
                               f"below AA 4.5:1", where=sel))
    return out


# ---------------------------------------------------------------------------------------------
# the run
# ---------------------------------------------------------------------------------------------
def scan(root=ROOT, rules=None):
    """Every finding on the site, as dicts. Called by scripts/validate.py for the error-level rules."""
    app_js = open(APP_JS, encoding="utf-8").read() if os.path.exists(APP_JS) else ""
    runtime_names = "function ariaFromKey(" in app_js
    keys = i18n_keys()
    pages = html_pages(root)
    out = []
    if rules is None or 1 in rules or 2 in rules or 3 in rules:
        for page in pages:
            source = open(os.path.join(root, page), encoding="utf-8").read()
            out += check(page, source, runtime_names, keys)
    if rules is None or 4 in rules:
        out += check_contrast()
    if rules is not None:
        out = [f for f in out if f["rule"] in rules]
    return out


def report(findings, pages, verbose=False, rules=None):
    shown = {r: v for r, v in RULES.items() if rules is None or r in rules}
    counts = {r: {"error": 0, "warning": 0} for r in shown}
    for f in findings:
        counts[f["rule"]][f["level"]] += 1
    wide = max(len(title) for _, title in shown.values())
    print(f"Accessibility and i18n QA — {pages} pages, assets/style.css (light and dark)\n")
    print(f"{'rule':<5}{'check':<{wide + 2}}{'level':<9}{'findings':<10}result")
    for rule, (level, title) in shown.items():
        n = counts[rule]["error"] + counts[rule]["warning"]
        result = "pass" if not n else ("BLOCK" if level == "error" else "review")
        print(f"{rule:<5}{title:<{wide + 2}}{level:<9}{n:<10}{result}")
    errors = sum(1 for f in findings if f["level"] == "error")
    warnings = sum(1 for f in findings if f["level"] == "warning")
    print(f"\n{errors} error(s), {warnings} warning(s) over {pages} pages")
    if findings:
        print()
        for f in findings:
            where = f" [{f['where']}]" if f["where"] else ""
            print(f"{f['level'].upper():<8}{f['page']}: {f['message']}{where}")
    if verbose:
        touched = sorted({f["page"] for f in findings})
        print("\n" + (f"{len(touched)} page(s) or stylesheet(s) carry a finding: " + ", ".join(touched)
                      if touched else "No page carries a finding."))
    return errors


def main(argv):
    ap = argparse.ArgumentParser(description="Accessibility and i18n QA for the static site (issue #182).")
    ap.add_argument("--rule", type=int, action="append", choices=sorted(RULES),
                    help="only this rule (repeatable)")
    ap.add_argument("--json", action="store_true", help="print the findings as JSON")
    ap.add_argument("--verbose", action="store_true", help="also summarise which pages carry a finding")
    args = ap.parse_args(argv)
    rules = set(args.rule) if args.rule else None
    findings = scan(rules=rules)
    pages = html_pages(ROOT)
    if args.json:
        print(json.dumps({"pages": len(pages), "findings": findings}, ensure_ascii=False, indent=2))
        return 1 if any(f["level"] == "error" for f in findings) else 0
    return 1 if report(findings, len(pages), args.verbose, rules) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
