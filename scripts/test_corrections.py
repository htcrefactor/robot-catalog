#!/usr/bin/env python3
"""Tests for community corrections (issue #241): issue forms and the prefilled report link.

1. The three GitHub Issue Forms (`correction.yml`, `new_robot.yml`, `maker_update.yml`) exist,
   are bilingual EN/KO, open with status:ready and type:data, carry the required fields, require
   an official maker source URL, and collect no personal contact fields. `config.yml` keeps
   blank_issues_enabled: false and still points at the data rules.
2. `robot.html` builds the "Report an error / suggest a fix" link as
   `?template=correction.yml&title=…&robot=<id>`, and `robot` is the field id in correction.yml.
   The builder is run through quickjs to check the actual URL it produces.
3. EN/KO parity: the `report_issue` string exists in both languages and the link uses it.
4. AGENTS.md documents the triage flow by id: official maker source only, official value wins on
   conflicts, unconfirmed records stay.
5. robot.html keeps the GTM snippet and meta description, and data.html still links the form.

Run: python3 scripts/test_corrections.py
"""
import os
import re
import sys
from urllib.parse import urlparse, parse_qs

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMPLATES = os.path.join(ROOT, ".github", "ISSUE_TEMPLATE")
ROBOT_HTML = os.path.join(ROOT, "robot.html")
I18N_JS = os.path.join(ROOT, "assets", "i18n.js")
AGENTS = os.path.join(ROOT, "AGENTS.md")

FORMS = {
    "correction.yml": {
        "title": "[Correction] ",
        "fields": ["robot", "field", "current_value", "proposed_value", "source_url"],
        "required": ["robot", "field", "current_value", "proposed_value", "source_url"],
        "source": "source_url",
    },
    "new_robot.yml": {
        "title": "[New robot] ",
        "fields": ["name", "maker", "category", "official_url"],
        "required": ["name", "maker", "category", "official_url"],
        "source": "official_url",
    },
    "maker_update.yml": {
        "title": "[Maker update] ",
        "fields": ["maker", "robot", "update_type", "current_value", "proposed_value", "source_url"],
        "required": ["maker", "robot", "update_type", "current_value", "proposed_value", "source_url"],
        "source": "source_url",
    },
}
PERSONAL_IDS = {"email", "e-mail", "phone", "tel", "contact", "full_name"}
VALID_TYPES = {"markdown", "input", "textarea", "dropdown", "checkboxes"}

fails = []


def ok(cond, label, detail=""):
    print(("ok   " if cond else "FAIL ") + label + (("  — " + detail) if detail and not cond else ""))
    if not cond:
        fails.append(label)


def parse_form(text):
    """Read the subset of an issue-form YAML that this repo writes: top-level keys and body items."""
    top = {}
    for key in ("name", "description", "title", "labels"):
        m = re.search(r"(?m)^" + key + r":\s*(.+)$", text)
        if m:
            top[key] = m.group(1).strip()
    lm = top.get("labels", "")
    labels = set(re.findall(r"[A-Za-z0-9:_.-]+", lm.strip("[]")))
    body_start = re.search(r"(?m)^body:\s*$", text)
    chunks = re.split(r"(?m)^  - type:\s*", text[body_start.end():])[1:] if body_start else []
    items = []
    for chunk in chunks:
        tm = re.match(r"([a-z]+)", chunk)
        item = {"type": tm.group(1) if tm else "", "id": None, "required": False, "text": chunk}
        im = re.search(r"(?m)^\s{4}id:\s*[\"']?([A-Za-z0-9_-]+)", chunk)
        if im:
            item["id"] = im.group(1)
        item["required"] = bool(re.search(r"(?m)^\s+required:\s*true\b", chunk))
        items.append(item)
    return top, labels, items


def main():
    # 1. issue forms
    for fname, spec in FORMS.items():
        path = os.path.join(TEMPLATES, fname)
        if not os.path.exists(path):
            ok(False, "form %s exists" % fname)
            continue
        text = open(path, encoding="utf-8").read()
        try:
            import yaml
            yaml.safe_load(text)
            yaml_ok = True
        except ImportError:
            yaml_ok = None
        except Exception as e:
            yaml_ok = False
            print("     YAML error:", e)
        if yaml_ok is not None:
            ok(yaml_ok, "form %s parses as YAML" % fname)
        top, labels, items = parse_form(text)
        ok(top.get("title", "").strip('"\'') == spec["title"], "form %s: default title %r" % (fname, spec["title"]))
        ok({"status:ready", "type:data"} <= labels, "form %s: labels include status:ready and type:data" % fname)
        ok(" / " in top.get("name", "") and re.search(r"[가-힣]", top.get("name", "")) is not None
           and re.search(r"[A-Za-z]", top.get("name", "")) is not None,
           "form %s: name is bilingual EN / KO" % fname)
        ok(" / " in top.get("description", "") and re.search(r"[가-힣]", top.get("description", "")) is not None
           and re.search(r"[A-Za-z]", top.get("description", "")) is not None,
           "form %s: description is bilingual EN / KO" % fname)
        ok(re.search(r"[가-힣]", text) is not None and re.search(r"[A-Za-z]", text) is not None,
           "form %s: body text is bilingual EN / KO" % fname)
        ids = [x["id"] for x in items if x["id"]]
        ok(len(ids) == len(set(ids)), "form %s: field ids are unique" % fname, str(ids))
        ok(all(re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]*", i) for i in ids), "form %s: field ids are GitHub-valid" % fname)
        ok(all(x["type"] in VALID_TYPES for x in items), "form %s: field types are GitHub-valid" % fname,
           str([x["type"] for x in items]))
        for fid in spec["fields"]:
            ok(fid in ids, "form %s: has field id %r" % (fname, fid))
        for fid in spec["required"]:
            item = next((x for x in items if x["id"] == fid), None)
            ok(item is not None and item["required"], "form %s: field %r is required" % (fname, fid))
        src = next((x for x in items if x["id"] == spec["source"]), None)
        ok(src is not None and src["required"] and src["type"] == "input",
           "form %s: official source URL %r is a required input" % (fname, spec["source"]))
        ok(not (set(ids) & PERSONAL_IDS), "form %s: collects no personal contact fields" % fname)
    cfg_path = os.path.join(TEMPLATES, "config.yml")
    cfg = open(cfg_path, encoding="utf-8").read() if os.path.exists(cfg_path) else ""
    ok("blank_issues_enabled: false" in cfg, "config.yml: blank issues stay disabled")
    ok("blob/main/AGENTS.md" in cfg, "config.yml: points at AGENTS.md for the data rules")

    # 2. the robot page link
    page = open(ROBOT_HTML, encoding="utf-8").read()
    m = re.search(r"const ISSUES_NEW=[^\n;]+;\nconst correctionUrl=\(\)=>[^\n;]+;", page)
    ok(bool(m), "robot.html: correctionUrl builder is present")
    url = ""
    if m:
        try:
            import quickjs
            ctx = quickjs.Context()
            ctx.eval('const r={id:"unitree-go2-pro", manufacturer:"Unitree Robotics", name:"Go2 Pro"};'
                     'const location={href:"https://htcrefactor.github.io/robot-catalog/robot.html?id=unitree-go2-pro"};'
                     + m.group(0) + "; correctionUrl();")
            url = ctx.eval("correctionUrl()")
        except Exception as e:
            ok(False, "robot.html: correctionUrl runs", str(e))
    ok(bool(url), "robot.html: correctionUrl produces a URL")
    if url:
        q = parse_qs(urlparse(url).query)
        ok("issues/new" in url, "robot.html: link opens New issue")
        ok(q.get("template") == ["correction.yml"], "robot.html: template=correction.yml", url)
        ok(q.get("robot") == ["unitree-go2-pro"], "robot.html: robot=<id> is prefilled", url)
        ok(q.get("title", [""])[0].startswith("[Correction] "), "robot.html: title is prefilled", url)
        ok("Unitree Robotics Go2 Pro" in q.get("title", [""])[0], "robot.html: title names the robot", url)
        corr = open(os.path.join(TEMPLATES, "correction.yml"), encoding="utf-8").read()
        ok(re.search(r"(?m)^\s{4}id:\s*robot\s*$", corr) is not None,
           "robot.html: the URL param 'robot' matches correction.yml's field id")
    ok('t("report_issue")' in page, "robot.html: the link uses the report_issue string")

    # 3. EN/KO parity
    i18n = open(I18N_JS, encoding="utf-8").read()
    ko_at = i18n.find("\nko:{")
    en_part, ko_part = (i18n[:ko_at], i18n[ko_at:]) if ko_at > 0 else (i18n, "")
    en_m = re.search(r'(?<![A-Za-z0-9_])report_issue\s*:\s*"((?:[^"\\]|\\.)*)"', en_part)
    ko_m = re.search(r'(?<![A-Za-z0-9_])report_issue\s*:\s*"((?:[^"\\]|\\.)*)"', ko_part)
    ok(en_m is not None and "Report an error" in en_m.group(1) and "suggest a fix" in en_m.group(1),
       "i18n.js: EN report_issue string")
    ok(ko_m is not None and re.search(r"[가-힣]", ko_m.group(1)) is not None, "i18n.js: KO report_issue string")
    ok("suggest_correction" not in page and 'suggest_correction:' not in i18n,
       "no stale suggest_correction key or reference")

    # 4. AGENTS.md triage flow
    agents = open(AGENTS, encoding="utf-8").read()
    tail = agents[agents.find("## 19. Community corrections"):] if "## 19. Community corrections" in agents else ""
    ok(bool(tail), "AGENTS.md: has the community corrections section")
    if tail:
        for needle, label in (
                ("correction.yml", "names correction.yml"),
                ("new_robot.yml", "names new_robot.yml"),
                ("maker_update.yml", "names maker_update.yml"),
                ("by id", "triage looks records up by id"),
                ("official maker", "official maker source only"),
                ("wins on conflicts", "official value wins on conflicts"),
                ("unconfirmed", "unconfirmed records stay"),
                ("robot=<id>", "documents the prefilled link")):
            ok(needle in tail, "AGENTS.md: " + label)

    # 5. head and other links
    ok("GTM-N5QZLXVX" in page, "robot.html: keeps the GTM-N5QZLXVX snippet")
    ok('<meta name="description"' in page, "robot.html: keeps the meta description")
    data_html = open(os.path.join(ROOT, "data.html"), encoding="utf-8").read()
    ok("template=correction.yml" in data_html, "data.html: still links the correction template")

    print("")
    if fails:
        print("corrections: %d check(s) failed" % len(fails))
        return 1
    print("corrections: all checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
