"""Validate catalog data. Fails on bad JSON, duplicate ids, missing required fields, unknown categories, a stale robots.json, robots.csv, feed.xml, feeds/ (per-maker and per-category Atom feeds), sitemap.xml or md/ layer, bad dated price observations, a missing FX table, or an unexplained drop in robot count."""
import csv, json, glob, os, re, sys, datetime
from urllib.parse import unquote, urlsplit

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from catalog_data import CSV_COLUMNS, csv_row, archive_url_count  # noqa: E402

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CATS = {"AMR","AGV","Humanoid","Quadruped","Wheel-legged","Indoor delivery","Outdoor delivery","Mobile platform","Misc"}
KINDS = {"list","from","rental","edu"}
PRECISIONS = {"INT8","INT4","FP8","FP4","FP16","BF16","FP32"}
err, ids, records, warn = [], {}, {}, []
KR_KINDS = {"direct", "distributor", "reseller"}
# Availability and where to buy (issue #178): countries as ISO 3166-1 alpha-2, the ordering modes the
# schema allows, and the keys one availability block may carry.
ORDER_MODES = {"direct", "distributor-only", "quote-only", "pre-order", "research-program"}
AVAIL_KEYS = {"sold_in", "ordering", "distributors", "support_regions", "source", "sources"}
DIST_KEYS = {"name", "country", "url", "source"}
# Fleet interoperability (issue #187): the standard fleet interfaces and the integration interfaces the
# catalog records, in the order they are listed, the keys one interop block may carry, and the categories
# the block applies to (AMR/AGV, delivery and mobile-platform records).
FLEET_PROTOCOLS = ["VDA 5050 v1", "VDA 5050 v2", "VDA 5050 v3", "VDA 5050", "MassRobotics", "OPC UA", "Open-RMF", "vendor-only"]
INTERFACES = ["REST API", "MQTT", "ROS 2", "PLC I/O", "WMS connector"]
INTEROP_KEYS = {"fleet_protocols", "integration_interfaces", "source", "sources", "note"}
INTEROP_CATS = {"AMR", "AGV", "Indoor delivery", "Outdoor delivery", "Mobile platform"}
# Official downloads (issue #206): the document kinds a record may list, the keys one entry may
# carry, and the two-level public suffixes used when comparing a download host with the maker's.
DOWNLOAD_TYPES = ["datasheet", "manual", "cad", "urdf", "mjcf", "sdk", "other"]
DOWNLOAD_KEYS = {"type", "url", "label", "lang"}
# Simulation and developer assets (issue #277): the asset kinds a record may list, the keys one
# entry carries, and their order in a record (urdf, mjcf, usd, ros2, sdk, docs).
DEV_ASSET_TYPES = ["urdf", "mjcf", "usd", "ros2", "sdk", "docs"]
DEV_ASSET_KEYS = {"type", "url", "source_url"}
TWO_LEVEL_SUFFIXES = {
    "co.kr", "or.kr", "go.kr", "re.kr", "ne.kr", "ms.kr", "es.kr", "sc.kr", "ac.kr",
    "co.jp", "ne.jp", "or.jp", "ac.jp", "go.jp",
    "com.cn", "net.cn", "org.cn", "gov.cn", "edu.cn", "ac.cn",
    "com.tw", "org.tw", "edu.tw", "com.hk", "org.hk", "edu.hk",
    "com.au", "net.au", "org.au", "edu.au", "co.uk", "org.uk", "ac.uk", "gov.uk",
    "co.in", "org.in", "net.in", "com.sg", "com.my", "co.id", "co.th", "com.vn", "com.ph",
    "com.br", "com.mx", "com.ar", "com.co", "com.pe", "com.tr", "com.ua", "com.pl", "com.ru",
    "co.il", "com.sa", "com.eg", "com.ng", "com.pk", "com.bd", "co.za", "com.nz", "com.hk",
}
# Labels that belong to a hosting or CDN platform rather than to a maker: sharing one of these never
# makes a download host the maker's own site.
GENERIC_HOST_LABELS = {"github", "githubusercontent", "github.io", "gitlab", "google", "shopify", "hubspot",
                       "cloudfront", "amazonaws", "aliyuncs", "s3", "storage", "app", "docs", "cdn", "drive",
                       "readthedocs", "wordpress", "wixsite", "notion", "figma", "spotify", "youtube",
                       "storyblok", "pardot", "sharepoint", "azureedge", "akamaihd", "fastly", "netlify",
                       "vercel", "pages", "web", "static", "media", "assets", "files", "images"}
# Battery and charging (issue #192): optional record fields, the dock-type and certification
# vocabularies, and sane ranges for the two numeric fields. A record with any of these fields must
# also list a maker source in `sources`.
BATTERY_KEYS = ("battery_capacity_wh", "battery_chemistry", "battery_swappable", "charge_time_full_min",
                "auto_dock", "dock_type", "opportunity_charging", "battery_certs")
DOCK_TYPES = ["charging dock", "battery swap station", "wireless charging", "cable", "contact plate"]
BATTERY_CERTS = ["UN 38.3", "IEC 62133", "IEC 62619", "UL 2271", "UL 2054", "GB 31241-2014"]
ISO_COUNTRY = set("""AD AE AF AG AI AL AM AO AQ AR AS AT AU AW AX AZ BA BB BD BE BF BG BH BI BJ BL BM BN BO BQ BR BS
BT BV BW BY BZ CA CC CD CF CG CH CI CK CL CM CN CO CR CU CV CW CX CY CZ DE DJ DK DM DO DZ EC EE EG EH ER ES ET
FI FJ FK FM FO FR GA GB GD GE GF GG GH GI GL GM GN GP GQ GR GS GT GU GW GY HK HM HN HR HT HU ID IE IL IM IN IO
IQ IR IS IT JE JM JO JP KE KG KH KI KM KN KP KR KW KY KZ LA LB LC LI LK LR LS LT LU LV LY MA MC MD ME MF MG MH
MK ML MM MN MO MP MQ MR MS MT MU MV MW MX MY MZ NA NC NE NF NG NI NL NO NP NR NU NZ OM PA PE PF PG PH PK PL PM
PN PR PS PT PW PY QA RE RO RS RU RW SA SB SC SD SE SG SH SI SJ SK SL SM SN SO SR SS ST SV SX SY SZ TC TD TF TG
TH TJ TK TL TM TN TO TR TT TV TW TZ UA UG UM US UY UZ VA VC VE VG VI VN VU WF WS YE YT ZA ZM ZW""".split())
# Terrain and mobility (issue #166): numeric fields whose key carries the unit, and their sane range.
TERRAIN_NUM = {"max_slope_deg": (0, 60), "max_step_height_mm": (0, 1200), "stairs_max_riser_mm": (0, 600),
               "min_turning_radius_mm": (0, 10000), "ground_clearance_mm": (0, 600), "min_door_width_mm": (300, 5000)}
TERRAIN_STAIRS = {"yes", "no", "unspecified"}
SDK_KEYS = {"languages", "open_source", "license", "url"}
SIM_KEYS = {"urdf", "mjcf", "usd", "isaac", "mujoco", "gazebo"}
# Software ecosystem (issue #186): the distributions a record may name, the languages an SDK is
# published in, and the three ways a developer can obtain it.
ROS_DISTROS = {"kinetic", "melodic", "noetic", "foxy", "galactic", "humble", "iron", "jazzy", "kilted", "rolling"}
SDK_LANGS = {"C", "C++", "C#", "Python", "Rust", "Java", "Go", "JavaScript", "TypeScript", "Kotlin", "Swift", "MATLAB", "LabVIEW"}
API_ACCESS = {"open", "gated", "none"}
def is_url(v): return isinstance(v, str) and v.startswith(("http://", "https://"))
def check_dev(r, rid):
    s = r.get("sdk")
    if s is not None:
        if not isinstance(s, dict): err.append(f"{rid}: sdk must be an object or null")
        else:
            for k in s:
                if k not in SDK_KEYS: err.append(f"{rid}: unknown sdk key {k}")
            l = s.get("languages")
            if l is not None and (not isinstance(l, list) or not all(isinstance(x, str) and x for x in l)):
                err.append(f"{rid}: sdk.languages must be a list of strings")
            elif isinstance(l, list):
                for x in l:
                    if x not in SDK_LANGS:
                        err.append(f"{rid}: sdk.languages has unknown language {x!r}")
            if s.get("open_source") not in (None, True, False): err.append(f"{rid}: sdk.open_source must be true/false/null")
            if s.get("license") is not None and not isinstance(s["license"], str): err.append(f"{rid}: sdk.license must be a string or null")
            if not is_url(s.get("url")): err.append(f"{rid}: sdk.url must be an http(s) URL")
            if r.get("sdk_available") is False: err.append(f"{rid}: sdk is filled but sdk_available is false")
    if r.get("ros2_support") not in (None, True, False): err.append(f"{rid}: ros2_support must be true/false/null")
    if r.get("ros2_url") is not None and not is_url(r["ros2_url"]): err.append(f"{rid}: ros2_url must be an http(s) URL")
    if r.get("ros2_support") is True and not r.get("ros2_url"): err.append(f"{rid}: ros2_support is true but ros2_url is empty")
    check_software(r, rid)
    sm = r.get("sim_models")
    if sm is not None:
        if not isinstance(sm, dict): err.append(f"{rid}: sim_models must be an object or null")
        else:
            for k, v in sm.items():
                if k not in SIM_KEYS: err.append(f"{rid}: unknown sim_models key {k}")
                elif not isinstance(v, dict) or not is_url(v.get("url")):
                    err.append(f"{rid}: sim_models.{k} needs an http(s) url")
                elif v.get("license") is not None and not isinstance(v["license"], str):
                    err.append(f"{rid}: sim_models.{k}.license must be a string or null")
                elif set(v) - {"url", "license"}: err.append(f"{rid}: sim_models.{k} has unknown keys {sorted(set(v) - {'url', 'license'})}")
    oss = r.get("open_source_repos")
    if oss is not None:
        if not isinstance(oss, list): err.append(f"{rid}: open_source_repos must be a list")
        else:
            for o in oss:
                if not isinstance(o, dict) or not o.get("name") or not is_url(o.get("url")):
                    err.append(f"{rid}: every open_source_repos entry needs a name and an http(s) url")
                elif set(o) - {"name", "url", "license"}: err.append(f"{rid}: open_source_repos entry has unknown keys {sorted(set(o) - {'name', 'url', 'license'})}")
    check_dev_assets(r, rid)


def check_software(r, rid):
    """A record's software-ecosystem values (issue #186): the ROS distributions and the way the SDK is
    obtained. Only a maker-stated distribution, a source URL that is also in the record's `sources`,
    and an access mode that agrees with `api_support` pass."""
    rd = r.get("ros_distros")
    if rd is not None:
        if not isinstance(rd, list) or not rd or not all(isinstance(x, str) and x for x in rd):
            err.append(f"{rid}: ros_distros must be a non-empty list of strings")
        else:
            for x in rd:
                if x not in ROS_DISTROS:
                    err.append(f"{rid}: ros_distros has unknown distribution {x!r}")
            if rd != sorted(set(rd)):
                err.append(f"{rid}: ros_distros must be sorted with no duplicates")
        if r.get("ros_support") is not True:
            err.append(f"{rid}: ros_distros is filled but ros_support is not true")
        if not is_url(r.get("ros_source")):
            err.append(f"{rid}: ros_distros needs ros_source as an http(s) URL")
    if r.get("ros_source") is not None:
        if not is_url(r["ros_source"]):
            err.append(f"{rid}: ros_source must be an http(s) URL")
        elif r["ros_source"] not in (r.get("sources") or []):
            err.append(f"{rid}: ros_source is not listed in sources")
    aa = r.get("api_access")
    if aa is not None:
        if aa not in API_ACCESS:
            err.append(f"{rid}: api_access must be one of {sorted(API_ACCESS)}")
        if not is_url(r.get("api_source")):
            err.append(f"{rid}: api_access needs api_source as an http(s) URL")
        if aa in ("open", "gated") and r.get("api_support") is not True:
            err.append(f"{rid}: api_access {aa} needs api_support true")
        if aa == "none" and r.get("api_support") is not False:
            err.append(f"{rid}: api_access none needs api_support false")
    if r.get("api_source") is not None:
        if not is_url(r["api_source"]):
            err.append(f"{rid}: api_source must be an http(s) URL")
        elif r["api_source"] not in (r.get("sources") or []):
            err.append(f"{rid}: api_source is not listed in sources")


def check_availability(r, rid):
    """One record's `availability` block (issue #178): ISO country codes, an ordering mode from the
    schema, distributor entries that each carry their own https source, and a source URL for the rest
    of the values that is also in the record's `sources` — no value without a maker page behind it."""
    av = r.get("availability")
    if av is None:
        return
    if not isinstance(av, dict):
        err.append(f"{rid}: availability must be an object")
        return
    for k in sorted(set(av) - AVAIL_KEYS):
        err.append(f"{rid}: unknown availability key {k}")
    if not any(av.get(k) for k in ("sold_in", "ordering", "distributors", "support_regions")):
        err.append(f"{rid}: availability carries no value — omit the field instead")
    for k in ("sold_in", "support_regions"):
        v = av.get(k)
        if v is None:
            continue
        if not isinstance(v, list) or not v:
            err.append(f"{rid}: availability.{k} must be a non-empty list of ISO country codes")
            continue
        if len(set(v)) != len(v):
            err.append(f"{rid}: availability.{k} lists the same country more than once")
        for c in v:
            if not (isinstance(c, str) and re.fullmatch(r"[A-Z]{2}", c)):
                err.append(f"{rid}: availability.{k} country {c!r} must be an ISO 3166-1 alpha-2 code in capitals")
            elif c not in ISO_COUNTRY:
                err.append(f"{rid}: availability.{k} country {c} is not an ISO 3166-1 alpha-2 code")
    om = av.get("ordering")
    if om is not None and om not in ORDER_MODES:
        err.append(f"{rid}: availability.ordering must be one of {sorted(ORDER_MODES)}, got {om!r}")
    sold = av.get("sold_in") or []
    dists = av.get("distributors")
    if dists is not None:
        if not isinstance(dists, list) or not dists:
            err.append(f"{rid}: availability.distributors must be a non-empty list of entries")
            dists = []
        seen = set()
        for d in dists:
            if not isinstance(d, dict):
                err.append(f"{rid}: availability.distributors entry must be an object")
                continue
            if set(d) - DIST_KEYS != set():
                err.append(f"{rid}: availability.distributors entry has unknown keys {sorted(set(d) - DIST_KEYS)}")
            missing = DIST_KEYS - set(d)
            if missing:
                err.append(f"{rid}: availability.distributors entry is missing {sorted(missing)}")
            name = d.get("name")
            if not (isinstance(name, str) and name.strip()):
                err.append(f"{rid}: availability.distributors entry without a name")
            elif name in seen:
                err.append(f"{rid}: duplicate availability.distributors name {name}")
            else:
                seen.add(name)
            c = d.get("country")
            if not (isinstance(c, str) and c in ISO_COUNTRY):
                err.append(f"{rid}: availability.distributors country {c!r} must be an ISO 3166-1 alpha-2 code")
            elif sold and c not in sold:
                err.append(f"{rid}: distributor {name!r} is in {c}, which the record's sold_in does not list")
            u = d.get("url")
            if not (isinstance(u, str) and u.startswith("https://")):
                err.append(f"{rid}: availability.distributors url must be an https URL ({name})")
            s = d.get("source")
            if not (isinstance(s, str) and s.startswith("https://")):
                err.append(f"{rid}: availability.distributors source must be an https URL ({name})")
            elif s not in (r.get("sources") or []):
                err.append(f"{rid}: availability.distributors source {s} is not listed in sources")
    src = av.get("source")
    srcs = av.get("sources")
    if src is not None and srcs is not None:
        err.append(f"{rid}: availability has both source and sources — keep one")
    if srcs is not None and (not isinstance(srcs, list) or not srcs):
        err.append(f"{rid}: availability.sources must be a non-empty list of URLs")
        srcs = []
    listed = [src] if src is not None else (srcs or [])
    for u in listed:
        if not (isinstance(u, str) and u.startswith("https://")):
            err.append(f"{rid}: availability source must be an https URL, got {u!r}")
        elif u not in (r.get("sources") or []):
            err.append(f"{rid}: availability source {u} is not listed in the record's sources")
    if len(set(listed)) != len(listed):
        err.append(f"{rid}: availability source lists the same URL more than once")
    if not listed and any(av.get(k) for k in ("sold_in", "ordering", "support_regions")):
        err.append(f"{rid}: availability states sold_in/ordering/support_regions without a source URL")


def check_interop(r, rid):
    """One record's `interop` block (issue #187): a fleet protocol list and an integration interface list
    from the schema's vocabularies, each value in the schema's order, and a maker source URL for them that
    is also in the record's `sources`. A block with no value, an unknown value or a value without a maker
    page behind it fails — the catalog never infers a protocol from marketing wording such as 'open'."""
    it = r.get("interop")
    if it is None:
        return
    if not isinstance(it, dict):
        err.append(f"{rid}: interop must be an object")
        return
    if r.get("category") not in INTEROP_CATS:
        err.append(f"{rid}: interop is only recorded for {sorted(INTEROP_CATS)} records, not {r.get('category')!r}")
    for k in sorted(set(it) - INTEROP_KEYS):
        err.append(f"{rid}: unknown interop key {k}")
    for key, vocab in (("fleet_protocols", FLEET_PROTOCOLS), ("integration_interfaces", INTERFACES)):
        v = it.get(key)
        if v is None:
            continue
        if not isinstance(v, list) or not v:
            err.append(f"{rid}: interop.{key} must be a non-empty list")
            continue
        if len(set(v)) != len(v):
            err.append(f"{rid}: interop.{key} lists the same value more than once")
        for x in v:
            if x not in vocab:
                err.append(f"{rid}: interop.{key} value {x!r} is not one of {vocab}")
        order = [vocab.index(x) for x in v if x in vocab]
        if order != sorted(order):
            err.append(f"{rid}: interop.{key} must be listed in the schema's order {vocab}")
    if not any(it.get(k) for k in ("fleet_protocols", "integration_interfaces")):
        err.append(f"{rid}: interop carries no value — omit the field instead")
    note = it.get("note")
    if note is not None and (not isinstance(note, str) or not note.strip()):
        err.append(f"{rid}: interop.note must be a non-empty string or omitted")
    src = it.get("source")
    srcs = it.get("sources")
    if src is not None and srcs is not None:
        err.append(f"{rid}: interop has both source and sources — keep one")
    if srcs is not None and (not isinstance(srcs, list) or not srcs):
        err.append(f"{rid}: interop.sources must be a non-empty list of URLs")
        srcs = []
    listed = [src] if src is not None else (srcs or [])
    for u in listed:
        if not (isinstance(u, str) and u.startswith("https://")):
            err.append(f"{rid}: interop source must be an https URL, got {u!r}")
        elif u not in (r.get("sources") or []):
            err.append(f"{rid}: interop source {u} is not listed in the record's sources")
    if len(set(listed)) != len(listed):
        err.append(f"{rid}: interop source lists the same URL more than once")
    if not listed and any(it.get(k) for k in ("fleet_protocols", "integration_interfaces")):
        err.append(f"{rid}: interop states a protocol or an interface without a source URL")


def _registrable_domain(host):
    """The host's site domain: the last two labels, or three under a two-level suffix such as
    .co.kr or .com.cn (www.example.com -> example.com, www.example.co.kr -> example.co.kr)."""
    host = (host or "").lower().strip(".")
    parts = [p for p in host.split(".") if p]
    if len(parts) >= 3 and ".".join(parts[-2:]) in TWO_LEVEL_SUFFIXES:
        return ".".join(parts[-3:])
    return ".".join(parts[-2:]) if len(parts) >= 2 else host


def _host_label(host):
    """The label a site is named after: example for www.example.com / www.example.co.kr."""
    host = (host or "").lower().strip(".")
    parts = [p for p in host.split(".") if p]
    if len(parts) >= 3 and ".".join(parts[-2:]) in TWO_LEVEL_SUFFIXES:
        return parts[-3]
    return parts[-2] if len(parts) >= 2 else host


def _github_owner(url):
    """The account behind a maker's own GitHub repository or GitHub Pages site, lowercased; None for
    any other host."""
    p = urlsplit(url or "")
    host = (p.hostname or "").lower()
    if host in ("github.com", "www.github.com"):
        segs = [x for x in p.path.split("/") if x]
        return segs[0].lower() if len(segs) >= 2 else None
    if host.endswith(".github.io"):
        return host.split(".")[0].lower() or None
    return None


def _maker_developer_urls(r):
    """URLs the record already cites as the maker's own: its official page and the maker-published
    developer fields (sdk, sim_models, open_source_repos, ros2_url, ros_source, api_source)."""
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
    for o in (r.get("open_source_repos") or []):
        if isinstance(o, dict) and o.get("url"):
            urls.append(o["url"])
    return [u for u in urls if is_url(u)]


def _maker_domains(r):
    """Site domains that belong to the maker: the official_url domain and the domains of its
    developer fields. GitHub hosts are checked by account instead (see _maker_orgs)."""
    domains, labels = set(), set()
    for u in _maker_developer_urls(r):
        host = (urlsplit(u).hostname or "").lower()
        owner = _github_owner(u)
        if owner is not None:
            # A maker's GitHub Pages site (<account>.github.io) names the maker's own label, which
            # also covers its main site (<label>.com); a github.com repository is checked by org.
            if host.endswith(".github.io") and owner not in GENERIC_HOST_LABELS:
                labels.add(owner)
            continue
        d = _registrable_domain(host)
        if not d:
            continue
        domains.add(d)
        lbl = _host_label(host)
        if lbl and lbl not in GENERIC_HOST_LABELS:
            labels.add(lbl)
    return domains, labels


def _maker_orgs(r):
    """GitHub accounts the record itself cites as the maker's (github.com/<owner>/… and
    <owner>.github.io)."""
    orgs = set()
    for u in _maker_developer_urls(r):
        owner = _github_owner(u)
        if owner:
            orgs.add(owner)
    return orgs


def check_downloads(r, rid):
    """A record's `downloads` list (issue #206): entries of {type, url, label, lang} where type is
    one of the schema's document kinds, the URL is https and is also listed in the record's
    `sources`, and the host is the maker's own — the official_url domain or a developer-field
    domain, or the maker's own GitHub organisation / GitHub Pages account. Mirrors, resellers and
    third-party aggregators fail; nothing is inferred and nothing is scored."""
    dls = r.get("downloads")
    if dls is None:
        return
    if not isinstance(dls, list) or not dls:
        err.append(f"{rid}: downloads must be a non-empty list — omit the field instead")
        return
    if not (r.get("sources") or []):
        err.append(f"{rid}: downloads is set but the record has no source URL")
    domains, labels = _maker_domains(r)
    orgs = _maker_orgs(r)
    seen = set()
    for n, d in enumerate(dls):
        at = f"{rid}: downloads[{n}]"
        if not isinstance(d, dict):
            err.append(f"{at} is not an object")
            continue
        extra = sorted(set(d) - DOWNLOAD_KEYS)
        if extra:
            err.append(f"{at} has unknown keys {extra}")
        missing = sorted({"type", "url", "label"} - set(d))
        if missing:
            err.append(f"{at} is missing {missing}")
        ty = d.get("type")
        if ty is not None and ty not in DOWNLOAD_TYPES:
            err.append(f"{at}: type must be one of {DOWNLOAD_TYPES}, got {ty!r}")
        label = d.get("label")
        if label is not None and (not isinstance(label, str) or not label.strip() or len(label) > 160):
            err.append(f"{at}: label must be a non-empty string of at most 160 characters")
        lang = d.get("lang")
        if lang is not None and not (isinstance(lang, str) and re.fullmatch(r"[a-z]{2,3}", lang)):
            err.append(f"{at}: lang must be a lowercase language code such as en, zh or ko, got {lang!r}")
        u = d.get("url")
        if not (isinstance(u, str) and u.startswith("https://")):
            err.append(f"{at}: url must be an https URL, got {u!r}")
            continue
        if u in seen:
            err.append(f"{at}: duplicate download url {u}")
        seen.add(u)
        if u not in (r.get("sources") or []):
            err.append(f"{at}: url {u} is not listed in the record's sources")
        host = (urlsplit(u).hostname or "").lower()
        owner = _github_owner(u)
        if owner is not None:
            if owner not in orgs:
                err.append(f"{at}: {host} URL is not the maker's own GitHub organisation (owner {owner!r})")
        else:
            dom = _registrable_domain(host)
            lbl = _host_label(host)
            if dom not in domains and not (lbl in labels and lbl not in GENERIC_HOST_LABELS):
                err.append(f"{at}: {host} is not on the maker's own domain (official_url or maker developer fields)")


def _maker_url_ok(u, domains, labels, orgs):
    """True when a URL is on the maker's own domain (official_url or a maker developer field) or
    in the maker's own GitHub organisation / GitHub Pages account cited by those fields."""
    host = (urlsplit(u).hostname or "").lower()
    owner = _github_owner(u)
    if owner is not None:
        return owner in orgs
    dom = _registrable_domain(host)
    lbl = _host_label(host)
    return dom in domains or (lbl in labels and lbl not in GENERIC_HOST_LABELS)


def check_dev_assets(r, rid):
    """A record's `dev_assets` list (issue #277): maker-official simulation models and developer
    assets, one entry per asset as {type, url, source_url}. type is one of urdf, mjcf, usd, ros2,
    sdk or docs; url and source_url are https URLs also listed in the record's `sources`; both are
    on the maker's own domain or GitHub organisation (derived from official_url and the record's
    existing developer fields, never from dev_assets itself). Entries are kept in the schema's
    type order then by url. Community ports, mirrors and third-party aggregators fail."""
    da = r.get("dev_assets")
    if da is None:
        return
    if not isinstance(da, list) or not da:
        err.append(f"{rid}: dev_assets must be a non-empty list — omit the field instead")
        return
    if not (r.get("sources") or []):
        err.append(f"{rid}: dev_assets is set but the record has no source URL")
    domains, labels = _maker_domains(r)
    orgs = _maker_orgs(r)
    srcs = r.get("sources") or []
    seen = set()
    prev_key = None
    for n, d in enumerate(da):
        at = f"{rid}: dev_assets[{n}]"
        if not isinstance(d, dict):
            err.append(f"{at} is not an object")
            continue
        extra = sorted(set(d) - DEV_ASSET_KEYS)
        if extra:
            err.append(f"{at} has unknown keys {extra}")
        missing = sorted(DEV_ASSET_KEYS - set(d))
        if missing:
            err.append(f"{at} is missing {missing}")
        ty = d.get("type")
        if ty is not None and ty not in DEV_ASSET_TYPES:
            err.append(f"{at}: type must be one of {DEV_ASSET_TYPES}, got {ty!r}")
        for key in ("url", "source_url"):
            u = d.get(key)
            if not (isinstance(u, str) and u.startswith("https://")):
                err.append(f"{at}: {key} must be an https URL, got {u!r}")
                continue
            if u not in srcs:
                err.append(f"{at}: {key} {u} is not listed in the record's sources")
            if not _maker_url_ok(u, domains, labels, orgs):
                err.append(f"{at}: {key} {u} is not on the maker's own domain or GitHub organisation")
        u = d.get("url")
        if ty in DEV_ASSET_TYPES and isinstance(u, str):
            key = (DEV_ASSET_TYPES.index(ty), u)
            if (ty, u) in seen:
                err.append(f"{at}: duplicate dev_assets entry {ty} {u}")
            seen.add((ty, u))
            if prev_key is not None and key < prev_key:
                err.append(f"{at}: dev_assets must be sorted by type order {DEV_ASSET_TYPES} then url")
            prev_key = key


def check_battery(r, rid):
    """A record's battery and charging fields (issue #192): types, units (Wh, min), sane ranges,
    the dock-type and certification vocabularies, and a maker source behind any value. Empty is not
    'no' — false is accepted only as an explicit maker statement, and nothing is inferred here."""
    present = [k for k in BATTERY_KEYS if k in r and r.get(k) is not None]
    if not present:
        return
    if not (r.get("sources") or []):
        err.append(f"{rid}: battery fields are set but the record has no source URL")
    cap = r.get("battery_capacity_wh")
    if cap is not None:
        if isinstance(cap, bool) or not isinstance(cap, (int, float)) or not (0 < cap <= 1000000):
            err.append(f"{rid}: battery_capacity_wh must be a positive number of Wh, got {cap!r}")
    chem = r.get("battery_chemistry")
    if chem is not None and (not isinstance(chem, str) or not chem.strip() or len(chem) > 80):
        err.append(f"{rid}: battery_chemistry must be a non-empty string")
    for k in ("battery_swappable", "auto_dock", "opportunity_charging"):
        v = r.get(k)
        if v is not None and not isinstance(v, bool):
            err.append(f"{rid}: {k} must be true or false, got {v!r}")
    ct = r.get("charge_time_full_min")
    if ct is not None:
        if isinstance(ct, bool) or not isinstance(ct, (int, float)) or not (0 < ct <= 10000):
            err.append(f"{rid}: charge_time_full_min must be a positive number of minutes, got {ct!r}")
    dt = r.get("dock_type")
    if dt is not None and dt not in DOCK_TYPES:
        err.append(f"{rid}: dock_type must be one of {DOCK_TYPES}, got {dt!r}")
    certs = r.get("battery_certs")
    if certs is not None:
        if not isinstance(certs, list) or not certs or not all(isinstance(x, str) and x for x in certs):
            err.append(f"{rid}: battery_certs must be a non-empty list of strings")
        else:
            if len(set(certs)) != len(certs):
                err.append(f"{rid}: battery_certs lists the same value more than once")
            for x in certs:
                if x not in BATTERY_CERTS:
                    err.append(f"{rid}: battery_certs value {x!r} is not one of {BATTERY_CERTS}")
            order = [BATTERY_CERTS.index(x) for x in certs if x in BATTERY_CERTS]
            if order != sorted(order):
                err.append(f"{rid}: battery_certs must be listed in the schema's order {BATTERY_CERTS}")


# Product lineage (issue #235): optional record fields naming the maker's own product family and the
# predecessor/successor models the maker states. A record with any of them must cite the maker page
# behind it in `lineage_source`, which is also in `sources`; ids must exist, never point at the record
# itself, and every link must be reciprocal (A's successor is B and B's predecessor is A).
LINEAGE_KEYS = ("product_family", "predecessor_ids", "successor_ids")

def _lineage_ids(rid, key, v, records):
    if not isinstance(v, list) or not v or not all(isinstance(x, str) and x.strip() for x in v):
        err.append(f"{rid}: {key} must be a non-empty list of catalog ids")
        return []
    if len(set(v)) != len(v):
        err.append(f"{rid}: {key} lists the same id more than once")
    if v != sorted(v):
        err.append(f"{rid}: {key} must be sorted (ascending) so the list is deterministic")
    for x in v:
        if x == rid:
            err.append(f"{rid}: {key} links the record to itself")
        elif x not in records:
            err.append(f"{rid}: {key} names unknown catalog id {x!r}")
    return v

def check_lineage(r, rid, records):
    """One record's product-lineage fields (issue #235)."""
    fam, preds, succs = r.get("product_family"), r.get("predecessor_ids"), r.get("successor_ids")
    present = any(v is not None for v in (fam, preds, succs))
    if fam is not None:
        if not isinstance(fam, str) or not fam.strip() or len(fam) > 80:
            err.append(f"{rid}: product_family must be a non-empty maker family name of at most 80 characters")
        elif fam != fam.strip():
            err.append(f"{rid}: product_family has leading or trailing whitespace")
    preds = _lineage_ids(rid, "predecessor_ids", preds, records) if preds is not None else []
    succs = _lineage_ids(rid, "successor_ids", succs, records) if succs is not None else []
    both = set(preds) & set(succs)
    if both:
        err.append(f"{rid}: an id cannot be both a predecessor and a successor: {sorted(both)}")
    for sid in succs:
        other = records.get(sid)
        if other is not None and rid not in (other.get("predecessor_ids") or []):
            err.append(f"{rid}: successor {sid} does not list {rid} in its predecessor_ids (links must be reciprocal)")
    for pid in preds:
        other = records.get(pid)
        if other is not None and rid not in (other.get("successor_ids") or []):
            err.append(f"{rid}: predecessor {pid} does not list {rid} in its successor_ids (links must be reciprocal)")
    src = r.get("lineage_source")
    if src is not None:
        if not (isinstance(src, str) and src.startswith("https://")):
            err.append(f"{rid}: lineage_source must be an https URL")
        elif src not in (r.get("sources") or []):
            err.append(f"{rid}: lineage_source {src} is not listed in sources")
        if not present:
            err.append(f"{rid}: lineage_source is set but no lineage value is recorded")
    elif present:
        err.append(f"{rid}: lineage fields set but lineage_source is missing — cite the maker page")


# Launch calendar (issue #259): optional launch milestones per record. Three ISO dates
# (announced_date, preorder_open_date, first_delivery_date) and one maker-wording text
# (ship_window). Every value carries its own <field>_source URL, which must be an https maker
# URL also listed in the record's `sources`; an empty field never carries a source, and nothing
# is inferred from release_year, status or a note.
LAUNCH_DATE_FIELDS = ("announced_date", "preorder_open_date", "first_delivery_date")
LAUNCH_TEXT_FIELDS = ("ship_window",)


def check_launch(r, rid):
    srcs = r.get("sources") or []
    for f in LAUNCH_DATE_FIELDS:
        v = r.get(f)
        src = r.get(f + "_source")
        if v is not None:
            if not (isinstance(v, str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}", v)):
                err.append(f"{rid}: {f} must be YYYY-MM-DD, got {v!r}")
            else:
                try:
                    datetime.date.fromisoformat(v)
                except ValueError:
                    err.append(f"{rid}: {f} {v!r} is not a real date")
            if not (isinstance(src, str) and src.startswith("https://")):
                err.append(f"{rid}: {f} is set but {f}_source is missing (needs an https maker URL)")
            elif src not in srcs:
                err.append(f"{rid}: {f}_source {src} is not listed in the record's sources")
        elif src is not None:
            err.append(f"{rid}: {f}_source is set but {f} is empty — remove the source or record the date")
    sw = r.get("ship_window")
    sws = r.get("ship_window_source")
    if sw is not None:
        if not isinstance(sw, str) or not sw.strip() or len(sw) > 80 or "\n" in sw:
            err.append(f"{rid}: ship_window must be one line of maker-stated text (1-80 characters), got {sw!r}")
        if not (isinstance(sws, str) and sws.startswith("https://")):
            err.append(f"{rid}: ship_window is set but ship_window_source is missing (needs an https maker URL)")
        elif sws not in srcs:
            err.append(f"{rid}: ship_window_source {sws} is not listed in the record's sources")
    elif sws is not None:
        err.append(f"{rid}: ship_window_source is set but ship_window is empty — remove the source or record the window")


def load_fx():
    p = os.path.join(root, "data/fx.json")
    try:
        fx = json.load(open(p, encoding="utf-8"))
    except Exception as e:
        err.append(f"data/fx.json: missing or invalid ({e}) — run scripts/build_fx.py")
        return {}
    if not re.match(r"^\d{4}-\d{2}-\d{2}$", str(fx.get("date", ""))):
        err.append("data/fx.json: no reference date")
    rates = fx.get("rates") or {}
    if not rates:
        err.append("data/fx.json: no rates")
    if rates.get("KRW") != 1:
        err.append("data/fx.json: KRW must be the base (rate 1)")
    if rates.get("USD") in (None, 0):
        err.append("data/fx.json: no USD rate, so observations cannot be shown in KRW and USD")
    if not fx.get("source_url"):
        err.append("data/fx.json: no source_url")
    return rates


RATES = load_fx()
today = datetime.date.today()
for f in sorted(glob.glob(os.path.join(root, "data/parts/*.json"))):
    try: recs = json.load(open(f, encoding="utf-8"))
    except Exception as e: err.append(f"{f}: invalid JSON ({e})"); continue
    for r in recs:
        i = r.get("id")
        if not i: err.append(f"{os.path.basename(f)}: record without id"); continue
        if i in ids: err.append(f"duplicate id {i} in {os.path.basename(f)} and {ids[i]}")
        ids[i] = os.path.basename(f)
        records[i] = r
        for k in ("name", "manufacturer", "category"):
            if not r.get(k): err.append(f"{i}: missing {k}")
        if r.get("category") and r["category"] not in CATS: err.append(f"{i}: unknown category {r['category']}")
        if r.get("verification") not in (None, "official", "unconfirmed"): err.append(f"{i}: bad verification {r.get('verification')}")
        # last_verified (issue #158): the ISO date the record was last checked against a maker source.
        # Absent means it has not been dated yet, which is not an error; a date the catalog never
        # checked is, so no date is backfilled. A future date is a typo, so it only warns.
        lv = r.get("last_verified")
        if lv is not None:
            if not isinstance(lv, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", lv):
                err.append(f"{i}: last_verified must be YYYY-MM-DD, got {lv!r}")
            else:
                try:
                    if datetime.date.fromisoformat(lv) > today:
                        warn.append(f"{i}: last_verified {lv} is in the future")
                except ValueError:
                    err.append(f"{i}: last_verified {lv!r} is not a real date")
        # every record lists its URLs in sources (AGENTS.md 2), and "official" means a maker source was read
        srcs = r.get("sources")
        if srcs is not None and not isinstance(srcs, list):
            err.append(f"{i}: sources must be a list of http(s) URLs")
            srcs = None
        if srcs is not None:
            for s in srcs:
                if not is_url(s): err.append(f"{i}: source is not an http(s) URL: {s!r}")
            if len(set(srcs)) != len(srcs): err.append(f"{i}: sources lists the same URL more than once")
        if r.get("verification") == "official" and not srcs:
            err.append(f"{i}: verification is official but sources is empty — list the maker source that was read")
        ou = r.get("official_url")
        if ou is not None and not is_url(ou): err.append(f"{i}: official_url must be an http(s) URL or null")
        check_dev(r, i)
        check_availability(r, i)
        check_interop(r, i)
        check_battery(r, i)
        check_downloads(r, i)
        check_dev_assets(r, i)
        check_launch(r, i)
        # safety & certification fields (issue #30)
        for k in ("safety_standards", "certifications"):
            v = r.get(k)
            if v is None:
                continue
            if not isinstance(v, list) or any(not isinstance(x, str) or not x.strip() for x in v):
                err.append(f"{i}: {k} must be a list of non-empty strings")
        for k in ("safety_pl", "safety_note"):
            v = r.get(k)
            if v is not None and (not isinstance(v, str) or not v.strip()):
                err.append(f"{i}: {k} must be a non-empty string or null")
        ssrc = r.get("safety_source")
        has_safety = any(r.get(k) for k in ("safety_standards", "certifications", "safety_pl", "safety_note"))
        if ssrc is not None:
            if not isinstance(ssrc, str) or not ssrc.startswith(("http://", "https://")):
                err.append(f"{i}: safety_source must be an http(s) URL")
            elif ssrc not in (r.get("sources") or []):
                err.append(f"{i}: safety_source {ssrc} is not listed in sources")
        elif has_safety:
            err.append(f"{i}: safety fields set but safety_source is null")
        # Terrain and mobility (issue #166): numbers in a sane range with the unit in the key name,
        # the stairs vocabulary, a riser only with stairs "yes", and a terrain_source in `sources`.
        for k, (lo, hi) in TERRAIN_NUM.items():
            v = r.get(k)
            if v is None:
                continue
            if isinstance(v, bool) or not isinstance(v, (int, float)):
                err.append(f"{i}: {k} must be a number (the key carries the unit), got {v!r}")
            elif not (lo <= v <= hi):
                err.append(f"{i}: {k}={v} outside the sane range {lo}–{hi}")
        stairs = r.get("stairs")
        if stairs is not None and stairs not in TERRAIN_STAIRS:
            err.append(f"{i}: stairs must be one of {sorted(TERRAIN_STAIRS)}, got {stairs!r}")
        if r.get("stairs_max_riser_mm") is not None and stairs != "yes":
            err.append(f"{i}: stairs_max_riser_mm is set but stairs is {stairs!r} (must be \"yes\")")
        tsrc = r.get("terrain_source")
        if tsrc is not None:
            if not is_url(tsrc):
                err.append(f"{i}: terrain_source must be an http(s) URL")
            elif tsrc not in (r.get("sources") or []):
                err.append(f"{i}: terrain_source {tsrc} is not listed in sources")
            if not any(k in r and r[k] is not None for k in list(TERRAIN_NUM) + ["stairs"]):
                err.append(f"{i}: terrain_source is set but no terrain value is recorded")
        for k in ("name_ko", "manufacturer_ko"):
            if r.get(k) is not None and not (isinstance(r[k], str) and r[k].strip()): err.append(f"{i}: {k} must be a non-empty string")
        if r.get("kr_note") is not None and not (isinstance(r["kr_note"], str) and r["kr_note"].strip()): err.append(f"{i}: kr_note must be a non-empty string")
        dists = r.get("kr_distributors")
        if dists is not None:
            if not isinstance(dists, list): err.append(f"{i}: kr_distributors must be a list")
            else:
                if len(dists) > 6: err.append(f"{i}: kr_distributors has more than 6 entries")
                seen = set()
                for d in dists:
                    if not isinstance(d, dict): err.append(f"{i}: kr_distributors entry must be an object"); continue
                    name = d.get("name")
                    if not (isinstance(name, str) and name.strip()): err.append(f"{i}: kr_distributors entry without name")
                    elif name in seen: err.append(f"{i}: duplicate kr_distributors name {name}")
                    else: seen.add(name)
                    if not (isinstance(d.get("url"), str) and d["url"].startswith("http")): err.append(f"{i}: kr_distributors entry needs an http(s) url ({name})")
                    if d.get("kind") not in KR_KINDS: err.append(f"{i}: kr_distributors kind must be one of {sorted(KR_KINDS)} ({name})")
        if r.get("country") == "South Korea" and not r.get("manufacturer_ko"): warn.append(f"{i}: South Korean record without manufacturer_ko")
        # structured compute (Issue #28): types, precision vocabulary, source must be in sources
        cs = r.get("compute_soc")
        if cs is not None and (not isinstance(cs, str) or not cs.strip()): err.append(f"{i}: compute_soc must be a non-empty string or null")
        ct = r.get("compute_tops")
        if ct is not None and (isinstance(ct, bool) or not isinstance(ct, (int, float)) or ct <= 0): err.append(f"{i}: compute_tops must be a positive number or null")
        cp = r.get("compute_tops_precision")
        if cp is not None and cp not in PRECISIONS: err.append(f"{i}: unknown compute_tops_precision {cp}")
        cm = r.get("compute_memory_gb")
        if cm is not None and (isinstance(cm, bool) or not isinstance(cm, int) or cm <= 0): err.append(f"{i}: compute_memory_gb must be a positive integer or null")
        csrc = r.get("compute_source")
        if csrc is not None and (not isinstance(csrc, str) or not csrc.startswith("http")): err.append(f"{i}: compute_source must be a URL or null")
        if csrc and csrc not in (r.get("sources") or []): err.append(f"{i}: compute_source {csrc} is not listed in sources")
        if (cs or ct or cm) and r.get("onboard_compute") is False: err.append(f"{i}: compute values but onboard_compute is false")
        obs = r.get("price_observations")
        if obs is None: continue
        if not isinstance(obs, list): err.append(f"{i}: price_observations must be a list"); continue
        if r.get("price_usd") is not None or r.get("price_note") is not None:
            err.append(f"{i}: has price_observations and also the legacy price_usd/price_note — keep one")
        if not obs: err.append(f"{i}: price_observations is empty — omit the field instead")
        seen = set()
        for n, o in enumerate(obs):
            at = f"{i}: price_observations[{n}]"
            if not isinstance(o, dict): err.append(f"{at} is not an object"); continue
            d = str(o.get("date", ""))
            if not re.match(r"^\d{4}-\d{2}-\d{2}$", d):
                err.append(f"{at}: date must be YYYY-MM-DD, got {o.get('date')!r}")
            else:
                try:
                    dd = datetime.date.fromisoformat(d)
                    if dd > today: err.append(f"{at}: date {d} is in the future")
                except ValueError:
                    err.append(f"{at}: date {d} is not a real date")
            a = o.get("amount")
            if not isinstance(a, (int, float)) or isinstance(a, bool) or a <= 0:
                err.append(f"{at}: amount must be a positive number, got {a!r}")
            c = o.get("currency")
            if not (isinstance(c, str) and re.match(r"^[A-Z]{3}$", c)):
                err.append(f"{at}: currency must be an ISO 4217 code, got {c!r}")
            elif c not in RATES:
                err.append(f"{at}: no FX rate for {c} in data/fx.json — run scripts/build_fx.py")
            k = o.get("kind")
            if k not in KINDS:
                err.append(f"{at}: kind must be one of {sorted(KINDS)}, got {k!r}")
            s = o.get("source")
            if not (isinstance(s, str) and s.startswith("http")):
                err.append(f"{at}: source must be an http(s) URL")
            elif s not in (r.get("sources") or []):
                err.append(f"{at}: source {s} is not listed in the record's sources")
            if o.get("note") is not None and not isinstance(o.get("note"), str):
                err.append(f"{at}: note must be a string")
            key = (d, a, c, k, s)
            if key in seen: err.append(f"{at}: duplicate observation {key}")
            seen.add(key)
# Product lineage (issue #235) is checked after every record is loaded: existence of linked ids and
# the reciprocal predecessor/successor rule need the whole catalog in view.
for _rid, _r in records.items():
    check_lineage(_r, _rid, records)
# Wikidata linkage (issue #250): optional `wikidata_qid` per robot (format ^Q[0-9]+$, unique per
# robot), maker-level QIDs in data/wikidata_makers.json, the data/wikidata_links.csv export
# (id,qid,maker_qid), the Wikidata URL in each robot's JSON-LD sameAs, the API schema and the
# dataset card. Identifiers only: no spec value is taken from Wikidata.
import build_wikidata  # noqa: E402
err += build_wikidata.check(root)
robots_json = json.load(open(os.path.join(root, "data/robots.json"), encoding="utf-8"))
built = robots_json["robots"]
if len(built) != len(ids): err.append(f"data/robots.json has {len(built)} robots but parts have {len(ids)}: run scripts/merge.py")
# Source archive (issues #167, #263): data/archive.json holds a Wayback Machine snapshot per source URL and
# spec-sheet document, keyed by robot id. It is evidence beside the maker's link and never changes a
# record, so validation checks that it points at real records with https Wayback URLs, and (issue #263)
# that every archived source URL is one the record itself publishes in `sources` or `official_url`.
# The robot page shows an "archived copy" link only for a URL in this sidecar.
import build_archive_links  # noqa: E402
archive_path = os.path.join(root, "data/archive.json")
archive_counts = {}
if not os.path.exists(archive_path):
    err.append("data/archive.json is missing: run python3 scripts/archive_sources.py (it is committed)")
else:
    try: archive = json.load(open(archive_path, encoding="utf-8"))
    except Exception as e: archive = {}; err.append(f"data/archive.json is not valid JSON ({e})")
    if not isinstance(archive.get("_meta"), dict):
        err.append("data/archive.json: no _meta block")
    for rid, entry in archive.items():
        if rid == "_meta": continue
        if rid not in ids:
            err.append(f"data/archive.json: unknown robot id {rid} — run python3 scripts/archive_sources.py")
            continue
        if not isinstance(entry, dict):
            err.append(f"data/archive.json: {rid} must be an object with sources/documents"); continue
        for k in set(entry) - {"sources", "documents"}:
            err.append(f"data/archive.json: {rid} has unknown key {k}")
        archive_counts[rid] = archive_url_count(entry)
        if rid in records:
            err += build_archive_links.entry_problems(rid, entry, records[rid])
        for kind in ("sources", "documents"):
            items = entry.get(kind)
            if items is None: continue
            if not isinstance(items, list): err.append(f"data/archive.json: {rid}.{kind} must be a list"); continue
            seen = set()
            for n, e in enumerate(items):
                at = f"data/archive.json: {rid}.{kind}[{n}]"
                if not isinstance(e, dict): err.append(f"{at} is not an object"); continue
                if set(e) - {"url", "archive_url", "archived_at", "snapshot_status", "checked", "method"}:
                    err.append(f"{at} has unknown keys {sorted(set(e) - {'url', 'archive_url', 'archived_at', 'snapshot_status', 'checked', 'method'})}")
                u = e.get("url")
                if not is_url(u):
                    err.append(f"{at}: url must be an http(s) URL")
                elif not u.startswith("https://"):
                    warn.append(f"{at}: source URL is not https ({u})")
                elif u in seen:
                    err.append(f"{at}: duplicate url {u}")
                else:
                    seen.add(u)
                a = e.get("archive_url")
                if not (isinstance(a, str) and a.startswith("https://web.archive.org/web/")):
                    err.append(f"{at}: archive_url must be an https Wayback URL (https://web.archive.org/web/…)")
                if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(e.get("archived_at") or "")):
                    err.append(f"{at}: archived_at must be YYYY-MM-DD")
                if e.get("checked") is not None and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(e.get("checked"))):
                    err.append(f"{at}: checked must be YYYY-MM-DD")
                if e.get("method") is not None and e.get("method") not in ("available", "saved", "cached"):
                    err.append(f"{at}: method must be available, saved or cached")
# Issue #263: robot.html shows the "archived copy" link beside a source only when data/archive.json
# holds a snapshot for that URL, and its EN/KO labels stay in assets/i18n.js.
robot_arc = open(os.path.join(root, "robot.html"), encoding="utf-8").read()
for needle, why in (('data/archive.json', "reads data/archive.json"),
                    ('t("archived_copy")', "the archived-copy label"),
                    ('ARE[u]?', "shows the archived-copy link only for a URL with a snapshot")):
    if needle not in robot_arc:
        err.append(f"robot.html has no {why} (issue #263: archived copy link)")
arc_i18n = open(os.path.join(root, "assets", "i18n.js"), encoding="utf-8").read()
arc_ko_at = arc_i18n.find("\nko:{")
arc_en, arc_ko = (arc_i18n[:arc_ko_at], arc_i18n[arc_ko_at:]) if arc_ko_at > 0 else (arc_i18n, "")
for k in ("archived_copy", "archived_copy_tip", "archived_note"):
    for lang_label, part in (("EN", arc_en), ("KO", arc_ko)):
        if not re.search(r'(?<![A-Za-z0-9_])' + re.escape(k) + r'\s*:', part):
            err.append(f"assets/i18n.js: no {lang_label} string for {k!r} (issue #263: archived copy link)")
# data/robots.csv is generated from the same parts: it must be present and match them cell for cell.
csv_path = os.path.join(root, "data/robots.csv")
if not os.path.exists(csv_path):
    err.append("data/robots.csv is missing: run scripts/merge.py")
else:
    with open(csv_path, encoding="utf-8", newline="") as fh:
        rows = list(csv.reader(fh))
    expected = [[i] + csv_row(records[i], archive_counts.get(i, 0))[1:] for i in sorted(records)]
    if not rows:
        err.append("data/robots.csv is empty: run scripts/merge.py")
    elif rows[0] != CSV_COLUMNS:
        err.append("data/robots.csv header is out of date: run scripts/merge.py")
    elif rows[1:] != expected:
        bad = next((n for n, (a, b) in enumerate(zip(rows[1:], expected)) if a != b), min(len(rows), len(expected)) - 1)
        err.append(f"data/robots.csv is out of date at row {bad + 2} (id {rows[bad + 1][0] if bad + 1 < len(rows) else '?'}, "
                   f"{len(rows) - 1} rows vs {len(expected)} expected): run scripts/merge.py")
for path in sorted(glob.glob(os.path.join(root, "data/history/*.json"))):
    name = os.path.basename(path)
    try: hist = json.load(open(path, encoding="utf-8"))
    except Exception as e: err.append(f"data/history/{name}: invalid JSON ({e})"); continue
    rid = hist.get("id") or name[:-5]
    if name != f"{rid}.json": err.append(f"data/history/{name}: file name must match its id ({rid}.json)")
    events = hist.get("events")
    if not isinstance(events, list) or not events: err.append(f"data/history/{name}: needs a non-empty events list"); continue
    # a robot dropped from the catalog keeps its history file, ending in a "removed" event
    if rid not in ids and events[-1].get("type") != "removed":
        err.append(f"data/history/{name}: unknown robot id {rid}")
    for e in events:
        if not isinstance(e, dict): err.append(f"data/history/{name}: event is not an object"); continue
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(e.get("date") or "")): err.append(f"data/history/{name}: bad date {e.get('date')!r}")
        if e.get("type") not in ("added", "updated", "removed"): err.append(f"data/history/{name}: bad type {e.get('type')!r}")
        if e.get("type") == "updated" and not e.get("changes"): err.append(f"data/history/{name}: updated event without changes")
        for c in e.get("changes") or []:
            if not isinstance(c, dict) or not c.get("field") or "from" not in c or "to" not in c:
                err.append(f"data/history/{name}: change needs field, from and to ({c!r})")
sys.path.insert(0, os.path.join(root, "scripts"))
import build_feed
from xml.etree import ElementTree
feed_path = os.path.join(root, "feed.xml")
if not os.path.exists(feed_path):
    err.append("feed.xml is missing: run scripts/merge.py (or scripts/build_feed.py)")
else:
    try: ElementTree.parse(feed_path)
    except Exception as e: err.append(f"feed.xml is not valid XML ({e})")
    if open(feed_path, encoding="utf-8").read() != build_feed.build():
        err.append("feed.xml is out of date: run scripts/merge.py (or scripts/build_feed.py)")
# Per-maker and per-category Atom feeds (issue #203): feeds/ holds one feed per maker with a page
# and one per category plus feeds/index.json; every feed must parse as Atom, stay fresh and match a
# fresh build, label unconfirmed records, and be linked from the maker, use and robot pages.
err += build_feed.check(root)
# The re-verification queue must follow the same records and the same check dates.
import build_stale_queue  # noqa: E402
queue_path = os.path.join(root, "data", "stale_queue.json")
if not os.path.exists(queue_path):
    err.append("data/stale_queue.json is missing: run scripts/build_stale_queue.py")
else:
    try: committed_queue = json.load(open(queue_path, encoding="utf-8"))
    except Exception as e: err.append(f"data/stale_queue.json is not valid JSON ({e})")
    else:
        expected_queue = json.loads(json.dumps(build_stale_queue.build(robots_json)))
        if committed_queue != expected_queue:
            err.append("data/stale_queue.json is out of date: run python3 scripts/build_stale_queue.py")
# Link health (issue #162): what each source, image and video URL answered on the last check. The
# file only reports; it must point at real records and use the statuses the queue builder reads.
LINK_STATUS = {"ok", "dead", "blocked", "error", "skipped"}
LINK_FIELDS = {"sources", "image_url", "videos"}
link_path = os.path.join(root, "data", "link_health.json")
if not os.path.exists(link_path):
    err.append("data/link_health.json is missing: run python3 scripts/check_links.py")
else:
    try: health = json.load(open(link_path, encoding="utf-8"))
    except Exception as e: err.append(f"data/link_health.json is not valid JSON ({e})")
    else:
        if not isinstance(health.get("_meta"), dict):
            err.append("data/link_health.json: no _meta block")
        for rid, entries in health.items():
            if rid == "_meta": continue
            if rid not in ids:
                err.append(f"data/link_health.json: unknown robot id {rid} — run python3 scripts/check_links.py")
                continue
            if not isinstance(entries, list):
                err.append(f"data/link_health.json: {rid} must be a list of URL checks"); continue
            for e in entries:
                if not isinstance(e, dict) or not is_url(e.get("url")):
                    err.append(f"data/link_health.json: {rid} entry without an http(s) url"); continue
                if e.get("field") not in LINK_FIELDS:
                    err.append(f"data/link_health.json: {rid} has unknown field {e.get('field')!r}")
                if e.get("status") not in LINK_STATUS:
                    err.append(f"data/link_health.json: {rid} has unknown status {e.get('status')!r}")
                if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(e.get("checked") or "")):
                    err.append(f"data/link_health.json: {rid} entry has no YYYY-MM-DD checked date")
                cf = e.get("consecutive_failures")
                if cf is not None and (isinstance(cf, bool) or not isinstance(cf, int) or cf < 1):
                    err.append(f"data/link_health.json: {rid} consecutive_failures must be a positive integer")
# The generated layer must follow the same records: sitemap.xml and one md/<id>.md per robot.
SITEMAP_NS = "{http://www.sitemaps.org/schemas/sitemap/0.9}"
def robot_ids_in_sitemap(path):
    found = set()
    for url in ElementTree.parse(path).getroot().findall(f"{SITEMAP_NS}url"):
        loc = url.findtext(f"{SITEMAP_NS}loc") or ""
        m = re.search(r"robot\.html\?id=([^&]+)", loc)
        if m: found.add(unquote(m.group(1)))
    return found
def report_set_gap(label, generated, script):
    missing = sorted(set(ids) - generated)
    extra = sorted(generated - set(ids))
    if missing:
        err.append(f"{label} has no entry for {len(missing)} robot(s): {', '.join(missing[:5])}{' …' if len(missing) > 5 else ''} — run python3 scripts/{script}")
    if extra:
        err.append(f"{label} lists {len(extra)} id(s) that are not in data/parts: {', '.join(extra[:5])}{' …' if len(extra) > 5 else ''} — run python3 scripts/{script}")
sitemap_path = os.path.join(root, "sitemap.xml")
if not os.path.exists(sitemap_path):
    err.append("sitemap.xml is missing: run python3 scripts/build_sitemap.py")
else:
    try: report_set_gap("sitemap.xml", robot_ids_in_sitemap(sitemap_path), "build_sitemap.py")
    except Exception as e: err.append(f"sitemap.xml is not valid XML ({e})")
md_dir = os.path.join(root, "md")
if not os.path.isdir(md_dir):
    err.append("md/ is missing: run python3 scripts/build_llms.py")
else:
    report_set_gap("md/", {f[:-3] for f in os.listdir(md_dir) if f.endswith(".md")}, "build_llms.py")
# Use-case landing pages (issue #171): data/usecases.json must be sound — every rule on a
# filterable field, every filter with an equivalent mega-table control, no page with 0 robots —
# and use/<slug>.html plus use/<slug>.ko.html must equal a fresh build, byte for byte.
import build_usecases  # noqa: E402
try:
    uc_cfg = build_usecases.load_config()
except Exception as e:
    err.append(f"data/usecases.json: missing or invalid ({e})")
    uc_cfg = None
if uc_cfg is not None:
    uc_robots = list(records.values())
    try:
        uc_strings, uc_value_ko = build_usecases.load_strings()
    except Exception as e:
        uc_strings = uc_value_ko = None
        err.append(f"assets/i18n.js: could not read the use-case strings ({e})")
    err += build_usecases.check_config(uc_cfg, uc_robots, uc_strings)
    uc_ok = not any(e.startswith("data/usecases.json") for e in err)
    uc_meta = {"updated": robots_json["meta"].get("updated")}
    sitemap_text = open(sitemap_path, encoding="utf-8").read() if os.path.exists(sitemap_path) else ""
    llms_path = os.path.join(root, "llms.txt")
    llms_text = open(llms_path, encoding="utf-8").read() if os.path.exists(llms_path) else ""
    for uc in uc_cfg.get("usecases") or []:
        if not isinstance(uc, dict) or not isinstance(uc.get("slug"), str):
            continue
        if not build_usecases.matched(uc_robots, uc):
            err.append(f"data/usecases.json {uc['slug']!r}: the rule matches 0 robots")
        for lang in ("en", "ko"):
            name = build_usecases.page_file(uc["slug"], lang)
            path = os.path.join(root, "use", name)
            if not os.path.exists(path):
                err.append(f"use/{name} is missing: run python3 scripts/build_usecases.py")
            elif uc_ok and uc_strings is not None:
                try:
                    want = build_usecases.render_page(uc, lang, uc_robots, uc_meta, uc_strings, uc_value_ko)
                except Exception as e:
                    err.append(f"use/{name} could not be rebuilt from the config ({e})")
                else:
                    if open(path, encoding="utf-8").read() != want:
                        err.append(f"use/{name} does not match data/usecases.json and data/robots.json: "
                                   f"run python3 scripts/build_usecases.py")
            if ("use/" + name) not in sitemap_text:
                err.append(f"sitemap.xml does not list use/{name}: run python3 scripts/build_sitemap.py")
            if ("use/" + name) not in llms_text:
                err.append(f"llms.txt does not list use/{name}: run python3 scripts/build_llms.py")
    for lang in ("en", "ko"):
        name = "index" + (".ko" if lang == "ko" else "") + ".html"
        path = os.path.join(root, "use", name)
        if not os.path.exists(path):
            err.append(f"use/{name} is missing: run python3 scripts/build_usecases.py")
        elif uc_ok and uc_strings is not None:
            try:
                want = build_usecases.render_index(lang, uc_cfg, uc_robots, uc_meta, uc_strings, uc_value_ko)
            except Exception as e:
                err.append(f"use/{name} could not be rebuilt from the config ({e})")
            else:
                if open(path, encoding="utf-8").read() != want:
                    err.append(f"use/{name} does not match data/usecases.json: run python3 scripts/build_usecases.py")
        if ("use/" + name) not in sitemap_text:
            err.append(f"sitemap.xml does not list use/{name}: run python3 scripts/build_sitemap.py")
# Pipeline view (issue #175): pipeline.html groups the Announced / Prototype / Pre-order records by
# the release year the record itself states. The page is hand-written code, not a generated file, so
# this checks that it exists with the house head (GTM snippet, meta description, canonical), is linked
# from the nav, listed in sitemap.xml and llms.txt, and that every string it uses exists in both
# languages — and, on the data side, that the statuses it groups on are statuses with at least one
# record each, so the view cannot silently go empty when the data changes, and that no grouped record
# carries a release_year that is not a year.
PIPE_PAGE = os.path.join(root, "pipeline.html")
PIPE_JS = os.path.join(root, "assets", "pipeline.js")
if not os.path.exists(PIPE_PAGE):
    err.append("pipeline.html is missing (issue #175)")
else:
    page_text = open(PIPE_PAGE, encoding="utf-8").read()
    for needle, why in (("GTM-N5QZLXVX", "the GTM snippet"), ('<meta name="description"', "a meta description"),
                        ('rel="canonical"', "a canonical link"), ("assets/pipeline.js", "the pipeline logic"),
                        ("assets/i18n.js", "the string table"), ('nav("pipeline.html")', "the shared nav")):
        if needle not in page_text:
            err.append(f"pipeline.html has no {why}")
    if '["pipeline.html","nav_pipeline"]' not in open(os.path.join(root, "assets", "app.js"), encoding="utf-8").read():
        err.append("assets/app.js: the nav does not link pipeline.html with nav_pipeline")
    for path, label in ((sitemap_path, "sitemap.xml"), (os.path.join(root, "llms.txt"), "llms.txt")):
        if os.path.exists(path) and "pipeline.html" not in open(path, encoding="utf-8").read():
            err.append(f"{label} does not list pipeline.html: {'run python3 scripts/build_sitemap.py' if label == 'sitemap.xml' else 'run python3 scripts/build_llms.py'}")
    if not os.path.exists(PIPE_JS):
        err.append("assets/pipeline.js is missing (issue #175)")
    else:
        js = open(PIPE_JS, encoding="utf-8").read()
        def js_list(name):
            m = re.search(name + r"\s*=\s*\[([^\]]*)\]", js)
            return re.findall(r'"([^"]+)"', m.group(1)) if m else []
        def js_map(name):
            m = re.search(name + r"\s*=\s*\{([^}]*)\}", js)
            return dict(re.findall(r'"([^"]+)"\s*:\s*"([^"]+)"', m.group(1))) if m else {}
        pl_status, pl_alias = js_list("PL_STATUS"), js_map("PL_ALIAS")
        if pl_status != ["Announced", "Prototype", "Pre-order"]:
            err.append(f"assets/pipeline.js: PL_STATUS must be the schema values Announced, Prototype, Pre-order, got {pl_status}")
        for s in pl_status:
            if not any(r.get("status") == s for r in records.values()):
                err.append(f"assets/pipeline.js: status {s!r} matches no record — update PL_STATUS to the statuses the data uses (an empty group is a broken view)")
        for rid, r in records.items():
            if r.get("status") in set(pl_status) | set(pl_alias):
                y = r.get("release_year")
                if y is not None and (isinstance(y, bool) or not isinstance(y, int) or not (1990 <= y <= 2100)):
                    err.append(f"{rid}: release_year {y!r} is not a year, so the pipeline view cannot group it")
    # Every string the page uses has to exist in EN and KO (AGENTS.md 4). The blocks are read from
    # assets/i18n.js directly, so a missing KO string fails here and not on the live page.
    i18n_text = open(os.path.join(root, "assets", "i18n.js"), encoding="utf-8").read()
    ko_at = i18n_text.find("\nko:{")
    en_text, ko_text = (i18n_text[:ko_at], i18n_text[ko_at:]) if ko_at > 0 else (i18n_text, "")
    used = set(re.findall(r'data-i18n="([A-Za-z0-9_]+)"', page_text)) | set(re.findall(r't\("([A-Za-z0-9_]+)"', page_text))
    used |= set(re.findall(r'"((?:pl|kind)_[a-z0-9_]+)"', page_text))
    for k in sorted(used):
        pat = r'(?<![A-Za-z0-9_])' + re.escape(k) + r'\s*:'
        if not re.search(pat, en_text):
            err.append(f"assets/i18n.js: no EN string for {k!r}, which pipeline.html uses")
        if not re.search(pat, ko_text):
            err.append(f"assets/i18n.js: no KO string for {k!r}, which pipeline.html uses")
# Maker profile pages (issue #174): one page per maker with at least two models and the two index
# pages, all generated by scripts/build_makers.py. Each page must equal a fresh build, the page set
# must match the makers in the data (no stale or missing file), and sitemap.xml and llms.txt must
# list every page. The i18n table must carry the maker keys in both languages.
import build_makers  # noqa: E402
try:
    mk_strings, mk_value_ko = build_usecases.load_strings()
except Exception as e:
    mk_strings = mk_value_ko = None
    err.append(f"assets/i18n.js: could not read the maker strings ({e})")
mk_entries = build_makers.maker_entries(list(records.values()))
if mk_strings is not None:
    err += build_makers.check(list(records.values()), mk_strings)
mk_ok = not any(e.startswith(("maker ", "assets/i18n.js: keys")) for e in err)
mk_meta = {"updated": robots_json["meta"].get("updated")}
mk_dir = os.path.join(root, "maker")
expected_files = set()
for e in mk_entries:
    if not e["slug"]:
        continue
    for lang in ("en", "ko"):
        name = build_makers.page_file(e["slug"], lang)
        expected_files.add(name)
        path = os.path.join(mk_dir, name)
        if not os.path.exists(path):
            err.append(f"maker/{name} is missing: run python3 scripts/build_makers.py")
        elif mk_ok and mk_strings is not None:
            try:
                want = build_makers.render_page(e, mk_entries, mk_meta, mk_strings, mk_value_ko, lang)
            except Exception as ex:
                err.append(f"maker/{name} could not be rebuilt from data/robots.json ({ex})")
            else:
                if open(path, encoding="utf-8").read() != want:
                    err.append(f"maker/{name} does not match data/robots.json: run python3 scripts/build_makers.py")
        if ("maker/" + name) not in sitemap_text:
            err.append(f"sitemap.xml does not list maker/{name}: run python3 scripts/build_sitemap.py")
        if ("maker/" + name) not in llms_text:
            err.append(f"llms.txt does not list maker/{name}: run python3 scripts/build_llms.py")
for lang in ("en", "ko"):
    name = "index" + (".ko" if lang == "ko" else "") + ".html"
    expected_files.add(name)
    path = os.path.join(mk_dir, name)
    if not os.path.exists(path):
        err.append(f"maker/{name} is missing: run python3 scripts/build_makers.py")
    elif mk_ok and mk_strings is not None:
        try:
            want = build_makers.render_index(lang, mk_entries, mk_meta, mk_strings, mk_value_ko)
        except Exception as ex:
            err.append(f"maker/{name} could not be rebuilt ({ex})")
        else:
            if open(path, encoding="utf-8").read() != want:
                err.append(f"maker/{name} does not match data/robots.json: run python3 scripts/build_makers.py")
    if ("maker/" + name) not in sitemap_text:
        err.append(f"sitemap.xml does not list maker/{name}: run python3 scripts/build_sitemap.py")
if os.path.isdir(mk_dir):
    stale = sorted(f for f in os.listdir(mk_dir) if f.endswith(".html") and f not in expected_files)
    if stale:
        err.append(f"maker/ holds {len(stale)} page(s) no maker has any more: {', '.join(stale[:5])}"
                   f" — run python3 scripts/build_makers.py")
# Spec glossary (issue #179): data/glossary.json must give every key in data/spec_keys.json an EN and
# a KO entry, and the two generated pages must equal a fresh build, sit in sitemap.xml and llms.txt,
# carry the house head (GTM snippet, meta description, canonical) and be linked from the nav. The
# record fields the page defines must be the same list robot.html links, so a label cannot point at
# an anchor the page does not have.
import build_glossary  # noqa: E402
# The use-case block above defines these only when data/usecases.json loads, so read the files here
# when it did not.
gl_sitemap_text = globals().get("sitemap_text") or (open(sitemap_path, encoding="utf-8").read()
                                                   if os.path.exists(sitemap_path) else "")
gl_llms_path = os.path.join(root, "llms.txt")
gl_llms_text = globals().get("llms_text") or (open(gl_llms_path, encoding="utf-8").read()
                                             if os.path.exists(gl_llms_path) else "")
gl_ok = True
try:
    gl_sk = json.load(open(os.path.join(root, "data", "spec_keys.json"), encoding="utf-8"))
    gl_data = json.load(open(os.path.join(root, "data", "glossary.json"), encoding="utf-8"))
except Exception as e:
    err.append(f"data/glossary.json: missing or invalid ({e})")
    gl_ok = False
    gl_sk = gl_data = None
if gl_ok:
    try:
        gl_strings, gl_value_ko = build_usecases.load_strings()
    except Exception as e:
        gl_strings = gl_value_ko = None
        err.append(f"assets/i18n.js: could not read the glossary strings ({e})")
    err += build_glossary.check(gl_sk, gl_data, gl_strings)
    gl_ok = not any(e.startswith("data/glossary.json") or e.startswith("assets/i18n.js: en is missing gl_")
                    for e in err)
    gl_meta = {"updated": robots_json["meta"].get("updated")}
    try:
        gl_group_ko = build_glossary.group_labels(gl_strings or {"en": {}, "ko": {}})
    except Exception as e:
        gl_group_ko = {}
        err.append(f"assets/specs-i18n.js: could not read the group names ({e})")
    for lang in ("en", "ko"):
        name = build_glossary.page_file(lang)
        path = os.path.join(root, name)
        if not os.path.exists(path):
            err.append(f"{name} is missing: run python3 scripts/build_glossary.py")
            continue
        page = open(path, encoding="utf-8").read()
        for needle, why in (("GTM-N5QZLXVX", "the GTM snippet"), ('<meta name="description"', "a meta description"),
                            ('rel="canonical"', "a canonical link"), ("assets/glossary.js", "the search script"),
                            ('nav("glossary.html")', "the shared nav"), ('<script src="assets/i18n.js">', "the string table")):
            if needle not in page:
                err.append(f"{name} has no {why}")
        if gl_ok and gl_strings is not None:
            try:
                want = build_glossary.render_page(lang, gl_sk, gl_data, gl_meta, gl_strings, gl_value_ko, gl_group_ko)
            except Exception as e:
                err.append(f"{name} could not be rebuilt from data/glossary.json ({e})")
            else:
                if page != want:
                    err.append(f"{name} does not match data/glossary.json and data/spec_keys.json: "
                               f"run python3 scripts/build_glossary.py")
        if name not in gl_sitemap_text:
            err.append(f"sitemap.xml does not list {name}: run python3 scripts/build_sitemap.py")
        if name not in gl_llms_text:
            err.append(f"llms.txt does not list {name}: run python3 scripts/build_llms.py")
    app_js = open(os.path.join(root, "assets", "app.js"), encoding="utf-8").read()
    if '["glossary.html","nav_glossary"]' not in app_js:
        err.append("assets/app.js: the nav does not link glossary.html with nav_glossary")
    robot_page = open(os.path.join(root, "robot.html"), encoding="utf-8").read()
    m = re.search(r"const GLF=new Set\(\[([^\]]*)\]\)", robot_page)
    linked = re.findall(r'"([a-z0-9_]+)"', m.group(1)) if m else []
    if not m:
        err.append("robot.html: no GLF field list, so spec and field labels do not link to the glossary")
    elif linked != [f for f, _, _ in build_glossary.FIELDS]:
        err.append("robot.html: GLF and scripts/build_glossary.py FIELDS differ — the labels a robot page "
                   "links and the entries the glossary defines must be the same list")
    if 'href="${glHref(' not in robot_page:
        err.append("robot.html: spec labels are not linked through glHref()")
# Accessibility and i18n QA (issue #182): scripts/check_a11y.py reads every page. Its rules 1-2 (a page
# that declares the wrong language, a broken hreflang pair, an image without alt text, a head that lost
# the GTM snippet or the meta description) are errors and fail this run, so the validate job that
# already runs on every PR enforces them; rules 3-4 (keyboard, contrast) are warnings the script prints
# itself and never block.
import check_a11y  # noqa: E402
err += [f'{f["page"]}: {f["message"]}' for f in check_a11y.scan(root) if f["level"] == "error"]

# Structured data (issue #183): every JSON-LD block on every page must parse and name an @type, and
# must pass the structural checks in scripts/build_jsonld.py (absolute URLs, ListItem positions in
# order, an additionalProperty only with a value, no offers/price/rating/score/ranking). The Product
# file in jsonld/ for every robot and the Dataset block in index.html and data.html must equal a
# fresh build, index.html and data.html must keep the GTM snippet and their meta description beside
# the block, every maker page must carry an Organization and an ItemList, and robot.html must load
# the built file rather than composing a block of its own.
import build_jsonld  # noqa: E402
sd_strings = mk_strings
if sd_strings is None:
    try:
        sd_strings = build_usecases.load_strings()[0]
    except Exception as e:
        sd_strings = None
        err.append(f"assets/i18n.js: could not read the JSON-LD strings ({e})")
if sd_strings is not None:
    err += build_jsonld.check(built, robots_json["meta"], sd_strings)
    for page in build_jsonld.DATASET_PAGES:
        path = os.path.join(root, page)
        if not os.path.exists(path):
            err.append(f"{page} is missing")
            continue
        text = open(path, encoding="utf-8").read()
        for needle, why in (("GTM-N5QZLXVX", "the GTM snippet"), ('<meta name="description"', "a meta description"),
                            ('rel="canonical"', "a canonical link")):
            if needle not in text:
                err.append(f"{page} has no {why}")
        if build_jsonld.BEGIN not in text:
            err.append(f"{page} has no Dataset block: run python3 scripts/build_jsonld.py")
            continue
        block = build_jsonld.dataset_block(
            build_jsonld.dataset_node(built, robots_json["meta"], sd_strings, page))
        if build_jsonld.with_dataset(text, block) != text:
            err.append(f"{page}: the Dataset block is out of date: run python3 scripts/build_jsonld.py")
# Every block on every page, read from the file as committed.
sd_files = [os.path.join(root, f) for f in sorted(os.listdir(root)) if f.endswith(".html")]
for sub in ("maker", "use"):
    sd_files += sorted(glob.glob(os.path.join(root, sub, "*.html")))
sd_types = {}
for path in sd_files:
    rel = os.path.relpath(path, root).replace(os.sep, "/")
    text = open(path, encoding="utf-8").read()
    kinds = []
    for n, raw in enumerate(re.findall(r'<script type="application/ld\+json"[^>]*>(.*?)</script>', text, re.S)):
        try:
            node = json.loads(raw)
        except Exception as e:
            err.append(f"{rel}: JSON-LD block {n + 1} is not valid JSON ({e})")
            continue
        err += build_jsonld.validate_node(node, f"{rel} block {n + 1}")
        kinds.append(node.get("@type"))
    if kinds:
        sd_types[rel] = kinds
for page in build_jsonld.DATASET_PAGES:
    if page in sd_types and "Dataset" not in sd_types[page]:
        err.append(f"{page}: the JSON-LD block is not a Dataset")
for rel, kinds in sd_types.items():
    if rel.startswith("maker/") and os.path.basename(rel) not in ("index.html", "index.ko.html"):
        for need in ("Organization", "ItemList"):
            if need not in kinds:
                err.append(f"{rel} has no {need} block: run python3 scripts/build_makers.py")
sd_robot_page = open(os.path.join(root, "robot.html"), encoding="utf-8").read()
if "loadJsonLd(" not in sd_robot_page:
    err.append("robot.html does not load the built JSON-LD (jsonld/<id>.json through assets/structured-data.js)")
sd_dir = os.path.join(root, "jsonld")
if not os.path.isdir(sd_dir):
    err.append("jsonld/ is missing: run python3 scripts/build_jsonld.py")
else:
    report_set_gap("jsonld/", {f[:-5] for f in os.listdir(sd_dir) if f.endswith(".json")}, "build_jsonld.py")
    for rid in sorted(ids):
        path = os.path.join(sd_dir, rid + ".json")
        if not os.path.exists(path):
            continue
        raw = open(path, encoding="utf-8").read()
        try:
            err += build_jsonld.validate_node(json.loads(raw), f"jsonld/{rid}.json")
        except Exception as e:
            err.append(f"jsonld/{rid}.json is not valid JSON ({e})")
            continue
        if raw != build_jsonld.dumps(build_jsonld.robot_node(records[rid])) + "\n":
            err.append(f"jsonld/{rid}.json does not match data/robots.json: run python3 scripts/build_jsonld.py")
# Static JSON API (issue #197, #239): data/api/ is generated by scripts/build_api.py from data/robots.json
# and data/specs/*.json (scripts/merge.py calls it on every build). Every file must equal a fresh
# build, the file set must match the data (no missing, stale or orphan maker / category / page /
# field file), counts and ids must agree with data/robots.json, a paged category's pages must add
# up to its index count and ids, each file must stay under ~1 MB (pages ~600 KB or less), and
# data.html and llms.txt must link the endpoints with EN/KO strings.
import build_api  # noqa: E402
err += build_api.check(root)
# Parquet export and Hugging Face dataset card (issue #202): data/export/*.parquet are built by
# scripts/build_parquet.py from data/robots.json and data/specs/*.json (scripts/merge.py calls it on
# every build). The check reads the Parquet footer without PyArrow, so CI keeps working without the
# build-only package: data/export/robots.parquet's row count must equal data/robots.json's count,
# robot_specs.parquet's row count must equal the non-empty spec rows, the columns and metadata must
# be the ones the build writes, and the dataset card, data.html, llms.txt and i18n strings must
# link and name the export in EN and KO.
import build_parquet  # noqa: E402
err += build_parquet.check(root)
# Recent changes pages (issue #213): changes.html and changes.ko.html are built by
# scripts/build_changes.py from data/history only. Both must equal a fresh build, carry the GTM
# snippet, meta description, canonical and EN/KO alternates, be listed in sitemap.xml and llms.txt,
# be linked from the shared footer, and state the current data version and 12-week window (a page
# left on an older data version fails the freshness check).
import build_changes  # noqa: E402
err += build_changes.check(root)
# Launch calendar (issue #259): launches.html / launches.ko.html, data/launches.ics, the per-robot
# data/launches/<id>.ics files and launches.xml are built by scripts/build_launches.py from
# data/robots.json and assets/i18n.js. Every artifact must equal a fresh build, the ICS must parse
# as RFC 5545 (CRLF, folded lines, VCALENDAR/VEVENT with UID, DTSTAMP, DTSTART, DTEND, SUMMARY),
# the Atom feed must parse with one entry per listed robot, both pages must carry the house head
# and the EN/KO alternates, be listed in sitemap.xml and llms.txt and be linked from the nav, and
# every launch string must exist in EN and KO.
import build_launches  # noqa: E402
err += build_launches.check(root)
# Print-ready spec sheet (issue #240): robot.html adds a "Print / save as PDF" button and a print-only
# spec sheet (#printSheet) built by assets/print.js, shown by the @media print rules (and the ?print=1
# view) in assets/style.css. Every string the sheet uses must exist in EN and KO, the group order
# must match the glossary (scripts/build_glossary.py GROUPS), the head keeps the GTM snippet, meta
# description and UTF-8 charset, and no pre-rendered PDF is shipped.
PRINT_JS = os.path.join(root, "assets", "print.js")
PRINT_I18N = ["print_btn", "print_doc_label", "print_field", "print_value", "print_source",
              "print_photo_credit", "print_catalog_url", "print_last_verified",
              "print_last_verified_none", "print_spec_checked", "print_license", "print_note",
              "print_no_values"]
print_js = open(PRINT_JS, encoding="utf-8").read() if os.path.exists(PRINT_JS) else ""
print_page = open(os.path.join(root, "robot.html"), encoding="utf-8").read()
print_css = open(os.path.join(root, "assets", "style.css"), encoding="utf-8").read()
print_i18n = open(os.path.join(root, "assets", "i18n.js"), encoding="utf-8").read()
pi_ko = print_i18n.find("\nko:{")
pi_en, pi_ko_txt = (print_i18n[:pi_ko], print_i18n[pi_ko:]) if pi_ko > 0 else (print_i18n, "")
if not print_js:
    err.append("assets/print.js is missing (issue #240: print-ready spec sheet)")
else:
    pm = re.search(r"const PS_GROUPS=\[([^\]]*)\]", print_js)
    pg = re.findall(r'"([^"]+)"', pm.group(1)) if pm else []
    if not pm:
        err.append("assets/print.js: no PS_GROUPS list, so the print sheet does not follow the glossary group order")
    elif pg != build_glossary.GROUPS:
        err.append("assets/print.js: PS_GROUPS and scripts/build_glossary.py GROUPS differ — "
                   "the print sheet groups must match the glossary")
    if "function printSheetHTML(" not in print_js:
        err.append("assets/print.js: no printSheetHTML(), so the robot page cannot build the sheet")
    pused = set(re.findall(r't\("([A-Za-z0-9_]+)"(?!\s*\+)', print_js)) | set(PRINT_I18N)
    for k in sorted(pused):
        pat = r'(?<![A-Za-z0-9_])' + re.escape(k) + r'\s*:'
        if not re.search(pat, pi_en):
            err.append(f"assets/i18n.js: no EN string for {k!r}, which the print sheet uses")
        if not re.search(pat, pi_ko_txt):
            err.append(f"assets/i18n.js: no KO string for {k!r}, which the print sheet uses")
for needle, why in (("assets/print.js", "the print sheet script"),
                    ('id="printBtn"', "the Print / save as PDF button"),
                    ('t("print_btn")', "the button label"),
                    ('id="printSheet"', "the print sheet container"),
                    ("printSheetHTML(", "the print sheet builder call"),
                    ('QS.get("print")', "the ?print=1 view switch"),
                    ("classList.add(\"printview\")", "the ?print=1 view class"),
                    ("window.print()", "the print dialog call"),
                    ("GTM-N5QZLXVX", "the GTM snippet"),
                    ('<meta name="description"', "a meta description"),
                    ('<meta charset="utf-8">', "the UTF-8 charset")):
    if needle not in print_page:
        err.append(f"robot.html has no {why} (issue #240 print sheet)")
for needle, why in (("@media print", "a print stylesheet"),
                    ("@page", "an @page size rule"),
                    ("header.top", "a rule that hides the top navigation in print"),
                    (".noprint", "a rule that hides buttons and controls in print"),
                    ("html.printview", "the ?print=1 view rules"),
                    ("data-theme=dark", "a rule that clears dark mode in print"),
                    ("Noto Sans KR", "a Korean font fallback for print")):
    if needle not in print_css:
        err.append(f"assets/style.css has no {why} (issue #240 print sheet)")
print_pdfs = []
for dp, dns, fns in os.walk(root):
    dns[:] = [d for d in dns if not d.startswith(".")]
    for fn in fns:
        if fn.lower().endswith(".pdf"):
            print_pdfs.append(os.path.relpath(os.path.join(dp, fn), root).replace(os.sep, "/"))
if print_pdfs:
    err.append("pre-rendered PDF files are not part of the print sheet (issue #240): "
               + ", ".join(print_pdfs[:5]))
# Optional unit lint (issue #236): `python3 scripts/validate.py --lint-units` prints the warning count.
# Off by default and advisory only — it never adds to `err` and changes nothing when the flag is absent.
if "--lint-units" in sys.argv:
    import lint_units  # noqa: E402
    print(lint_units.summary_line(lint_units.build_report(root)))
# Community corrections (issue #241): GitHub Issue Forms under .github/ISSUE_TEMPLATE/. The three
# data forms ("Correct a spec", "Add a robot", "Maker update") must exist, be bilingual EN/KO, open
# with status:ready and type:data, require an official maker source URL, and collect no personal
# contact fields. The robot page's "Report an error / suggest a fix" link must open correction.yml
# with the robot id prefilled as robot=<id>, matching the form field id.
CORR_DIR = os.path.join(root, ".github", "ISSUE_TEMPLATE")
CORR_FORMS = {
    "correction.yml": (["robot", "field", "current_value", "proposed_value", "source_url"],
                       ["robot", "field", "current_value", "proposed_value", "source_url"]),
    "new_robot.yml": (["name", "maker", "category", "official_url"],
                      ["name", "maker", "category", "official_url"]),
    "maker_update.yml": (["maker", "robot", "update_type", "current_value", "proposed_value", "source_url"],
                         ["maker", "robot", "source_url"]),
}
def _issue_form_fields(text):
    fields = {}
    for part in re.split(r"(?m)^  - type:\s*", text)[1:]:
        tm = re.match(r"([a-z]+)", part)
        im = re.search(r"(?m)^\s{4}id:\s*[\"']?([A-Za-z0-9_-]+)", part)
        if not im:
            continue
        fields[im.group(1)] = (tm.group(1) if tm else "", bool(re.search(r"(?m)^\s+required:\s*true\b", part)))
    return fields
for fname, (want_fields, want_required) in CORR_FORMS.items():
    fpath = os.path.join(CORR_DIR, fname)
    if not os.path.exists(fpath):
        err.append(f".github/ISSUE_TEMPLATE/{fname} is missing (issue #241)")
        continue
    ftxt = open(fpath, encoding="utf-8").read()
    for key in ("name", "description", "title", "labels", "body"):
        if not re.search(r"(?m)^" + key + r":", ftxt):
            err.append(f".github/ISSUE_TEMPLATE/{fname}: missing top-level {key!r} (issue #241)")
    lm = re.search(r"(?m)^labels:\s*\[(.*?)\]", ftxt)
    flabels = set(re.findall(r"[A-Za-z0-9:_.-]+", lm.group(1))) if lm else set()
    for lab in ("status:ready", "type:data"):
        if lab not in flabels:
            err.append(f".github/ISSUE_TEMPLATE/{fname}: labels must include {lab!r} (issue #241)")
    for key in ("name", "description"):
        km = re.search(r"(?m)^" + key + r":\s*(.+)$", ftxt)
        if not km or " / " not in km.group(1) or not re.search(r"[가-힣]", km.group(1)) or not re.search(r"[A-Za-z]", km.group(1)):
            err.append(f".github/ISSUE_TEMPLATE/{fname}: {key} must be bilingual EN / KO (issue #241)")
    ffields = _issue_form_fields(ftxt)
    for fid in want_fields:
        if fid not in ffields:
            err.append(f".github/ISSUE_TEMPLATE/{fname}: no field with id {fid!r} (issue #241)")
    for fid in want_required:
        if fid in ffields and not ffields[fid][1]:
            err.append(f".github/ISSUE_TEMPLATE/{fname}: field {fid!r} must set required: true (issue #241)")
    if not any(fid in ffields and ffields[fid][1] for fid in ("source_url", "official_url")):
        err.append(f".github/ISSUE_TEMPLATE/{fname}: a required official source URL field is missing (issue #241)")
    for fid in sorted(ffields):
        if fid in {"email", "e-mail", "phone", "tel", "contact", "full_name"}:
            err.append(f".github/ISSUE_TEMPLATE/{fname}: personal-data field {fid!r} is not allowed (issue #241)")
corr_cfg = os.path.join(CORR_DIR, "config.yml")
if not os.path.exists(corr_cfg) or "blank_issues_enabled: false" not in open(corr_cfg, encoding="utf-8").read():
    err.append(".github/ISSUE_TEMPLATE/config.yml must keep blank_issues_enabled: false (issue #241)")
corr_page = os.path.join(root, "robot.html")
if not os.path.exists(corr_page):
    err.append("robot.html is missing (issue #241)")
else:
    ct = open(corr_page, encoding="utf-8").read()
    if "template=correction.yml" not in ct or "&robot=" not in ct or 't("report_issue")' not in ct:
        err.append("robot.html: the Report an error / suggest a fix link must open correction.yml with robot=<id> prefilled (issue #241)")
    for needle, why in (("GTM-N5QZLXVX", "the GTM snippet"), ('<meta name="description"', "a meta description")):
        if needle not in ct:
            err.append(f"robot.html has no {why} (issue #241)")
    i18n_txt = open(os.path.join(root, "assets", "i18n.js"), encoding="utf-8").read()
    k_at = i18n_txt.find("\nko:{")
    en_part, ko_part = (i18n_txt[:k_at], i18n_txt[k_at:]) if k_at > 0 else (i18n_txt, "")
    for part, lang in ((en_part, "EN"), (ko_part, "KO")):
        if not re.search(r'(?<![A-Za-z0-9_])report_issue\s*:', part):
            err.append(f"assets/i18n.js: no {lang} string for 'report_issue', which robot.html uses (issue #241)")
# Use-case presets (issue #251): data/presets.json is a list of named filter bundles that table.html
# and index.html both apply (the same ?preset=<slug>, the same controls). Every filter must name a
# field the catalog stores from a maker source and both pages already filter on — the whitelist is
# PRESET_FIELDS in assets/presets.js, whose requirement minima must exist in assets/reqfilter.js
# REQ_FIELDS — an op its kind allows and a value the data holds; each filter and each preset must
# match at least one robot. Every preset needs a name and a one-line description in assets/i18n.js
# in EN and KO with no score, ranking or recommendation wording, and both pages keep the preset
# container, the script, the controls a preset sets, the GTM snippet and the meta description.
PRESETS_JSON = os.path.join(root, "data", "presets.json")
PRESETS_JS = os.path.join(root, "assets", "presets.js")
PRESET_KINDS = {"text": ["eq"], "verify": ["eq"], "num": ["gte"], "ip": ["ip_at_least"], "price": ["price_max_usd"]}
PRESET_I18N = ["preset_title", "preset_title_t", "preset_active", "preset_clear", "preset_clear_t",
               "preset_remove", "preset_cond_eq", "preset_cond_gte", "preset_cond_price",
               "preset_cond_unknown", "preset_match_n", "preset_unknown_n", "preset_unknown_t",
               "preset_note_unknown", "preset_note_included"]
PRESET_BANNED = re.compile(r"\b(best|top|rank|ranked|ranking|score|scored|recommend|recommended|recommendation)\b", re.I)

def _preset_fields(src):
    m = re.search(r"const PRESET_FIELDS\s*=\s*\{(.*?)\n\};", src, re.S)
    if not m:
        return None
    out = {}
    for fm in re.finditer(r"(?:^|[\s,{])([a-z][a-z0-9_]*)\s*:\s*\{([^}]*)\}", m.group(1)):
        name, body = fm.group(1), fm.group(2)
        om = re.search(r"ops\s*:\s*\[([^\]]*)\]", body)
        spec = {"ops": re.findall(r'"([^"]+)"', om.group(1)) if om else []}
        for key in ("kind", "label", "unit", "req", "value", "param"):
            km = re.search(r"\b" + key + r'\s*:\s*"([^"]*)"', body)
            if km:
                spec[key] = km.group(1)
        out[name] = spec
    return out

preset_pages = {}
for pname in ("table.html", "index.html"):
    pp = os.path.join(root, pname)
    ptxt = open(pp, encoding="utf-8").read() if os.path.exists(pp) else ""
    preset_pages[pname] = ptxt
    if not ptxt:
        err.append(f"{pname} is missing (issue #251: use-case presets)")
        continue
    for needle, why in (('id="presets"', "the preset container (#presets)"),
                        ("assets/presets.js", "the presets script (assets/presets.js)"),
                        ("initPresets(", "the initPresets() call"),
                        ("assets/reqfilter.js", "the shared requirement-minimum bar (assets/reqfilter.js)"),
                        ("GTM-N5QZLXVX", "the GTM snippet"), ('<meta name="description"', "a meta description")):
        if needle not in ptxt:
            err.append(f"{pname}: no {why} (issue #251)")
for fid, pname in (("cat", "table.html"), ("chips", "index.html"), ("status", "table.html"), ("status", "index.html"),
                   ("ver", "table.html"), ("ver", "index.html"), ("pmax", "table.html"), ("pmax", "index.html")):
    if f'id="{fid}"' not in preset_pages.get(pname, ""):
        err.append(f"{pname}: no control id={fid!r}, which a use-case preset sets (issue #251)")
if "assets/price.js" not in preset_pages.get("index.html", ""):
    err.append("index.html: does not load assets/price.js, so the price preset filter (usdPrice) cannot run (issue #251)")
rf_path = os.path.join(root, "assets", "reqfilter.js")
rf_src = open(rf_path, encoding="utf-8").read() if os.path.exists(rf_path) else ""
rm = re.search(r"const REQ_FIELDS=\[(.*?)\];", rf_src, re.S)
req_map = {k: f for k, f in re.findall(r'\["([a-z_]+)","([a-z_]+)"', rm.group(1))} if rm else {}
if "function set(values)" not in rf_src or "return {state:S,match,active,note,set}" not in rf_src:
    err.append("assets/reqfilter.js: no set(values) writer for the use-case presets (issue #251)")
preset_strings = None
try:
    preset_strings, _preset_vko = build_usecases.load_strings()
except Exception as e:
    err.append(f"assets/i18n.js: could not read the preset strings ({e})")
pf = {}
if not os.path.exists(PRESETS_JS):
    err.append("assets/presets.js is missing (issue #251: use-case presets)")
else:
    pjs = open(PRESETS_JS, encoding="utf-8").read()
    pf = _preset_fields(pjs) or {}
    if not pf:
        err.append("assets/presets.js: no PRESET_FIELDS map, so the fields a preset may set are not declared (issue #251)")
    for field, spec in pf.items():
        kind = spec.get("kind")
        if kind not in PRESET_KINDS:
            err.append(f"assets/presets.js PRESET_FIELDS[{field!r}]: unknown kind {kind!r}")
            continue
        if sorted(spec.get("ops") or []) != sorted(PRESET_KINDS[kind]):
            err.append(f"assets/presets.js PRESET_FIELDS[{field!r}]: ops must be {PRESET_KINDS[kind]}")
        if kind != "price" and not any(field in r for r in records.values()):
            err.append(f"assets/presets.js PRESET_FIELDS[{field!r}]: no record carries this field — "
                       f"a preset may only reference existing fields (issue #251)")
        if spec.get("req"):
            if spec["req"] not in req_map:
                err.append(f"assets/presets.js PRESET_FIELDS[{field!r}]: req {spec['req']!r} is not in assets/reqfilter.js REQ_FIELDS")
            elif req_map[spec["req"]] != field:
                err.append(f"assets/presets.js PRESET_FIELDS[{field!r}]: req {spec['req']!r} filters {req_map[spec['req']]!r} in assets/reqfilter.js, not {field!r}")
    if preset_strings:
        for key in sorted(set(re.findall(r'(?<![A-Za-z0-9_])t\("([A-Za-z0-9_]+)"(?!\s*\+)', pjs))):
            for lang in ("en", "ko"):
                if key not in preset_strings[lang]:
                    err.append(f"assets/i18n.js: no {lang.upper()} string for {key!r}, which assets/presets.js uses")
        for field, spec in pf.items():
            if spec.get("label"):
                for lang in ("en", "ko"):
                    if spec["label"] not in preset_strings[lang]:
                        err.append(f"assets/i18n.js: no {lang.upper()} string for {spec['label']!r}, the label of preset field {field!r}")
try:
    pcfg = json.load(open(PRESETS_JSON, encoding="utf-8"))
except Exception as e:
    err.append(f"data/presets.json: missing or invalid ({e})")
    pcfg = None
preset_slugs = []
if pcfg is not None:
    if not isinstance(pcfg, dict) or not isinstance(pcfg.get("presets"), list) or not pcfg["presets"]:
        err.append("data/presets.json: no presets list (issue #251)")
    else:
        if not isinstance(pcfg.get("meta"), dict):
            err.append("data/presets.json: no meta block")
        seen_slugs, plist = set(), list(records.values())
        for i, pr in enumerate(pcfg["presets"]):
            where = f"data/presets.json[{i}]"
            if not isinstance(pr, dict):
                err.append(f"{where}: must be an object")
                continue
            unknown = set(pr) - {"slug", "filters"}
            if unknown:
                err.append(f"{where}: unknown key(s) {', '.join(sorted(unknown))}")
            slug = pr.get("slug")
            where = f"data/presets.json {slug!r}"
            if not isinstance(slug, str) or not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", slug or ""):
                err.append(f"{where}: slug must be lowercase words separated by hyphens")
                continue
            if slug in seen_slugs:
                err.append(f"{where}: duplicate slug")
            seen_slugs.add(slug)
            preset_slugs.append(slug)
            filters = pr.get("filters")
            if not isinstance(filters, list) or not filters:
                err.append(f"{where}: filters must be a non-empty list")
                continue
            for f in filters:
                if not isinstance(f, dict) or set(f) != {"field", "op", "value"}:
                    err.append(f"{where}: every filter needs exactly field, op and value")
                    continue
                field, op, val = f["field"], f["op"], f["value"]
                spec = pf.get(field)
                if spec is None:
                    err.append(f"{where}: {field!r} is not one of the preset fields in assets/presets.js PRESET_FIELDS — "
                               f"a preset may only reference existing filters and fields (issue #251)")
                    continue
                kind = spec.get("kind")
                if kind in PRESET_KINDS and op not in PRESET_KINDS[kind]:
                    err.append(f"{where}: op {op!r} is not allowed on {field!r} (allowed: {', '.join(PRESET_KINDS[kind])})")
                    continue
                if kind == "text":
                    if not (isinstance(val, str) and val.strip()):
                        err.append(f"{where}: {field} needs a non-empty text value")
                    elif not any(r.get(field) == val for r in plist):
                        err.append(f"{where}: no record has {field} = {val!r}")
                elif kind == "verify":
                    if val != "official":
                        err.append(f"{where}: {field} only takes 'official' (the Maker-verified only filter)")
                elif kind == "ip":
                    if not (isinstance(val, str) and re.fullmatch(r"IP[0-9X]{2}", val)):
                        err.append(f"{where}: {field} needs an IP rating such as IP54")
                    elif not any(r.get(field) == val for r in plist):
                        err.append(f"{where}: no record states {field} = {val!r}, so the IP filter control has no such choice")
                elif kind in ("num", "price"):
                    if isinstance(val, bool) or not isinstance(val, (int, float)) or val <= 0:
                        err.append(f"{where}: {field} needs a positive number")
                try:
                    if not any(build_usecases.match_one(r, f) for r in plist):
                        err.append(f"{where}: no robot matches {field} {op} {val!r}, so the filter is probably wrong")
                except Exception as e:
                    err.append(f"{where}: could not evaluate {field} {op} {val!r} ({e})")
            if not any(all(build_usecases.match_one(r, f) for f in filters) for r in plist):
                err.append(f"{where}: the preset matches 0 robots")
    if preset_strings:
        en_s, ko_s = preset_strings["en"], preset_strings["ko"]
        for k in PRESET_I18N:
            for lang, table in (("EN", en_s), ("KO", ko_s)):
                if not str(table.get(k, "")).strip():
                    err.append(f"assets/i18n.js: no {lang} string for {k!r}, which the use-case presets use (issue #251)")
        for slug in preset_slugs:
            k = slug.replace("-", "_")
            for name_kind in ("name", "desc"):
                key = f"preset_{name_kind}_{k}"
                for lang, table in (("EN", en_s), ("KO", ko_s)):
                    s = table.get(key)
                    if not isinstance(s, str) or not s.strip():
                        err.append(f"assets/i18n.js: no {lang} string for {key!r} (preset {slug!r}, issue #251)")
                    elif PRESET_BANNED.search(s):
                        err.append(f"assets/i18n.js {key!r} ({lang}): no score, ranking or recommendation wording in a preset (issue #251): "
                                   f"{PRESET_BANNED.search(s).group(0)!r}")
        want_keys = {f"preset_{n}_{s.replace('-', '_')}" for s in preset_slugs for n in ("name", "desc")}
        for lang, table in (("EN", en_s), ("KO", ko_s)):
            for key in table:
                if key.startswith(("preset_name_", "preset_desc_")) and key not in want_keys:
                    err.append(f"assets/i18n.js: {key!r} ({lang}) names no preset in data/presets.json")
# Korean search (issue #255): shared query normalisation (NFC/NFD), 초성 matching and search-only
# aliases. scripts/test_search_ko.py holds the whole check — data/search_aliases.json structure and
# the 50-maker minimum, the aliases staying out of the records, index.html/table.html wiring and
# their unchanged result sort, and the query/expected-id pairs over the real records (the shipped
# assets/search-ko.js is executed through quickjs when installed, else through Node.js). Running
# it here is what puts it in CI: .github/workflows/validate.yml runs this script on every PR.
try:
    import test_search_ko  # noqa: E402
    _ko_err, _ko_info = test_search_ko.check(root)
    for _e in _ko_err:
        if _e not in err:
            err.append(_e)
except Exception as _e:
    err.append(f"scripts/test_search_ko.py: check could not run ({_e})")
# Embeddable spec card and static oEmbed files (issue #254, extending #159): embed.html exists,
# draws the card through assets/embed.js with ?id/lang/theme support and no frame-busting, keeps
# the GTM snippet, meta description and a noindex meta, robot.html has the Copy embed button that
# copies the iframe snippet, embed.html is not listed in sitemap.xml, and data/oembed/<id>.json
# equals a fresh build for every record (scripts/build_oembed.py, run by scripts/merge.py).
import build_oembed  # noqa: E402
err += build_oembed.check(root)
EMBED_HTML = os.path.join(root, "embed.html")
EMBED_JS = os.path.join(root, "assets", "embed.js")
EMBED_I18N = ["embed_title", "embed_not_found", "embed_no_id", "embed_official", "embed_open",
              "embed_oembed_link", "embed_checked", "embed_copy_btn", "embed_copied", "embed_copy_fail",
              "dims", "height", "weight", "payload", "max_speed", "runtime", "battery", "dof", "ip", "released",
              "f_length", "f_width", "f_height", "pv_official", "pv_official_t", "pv_unconfirmed",
              "pv_unconfirmed_t", "pv_unchecked_t"]
if not os.path.exists(EMBED_HTML):
    err.append("embed.html is missing (issue #254: embeddable spec card)")
else:
    et = open(EMBED_HTML, encoding="utf-8").read()
    for needle, why in (("GTM-N5QZLXVX", "the GTM snippet"), ('<meta name="description"', "a meta description"),
                        ('content="noindex', "a noindex robots meta"), ("assets/embed.js", "the card script (assets/embed.js)"),
                        ('P.get("id")', "the ?id parameter"), ('P.get("lang")', "the ?lang parameter"),
                        ('P.get("theme")', "the ?theme parameter"), ("embedCardHTML(", "the card builder call")):
        if needle not in et:
            err.append(f"embed.html has no {why} (issue #254)")
    for needle in ("top.location", "window.top", "top != self", "top !== self", "self !== top", "frameElement"):
        if needle in et:
            err.append(f"embed.html must work inside an iframe, but contains {needle!r} (issue #254)")
if not os.path.exists(EMBED_JS):
    err.append("assets/embed.js is missing (issue #254: embeddable spec card)")
else:
    ej = open(EMBED_JS, encoding="utf-8").read()
    for needle, why in (("EMBED_MAX_SPECS=6", "the six-headline-spec cap"),
                        ("function embedHeadlineSpecs(", "the headline spec builder"),
                        ("function embedCardHTML(", "the card builder"),
                        ("function embedIframe(", "the iframe snippet builder"),
                        ("r.image_url", "the photo"), ("r.official_url", "the official source link"),
                        ("r.status", "the status"), ('t("embed_open")', "the Open in Robot Catalog backlink")):
        if needle not in ej:
            err.append(f"assets/embed.js has no {why} (issue #254)")
    # Empty specs are omitted: only values passing hasVal() are pushed, never a dash or a 0 fallback.
    if "hasVal(" not in ej or 'fmt(v,u)' not in ej:
        err.append("assets/embed.js: headline specs must be filtered through hasVal() (issue #254: empty specs are omitted)")
embed_rb = open(os.path.join(root, "robot.html"), encoding="utf-8").read()
for needle, why in (("assets/embed.js", "loads assets/embed.js"),
                    ('id="copyEmbedBtn"', "the Copy embed button (#copyEmbedBtn)"),
                    ('t("embed_copy_btn")', "the Copy embed button label"),
                    ("embedIframe(", "the iframe snippet builder call"),
                    ('t("embed_oembed_link")', "the per-robot oEmbed JSON link")):
    if needle not in embed_rb:
        err.append(f"robot.html has no {why} (issue #254)")
embed_sitemap = open(os.path.join(root, "sitemap.xml"), encoding="utf-8").read() if os.path.exists(os.path.join(root, "sitemap.xml")) else ""
if "embed.html" in embed_sitemap:
    err.append("sitemap.xml must not list embed.html: the card is noindex and exists to be embedded (issue #254)")
embed_i18n = open(os.path.join(root, "assets", "i18n.js"), encoding="utf-8").read()
ei_ko = embed_i18n.find("\nko:{")
ei_en, ei_ko = (embed_i18n[:ei_ko], embed_i18n[ei_ko:]) if ei_ko > 0 else (embed_i18n, "")
embed_used = set(EMBED_I18N)
if os.path.exists(EMBED_JS):
    embed_used |= set(re.findall(r't\("([A-Za-z0-9_]+)"(?!\s*\+)', open(EMBED_JS, encoding="utf-8").read()))
for k in sorted(embed_used):
    for lang_label, part in (("EN", ei_en), ("KO", ei_ko)):
        if not re.search(r'(?<![A-Za-z0-9_])' + re.escape(k) + r'\s*:', part):
            err.append(f"assets/i18n.js: no {lang_label} string for {k!r}, which the embed card uses (issue #254)")
embed_css = open(os.path.join(root, "assets", "style.css"), encoding="utf-8").read()
for needle, why in ((".card.embedcard .embedphoto", "a rule for the embed photo"),
                    (".card.embedcard .embedtop", "a rule for the embed header layout"),
                    ("body.embedbody", "the embed body rule")):
    if needle not in embed_css:
        err.append(f"assets/style.css has no {why} (issue #254)")
# Maker spec-gap report (issue #260): makers-gaps.html / makers-gaps.ko.html and
# data/api/maker-gaps/<slug>.json (+ index.json) are built by scripts/build_maker_gaps.py from
# data/robots.json (scripts/merge.py calls it on every build). Every file must equal a fresh build,
# no field listed may actually have a value, the pages keep the house head and are listed in
# sitemap.xml and llms.txt, the mg_* strings exist in EN and KO, and each maker page and robot.html
# link the report. scripts/test_maker_gaps.py adds the independent disk read, the prefilled EN/KO
# request checks and the apiMakerSlug() parity against the scripts/build_api.py slugs.
import build_maker_gaps  # noqa: E402
err += build_maker_gaps.check(root)
try:
    import test_maker_gaps  # noqa: E402
    _mg_quiet = test_maker_gaps.QUIET
    test_maker_gaps.QUIET = True
    try:
        _mg_err, _mg_info = test_maker_gaps.check(root)
    finally:
        test_maker_gaps.QUIET = _mg_quiet
    for _e in _mg_err:
        if _e not in err:
            err.append(_e)
except Exception as _e:
    err.append(f"scripts/test_maker_gaps.py: check could not run ({_e})")
# Robotics data flywheel page (issue #234): data/flywheel.json must fill every template field in both
# languages with a source on every fact and player, and the two pages must match a fresh build.
import build_flywheel  # noqa: E402
try:
    fw_data = build_flywheel.load()
    fw_strings, _ = build_flywheel.uc.load_strings()
    err += build_flywheel.check(fw_data, fw_strings)
    for _lang in ("en", "ko"):
        _name = build_flywheel.page_file(_lang)
        _path = os.path.join(root, _name)
        if not os.path.exists(_path):
            err.append(f"{_name} is missing: run python3 scripts/build_flywheel.py")
            continue
        _have = open(_path, encoding="utf-8").read()
        if "GTM-N5QZLXVX" not in _have or 'name="description"' not in _have:
            err.append(f"{_name}: missing the GTM snippet or the meta description")
        if _have != build_flywheel.render_page(_lang, fw_data, fw_strings):
            err.append(f"{_name} does not match data/flywheel.json: run python3 scripts/build_flywheel.py")
        if _name not in open(os.path.join(root, "sitemap.xml"), encoding="utf-8").read():
            err.append(f"{_name} is missing from sitemap.xml: run python3 scripts/build_sitemap.py")
except Exception as e:  # noqa: BLE001
    err.append(f"data/flywheel.json: missing or invalid ({e})")

# Scale panel (issue #264): robot.html renders a "Scale" panel (scalePanelHTML(r) from
# assets/scale.js) — an inline SVG schematic bounding box drawn client-side from the record's own
# length_mm / width_mm / height_mm, next to a 1.7 m human reference bar on a 1 m grid. Only when
# height_mm or both length_mm and width_mm exist; side + top views when all three exist; no image,
# no new data, no second robot, no scoring. scripts/test_scale_panel.py holds the whole check:
# robot.html/scale.js/style.css wiring, EN/KO i18n parity and the shipped scale.js over every
# record (quickjs when installed, else Node.js on CI) — panel visibility, views and geometry.
try:
    import test_scale_panel  # noqa: E402
    _sc_quiet = test_scale_panel.QUIET
    test_scale_panel.QUIET = True
    try:
        _sc_err, _sc_info = test_scale_panel.check(root)
    finally:
        test_scale_panel.QUIET = _sc_quiet
    for _e in _sc_err:
        if _e not in err:
            err.append(_e)
except Exception as _e:
    err.append(f"scripts/test_scale_panel.py: check could not run ({_e})")
# Scatter explorer (issue #268): explore.html / explore.ko.html plot any two numeric record fields
# with >= 30 populated values as an inline SVG scatter (assets/explore.js), coloured by category,
# with an accessible point table and URL state ?x=&y=&cat=&log=1. scripts/test_explore.py holds
# the whole check: pages and house head, links from table.html and dashboard.html, sitemap/llms
# listing, the offered field list (fields with >= 30 values wired into the selects), N plotted /
# N missing, log scale, category colours, the shared provenance badge, EN/KO i18n parity, and the
# shipped script run through quickjs (else Node.js on CI) over all records and synthetic cases.
try:
    import test_explore  # noqa: E402
    _ex_quiet = test_explore.QUIET
    test_explore.QUIET = True
    try:
        _ex_err, _ex_info = test_explore.check(root)
    finally:
        test_explore.QUIET = _ex_quiet
    for _e in _ex_err:
        if _e not in err:
            err.append(_e)
except Exception as _e:
    err.append(f"scripts/test_explore.py: check could not run ({_e})")

# Shortlist (issue #269): a star button on index cards, mega-table rows and robot.html, a
# localStorage list of up to 50 ids in starred order, and shortlist.html / shortlist.ko.html — a
# plain table with Export CSV (data/robots.csv column names, empty stays empty), Copy share link
# (?ids=a,b,c, read-only, no localStorage) and Clear. No diff, score or ranking (#34).
# scripts/test_shortlist.py holds the whole check: page wiring, EN/KO i18n parity, and the shipped
# assets/shortlist.js run through quickjs (else Node.js) over the real records — storage and the
# 50 limit, share-link parsing and unknown ids, CSV cells, table order, star buttons.
try:
    import test_shortlist  # noqa: E402
    _sl_quiet = test_shortlist.QUIET
    test_shortlist.QUIET = True
    try:
        _sl_err, _sl_info = test_shortlist.check(root)
    finally:
        test_shortlist.QUIET = _sl_quiet
    for _e in _sl_err:
        if _e not in err:
            err.append(_e)
except Exception as _e:
    err.append(f"scripts/test_shortlist.py: check could not run ({_e})")
# Published JSON Schema and Python client (issue #272): data/schema/robot.schema.json (JSON Schema
# draft 2020-12, built by scripts/build_schema.py) validates every record and lists every field in
# data/api/fields with unit and EN/KO label; clients/python/robotcatalog.py is the stdlib-only
# client over the static JSON API; data.html carries the validation guide and examples.
# scripts/test_schema.py holds the whole check: fresh build, field count, labels, the stdlib schema
# validator over every record and spec row, vocabularies vs validate.py, and the client run.
try:
    import test_schema  # noqa: E402
    _ts_quiet = test_schema.QUIET
    test_schema.QUIET = True
    try:
        _ts_err, _ts_info = test_schema.check(root)
    finally:
        test_schema.QUIET = _ts_quiet
    for _e in _ts_err:
        if _e not in err:
            err.append(_e)
except Exception as _e:
    err.append(f"scripts/test_schema.py: check could not run ({_e})")
# Owner cost worksheet (issue #273): worksheet.html / worksheet.ko.html and assets/worksheet.js lay
# the user's own assumptions (years, shifts per day, electricity price, service contract %, battery
# replacement interval) over ONE robot's published catalog values — its dated price observation,
# runtime, battery capacity, charge time and warranty — as a plain arithmetic table with CSV export
# and shareable URL state ?id=&years=&…. A value the record lacks stays blank for the user and is
# never imputed; KRW uses the existing FX table with its rate date; no scoring, ranking or comparison
# between robots. scripts/test_worksheet.py holds the whole check: page wiring and house head,
# robot.html entry, sitemap/llms listing, EN/KO i18n parity, the arithmetic recomputed in Python,
# dated price vs "price not published", provenance badges and dates, URL state, CSV, and the sweep
# over every record through quickjs (else Node.js on CI).
try:
    import test_worksheet  # noqa: E402
    _ws_quiet = test_worksheet.QUIET
    test_worksheet.QUIET = True
    try:
        _ws_err, _ws_info = test_worksheet.check(root)
    finally:
        test_worksheet.QUIET = _ws_quiet
    for _e in _ws_err:
        if _e not in err:
            err.append(_e)
except Exception as _e:
    err.append(f"scripts/test_worksheet.py: check could not run ({_e})")
# Simulation and developer assets (issue #277): optional `dev_assets` list of maker-official
# simulation models and developer links per record (urdf, mjcf, usd, ros2, sdk, docs), shown as a
# "Developer assets" panel on robot.html, a column and shareable ?da= filter on table.html, and
# carried into data/robots.csv, data/export/robots.parquet and data/schema/robot.schema.json.
# scripts/test_dev_assets.py holds the whole check: data rules (40 records, official-only URLs in
# sources, schema type order), the shipped helpers through quickjs over synthetic records and the
# whole catalog, EN/KO i18n parity, page wiring, schema, CSV, Parquet and the stdlib client.
try:
    import test_dev_assets  # noqa: E402
    _da_quiet = test_dev_assets.QUIET
    test_dev_assets.QUIET = True
    try:
        _da_err, _da_info = test_dev_assets.check(root)
    finally:
        test_dev_assets.QUIET = _da_quiet
    for _e in _da_err:
        if _e not in err:
            err.append(_e)
except Exception as _e:
    err.append(f"scripts/test_dev_assets.py: check could not run ({_e})")
base = os.environ.get("BASE_COUNT")
if base and len(ids) < int(base) and os.environ.get("ALLOW_DROP") != "1":
    err.append(f"robot count dropped from {base} to {len(ids)}: explain in the PR and add the label count-drop-ok")
print(f"{len(ids)} robots checked, {len(err)} problems")
for e in err[:300]: print("ERROR:", e)
for w in warn[:50]: print("WARN:", w)
sys.exit(1 if err else 0)
