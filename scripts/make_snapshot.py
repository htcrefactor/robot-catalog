"""Build a citable, dated snapshot of the catalogue as a zip (issue #163).

The catalogue in data/ changes every day, so a paper cannot say which build it read. This
script writes one zip per month, named `snapshots/robot-catalog-YYYY-MM.zip`, holding:

  robots.json      data/robots.json as built (meta + every record)
  robots.csv       data/robots.csv as built (one row per robot)
  SCHEMA.md        data/SCHEMA.md (what each field means and its unit)
  DATA-LICENSE.md  the licence that covers the data (CC BY 4.0)
  CITATION.cff     the repository's citation metadata
  MANIFEST.json    record count, catalogue version, licence and a SHA-256 per file

Only catalogue data goes in: no photos, no scores, no rankings (AGENTS.md section 3). The zip
is reproducible — entries in a fixed order with a fixed timestamp — so running the script
twice on the same data writes the same bytes and the same SHA-256.

Usage:
  python3 scripts/make_snapshot.py                      # snapshots/robot-catalog-<month of its build>.zip
  python3 scripts/make_snapshot.py --month 2026-12 --out dist --json
  python3 scripts/make_snapshot.py --verify dist/robot-catalog-2026-12.zip

--month defaults to the month of the catalogue's own build date (`meta.version`), so a run on
the 1st of the next month still names the release for the month whose data it holds.

--verify reads the zip's manifest and checks every file against its SHA-256, and the record
count against the robots.json inside; when the zip holds this checkout's catalogue version it
also checks that data/robots.json still matches. An older snapshot is not compared with today's
data, which would only report a difference that is expected.
"""
import argparse
import hashlib
import io
import json
import os
import sys
import zipfile
from datetime import date, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# name inside the zip -> path in the repository
FILES = [
    ("robots.json", "data/robots.json"),
    ("robots.csv", "data/robots.csv"),
    ("SCHEMA.md", "data/SCHEMA.md"),
    ("DATA-LICENSE.md", "DATA-LICENSE.md"),
    ("CITATION.cff", "CITATION.cff"),
]
REPOSITORY = "https://github.com/htcrefactor/robot-catalog"


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def read(rel):
    with open(os.path.join(ROOT, rel), "rb") as f:
        return f.read()


def catalog():
    """data/robots.json, checked against its own meta.count."""
    doc = json.loads(read("data/robots.json").decode("utf-8"))
    meta = doc.get("meta") or {}
    robots = doc.get("robots") or []
    if not robots:
        raise SystemExit("data/robots.json holds no records — run scripts/merge.py first")
    if meta.get("count") != len(robots):
        raise SystemExit(
            f"data/robots.json: meta.count is {meta.get('count')} but the file holds "
            f"{len(robots)} records — run scripts/merge.py"
        )
    return meta, robots


def month_of(value):
    """'2026.12.10' -> '2026-12'."""
    parts = str(value or "").split(".")
    if len(parts) >= 2 and parts[0].isdigit() and parts[1].isdigit():
        return f"{parts[0]}-{parts[1].zfill(2)}"
    return None


def release_tag(month):
    return "v" + month.replace("-", ".")


def manifest_for(month, meta, robots, payload_files):
    found = [r.get("manufacturer") for r in robots if r.get("manufacturer")]
    cats = sorted({r.get("category") for r in robots if r.get("category")})
    version = meta.get("version") or meta.get("updated")
    homepage = meta.get("homepage") or "https://htcrefactor.github.io/robot-catalog/data.html"
    return {
        "dataset": "Robot Catalog",
        "title": "Robot Catalog: mobile robot specifications",
        "snapshot": month,
        "release_tag": release_tag(month),
        "catalog_version": meta.get("version"),
        "catalog_built": meta.get("updated"),
        "record_count": len(robots),
        "manufacturers": len(set(found)),
        "categories": cats,
        "license": meta.get("license") or "CC BY 4.0",
        "license_url": meta.get("license_url") or "https://creativecommons.org/licenses/by/4.0/",
        "homepage": homepage,
        "repository": REPOSITORY,
        "citation": f"Robot Catalog ({homepage}), snapshot {version}, CC BY 4.0",
        "scope": "Catalogue data only: no photos, no scores, no rankings.",
        "files": payload_files,
    }


def write_zip(path, month, payload):
    top = f"robot-catalog-{month}"
    year, mon = int(month[:4]), int(month[5:7])
    stamp = (year, mon, 1, 0, 0, 0)  # fixed: the same data gives the same zip
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for name in sorted(payload):
            info = zipfile.ZipInfo(f"{top}/{name}", date_time=stamp)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            z.writestr(info, payload[name], compresslevel=9)
    data = buf.getvalue()
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "wb") as f:
        f.write(data)
    return data


def build(month, out_dir):
    meta, robots = catalog()
    payload, listed = {}, []
    for name, rel in FILES:
        data = read(rel)
        payload[name] = data
        listed.append({"name": name, "source": rel, "bytes": len(data), "sha256": sha256(data)})
    manifest = manifest_for(month, meta, robots, listed)
    payload["MANIFEST.json"] = (
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n"
    ).encode("utf-8")
    path = os.path.join(out_dir, f"robot-catalog-{month}.zip")
    data = write_zip(path, month, payload)
    return {
        "file": path,
        "snapshot": month,
        "release_tag": release_tag(month),
        "catalog_version": manifest["catalog_version"],
        "record_count": manifest["record_count"],
        "bytes": len(data),
        "sha256": sha256(data),
    }


def verify(path):
    """Check a zip's own manifest and, when it was built from this checkout, the data in it.

    Returns (problems, notes). An older snapshot is checked for internal consistency only: its
    version is no longer the current data/robots.json version, so comparing it with today's data
    would report a problem that is not one.
    """
    problems, notes = [], []
    with zipfile.ZipFile(path) as z:
        names = z.namelist()
        man_name = next((n for n in names if n.endswith("MANIFEST.json")), None)
        if man_name is None:
            return [f"{path}: no MANIFEST.json inside"], notes
        prefix = man_name[: -len("MANIFEST.json")]
        try:
            man = json.loads(z.read(man_name).decode("utf-8"))
        except Exception as e:  # noqa: BLE001
            return [f"{path}: MANIFEST.json is not valid JSON ({e})"], notes

        meta, _ = catalog()
        inner = json.loads(z.read(prefix + "robots.json").decode("utf-8"))
        if len(inner.get("robots") or []) != man.get("record_count"):
            problems.append(
                f"robots.json inside holds {len(inner.get('robots') or [])} records, "
                f"manifest says {man.get('record_count')}"
            )
        if man.get("catalog_version") == meta.get("version"):
            if man.get("record_count") != meta.get("count"):
                problems.append(
                    f"manifest record_count {man.get('record_count')} != data/robots.json "
                    f"meta.count {meta.get('count')}"
                )
            data = z.read(prefix + "robots.json")
            if sha256(data) != sha256(read("data/robots.json")):
                problems.append("robots.json inside differs from data/robots.json in this checkout")
        else:
            notes.append(
                f"built from catalogue {man.get('catalog_version')}; this checkout holds "
                f"{meta.get('version')}, so only the zip's own manifest was checked"
            )
        listed = man.get("files") or []
        for f in listed:
            name = f.get("name")
            if prefix + name not in names:
                problems.append(f"{name}: listed in the manifest but missing from the zip")
                continue
            data = z.read(prefix + name)
            if sha256(data) != f.get("sha256"):
                problems.append(f"{name}: sha256 does not match the manifest")
            if len(data) != f.get("bytes"):
                problems.append(f"{name}: size does not match the manifest")
        extra = [n for n in names if n.startswith(prefix) and n[len(prefix):] != "MANIFEST.json"
                 and n[len(prefix):] not in {f.get("name") for f in listed}]
        if extra:
            problems.append(f"unlisted files in the zip: {', '.join(extra)}")
    return problems, notes


def main(argv=None):
    ap = argparse.ArgumentParser(description="Build or verify a monthly Robot Catalog snapshot zip.")
    ap.add_argument("--month", help="snapshot month, YYYY-MM (default: month of data/robots.json meta.version)")
    ap.add_argument("--out", default=os.path.join(ROOT, "snapshots"), help="output directory")
    ap.add_argument("--json", action="store_true", help="print one JSON object, for a workflow")
    ap.add_argument("--verify", metavar="ZIP", help="check an existing zip and exit 1 on a problem")
    args = ap.parse_args(argv)

    if args.verify:
        problems, notes = verify(args.verify)
        for n in notes:
            print(f"NOTE {n}")
        if problems:
            for p in problems:
                print(f"FAIL {p}")
            return 1
        with zipfile.ZipFile(args.verify) as z:
            man = json.loads(z.read(next(n for n in z.namelist() if n.endswith("MANIFEST.json"))))
        print(f"OK {args.verify}: {man.get('record_count')} records, catalogue "
              f"{man.get('catalog_version')}, every file matches its SHA-256")
        return 0

    if not args.month:
        meta, _ = catalog()
        month = month_of(meta.get("version")) or month_of(meta.get("updated")) or date.today().strftime("%Y-%m")
    else:
        month = args.month
    try:
        datetime.strptime(month + "-01", "%Y-%m-%d")
    except ValueError:
        raise SystemExit(f"--month must be YYYY-MM, got {month!r}")

    result = build(month, args.out)
    if args.json:
        print(json.dumps(result, ensure_ascii=False))
    else:
        print(f"Snapshot {result['file']}")
        print(f"  release   {result['release_tag']}")
        print(f"  records   {result['record_count']}")
        print(f"  version   {result['catalog_version']}")
        print(f"  size      {result['bytes']:,} bytes")
        print(f"  sha256    {result['sha256']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
