// Pipeline view (issue #175): the robots the catalog records as announced, in prototype or on
// pre-order, grouped by the release year the record itself states.
//
// Where a robot is in its life is `status`; when it is expected is `release_year`. This file does
// two things and nothing else:
//   * keeps the records whose status is Announced, Prototype or Pre-order (the schema's values),
//     and
//   * sorts them into one group per stated release year, with every record that carries no year in
//     an "unspecified" group.
//
// A year is never inferred: not from a note, not from a summary, not from another record. A record
// with `release_year: null` is listed as unspecified, which is a fact about the record, not a gap
// the page fills in. Prices are read exactly as recorded (a dated observation in the currency the
// maker states, the older undated price_usd, or the maker's own price note) and nothing is
// converted. Nothing is scored or ranked: groups follow the year, names inside a group are
// alphabetical.
//
// plGroups(), plFilter(), plPrice(), plFeedEntries() and the rest are pure, so
// scripts/test_pipeline.py can run this very file through a JavaScript engine and test what ships.

var PL_STATUS = ["Announced", "Prototype", "Pre-order"];
// One spelling of the same word: the schema spells it "Pre-order" and a single record still says
// "Preorder" (issue #95 normalises those records). No other value is mapped, and an unknown status
// is never read as one of the three.
var PL_ALIAS = { "Preorder": "Pre-order" };
var PL_UNSPECIFIED = "unspecified";
// A release year outside this range is not a year a maker stated, so the record is treated as
// having no year rather than being grouped on a number the catalog cannot stand behind.
var PL_MIN_YEAR = 1990, PL_MAX_YEAR = 2100;
// "Recently added" reads the change feed, which keeps the latest 100 events; the window is 30 days
// back from the newest event in it.
var PL_RECENT_DAYS = 30, PL_RECENT_MAX = 12;

// A record's pipeline status, in the schema's spelling, or null when it is not in the pipeline.
function plStatus(rec) {
  var s = rec && rec.status;
  if (typeof s !== "string") return null;
  if (PL_STATUS.indexOf(s) >= 0) return s;
  if (Object.prototype.hasOwnProperty.call(PL_ALIAS, s)) return PL_ALIAS[s];
  return null;
}

function plIsPipeline(rec) { return plStatus(rec) !== null; }

// The stated release year as an integer, or null. Only a whole number in range counts: a string, a
// fraction or a range is not a year the record states in the field the catalog reads.
function plYear(rec) {
  var y = rec && rec.release_year;
  if (typeof y !== "number" || !isFinite(y) || Math.floor(y) !== y) return null;
  return (y >= PL_MIN_YEAR && y <= PL_MAX_YEAR) ? y : null;
}

function plGroupOf(rec) {
  var y = plYear(rec);
  return y === null ? PL_UNSPECIFIED : String(y);
}

// Filter state from a query string: category, country and status. The page only offers values that
// exist in the data, and an unknown value simply matches nothing rather than being "corrected".
function plRead(get) {
  var s = function (k) { var v = get(k); return v === null || v === undefined ? "" : String(v).trim(); };
  return { cat: s("cat"), country: s("country"), status: s("status") };
}

function plParams(f) {
  var out = [];
  var put = function (k, v) { if (v) out.push(k + "=" + encodeURIComponent(v)); };
  put("cat", f && f.cat); put("country", f && f.country); put("status", f && f.status);
  return out.join("&");
}

function plMatch(rec, f) {
  f = f || {};
  if (f.cat && rec.category !== f.cat) return false;
  if (f.country && rec.country !== f.country) return false;
  if (f.status && plStatus(rec) !== f.status) return false;
  return true;
}

// Alphabetical by name, then by id so the order is total. Never by year, price or anything that
// would read as a ranking inside a group.
function plByName(a, b) {
  var n = String(a.name || "").localeCompare(String(b.name || ""));
  return n || String(a.id || "").localeCompare(String(b.id || ""));
}

// The robots in the pipeline, filtered, as groups: newest stated year first, "unspecified" last,
// and inside each group alphabetical by name.
function plFilter(robots, f) {
  return (robots || []).filter(plIsPipeline).filter(function (r) { return plMatch(r, f || {}); });
}

function plGroups(robots, f) {
  var pick = plFilter(robots, f);
  var by = {}, keys = [];
  pick.forEach(function (r) {
    var k = plGroupOf(r);
    if (!by[k]) { by[k] = []; keys.push(k); }
    by[k].push(r);
  });
  keys.sort(function (a, b) {
    if (a === PL_UNSPECIFIED) return 1;
    if (b === PL_UNSPECIFIED) return -1;
    return (+b) - (+a);
  });
  return keys.map(function (k) {
    return { key: k, year: k === PL_UNSPECIFIED ? null : +k, rows: by[k].slice().sort(plByName) };
  });
}

// The price exactly as the record states it, or null when it states none. A dated observation
// wins over the older undated price_usd only when the record has no price_usd at all (the schema
// keeps the two apart: a record with observations carries price_usd: null). On the newest
// observation date the order is from → list → education → rental, so a "from" price is not hidden
// behind a rental rate. No amount is converted here.
function plPrice(rec) {
  if (!rec) return null;
  var u = rec.price_usd;
  if (u !== null && u !== undefined && u !== "" && isFinite(+u)) {
    return { amount: +u, currency: "USD", kind: "", date: "", legacy: true };
  }
  var O = (rec.price_observations || []).slice().sort(function (a, b) {
    return a.date < b.date ? -1 : a.date > b.date ? 1 : 0;
  });
  if (!O.length) return null;
  var d = O[O.length - 1].date;
  var order = function (k) { var i = ["from", "list", "edu", "rental"].indexOf(k); return i < 0 ? 9 : i; };
  var same = O.filter(function (o) { return o.date === d; }).sort(function (a, b) {
    return order(a.kind) - order(b.kind) || a.amount - b.amount;
  });
  var o = same[0];
  if (!o || !isFinite(+o.amount)) return null;
  return { amount: +o.amount, currency: o.currency || "", kind: o.kind || "", date: d, legacy: false };
}

// Atom entries from feed.xml (scripts/build_feed.py writes it on every merge): the change feed that
// "recently added" reads, newest first.
function plDecode(s) {
  return String(s === null || s === undefined ? "" : s)
    .replace(/&lt;/g, "<").replace(/&gt;/g, ">").replace(/&quot;/g, '"')
    .replace(/&#39;/g, "'").replace(/&amp;/g, "&");
}

function plFeedEntries(xml) {
  var out = [];
  String(xml || "").split("<entry>").slice(1).forEach(function (b) {
    var pick = function (re) { var m = b.match(re); return m ? m[1] : ""; };
    var title = plDecode(pick(/<title>([\s\S]*?)<\/title>/));
    var date = pick(/<updated>([^<]*)<\/updated>/).slice(0, 10);
    var link = pick(/<link[^>]*href="([^"]*)"/);
    var kind = pick(/<category term="([^"]*)"/);
    var id = "", m = link.match(/[?&]id=([^&]+)/);
    if (m) { try { id = decodeURIComponent(m[1]); } catch (e) { id = m[1]; } }
    if (!date) return;
    out.push({ title: title, date: date, link: link, kind: kind, id: id });
  });
  out.sort(function (a, b) {
    return a.date < b.date ? 1 : a.date > b.date ? -1 : a.title.localeCompare(b.title);
  });
  return out;
}

function plAddDays(iso, n) {
  var d = new Date(String(iso) + "T00:00:00Z");
  if (isNaN(d.getTime())) return String(iso);
  d.setUTCDate(d.getUTCDate() + n);
  return d.toISOString().slice(0, 10);
}

// The "added" entries inside the window that ends at the newest event in the feed. The date shown
// is the day the record entered the catalog, from the feed (built from data/history/<id>.json), so
// nothing depends on the clock of the machine reading the page.
function plRecentAdded(entries, days) {
  var E = (entries || []).filter(function (e) { return e && e.date; });
  if (!E.length) return [];
  var newest = E[0].date;
  var cut = plAddDays(newest, -(days || PL_RECENT_DAYS));
  return E.filter(function (e) { return e.kind === "added" && e.date >= cut; });
}

// One record's own change history (data/history/<id>.json): the day it was added and how many
// later merges changed a field in it. null when the browser could not read the file.
function plHistoryInfo(hist) {
  var ev = (hist && hist.events) || [];
  var added = null, updates = 0, last = null;
  ev.forEach(function (e) {
    if (!e || !e.date) return;
    if (e.type === "added" && !added) added = e.date;
    if (e.type === "updated") updates++;
    if (!last || e.date > last) last = e.date;
  });
  return { added: added, updates: updates, last: last };
}

if (typeof module !== "undefined" && module.exports) {
  module.exports = {
    PL_STATUS: PL_STATUS, PL_ALIAS: PL_ALIAS, PL_UNSPECIFIED: PL_UNSPECIFIED,
    PL_RECENT_DAYS: PL_RECENT_DAYS, PL_RECENT_MAX: PL_RECENT_MAX,
    plStatus: plStatus, plIsPipeline: plIsPipeline, plYear: plYear, plGroupOf: plGroupOf,
    plRead: plRead, plParams: plParams, plMatch: plMatch, plByName: plByName,
    plFilter: plFilter, plGroups: plGroups, plPrice: plPrice,
    plFeedEntries: plFeedEntries, plRecentAdded: plRecentAdded, plHistoryInfo: plHistoryInfo
  };
}
