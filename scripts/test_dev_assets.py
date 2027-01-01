#!/usr/bin/env python3
"""Tests for simulation and developer assets (`dev_assets`, issue #277).

1. Data: every `dev_assets` entry is {type, url, source_url} with a schema type (urdf, mjcf, usd,
   ros2, sdk, docs), https URLs both also listed in the record's `sources`, on the maker's own
   domain or GitHub organisation, kept in the schema's type order then by url, with no duplicate.
   At least 40 records carry the list (the 40 representative platforms), the well-known makers are
   among them, and the robot count is unchanged.
2. The shipped helpers (`DEV_ASSET_TYPES`, `daTypeKey`, `daTypeLabel`, `devAssetList`,
   `devAssetTypes`, `hasDevAsset`, `hasOfficialSimModel`, `hasRos2Package`, `devAssetMatch`) are
   read out of assets/app.js and run through quickjs over synthetic records and over the whole
   catalog, so what is tested is what ships.
3. EN/KO parity for every dev-asset string the robot page and mega table use, and the pages wire
   the "Developer assets" panel, the table column and the shareable `?da=` filter.
4. Export layers: data/schema/robot.schema.json declares dev_assets; data/robots.csv carries
   has_dev_assets / dev_asset_types / dev_assets with matching cells; data/export/robots.parquet's
   core columns include the same three; clients/python/robotcatalog.py loads the list as stored.

Run: python3 scripts/test_dev_assets.py
"""
import csv
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from urllib.parse import urlsplit

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROBOTS = os.path.join(ROOT, "data", "robots.json")
APP_JS = os.path.join(ROOT, "assets", "app.js")
I18N_JS = os.path.join(ROOT, "assets", "i18n.js")
ROBOT_HTML = os.path.join(ROOT, "robot.html")
TABLE_HTML = os.path.join(ROOT, "table.html")
SCHEMA = os.path.join(ROOT, "data", "schema", "robot.schema.json")

DEV_ASSET_TYPES = ["urdf", "mjcf", "usd", "ros2", "sdk", "docs"]
REQUIRED_KEYS = {"type", "url", "source_url"}
NEW_I18N = ["da_title", "col_devassets", "da_filter", "da_all", "da_sim", "da_ros2",
            "da_type_urdf", "da_type_mjcf", "da_type_usd", "da_type_ros2", "da_type_sdk",
            "da_type_docs", "da_note", "da_src", "da_filter_see", "da_empty"]
NAMED_MAKERS = ["Unitree Robotics", "DEEP Robotics", "Boston Dynamics", "AgileX Robotics",
                "Clearpath Robotics (Rockwell Automation)", "Fourier", "UBTECH Robotics",
                "ANYbotics", "PAL Robotics", "Kinova", "Franka Robotics", "AgiBot"]
TWO_LEVEL = {"co.kr", "co.jp", "com.cn", "com.au", "co.uk", "com.br", "com.tw", "com.hk", "co.in"}

QUIET = False
fails = []


def js_eval(src):
    """Run a JavaScript expression and return its JSON value: quickjs when installed, else Node.js
    (present on GitHub Actions runners, the same fallback scripts/test_explore.py uses)."""
    try:
        import quickjs  # type: ignore
    except ImportError:
        quickjs = None
    if quickjs is not None:
        return json.loads(quickjs.Context().eval(src))
    node = shutil.which("node")
    if not node:
        raise RuntimeError("no JS engine (quickjs not installed, node not found)")
    with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as fh:
        fh.write("const __r = (0, eval)(%s); process.stdout.write(typeof __r === 'string' ? __r : JSON.stringify(__r));\n"
                 % json.dumps(src))
        path = fh.name
    try:
        p = subprocess.run([node, path], capture_output=True, text=True, timeout=120)
        if p.returncode != 0:
            raise RuntimeError("node failed: %s" % p.stderr.strip()[:300])
        return json.loads(p.stdout.strip().splitlines()[-1])
    finally:
        try:
            os.unlink(path)
        except OSError:
            pass


def ok(cond, label, detail=""):
    if not QUIET:
        print(("ok   " if cond else "FAIL ") + label + (("  — " + detail) if detail and not cond else ""))
    if not cond:
        fails.append(label + ((": " + detail) if detail else ""))
    return cond


def _domain(host):
    host = (host or "").lower().strip(".")
    parts = [p for p in host.split(".") if p]
    if len(parts) >= 3 and ".".join(parts[-2:]) in TWO_LEVEL:
        return ".".join(parts[-3:])
    return ".".join(parts[-2:]) if len(parts) >= 2 else host


def _github_owner(u):
    host = (urlsplit(u).hostname or "").lower()
    if host in ("github.com", "www.github.com"):
        segs = [x for x in urlsplit(u).path.split("/") if x]
        return segs[0].lower() if len(segs) >= 2 else None
    if host.endswith(".github.io"):
        return host.split(".")[0].lower() or None
    return None


def _maker_refs(r):
    """Domains and GitHub owners the record already cites as the maker's (official_url + the older
    developer fields), the same basis scripts/validate.py uses."""
    urls = []
    if r.get("official_url"):
        urls.append(r["official_url"])
    for k in ("ros2_url", "ros_source", "api_source"):
        if r.get(k):
            urls.append(r[k])
    sdk = r.get("sdk")
    if isinstance(sdk, dict) and sdk.get("url"):
        urls.append(sdk["url"])
    for v in (r.get("sim_models") or {}).values():
        if isinstance(v, dict) and v.get("url"):
            urls.append(v["url"])
    for o in r.get("open_source_repos") or []:
        if isinstance(o, dict) and o.get("url"):
            urls.append(o["url"])
    domains, owners, labels = set(), set(), set()
    for u in urls:
        owner = _github_owner(u)
        if owner:
            owners.add(owner)
            continue
        host = (urlsplit(u).hostname or "").lower()
        if not host:
            continue
        domains.add(_domain(host))
        parts = host.split(".")
        if len(parts) >= 3 and ".".join(parts[-2:]) in TWO_LEVEL:
            labels.add(parts[-3])
        elif len(parts) >= 2:
            labels.add(parts[-2])
    return domains, owners, labels


def _maker_owned(u, domains, owners, labels):
    owner = _github_owner(u)
    if owner is not None:
        return owner in owners
    host = (urlsplit(u).hostname or "").lower()
    if _domain(host) in domains:
        return True
    parts = host.split(".")
    lbl = parts[-3] if len(parts) >= 3 and ".".join(parts[-2:]) in TWO_LEVEL else (parts[-2] if len(parts) >= 2 else "")
    return lbl in labels


def check(root=ROOT):
    global fails
    fails = []
    errs = []
    robots = json.load(open(ROBOTS, encoding="utf-8"))["robots"]
    by_id = {r["id"]: r for r in robots}

    # 1. data invariants
    bad = []
    filled = 0
    total = 0
    by_type = {t: 0 for t in DEV_ASSET_TYPES}
    makers = set()
    for r in robots:
        rid = r["id"]
        da = r.get("dev_assets")
        if da is None:
            continue
        if not isinstance(da, list) or not da:
            bad.append("%s: dev_assets is not a non-empty list" % rid)
            continue
        filled += 1
        makers.add(r.get("manufacturer"))
        srcs = r.get("sources") or []
        domains, owners, labels = _maker_refs(r)
        seen, prev = set(), None
        for n, d in enumerate(da):
            at = "%s[%d]" % (rid, n)
            if not isinstance(d, dict):
                bad.append("%s: not an object" % at)
                continue
            if set(d) != REQUIRED_KEYS:
                bad.append("%s: keys %s != type,url,source_url" % (at, sorted(d)))
            ty = d.get("type")
            if ty not in DEV_ASSET_TYPES:
                bad.append("%s: bad type %r" % (at, ty))
            else:
                by_type[ty] += 1
            for key in ("url", "source_url"):
                u = d.get(key)
                if not (isinstance(u, str) and u.startswith("https://")):
                    bad.append("%s: %s is not https: %r" % (at, key, u))
                elif u not in srcs:
                    bad.append("%s: %s not in sources %s" % (at, key, u))
                elif not _maker_owned(u, domains, owners, labels):
                    bad.append("%s: %s is not maker-owned %s" % (at, key, u))
            u = d.get("url")
            if ty in DEV_ASSET_TYPES and isinstance(u, str):
                total += 1
                k = (DEV_ASSET_TYPES.index(ty), u)
                if (ty, u) in seen:
                    bad.append("%s: duplicate %s %s" % (at, ty, u))
                seen.add((ty, u))
                if prev is not None and k < prev:
                    bad.append("%s: entries not sorted by type order then url" % at)
                prev = k
    ok(not bad, "data: every dev_assets entry has type, https url and source_url in sources, maker-owned and sorted",
       "; ".join(bad[:6]))
    print("     filled: %d records, %d assets; " % (filled, total) + ", ".join("%s %d" % (k, v) for k, v in by_type.items()))
    ok(filled >= 40, "data: at least 40 records carry dev_assets (%d)" % filled)
    ok(total >= 100, "data: at least 100 maker-official assets are linked (%d)" % total)
    for maker in NAMED_MAKERS:
        ok(maker in makers, "data: %s has a record with dev_assets" % maker)
    ok(len(robots) == 1053, "data: robot count unchanged (1,053)", str(len(robots)))

    # 2. shipped helpers through quickjs
    app = open(APP_JS, encoding="utf-8").read()
    m = re.search(r"const DEV_ASSET_TYPES=\[[^\]]*\];\n(?:const daTypeKey=[^\n]*\nconst daTypeLabel=[^\n]*\n"
                  r"function devAssetList\(r\)\{[^\n]*\}\nfunction devAssetTypes\(r\)\{[^\n]*\}\n"
                  r"function hasDevAsset\(r,ty\)\{[^\n]*\}\nfunction hasOfficialSimModel\(r\)\{[^\n]*\}\n"
                  r"function hasRos2Package\(r\)\{[^\n]*\}\nfunction devAssetMatch\(r,v\)\{[^\n]*\})", app)
    ok(bool(m), "app.js: DEV_ASSET_TYPES, daTypeKey/daTypeLabel and the dev-asset helpers are there")
    if m:
        sample = [
            {"id": "a", "dev_assets": [
                {"type": "urdf", "url": "https://a/1.urdf", "source_url": "https://a/"},
                {"type": "ros2", "url": "https://a/ros2", "source_url": "https://a/"},
                {"type": "docs", "url": "https://a/docs", "source_url": "https://a/"}]},
            {"id": "b", "sim_models": {"urdf": {"url": "https://b/1.urdf"}}, "ros2_support": True},
            {"id": "c", "dev_assets": []},
            {"id": "d"},
        ]
        pre = ("const SIMK=['urdf','mjcf','usd','isaac','mujoco','gazebo'];\n"
               "const I18N={en:{da_type_urdf:'URDF',da_type_mjcf:'MJCF',da_type_usd:'USD',da_type_ros2:'ROS 2',"
               "da_type_sdk:'SDK',da_type_docs:'Docs'}};let LANG='en';const t=k=>I18N.en[k]||k;\n")
        src = (pre + m.group(0) + "const S=%s;JSON.stringify(S.map(r=>({ty:devAssetTypes(r),"
               "l:devAssetTypes(r).map(daTypeLabel),sim:hasOfficialSimModel(r),ros:hasRos2Package(r),"
               "m:['sim','urdf','ros2','docs','sdk'].map(v=>devAssetMatch(r,v))})))" % json.dumps(sample))
        out = js_eval(src)
        ok(out[0]["ty"] == ["urdf", "ros2", "docs"] and out[0]["l"] == ["URDF", "ROS 2", "Docs"]
           and out[0]["sim"] is True and out[0]["ros"] is True,
           "helpers: devAssetTypes/list keep schema order and labels", str(out[0]))
        ok(out[0]["m"] == [True, True, True, True, False], "helpers: devAssetMatch filters sim/urdf/ros2/docs", str(out[0]["m"]))
        ok(out[1]["sim"] is True and out[1]["ros"] is True and out[1]["m"][0] is True and out[1]["ty"] == [],
           "helpers: sim/ros2 filters also count older sim_models and ros2_support", str(out[1]))
        ok(out[2]["ty"] == [] and out[2]["sim"] is False and out[2]["ros"] is False and not any(out[2]["m"]),
           "helpers: an empty record matches nothing", str(out[2]))
        ok(out[3]["ty"] == [] and not any(out[3]["m"]), "helpers: a record without dev_assets matches nothing", str(out[3]))
        # sweep the whole catalog: Python's independent view of the same filters
        src2 = (pre + m.group(0) + "const S=%s;JSON.stringify(S.map(r=>({ty:devAssetTypes(r),"
                "a:hasOfficialSimModel(r),b:hasRos2Package(r)})))" % json.dumps(robots))
        sweep = js_eval(src2)
        mismatch = []
        for r, got in zip(robots, sweep):
            da = [d for d in (r.get("dev_assets") or []) if isinstance(d, dict) and d.get("url")]
            types = [t for t in DEV_ASSET_TYPES if any(d.get("type") == t for d in da)]
            sim = any(d.get("type") in ("urdf", "mjcf", "usd") for d in da) or any(
                k in ("urdf", "mjcf", "usd", "isaac", "mujoco", "gazebo") for k in (r.get("sim_models") or {}))
            ros = any(d.get("type") == "ros2" for d in da) or r.get("ros2_support") is True
            if got != {"ty": types, "a": sim, "b": ros}:
                mismatch.append(r["id"])
        ok(not mismatch, "helpers: the catalog sweep agrees on every one of %d records" % len(robots), ",".join(mismatch[:5]))

    # 3. i18n parity and page wiring
    i18n = open(I18N_JS, encoding="utf-8").read()
    ko_at = i18n.find("\nko:{")
    en_text, ko_text = (i18n[:ko_at], i18n[ko_at:]) if ko_at > 0 else (i18n, "")
    missing = [k for k in NEW_I18N
               if not re.search(r"[{,]\s*%s:\"" % re.escape(k), en_text)
               or not re.search(r"[{,]\s*%s:\"" % re.escape(k), ko_text)]
    ok(not missing, "i18n: every dev_assets string exists in EN and KO", ", ".join(missing))
    used = set()
    for path in (ROBOT_HTML, TABLE_HTML):
        used |= set(re.findall(r't\("(da_[a-z0-9_]+|col_devassets)"', open(path, encoding="utf-8").read()))
    used |= {"da_type_" + t for t in DEV_ASSET_TYPES if t != "ros2"}
    for k in sorted(used):
        for label, part in (("EN", en_text), ("KO", ko_text)):
            if not re.search(r"[{,]\s*%s:\"" % re.escape(k), part):
                ok(False, "i18n: %s string for %r used by the pages" % (label, k))
    ok(True, "i18n: every dev_assets key the pages use is present in both languages")
    rb = open(ROBOT_HTML, encoding="utf-8").read()
    for needle, why in (("devAssetList(r)", "the record's dev_assets list"), ('id="dev-assets"', "the Developer assets panel"),
                        ('t("da_title")', "the Developer assets heading"), ('t("da_note")', "the maker-only note"),
                        ("daTypeLabel(d.type)", "the asset-type label"), ("table.html?da=", "the link to the table filter"),
                        ("${daPanel()}", "the panel rendered on the page"), ("assets/app.js", "the shared helpers")):
        if needle not in rb:
            ok(False, "robot.html: %s (issue #277)" % why)
    ok(True, "robot.html: Developer assets panel wired")
    tb = open(TABLE_HTML, encoding="utf-8").read()
    for needle, why in (('id="da"', "the developer-assets filter select"), ('data-i18n-aria="da_filter"', "its accessible name"),
                        ('["_da","col_devassets"]', "the Developer assets column"), ("devAssetMatch(r,ds)", "the filter predicate"),
                        ("devAssetTypes(r)", "the row's asset kinds"), ("?da=", "the per-type filter link"),
                        ('set("da"', "the shareable ?da= URL parameter")):
        if needle not in tb:
            ok(False, "table.html: %s (issue #277)" % why)
    ok(True, "table.html: Developer assets column and ?da= filter wired")

    # 4. export layers
    schema = json.load(open(SCHEMA, encoding="utf-8"))
    prop = (schema.get("properties") or {}).get("dev_assets")
    sch_ok = (isinstance(prop, dict) and prop.get("type") == ["array", "null"]
              and prop.get("items", {}).get("required") == ["type", "url", "source_url"]
              and prop.get("items", {}).get("additionalProperties") is False
              and prop.get("items", {}).get("properties", {}).get("type", {}).get("enum") == DEV_ASSET_TYPES
              and prop.get("items", {}).get("properties", {}).get("url", {}).get("pattern") == "^https?://"
              and prop.get("items", {}).get("properties", {}).get("source_url", {}).get("pattern") == "^https?://"
              and prop.get("label_en") and prop.get("label_ko"))
    ok(bool(sch_ok), "schema: robot.schema.json declares dev_assets with the type enum and both URL patterns")
    with open(os.path.join(ROOT, "data", "robots.csv"), encoding="utf-8", newline="") as fh:
        rows = list(csv.reader(fh))
    head = rows[0]
    ok(all(c in head for c in ("has_dev_assets", "dev_asset_types", "dev_assets")),
       "csv: robots.csv carries has_dev_assets, dev_asset_types and dev_assets")
    ci = {c: head.index(c) for c in ("id", "has_dev_assets", "dev_asset_types", "dev_assets")}
    csv_bad = []
    filled_rows = 0
    for row in rows[1:]:
        r = by_id.get(row[ci["id"]])
        if r is None:
            continue
        da = r.get("dev_assets") or []
        want_types = "; ".join(t for t in DEV_ASSET_TYPES if any(d["type"] == t for d in da))
        want_entries = "; ".join("%s|%s|%s" % (d["type"], d["url"], d["source_url"]) for d in da)
        got = (row[ci["has_dev_assets"]], row[ci["dev_asset_types"]], row[ci["dev_assets"]])
        want = ("true" if da else "false", want_types, want_entries)
        if got != want:
            csv_bad.append(r["id"])
        if da:
            filled_rows += 1
    ok(not csv_bad, "csv: every row's dev_assets cells match the record", ",".join(csv_bad[:5]))
    ok(filled_rows == filled, "csv: %d filled records carry the list" % filled, str(filled_rows))
    sys.path.insert(0, os.path.join(ROOT, "scripts"))
    import build_parquet
    cols = [c for c, _ in build_parquet.CORE_COLUMNS]
    ok(all(c in cols for c in ("has_dev_assets", "dev_asset_types", "dev_assets")),
       "parquet: CORE_COLUMNS includes the three dev_assets columns")
    pq_path = os.path.join(ROOT, "data", "export", "robots.parquet")
    if os.path.exists(pq_path):
        try:
            foot = build_parquet.parquet_footer(pq_path)
            ok(all(c in foot["columns"] for c in ("has_dev_assets", "dev_asset_types", "dev_assets")),
               "parquet: data/export/robots.parquet has the three dev_assets columns")
        except Exception as e:  # noqa: BLE001
            ok(False, "parquet: footer readable", str(e))
    # stdlib client: dev_assets passes through as stored
    try:
        import importlib.util
        spec = importlib.util.spec_from_file_location("robotcatalog", os.path.join(ROOT, "clients", "python", "robotcatalog.py"))
        rc = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(rc)
        api_dir = os.path.join(ROOT, "data", "api") + "/"
        loaded = rc.load(api_dir)
        sample_ids = [r["id"] for r in robots if r.get("dev_assets")][:5]
        same = all(rc.get(i, loaded) == by_id[i] for i in sample_ids)
        ok(len(loaded) == len(robots) and same,
           "client: robotcatalog.py load() returns records with dev_assets as stored")
    except Exception as e:  # noqa: BLE001
        ok(False, "client: robotcatalog.py compatibility", str(e))

    info = {"filled": filled, "assets": total, "by_type": by_type}
    errs = list(fails)
    return errs, info


def main():
    errs, info = check(ROOT)
    print("")
    print("dev_assets: %(filled)d records, %(assets)d assets, %(by_type)s" % info)
    if errs:
        print("dev_assets: %d check(s) failed" % len(errs))
        return 1
    print("dev_assets: all checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
