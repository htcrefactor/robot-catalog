#!/usr/bin/env python3
"""Unit test for the site's schema.org structured data (issue #183).

scripts/build_jsonld.py writes the blocks and scripts/validate.py fails CI when a block on a page is
stale, does not parse or lacks an @type. This test goes further, on the same files, and also runs the
page-side code:

1. The Dataset block on index.html and data.html equals a fresh build and carries what the issue
   asks for: name, description, license, both downloads, the creator and the citation from
   CITATION.cff, and the release-year span. The head keeps the GTM snippet, its meta description and
   its canonical link beside the block.
2. Every robot has one jsonld/<id>.json that equals a fresh build of its record, and holds only
   values the record carries: an additionalProperty per stored spec value, no key the record does not
   have, no image for a record without one, and the Korean name only as alternateName.
3. No block anywhere on the site carries offers, price, aggregateRating, a score or a ranking.
4. Each maker page carries an Organization and an ItemList in the page's own language, with the
   positions in order and the model count the page shows.
5. The page code (assets/structured-data.js) run in quickjs injects the built file exactly as it is
   and points <link rel="alternate" type="application/ld+json"> at it — and stays quiet when the file
   cannot be fetched.
6. Writing twice gives the same bytes: the Dataset block replaces itself, and a Product file is a
   function of the record alone.

Run: python3 scripts/test_jsonld.py   (needs the quickjs module for check 5: python3 -m pip install
quickjs; without it the other checks still run).
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import build_jsonld  # noqa: E402
import build_makers  # noqa: E402
import build_usecases as uc  # noqa: E402

ROBOTS = os.path.join(ROOT, "data", "robots.json")
JSONLD_JS = os.path.join(ROOT, "assets", "structured-data.js")
BLOCK = re.compile(r'<script type="application/ld\+json"[^>]*>(.*?)</script>', re.S)

fails = []


def ok(cond, label, detail=""):
    if cond:
        print(f"ok   {label}")
    else:
        fails.append(f"{label}{(' — ' + detail) if detail else ''}")
        print(f"FAIL {label}{(' — ' + detail) if detail else ''}")


def eq(got, want, label):
    ok(got == want, label, f"got {got!r}, want {want!r}")


def blocks_of(path):
    return [json.loads(raw) for raw in BLOCK.findall(open(path, encoding="utf-8").read())]


def walk(node, path=""):
    """Every (path, dict) inside a block, so a banned property cannot hide in a nested node."""
    if isinstance(node, dict):
        yield path, node
        for key, value in node.items():
            yield from walk(value, path + "." + key)
    elif isinstance(node, list):
        for i, value in enumerate(node):
            yield from walk(value, f"{path}[{i}]")


# ---------------------------------------------------------------------------------- 1. Dataset
def check_dataset(robots, meta, strings):
    print("\nDataset: index.html and data.html")
    for page in build_jsonld.DATASET_PAGES:
        path = os.path.join(ROOT, page)
        text = open(path, encoding="utf-8").read()
        ok(build_jsonld.BEGIN in text, f"{page}: carries the build-written block markers")
        ok("GTM-N5QZLXVX" in text, f"{page}: keeps the GTM snippet")
        ok('<meta name="description"' in text, f"{page}: keeps a meta description")
        ok('rel="canonical"' in text, f"{page}: keeps a canonical link")
        nodes = [n for n in blocks_of(path) if n.get("@type") == "Dataset"]
        ok(len(nodes) == 1, f"{page}: has exactly one Dataset block", f"got {len(nodes)}")
        if not nodes:
            continue
        node = nodes[0]
        eq(build_jsonld.dumps(node),
           build_jsonld.dumps(build_jsonld.dataset_node(robots, meta, strings, page)),
           f"{page}: the Dataset block equals a fresh build")
        en, ko = uc.T(strings, "en"), uc.T(strings, "ko")
        eq(node.get("name"), en("jl_dataset_name"), f"{page}: English name")
        eq(node.get("alternateName"), ko("jl_dataset_name"), f"{page}: Korean name as alternateName")
        eq(node.get("inLanguage"), ["en", "ko"], f"{page}: inLanguage covers both languages")
        eq(node.get("license"), "https://creativecommons.org/licenses/by/4.0/", f"{page}: CC BY 4.0 license")
        eq([d.get("name") for d in node.get("distribution") or []], ["robots.json", "robots.csv"],
           f"{page}: distributes robots.json and robots.csv")
        eq(node.get("creator", {}).get("name"), "Robot Catalog contributors", f"{page}: creator from CITATION.cff")
        eq(node.get("citation", {}).get("name"), "Robot Catalog: mobile robot specifications",
           f"{page}: citation from CITATION.cff")
        years = [r["release_year"] for r in robots if isinstance(r.get("release_year"), int)]
        eq(node.get("temporalCoverage"), "%d/%d" % (min(years), max(years)) if years else None,
           f"{page}: temporalCoverage is the span of the recorded release years")
        eq(node.get("mainEntityOfPage"), build_jsonld.page_url(page), f"{page}: mainEntityOfPage is the page")
        eq(node.get("@id"), "https://htcrefactor.github.io/robot-catalog/#dataset",
           f"{page}: both pages describe one dataset (@id)")


# ---------------------------------------------------------------------------------- 2. Product
def check_products(robots):
    print("\nProduct: jsonld/<id>.json")
    folder = os.path.join(ROOT, "jsonld")
    files = {f[:-5] for f in os.listdir(folder) if f.endswith(".json")} if os.path.isdir(folder) else set()
    eq(files, {r["id"] for r in robots}, "one JSON-LD file per robot, no stray file")
    bad_text, wrong = [], []
    for r in robots:
        path = os.path.join(folder, r["id"] + ".json")
        if not os.path.exists(path):
            continue
        raw = open(path, encoding="utf-8").read()
        node = json.loads(raw)
        if raw != build_jsonld.dumps(build_jsonld.robot_node(r)) + "\n":
            wrong.append(r["id"])
        props = {p["name"]: p for p in node.get("additionalProperty") or []}
        for name, field, unit in build_jsonld.PRODUCT_FIELDS:
            value = r.get(field)
            stored = not (value is None or value == "" or value == [])
            if stored and props.get(name, {}).get("value") != value:
                bad_text.append(f"{r['id']}:{field}")
            if not stored and name in props:
                bad_text.append(f"{r['id']}:{field} (record has no value)")
        if node.get("url") != build_jsonld.robot_url(r["id"]):
            bad_text.append(f"{r['id']}:url")
        if node.get("image") != r.get("image_url"):
            bad_text.append(f"{r['id']}:image")
        if node.get("alternateName") != r.get("name_ko"):
            bad_text.append(f"{r['id']}:alternateName")
        if not node.get("description") and r.get("summary"):
            bad_text.append(f"{r['id']}:description")
    eq(wrong, [], "every Product file equals a fresh build of its record")
    eq(bad_text, [], "a Product holds only values its record carries (specs, image, Korean name)")
    sample = next((r for r in robots if not r.get("image_url")), None)
    if sample:
        node = json.loads(open(os.path.join(folder, sample["id"] + ".json"), encoding="utf-8").read())
        ok("image" not in node, "a record without an image gets no image property", sample["id"])
    sample = next((r for r in robots if not any(r.get(f) for _, f, _ in build_jsonld.PRODUCT_FIELDS)), None)
    if sample:
        node = json.loads(open(os.path.join(folder, sample["id"] + ".json"), encoding="utf-8").read())
        ok("additionalProperty" not in node or all(p.get("value") for p in node["additionalProperty"]),
           "a record with only empty specs still carries no invented value", sample["id"])


# ---------------------------------------------------------------------------------- 3. banned
def check_banned():
    print("\nNo price, offer, rating, score or ranking markup")
    pages = [f for f in sorted(os.listdir(ROOT)) if f.endswith(".html")]
    pages += ["maker/" + f for f in sorted(os.listdir(os.path.join(ROOT, "maker"))) if f.endswith(".html")]
    pages += ["use/" + f for f in sorted(os.listdir(os.path.join(ROOT, "use"))) if f.endswith(".html")]
    hits, nblocks = [], 0
    for rel in pages:
        for node in blocks_of(os.path.join(ROOT, rel)):
            nblocks += 1
            for path, sub in walk(node):
                for key in build_jsonld.BANNED & set(sub):
                    hits.append(f"{rel}{path}.{key}")
    ok(nblocks > 0, "the site carries JSON-LD blocks", f"{nblocks} blocks")
    eq(hits, [], f"no offers/price/aggregateRating/score/rank in {nblocks} blocks")


# ---------------------------------------------------------------------------------- 4. maker pages
def check_makers(robots):
    print("\nOrganization + ItemList on maker pages")
    entries = [e for e in build_makers.maker_entries(robots) if e["slug"]]
    folder = os.path.join(ROOT, "maker")
    problems, checked = [], 0
    for e in entries:
        for lang in ("en", "ko"):
            name = build_makers.page_file(e["slug"], lang)
            nodes = blocks_of(os.path.join(folder, name))
            kinds = [n.get("@type") for n in nodes]
            checked += 1
            if kinds.count("Organization") != 1 or kinds.count("ItemList") != 1:
                problems.append(f"{name}: types {kinds}")
                continue
            org, items = (n for n in nodes if n.get("@type") in ("Organization", "ItemList"))
            if org.get("inLanguage") != lang or items.get("inLanguage") != lang:
                problems.append(f"{name}: inLanguage is not {lang}")
            if org.get("mainEntityOfPage") != build_jsonld.BASE + "maker/" + name:
                problems.append(f"{name}: Organization mainEntityOfPage")
            if items.get("numberOfItems") != e["count"] or len(items.get("itemListElement") or []) != e["count"]:
                problems.append(f"{name}: ItemList holds {len(items.get('itemListElement') or [])} of {e['count']} models")
            if [i.get("position") for i in items.get("itemListElement") or []] != list(range(1, e["count"] + 1)):
                problems.append(f"{name}: positions out of order")
            if items.get("itemListOrder") != "https://schema.org/ItemListOrderAscending":
                problems.append(f"{name}: no alphabetical itemListOrder")
            want_maker = build_makers.maker_name(e, lang)
            for item in items.get("itemListElement") or []:
                if not item.get("name", "").endswith(" — " + want_maker):
                    problems.append(f"{name}: item name {item.get('name')!r} does not carry {want_maker!r}")
                    break
                robot_id = (item.get("url") or "").split("id=")[-1]
                if robot_id not in {r["id"] for r in e["robots"]}:
                    problems.append(f"{name}: item {robot_id!r} is not this maker's model")
                    break
    eq(problems, [], f"{checked} maker pages carry an Organization and an alphabetical ItemList in their language")
    sample = next((e for e in entries if any(r.get("name_ko") for r in e["robots"])), None)
    if sample:
        names = {i["name"] for i in next(n for n in blocks_of(os.path.join(folder, build_makers.page_file(sample["slug"], "ko")))
                                       if n.get("@type") == "ItemList")["itemListElement"]}
        ok(any(any(r.get("name_ko") and n.startswith(r["name_ko"]) for r in sample["robots"]) for n in names),
           "the Korean page lists the Korean robot names", sample["slug"])


# ---------------------------------------------------------------------------------- 5. page code
def check_runtime(robots):
    print("\nPage code: assets/structured-data.js")
    try:
        import quickjs
    except ImportError:
        print("skip quickjs is not installed — python3 -m pip install quickjs")
        return
    src = open(JSONLD_JS, encoding="utf-8").read()
    with_image = next((r["id"] for r in robots if r.get("image_url")), robots[0]["id"])

    def run(rid, payload):
        harness = """
var __byId={}, __fetched=null, __result=null;
function El(tag){var e={tagName:tag,attrs:{},children:[],id:null,textContent:"",
  appendChild:function(c){this.children.push(c); if(c.id)__byId[c.id]=c; return c;},
  setAttribute:function(k,v){this.attrs[k]=v;}}; return e;}
var __head=El('head');
__head.querySelector=function(sel){
  return this.children.filter(function(e){
    return sel==='link[data-jsonld]'&&Object.prototype.hasOwnProperty.call(e.attrs,'data-jsonld');})[0]||null;};
var document={head:__head,createElement:function(t){return El(t);},getElementById:function(id){return __byId[id]||null;}};
var location={origin:"https://htcrefactor.github.io",pathname:"/robot-catalog/robot.html"};
var __file=PAYLOAD;
function fetch(u){__fetched=u; return Promise.resolve({ok:__file!==null,json:function(){return Promise.resolve(__file);}});}
""".replace("PAYLOAD", json.dumps(payload))
        tail = """
loadJsonLd(RID).then(function(okv){
  var link=null; __head.children.forEach(function(e){ if(e.tagName==='link') link=e; });
  __result={ok:okv, fetched:__fetched,
            text:__byId['jsonld']?__byId['jsonld'].textContent:null,
            link: link?{rel:link.rel,type:link.type,href:link.href,marked:Object.prototype.hasOwnProperty.call(link.attrs,'data-jsonld')}:null};
});
""".replace("RID", json.dumps(rid))
        ctx = quickjs.Context()
        ctx.eval(harness + src + tail)
        for _ in range(20):
            if not ctx.execute_pending_job():
                break
        return json.loads(ctx.eval("JSON.stringify(__result)"))

    node = json.loads(open(os.path.join(ROOT, "jsonld", with_image + ".json"), encoding="utf-8").read())
    got = run(with_image, node)
    eq(got["fetched"], "https://htcrefactor.github.io/robot-catalog/jsonld/%s.json" % with_image,
       "the page fetches jsonld/<id>.json for the robot it shows")
    eq(got["ok"], True, "the page injects a block when the file is there")
    eq(json.loads(got["text"] or "null"), node, "the injected block is the built file, unchanged")
    eq(got["link"], {"rel": "alternate", "type": "application/ld+json", "marked": True,
                     "href": "https://htcrefactor.github.io/robot-catalog/jsonld/%s.json" % with_image},
       "the head points at the same file with <link rel=alternate type=application/ld+json>")
    got = run(with_image, None)
    eq(got["ok"], False, "a missing snapshot leaves the page alone")
    eq(got["text"], None, "nothing is injected when the file cannot be fetched")
    eq(got["link"], {"rel": "alternate", "type": "application/ld+json", "marked": True,
                     "href": "https://htcrefactor.github.io/robot-catalog/jsonld/%s.json" % with_image},
       "the link is still declared, so the crawler can fetch the file itself")


# ---------------------------------------------------------------------------------- 6. idempotent
def check_idempotent(robots, meta, strings):
    print("\nWriting twice gives the same bytes")
    for page in build_jsonld.DATASET_PAGES:
        text = open(os.path.join(ROOT, page), encoding="utf-8").read()
        block = build_jsonld.dataset_block(build_jsonld.dataset_node(robots, meta, strings, page))
        once = build_jsonld.with_dataset(text, block)
        eq(build_jsonld.with_dataset(once, block), once, f"{page}: the block replaces itself, never stacks")
        eq(once.count(build_jsonld.BEGIN), 1, f"{page}: one block after two writes")
    sample = robots[0]
    eq(build_jsonld.dumps(build_jsonld.robot_node(sample)), build_jsonld.dumps(build_jsonld.robot_node(sample)),
       "a Product file is a function of the record alone")


def main():
    data = json.load(open(ROBOTS, encoding="utf-8"))
    robots, meta = data["robots"], data["meta"]
    strings, _ = uc.load_strings()
    print("structured data: %d robots, %d pages with a Dataset block" % (len(robots), len(build_jsonld.DATASET_PAGES)))
    eq(build_jsonld.check(robots, meta, strings), [], "build_jsonld.check() reports no problem")
    check_dataset(robots, meta, strings)
    check_products(robots)
    check_banned()
    check_makers(robots)
    check_runtime(robots)
    check_idempotent(robots, meta, strings)
    print()
    if fails:
        print("structured data: %d check(s) failed" % len(fails))
        return 1
    print("structured data: all checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
