// Site-fit arithmetic (issue #170): does a robot physically fit a site?
//
// Every answer is a comparison between a limit the user types and a value the maker publishes.
// A single check has one of three outcomes, and the third one matters as much as the other two:
//   pass    the published value meets the limit; the page shows the clearance as a plain number
//   fail    the published value does not meet the limit (the clearance is negative)
//   unknown the maker publishes no value for what this check needs. It is never a pass and never a
//           fail: the robot is reported in the "cannot check" group instead of being dropped.
// No value is filled in, nothing is inferred from a photo or from another field, and nothing is
// scored or ranked. The margin is arithmetic only, always in the direction a buyer reads it: the
// space left (site door minus the robot's width), the capacity left (published payload minus what
// the site needs), or the grade left (the maker's slope in percent minus the site's percent).
//
// sfFit() is pure (a robot record plus a constraints object in, one result out) so that
// scripts/test_sitefit.py can exercise the same code the page runs.

var SF_UNKNOWN = "unknown", SF_PASS = "pass", SF_FAIL = "fail";
// A margin this close to zero reads as "+0.00" on the page, so it also counts as meeting the limit.
var SF_EPS = 0.005;

function sfNum(v) {
  if (v === null || v === undefined || v === "") return null;
  var n = +v;
  return isFinite(n) ? n : null;
}

// The maker's slope is stored in degrees (data/SCHEMA.md); a site's ramp is normally given as a
// percent grade. tan() converts one to the other, and only that conversion happens here.
function sfSlopePctFromDeg(deg) { return Math.tan(deg * Math.PI / 180) * 100; }
function sfSlopeDegFromPct(pct) { return Math.atan(pct / 100) * 180 / Math.PI; }

function sfCheck(key, state, margin, unit, missing, published, note) {
  return {
    key: key,
    state: state,
    margin: (margin === null || margin === undefined) ? null : margin,
    unit: unit || "",
    missing: missing || [],
    published: (published === undefined) ? null : published,
    note: note || ""
  };
}

// A space a robot has to fit through: the clearance is the site limit minus the published value.
function sfLimitCheck(key, published, limit, unit, missingField) {
  var v = sfNum(published);
  if (v === null) return sfCheck(key, SF_UNKNOWN, null, unit, [missingField]);
  var m = limit - v;
  return sfCheck(key, m >= 0 ? SF_PASS : SF_FAIL, m, unit, [], v);
}

// A floor a robot has to reach (payload): the margin is the published value minus what the site
// needs, so a negative number is how much the robot is short.
function sfFloorCheck(key, published, required, unit, missingField) {
  var v = sfNum(published);
  if (v === null) return sfCheck(key, SF_UNKNOWN, null, unit, [missingField]);
  var m = v - required;
  return sfCheck(key, m >= 0 ? SF_PASS : SF_FAIL, m, unit, [], v);
}

// Door: the robot's own width, or the narrowest doorway the maker says it passes when that is
// larger. Both are maker values, so the door is answerable when either one exists.
function sfDoorCheck(r, c) {
  var w = sfNum(r.width_mm), md = sfNum(r.min_door_width_mm), need = null, src = "";
  if (w !== null) { need = w; src = "width_mm"; }
  if (md !== null && (need === null || md > need)) { need = md; src = "min_door_width_mm"; }
  if (need === null) return sfCheck("door", SF_UNKNOWN, null, "mm", ["width_mm"]);
  var m = c.door - need;
  return sfCheck("door", m >= 0 ? SF_PASS : SF_FAIL, m, "mm", [], need,
    src === "min_door_width_mm" ? "min_door_width_mm" : "");
}

// Slope: compare grades in percent. The maker's degree figure is converted with tan(); a margin
// under SF_EPS counts as meeting the limit because the page prints two decimals.
function sfSlopeCheck(r, c) {
  var deg = sfNum(r.max_slope_deg);
  if (deg === null) return sfCheck("slope", SF_UNKNOWN, null, "%", ["max_slope_deg"]);
  var m = sfSlopePctFromDeg(deg) - c.slope;
  return sfCheck("slope", m >= -SF_EPS ? SF_PASS : SF_FAIL, m, "%", [], deg);
}

// Stairs is a statement in the data, not a number: "yes", "no" or nothing.
function sfStairsCheck(r) {
  if (r.stairs === "yes") return sfCheck("stairs", SF_PASS, null, "", [], "yes");
  if (r.stairs === "no") return sfCheck("stairs", SF_FAIL, null, "", [], "no");
  return sfCheck("stairs", SF_UNKNOWN, null, "", ["stairs"]);
}

// Which limits are set. Order is the order the page shows them in.
function sfActive(c) {
  var a = [];
  if (sfNum(c.door) !== null) a.push("door");
  if (sfNum(c.aisle) !== null) a.push("aisle");
  if (sfNum(c.lift_w) !== null) a.push("lift_w");
  if (sfNum(c.lift_d) !== null) a.push("lift_d");
  if (sfNum(c.payload) !== null) a.push("payload");
  if (sfNum(c.slope) !== null) a.push("slope");
  if (c.stairs) a.push("stairs");
  return a;
}

// Site limits from a query string (the page passes URLSearchParams.get bound to its own search).
function sfRead(get) {
  var n = function (k) {
    var v = get(k);
    if (v === null || v === undefined || String(v).trim() === "") return null;
    var x = +v;
    return isFinite(x) ? x : null;
  };
  return { door: n("door_mm"), aisle: n("aisle_mm"), lift_w: n("lift_w_mm"), lift_d: n("lift_d_mm"),
    payload: n("payload_kg"), slope: n("slope_pct"), stairs: get("stairs") === "1" };
}

// The same limits back as a query string, so a filtered view can be shared.
function sfParams(c) {
  var out = [];
  var put = function (k, v) { if (v !== null && v !== undefined && v !== "") out.push(k + "=" + encodeURIComponent(v)); };
  put("door_mm", sfNum(c.door)); put("aisle_mm", sfNum(c.aisle));
  put("lift_w_mm", sfNum(c.lift_w)); put("lift_d_mm", sfNum(c.lift_d));
  put("payload_kg", sfNum(c.payload)); put("slope_pct", sfNum(c.slope));
  if (c.stairs) out.push("stairs=1");
  return out.join("&");
}

// One robot against the site limits.
// state: "none" (no limit set), "fit" (every check passes), "cannot" (nothing fails but at least
// one check has no published value) or "nofit" (at least one check fails).
function sfFit(r, c) {
  var checks = [];
  if (sfNum(c.door) !== null) checks.push(sfDoorCheck(r, c));
  if (sfNum(c.aisle) !== null) checks.push(sfLimitCheck("aisle", r.width_mm, c.aisle, "mm", "width_mm"));
  if (sfNum(c.lift_w) !== null) checks.push(sfLimitCheck("lift_w", r.width_mm, c.lift_w, "mm", "width_mm"));
  if (sfNum(c.lift_d) !== null) checks.push(sfLimitCheck("lift_d", r.length_mm, c.lift_d, "mm", "length_mm"));
  if (sfNum(c.payload) !== null) checks.push(sfFloorCheck("payload", r.payload_kg, c.payload, "kg", "payload_kg"));
  if (sfNum(c.slope) !== null) checks.push(sfSlopeCheck(r, c));
  if (c.stairs) checks.push(sfStairsCheck(r));

  var fail = [], unknown = [], missing = [];
  checks.forEach(function (ch) {
    if (ch.state === SF_FAIL) fail.push(ch.key);
    else if (ch.state === SF_UNKNOWN) unknown.push(ch.key);
    ch.missing.forEach(function (f) { if (missing.indexOf(f) < 0) missing.push(f); });
  });
  return {
    state: checks.length === 0 ? "none" : (fail.length ? "nofit" : (unknown.length ? "cannot" : "fit")),
    checks: checks, fail: fail, unknown: unknown, missing: missing
  };
}

if (typeof module !== "undefined" && module.exports) {
  module.exports = { sfNum: sfNum, sfSlopePctFromDeg: sfSlopePctFromDeg, sfSlopeDegFromPct: sfSlopeDegFromPct,
    sfActive: sfActive, sfRead: sfRead, sfParams: sfParams, sfFit: sfFit };
}
