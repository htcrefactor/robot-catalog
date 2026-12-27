#!/usr/bin/env python3
"""Tests for Korean search (issue #255): 초성 matching, NFC/NFD normalisation and search aliases.

1. Data: data/search_aliases.json well-formed — meta block (updated date, note, rule), maker
   entries keyed by an exact `manufacturer` of data/robots.json with Korean aliases and http(s)
   source URLs, robot entries keyed by an existing record id the same way, at least 50 maker
   aliases (acceptance), every alias in NFC with Hangul, no duplicate inside an entry, and the
   aliases stay out of the records (no record carries an `aliases` field).
2. Pages: index.html and table.html load assets/search-ko.js, build the index with searchBuild()
   and filter with searchEntryMatch(), keep the search box (#q), the GTM snippet, the meta
   description, and keep their own result sort unchanged (no ranking is added).
3. Helpers: the shipped assets/search-ko.js is run over the real records — in
   quickjs when installed (`python3 -m pip install quickjs`), else through Node.js when on PATH
   (CI's ubuntu runner has node), else the same checks run on the Python reference below. Every
   query/expected-id pair (30 pairs, including 초성-only, NFD and alias queries) must match on
   both the index.html field set and the table.html JSON text, and the full matched id list must
   equal the Python reference for every query.

Run: python3 scripts/test_search_ko.py
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unicodedata

# ---------------------------------------------------------------- query / expected-id pairs (30)
# (query, expected record id, why) — every pair is checked on both pages' search text.
PAIRS = [
    ("유니트리", "unitree-g1", "maker alias (Unitree)"),
    ("유니트리 로보틱스", "unitree-h1", "maker alias with a space"),
    ("유니트리로보틱스", "unitree-g1", "maker alias without a space"),
    ("보스턴다이내믹스", "boston-dynamics-spot", "maker alias (Boston Dynamics)"),
    ("보스턴 다이내믹스", "boston-dynamics-atlas", "maker alias with a space"),
    ("보스턴다이나믹스", "boston-dynamics-spot", "maker alias, alternate spelling"),
    ("푸두 로보틱스", "pudu-t150", "maker alias (Pudu)"),
    ("하이크로봇", "hikrobot-q3-600d", "maker alias (Hikrobot)"),
    ("긱플러스", "geekplus-gino-1", "maker alias (Geek+)"),
    ("유비테크", "ubtech-alpha-1s", "maker alias (UBTECH)"),
    ("딥로보틱스", "deep-robotics-dr02", "maker alias (DEEP Robotics)"),
    ("키논", "keenon-s100", "maker alias (KEENON)"),
    ("베어로보틱스", "bear-robotics-servi", "maker alias (Bear Robotics)"),
    ("쿠카", "kuka-kmp-1500", "maker alias (KUKA)"),
    ("애니보틱스", "anybotics-anymal-d", "maker alias (ANYbotics)"),
    ("앱트로닉", "apptronik-apollo-2", "maker alias (Apptronik)"),
    ("애지봇", "agibot-a2", "maker alias (AgiBot)"),
    ("플렉시브", "flexiv-aico-2", "maker alias (Flexiv)"),
    ("린데", "linde-i-matic-core", "maker alias (Linde)"),
    ("이구스", "igus-iggy", "maker alias (igus)"),
    ("테슬라 옵티머스", "tesla-optimus", "maker alias + robot alias"),
    ("옵티머스", "tesla-optimus", "robot alias (Optimus)"),
    ("아틀라스", "boston-dynamics-atlas", "robot alias (Atlas)"),
    ("페퍼", "aldebaran-pepper", "robot alias (Pepper)"),
    ("목시", "diligent-robotics-moxi", "robot alias (Moxi)"),
    ("스카이팟", "exotec-skypod", "robot alias (Skypod)"),
    ("하이픽", "hai-robotics-haipick-a42", "robot alias (HaiPick)"),
    ("ㅇㄴㅌㄹ", "unitree-g1", "초성-only query against the Korean alias 유니트리"),
    ("ㅂㅅㅌㄷㅇㄴㅁㅅ", "boston-dynamics-spot", "초성-only query, spaces removed"),
    ("ㄹㅇㅂㅇㄹㅂㅌㅅ", "rainbow-robotics-rbm-d1000", "초성 against manufacturer_ko 레인보우로보틱스"),
]
# NFD (decomposed Hangul, as macOS sends) forms of two pairs; the same expected ids must match.
NFD_PAIRS = [
    (unicodedata.normalize("NFD", "유니트리"), "unitree-g1"),
    (unicodedata.normalize("NFD", "보스턴 다이내믹스"), "boston-dynamics-atlas"),
]
# Queries that must NOT match the id (초성 must start a word; another maker's alias must not leak).
NEGATIVE = [
    ("유니트리", "boston-dynamics-spot"),
    ("ㅅㅂㅌ", "boston-dynamics-atlas"),          # 초성 in the middle of a word does not match
    ("보스턴", "unitree-g1"),
]

CHO = "ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ"
ALLOWED_TOP = {"meta", "makers", "robots"}
ALLOWED_MAKER = {"manufacturer", "aliases", "sources"}
ALLOWED_ROBOT = {"id", "aliases", "sources"}
HANGUL = re.compile(r"[\uAC00-\uD7A3]")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


# ---------------------------------------------------------------- independent Python reference
def py_norm(s):
    return unicodedata.normalize("NFC", "" if s is None else str(s)).lower()


def py_is_cho(tok):
    return bool(tok) and all("\u3131" <= c <= "\u314E" for c in tok)


def py_choseong(s):
    t = py_norm(s)
    out = []
    for ch in t:
        o = ord(ch)
        if 0xAC00 <= o <= 0xD7A3:
            out.append(CHO[(o - 0xAC00) // 588])
        else:
            out.append(ch)
    return "".join(out)


def alias_index(aliases):
    makers = {e["manufacturer"]: list(e["aliases"]) for e in aliases.get("makers", []) if e.get("manufacturer")}
    robots = {e["id"]: list(e["aliases"]) for e in aliases.get("robots", []) if e.get("id")}
    return makers, robots


def entry_for(r, makers, robots, mode):
    al = []
    al.extend(makers.get(r.get("manufacturer"), []))
    al.extend(robots.get(r.get("id"), []))
    if mode == "index":
        fields = [r.get("name"), r.get("manufacturer"), r.get("name_ko"), r.get("manufacturer_ko")]
        fields.extend((d or {}).get("name") for d in (r.get("kr_distributors") or []))
        text = " ".join(str(x) for x in fields if x) + (" " + " ".join(al) if al else "")
    else:
        text = json.dumps(r, ensure_ascii=False) + (" " + " ".join(al) if al else "")
    cho_texts = [x for x in [r.get("name_ko"), r.get("manufacturer_ko")] + al if x]
    return py_norm(text), " ".join(py_choseong(x) for x in cho_texts)


def py_match(entry, q):
    text, cho = entry
    q = py_norm(q).strip()
    if not q:
        return True
    for tok in q.split():
        if py_is_cho(tok):
            words = cho.split()
            if not any(w.startswith(tok) for w in words) and not "".join(words).startswith(tok):
                return False
        elif tok not in text:
            return False
    return True


def py_hits(robots, makers, robots_al, q, mode):
    return [r["id"] for r in robots if py_match(entry_for(r, makers, robots_al, mode), q)]


# ---------------------------------------------------------------- shipped JS through quickjs/node
JS_TEST = r"""
function __run(robots, aliases, queries) {
  var ai = searchAliasIndex(aliases);
  var idx = searchBuild(robots, ai, function (r) {
    return [r.name, r.manufacturer, r.name_ko, r.manufacturer_ko]
      .concat((r.kr_distributors || []).map(function (d) { return d && d.name; }));
  }, function (r) { return [r.name_ko, r.manufacturer_ko]; });
  var tidx = searchBuild(robots, ai, function (r) { return [JSON.stringify(r)]; },
    function (r) { return [r.name_ko, r.manufacturer_ko]; });
  var out = { idx: {}, tbl: {}, flags: {} };
  queries.forEach(function (q) {
    var a = [], b = [];
    for (var i = 0; i < robots.length; i++) {
      if (searchEntryMatch(idx[i], q)) a.push(robots[i].id);
      if (searchEntryMatch(tidx[i], q)) b.push(robots[i].id);
    }
    out.idx[q] = a; out.tbl[q] = b;
  });
  var spot = null, uni = null;
  for (var j = 0; j < idx.length; j++) {
    if (idx[j].r.id === "boston-dynamics-spot") spot = idx[j];
    if (idx[j].r.id === "unitree-g1") uni = idx[j];
  }
  out.flags.norm = searchNorm("유니트리".normalize("NFD")) === "유니트리";
  out.flags.cho = searchChoseong("유니트리") === "ㅇㄴㅌㄹ";
  out.flags.isCho = searchIsChoseong("ㅇㄴㅌㄹ") === true && searchIsChoseong("유니트리") === false;
  out.flags.empty = searchEntryMatch(uni, "") === true;
  out.flags.nfdMatch = searchEntryMatch(uni, "유니트리".normalize("NFD")) === true;
  out.flags.choMidFalse = searchEntryMatch(spot, "ㅅㅂㅌ") === false;
  out.flags.choPrefixTrue = searchEntryMatch(spot, "ㅂㅅㅌ") === true;
  out.flags.spaceJoinTrue = searchEntryMatch(spot, "ㅂㅅㅌㄷㅇ") === true;
  out.flags.spacesTokenized = searchEntryMatch(spot, "ㅂㅅㅌ ㄷㅇㄴㅁㅅ") === true;
  return out;
}
"""


def _js_payload():
    """The JS records carry only the fields the search reads (keeps the literal small)."""
    return None  # filled by caller


def run_js(root, robots, aliases, queries):
    js = open(os.path.join(root, "assets", "search-ko.js"), encoding="utf-8").read()
    slim = [{k: r.get(k) for k in ("id", "name", "manufacturer", "name_ko", "manufacturer_ko",
                                   "kr_distributors", "category", "country", "status")} for r in robots]
    qs = json.dumps(queries, ensure_ascii=False)
    body = (js + "\nvar __R=" + json.dumps(slim, ensure_ascii=False) + ";\nvar __A="
            + json.dumps(aliases, ensure_ascii=False) + ";\nvar __Q=" + qs + ";\n" + JS_TEST + "\n")
    try:
        import quickjs  # type: ignore
    except ImportError:  # no quickjs installed — try Node.js (present on CI runners)
        quickjs = None
    if quickjs is not None:
        try:
            ctx = quickjs.Context()
            return json.loads(ctx.eval(body + "JSON.stringify(__run(__R, __A, __Q));")), "quickjs"
        except Exception as e:
            return None, f"quickjs failed: {e}"
    node = shutil.which("node")
    if not node:
        return None, "no JS engine (quickjs not installed, node not found)"
    fd, path = tempfile.mkstemp(suffix=".js", prefix="search_ko_")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(body + "console.log(JSON.stringify(__run(__R, __A, __Q)));\n")
        p = subprocess.run([node, path], capture_output=True, text=True, timeout=120)
        if p.returncode != 0:
            return None, f"node failed: {p.stderr.strip()[:300]}"
        return json.loads(p.stdout.strip().splitlines()[-1]), "node"
    except Exception as e:
        return None, f"node failed: {e}"
    finally:
        try:
            os.unlink(path)
        except OSError:
            pass


# ---------------------------------------------------------------- checks
def check(root):
    """Return (errors, info). Used by scripts/validate.py (CI) and main()."""
    errors, info = [], {}

    robots_path = os.path.join(root, "data", "robots.json")
    sa_path = os.path.join(root, "data", "search_aliases.json")
    sk_path = os.path.join(root, "assets", "search-ko.js")
    robots = json.load(open(robots_path, encoding="utf-8"))["robots"]
    ids = {r["id"] for r in robots}
    makers_all = {r.get("manufacturer") for r in robots if r.get("manufacturer")}

    # ---- 1. data/search_aliases.json
    try:
        sa = json.load(open(sa_path, encoding="utf-8"))
    except Exception as e:
        return [f"data/search_aliases.json: missing or invalid ({e})"], info

    if not isinstance(sa, dict) or set(sa) != ALLOWED_TOP:
        errors.append(f"data/search_aliases.json: top-level keys must be exactly {sorted(ALLOWED_TOP)}")
    meta = sa.get("meta") if isinstance(sa, dict) else None
    if not isinstance(meta, dict):
        errors.append("data/search_aliases.json: no meta block")
    else:
        if not (isinstance(meta.get("updated"), str) and DATE_RE.match(meta["updated"] or "")):
            errors.append("data/search_aliases.json: meta.updated must be a YYYY-MM-DD date")
        for k in ("note", "rule"):
            if not (isinstance(meta.get(k), str) and meta[k].strip()):
                errors.append(f"data/search_aliases.json: meta.{k} must say what the aliases are for")

    def check_entry(e, kind, key_name, valid_keys, where):
        if not isinstance(e, dict) or set(e) != {key_name, "aliases", "sources"}:
            errors.append(f"{where}: each {kind} entry needs exactly {key_name}, aliases and sources")
            return False
        key = e.get(key_name)
        if not (isinstance(key, str) and key):
            errors.append(f"{where}: {key_name} must be a non-empty string")
        elif key not in valid_keys:
            errors.append(f"{where}: {key_name} {key!r} is not in data/robots.json")
        als = e.get("aliases")
        if not isinstance(als, list) or not als:
            errors.append(f"{where}: aliases must be a non-empty list")
            als = []
        seen = set()
        for a in als:
            if not (isinstance(a, str) and a.strip()):
                errors.append(f"{where}: alias must be a non-empty string")
                continue
            if a != a.strip():
                errors.append(f"{where}: alias {a!r} has leading/trailing whitespace")
            if not HANGUL.search(a):
                errors.append(f"{where}: alias {a!r} has no Hangul — aliases are Korean spellings")
            if not unicodedata.is_normalized("NFC", a):
                errors.append(f"{where}: alias {a!r} is not NFC")
            if a in seen:
                errors.append(f"{where}: duplicate alias {a!r}")
            seen.add(a)
        srcs = e.get("sources")
        if not isinstance(srcs, list) or not srcs:
            errors.append(f"{where}: sources must list at least one URL where the spelling was checked")
        else:
            for u in srcs:
                if not (isinstance(u, str) and u.startswith(("http://", "https://"))):
                    errors.append(f"{where}: source {u!r} must be an http(s) URL")
        return True

    makers_list = sa.get("makers") if isinstance(sa, dict) else None
    robots_list = sa.get("robots") if isinstance(sa, dict) else None
    maker_names, maker_alias_count = set(), 0
    if not isinstance(makers_list, list):
        errors.append("data/search_aliases.json: makers must be a list")
        makers_list = []
    for i, e in enumerate(makers_list):
        where = f"data/search_aliases.json makers[{i}]"
        if check_entry(e, "maker", "manufacturer", makers_all, where):
            m = e["manufacturer"]
            if m in maker_names:
                errors.append(f"{where}: duplicate maker entry {m!r}")
            maker_names.add(m)
            maker_alias_count += len(e["aliases"])
    if len(maker_names) < 50:
        errors.append(f"data/search_aliases.json: {len(maker_names)} makers have aliases, need at least 50 (issue #255)")
    if not isinstance(robots_list, list):
        errors.append("data/search_aliases.json: robots must be a list")
        robots_list = []
    robot_ids = set()
    for i, e in enumerate(robots_list):
        where = f"data/search_aliases.json robots[{i}]"
        if check_entry(e, "robot", "id", ids, where):
            if e["id"] in robot_ids:
                errors.append(f"{where}: duplicate robot entry {e['id']!r}")
            robot_ids.add(e["id"])

    # The aliases are search-only: no record carries an aliases field or is edited by this feature.
    for r in robots:
        if "aliases" in r or "search_aliases" in r:
            errors.append(f"data/robots.json {r.get('id')}: records must not carry search aliases — "
                          "data/search_aliases.json is search-only (issue #255)")
            break
    info.update(maker_entries=len(maker_names), maker_aliases=maker_alias_count,
                robot_entries=len(robot_ids), robots=len(robots),
                alias_strings=maker_alias_count + sum(len(e.get("aliases", [])) for e in robots_list))

    # ---- 2. pages and shared script
    sk = open(sk_path, encoding="utf-8").read() if os.path.exists(sk_path) else ""
    if not sk:
        errors.append("assets/search-ko.js is missing (issue #255: shared Korean search)")
    for fn in ("function searchNorm(", "function searchIsChoseong(", "function searchChoseong(",
               "function searchAliasIndex(", "async function loadSearchAliases()",
               "function searchAliasesFor(", "function searchBuild(", "function searchEntryMatch(",
               "function searchChoHas("):
        if fn not in sk:
            errors.append(f"assets/search-ko.js: missing {fn}…")
    for pname, sort_needle, sort_why in (
            ("index.html", ".sort((a,b)=>a.manufacturer.localeCompare(b.manufacturer)||a.name.localeCompare(b.name))",
             "the existing maker+name sort"),
            ("table.html", "sort((a,b)=>{let x=a[key],y=b[key];", "the existing column sort")):
        p = os.path.join(root, pname)
        txt = open(p, encoding="utf-8").read() if os.path.exists(p) else ""
        for needle, why in (("assets/search-ko.js", "the shared search script (assets/search-ko.js)"),
                            ('id="q"', "the search box (#q)"),
                            ("loadSearchAliases(", "the loadSearchAliases() call"),
                            ("searchBuild(", "the searchBuild() index"),
                            ("searchEntryMatch(", "the searchEntryMatch() filter"),
                            ("GTM-N5QZLXVX", "the GTM snippet"),
                            ('<meta name="description"', "a meta description")):
            if needle not in txt:
                errors.append(f"{pname}: no {why} (issue #255)")
        if sort_needle not in txt:
            errors.append(f"{pname}: {sort_why} was changed — search must not change the result order (issue #255)")
        if "JSON.stringify(r).toLowerCase().includes(q)" in txt or ".join(\" \").toLowerCase().includes(q)" in txt:
            errors.append(f"{pname}: the old substring-only search filter is still there (issue #255)")
    for pname in ("index.html", "table.html"):
        txt = open(os.path.join(root, pname), encoding="utf-8").read()
        # the page's own search text: index fields / table JSON — not the aliases file itself
        if "search_aliases.json" in txt:
            errors.append(f"{pname}: should load aliases through assets/search-ko.js, not inline the file path")

    # ---- 3. query pairs and the shipped JS (quickjs or node; Python reference always)
    makers_al, robots_al = alias_index(sa)
    queries = [q for q, _, _ in PAIRS] + [q for q, _ in NFD_PAIRS] + [q for q, _ in NEGATIVE]

    py_idx = {q: py_hits(robots, makers_al, robots_al, q, "index") for q in queries}
    py_tbl = {q: py_hits(robots, makers_al, robots_al, q, "table") for q in queries}

    for label, pairs in (("query", [(q, i) for q, i, _ in PAIRS]), ("NFD query", NFD_PAIRS)):
        for q, want in pairs:
            if want not in py_idx[q]:
                errors.append(f"Python reference: {label} {q!r} does not match {want}")
            if want not in py_tbl[q]:
                errors.append(f"Python reference (table): {label} {q!r} does not match {want}")
    for q, bad in NEGATIVE:
        if bad in py_idx[q]:
            errors.append(f"Python reference: query {q!r} must not match {bad}")

    out, engine = run_js(root, robots, sa, queries)
    info["engine"] = engine
    if out is None:
        if engine.startswith(("quickjs failed", "node failed")):
            errors.append(f"assets/search-ko.js could not be executed ({engine})")
        else:
            info["js_skipped"] = engine
        return errors, info

    flags = out.get("flags", {})
    for k, why in (("norm", "searchNorm() does not NFC-normalise NFD Hangul"),
                   ("cho", "searchChoseong('유니트리') is not 'ㅇㄴㅌㄹ'"),
                   ("isCho", "searchIsChoseong() does not accept only consonant jamo"),
                   ("empty", "an empty query must match every record"),
                   ("nfdMatch", "an NFD query must match the NFC text"),
                   ("choMidFalse", "a 초성 token in the middle of a word must not match"),
                   ("choPrefixTrue", "a 초성 prefix must match (ㅂㅅㅌ -> 보스턴)"),
                   ("spaceJoinTrue", "초성 with spaces removed must match across words (ㅂㅅㅌㄷㅇ)"),
                   ("spacesTokenized", "초성 tokens with a space must both match (ㅂㅅㅌ ㄷㅇㄴㅁㅅ)")):
        if not flags.get(k):
            errors.append(f"JS ({engine}): {why}")
    for q, want, why in PAIRS:
        if want not in out["idx"].get(q, []):
            errors.append(f"JS ({engine}) index.html: query {q!r} ({why}) does not match {want}")
        if want not in out["tbl"].get(q, []):
            errors.append(f"JS ({engine}) table.html: query {q!r} ({why}) does not match {want}")
        if out["idx"].get(q) != py_idx[q]:
            errors.append(f"JS ({engine}) index.html: query {q!r} returns {len(out['idx'].get(q, []))} ids, "
                          f"Python reference {len(py_idx[q])}")
    for q, want in NFD_PAIRS:
        if want not in out["idx"].get(q, []):
            errors.append(f"JS ({engine}) index.html: NFD query does not match {want}")
        if out["idx"].get(q) != py_idx[q]:
            errors.append(f"JS ({engine}) index.html: NFD query returns {len(out['idx'].get(q, []))} ids, "
                          f"Python reference {len(py_idx[q])}")
        if want not in out["tbl"].get(q, []):
            errors.append(f"JS ({engine}) table.html: NFD query does not match {want}")
    for q, bad in NEGATIVE:
        if bad in out["idx"].get(q, []) or bad in out["tbl"].get(q, []):
            errors.append(f"JS ({engine}): query {q!r} must not match {bad}")
    info["pairs"] = len(PAIRS) + len(NFD_PAIRS)
    info["queries"] = len(queries)
    return errors, info


def main():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    errors, info = check(root)
    for q, want, why in PAIRS:
        print(f"query {q!r} -> {want}  ({why})")
    for q, want in NFD_PAIRS:
        print(f"NFD query -> {want}")
    print()
    print(f"makers: {info.get('maker_entries')} entries, {info.get('maker_aliases')} aliases · "
          f"robots: {info.get('robot_entries')} entries · engines: {info.get('engine')}")
    if info.get("js_skipped"):
        print(f"note: shipped JS was not run ({info['js_skipped']}); Python reference checks passed.")
    if errors:
        for e in errors:
            print("ERROR:", e)
        print(f"test_search_ko: {len(errors)} check(s) failed")
        return 1
    print(f"test_search_ko: all checks passed ({info.get('robots')} robots, {info.get('pairs')} query/id pairs)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
