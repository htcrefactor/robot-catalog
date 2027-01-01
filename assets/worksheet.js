// Owner cost worksheet (issue #273): a client-side worksheet that lays the user's own ownership
// assumptions over the published catalog values of ONE robot — its dated price observation,
// runtime, battery capacity, charge time and warranty — and shows a plain arithmetic table plus a
// CSV export. Only values the record publishes (and values the user types) are used: a field the
// record does not carry is left blank for the user to fill in and is never imputed, interpolated
// or read from another field. Amounts in another currency are converted to KRW with the site's
// existing FX table (data/fx.json, ECB reference rates) and the rate date is shown. Nothing is
// scored, ranked or compared between robots.
//
// Pure helpers (wsNum, wsPriceObs, wsCatalog, wsState, wsQuery, wsCalc, wsCSV, wsLinesHTML,
// wsCatalogHTML) are also exercised by scripts/test_worksheet.py.

var WS_NUM = [["years", "ws_a_years"], ["shifts", "ws_a_shifts"], ["hours", "ws_a_hours"],
  ["days", "ws_a_days"], ["elec", "ws_a_elec"], ["service", "ws_a_service"],
  ["batt_years", "ws_a_batt_years"], ["batt_cost", "ws_a_batt_cost"],
  ["price", "ws_f_price"], ["runtime", "ws_f_runtime"], ["battery", "ws_f_battery"]];
var WS_CUR = ["USD", "KRW"];
var WS_DEFAULT_CUR = "USD";

// ---- numbers and URL state ----
function wsNum(v) {
  if (v === null || v === undefined || v === "") return null;
  if (typeof v !== "number" && typeof v !== "string") return null;
  var n = +v;
  return isFinite(n) ? n : null;
}
function wsNonNeg(v) { var n = wsNum(v); return n === null || n < 0 ? null : n; }
function wsPos(v) { var n = wsNum(v); return n === null || n <= 0 ? null : n; }

function wsParam(search, key) {
  var s = String(search || "").replace(/^\?/, "");
  if (!s) return null;
  var parts = s.split("&");
  for (var i = 0; i < parts.length; i++) {
    var kv = parts[i].split("=");
    var k = kv[0] || "";
    try { k = decodeURIComponent(k.replace(/\+/g, " ")); } catch (e) {}
    if (k === key) {
      var v = kv.slice(1).join("=");
      try { v = decodeURIComponent(v.replace(/\+/g, " ")); } catch (e) {}
      return v;
    }
  }
  return null;
}

// ?id=<robot id>&years=5&shifts=2&hours=8&days=250&elec=0.15&cur=USD&service=8&batt_years=3&batt_cost=500
// (&price=, &runtime=, &battery= when the record lacks the value and the user filled it in).
// A value that is not a non-negative number reads as blank (null).
function wsState(search) {
  var idv = wsParam(search, "id");
  var cur = wsParam(search, "cur");
  var st = { id: idv !== null && idv !== "" ? idv : null, cur: WS_CUR.indexOf(cur) >= 0 ? cur : WS_DEFAULT_CUR };
  for (var i = 0; i < WS_NUM.length; i++) st[WS_NUM[i][0]] = wsNonNeg(wsParam(search, WS_NUM[i][0]));
  return st;
}
function wsQuery(st) {
  st = st || {};
  var out = [];
  if (st.id) out.push("id=" + encodeURIComponent(st.id));
  var put = function (k, v) { if (v !== null && v !== undefined && v !== "" && isFinite(v)) out.push(k + "=" + encodeURIComponent(String(v))); };
  put("years", wsNonNeg(st.years));
  put("shifts", wsNonNeg(st.shifts));
  put("hours", wsNonNeg(st.hours));
  put("days", wsNonNeg(st.days));
  put("elec", wsNonNeg(st.elec));
  if (st.cur && st.cur !== WS_DEFAULT_CUR && WS_CUR.indexOf(st.cur) >= 0) out.push("cur=" + encodeURIComponent(st.cur));
  put("service", wsNonNeg(st.service));
  put("batt_years", wsNonNeg(st.batt_years));
  put("batt_cost", wsNonNeg(st.batt_cost));
  put("price", wsNonNeg(st.price));
  put("runtime", wsNonNeg(st.runtime));
  put("battery", wsNonNeg(st.battery));
  return out.length ? "?" + out.join("&") : "";
}

// ---- robot picker ----
// An old id in data/aliases.json (issue #276) picks the record it was merged into.
function wsPickRobot(text, robots, aliases) {
  var q = String(text || "").trim().toLowerCase();
  if (!q) return null;
  var i, r;
  for (i = 0; i < robots.length; i++) { r = robots[i]; if (String(r.id).toLowerCase() === q) return r; }
  if (aliases) {
    var ah = aliasResolve(String(text || "").trim(), aliases);
    if (ah.movedFrom) { for (i = 0; i < robots.length; i++) { r = robots[i]; if (r.id === ah.id) return r; } }
  }
  for (i = 0; i < robots.length; i++) {
    r = robots[i];
    if ((String(r.manufacturer || "") + " " + String(r.name || "")).toLowerCase() === q) return r;
  }
  return null;
}

// ---- published catalog values ----
// The headline dated PURCHASE observation: the latest date, and on that date "from" before "list"
// before "edu", then the lower amount. A rental rate is not a purchase price, so a record whose
// only dated observation is a rental has no dated purchase price here (the rental is reported but
// never used as a purchase price). An undated legacy price_usd is not a dated price either.
function wsMarkOrder(k) { var i = ["from", "list", "edu"].indexOf(k); return i >= 0 ? i : 9; }
function wsObs(r) { return (r && Array.isArray(r.price_observations)) ? r.price_observations : []; }
function wsPriceObs(r) {
  var O = wsObs(r), good = [];
  for (var i = 0; i < O.length; i++) {
    var o = O[i];
    if (o && o.date && o.currency && o.kind !== "rental" && typeof o.amount === "number" && isFinite(o.amount)) good.push(o);
  }
  if (!good.length) return null;
  good.sort(function (a, b) {
    if (a.date < b.date) return -1;
    if (a.date > b.date) return 1;
    var m = wsMarkOrder(a.kind) - wsMarkOrder(b.kind);
    if (m) return m;
    return a.amount - b.amount;
  });
  return good[good.length - 1];
}
function wsRentalObs(r) {
  var O = wsObs(r), good = [];
  for (var i = 0; i < O.length; i++) {
    var o = O[i];
    if (o && o.kind === "rental" && o.date && o.currency && typeof o.amount === "number" && isFinite(o.amount)) good.push(o);
  }
  if (!good.length) return null;
  good.sort(function (a, b) { return a.date < b.date ? -1 : a.date > b.date ? 1 : 0; });
  return good[good.length - 1];
}

// Everything the worksheet may read from the record, with the shared provenance badge of each
// value. A field the record does not carry is null — never a guess.
function wsCatalog(r, fx) {
  var o = wsPriceObs(r);
  var rate = o ? fxRate(o.currency, fx) : null;
  var bw = wsNum(r.battery_wh), bc = wsNum(r.battery_capacity_wh);
  var bat = bw !== null ? { value: bw, field: "battery_wh" } : (bc !== null ? { value: bc, field: "battery_capacity_wh" } : null);
  var rt = wsNum(r.runtime_h), ct = wsNum(r.charge_time_full_min);
  var sw = typeof r.battery_swappable === "boolean" ? r.battery_swappable : null;
  var wp = (typeof r.warranty_period === "string" && r.warranty_period.trim()) ? r.warranty_period.trim() : null;
  return {
    price: o ? { obs: o, amount: o.amount, currency: o.currency, date: o.date, kind: o.kind, source: o.source || "",
        note: o.note || "", rate: rate, krw: rate == null ? null : o.amount * rate, field: "price_observations",
        badge: pvBadge(r, "price_observations"), prov: provenance(r, "price_observations").l } : null,
    rental: wsRentalObs(r),
    runtime: rt !== null ? { value: rt, field: "runtime_h", badge: pvBadge(r, "runtime_h"), prov: provenance(r, "runtime_h").l } : null,
    battery: bat ? { value: bat.value, field: bat.field, badge: pvBadge(r, bat.field), prov: provenance(r, bat.field).l } : null,
    charge: ct !== null ? { value: ct, field: "charge_time_full_min", badge: pvBadge(r, "charge_time_full_min"), prov: provenance(r, "charge_time_full_min").l } : null,
    swappable: sw !== null ? { value: sw, field: "battery_swappable", badge: pvBadge(r, "battery_swappable"), prov: provenance(r, "battery_swappable").l } : null,
    warranty: wp !== null ? { text: wp, field: "warranty_period", badge: pvBadge(r, "warranty_period"), prov: provenance(r, "warranty_period").l } : null,
    recordDate: r.last_verified || null,
    fxDate: fx && fx.date ? fx.date : null,
    fxSource: fx ? (fx.source_url || fx.source || "") : ""
  };
}

// ---- arithmetic ----
function wsUnion() {
  var out = [];
  for (var i = 0; i < arguments.length; i++) {
    var a = arguments[i] || [];
    for (var j = 0; j < a.length; j++) if (out.indexOf(a[j]) < 0) out.push(a[j]);
  }
  return out;
}
function wsNeed(missing) { return missing.length ? t("ws_need", { items: missing.map(function (k) { return t(k); }).join(", ") }) : ""; }
function wsFxSuffix(cur, rate, fxDate) {
  if (cur === "KRW") return "";
  return t("ws_fx_suffix", { rate: numText(rate), cur: cur, fxdate: fxDate || "—" });
}

// One pass over the assumptions; every line is null until all values it needs are published or
// entered. Returns {cur, rateCur, c, lines, ...} with the same numbers the page renders and the CSV
// exports.
function wsCalc(r, fx, st) {
  st = st || {};
  var c = wsCatalog(r, fx);
  var cur = WS_CUR.indexOf(st.cur) >= 0 ? st.cur : WS_DEFAULT_CUR;
  var rateCur = fxRate(cur, fx);
  var years = wsPos(st.years);
  var shifts = wsNonNeg(st.shifts), hours = wsNonNeg(st.hours), days = wsNonNeg(st.days);
  var elec = wsNonNeg(st.elec), service = wsNonNeg(st.service);
  var interval = wsPos(st.batt_years), bCost = wsNonNeg(st.batt_cost);
  var userPrice = wsNonNeg(st.price);
  var runtime = c.runtime ? wsPos(c.runtime.value) : wsPos(st.runtime);
  var battery = c.battery ? wsPos(c.battery.value) : wsPos(st.battery);

  // 1. Purchase price: the dated catalog observation, or the user's own quoted price when the
  //    record publishes no dated price. Never the undated legacy price_usd, never a rental rate.
  var purchaseKrw = null, native = null, pBasis = "", pMissing = [];
  if (c.price) {
    native = { amount: c.price.amount, currency: c.price.currency };
    purchaseKrw = c.price.krw;
    if (purchaseKrw === null) pBasis = t("ws_need_fx");
    else pBasis = t("ws_b_purchase_cat", { amount: money(c.price.amount, c.price.currency), kind: kindText(c.price.kind), date: c.price.date })
      + wsFxSuffix(c.price.currency, c.price.rate, c.fxDate);
  } else if (userPrice !== null) {
    native = { amount: userPrice, currency: cur };
    purchaseKrw = rateCur == null ? null : userPrice * rateCur;
    pBasis = purchaseKrw === null ? t("ws_need_fx") : t("ws_b_purchase_user", { amount: money(userPrice, cur) }) + wsFxSuffix(cur, rateCur, c.fxDate);
  } else {
    pMissing = ["ws_f_price"];
    pBasis = wsNeed(pMissing);
  }

  // 2. Charges per day = shifts/day × hours/shift ÷ runtime per charge.
  var cMissing = [];
  if (runtime === null) cMissing.push("ws_f_runtime");
  if (shifts === null) cMissing.push("ws_a_shifts");
  if (hours === null) cMissing.push("ws_a_hours");
  var chargesDay = (runtime !== null && shifts !== null && hours !== null) ? shifts * hours / runtime : null;
  var chargesBasis = chargesDay === null ? wsNeed(cMissing)
    : t("ws_b_charges", { shifts: numText(shifts), hours: numText(hours), runtime: numText(runtime) });

  // 3. Energy per charge = battery capacity (Wh) ÷ 1000.
  var kwhMissing = battery === null ? ["ws_f_battery"] : [];
  var kwhCharge = battery === null ? null : battery / 1000;
  var kwhChargeBasis = kwhCharge === null ? wsNeed(kwhMissing) : t("ws_b_kwh_charge", { wh: numText(battery) });

  // 4. Energy per year = charges/day × operating days/year × energy per charge.
  var yMissing = wsUnion(cMissing, kwhMissing, days === null ? ["ws_a_days"] : []);
  var energyYr = (chargesDay !== null && days !== null && kwhCharge !== null) ? chargesDay * days * kwhCharge : null;
  var energyYrBasis = energyYr === null ? wsNeed(yMissing)
    : t("ws_b_kwh_year", { charges: numText(chargesDay), days: numText(days), kwh: numText(kwhCharge) });

  // 5. Energy over ownership = energy/year × years.
  var tMissing = wsUnion(yMissing, years === null ? ["ws_a_years"] : []);
  var energyTotal = (energyYr !== null && years !== null) ? energyYr * years : null;
  var energyTotalBasis = energyTotal === null ? wsNeed(tMissing)
    : t("ws_b_kwh_total", { kwh: numText(energyYr), years: numText(years) });

  // 6. Electricity cost = energy over ownership × electricity price per kWh (converted to KRW).
  var eMissing = wsUnion(tMissing, elec === null ? ["ws_a_elec"] : []);
  var elecKrw = null, elecBasis = "";
  if (energyTotal !== null && elec !== null) {
    if (rateCur == null) elecBasis = t("ws_need_fx");
    else elecKrw = energyTotal * elec * rateCur;
    elecBasis = elecBasis || (t("ws_b_elec", { kwh: numText(energyTotal), price: numText(elec), cur: cur }) + wsFxSuffix(cur, rateCur, c.fxDate));
  } else {
    elecBasis = wsNeed(eMissing);
  }

  // 7. Service contract = purchase price × service % per year × years.
  var sMissing = wsUnion(pMissing, service === null ? ["ws_a_service"] : [], years === null ? ["ws_a_years"] : []);
  var serviceKrw = null;
  if (purchaseKrw !== null && service !== null && years !== null) serviceKrw = purchaseKrw * (service / 100) * years;
  var serviceBasis = serviceKrw === null ? wsNeed(sMissing)
    : t("ws_b_service", { price: krwText(purchaseKrw), pct: numText(service), years: numText(years) });

  // 8. Battery replacements = floor(years ÷ interval) × cost per battery.
  var bMissing = wsUnion(years === null ? ["ws_a_years"] : [], interval === null ? ["ws_a_batt_years"] : [],
    bCost === null ? ["ws_a_batt_cost"] : []);
  var replacements = (years !== null && interval !== null) ? Math.floor(years / interval + 1e-9) : null;
  var battKrw = null, battBasis = "";
  if (replacements !== null && bCost !== null) {
    if (rateCur == null) battBasis = t("ws_need_fx");
    else battKrw = replacements * bCost * rateCur;
    battBasis = battBasis || (t("ws_b_battery", { years: numText(years), interval: numText(interval), n: String(replacements), cost: numText(bCost), cur: cur })
      + wsFxSuffix(cur, rateCur, c.fxDate));
  } else {
    battBasis = wsNeed(bMissing);
  }

  // 9. Total over ownership = the four cost lines, and only when all four have a value.
  var totalKrw = null, totalBasis = "";
  if (purchaseKrw !== null && elecKrw !== null && serviceKrw !== null && battKrw !== null) {
    totalKrw = purchaseKrw + elecKrw + serviceKrw + battKrw;
    totalBasis = t("ws_b_total", { purchase: krwText(purchaseKrw), elec: krwText(elecKrw), service: krwText(serviceKrw), battery: krwText(battKrw) });
  } else {
    var allMissing = wsUnion(pMissing, eMissing, sMissing, bMissing);
    totalBasis = allMissing.length ? wsNeed(allMissing) : t("ws_total_blank");
  }

  // 10. Average per year = total ÷ years.
  var pyKrw = (totalKrw !== null && years !== null) ? totalKrw / years : null;
  var pyBasis;
  if (pyKrw !== null) pyBasis = t("ws_b_per_year", { total: krwText(totalKrw), years: numText(years) });
  else if (totalKrw === null) pyBasis = totalBasis;
  else pyBasis = wsNeed(["ws_a_years"]);

  var lines = [
    { key: "purchase", labelKey: "ws_l_purchase", unit: "krw", value: purchaseKrw, native: native, basis: pBasis, missing: pMissing },
    { key: "charges_day", labelKey: "ws_l_charges_day", unit: "ws_u_charge_day", value: chargesDay, basis: chargesBasis, missing: cMissing },
    { key: "kwh_charge", labelKey: "ws_l_kwh_charge", unit: "ws_u_kwh", value: kwhCharge, basis: kwhChargeBasis, missing: kwhMissing },
    { key: "kwh_year", labelKey: "ws_l_kwh_year", unit: "ws_u_kwh", value: energyYr, basis: energyYrBasis, missing: yMissing },
    { key: "kwh_total", labelKey: "ws_l_kwh_total", unit: "ws_u_kwh", value: energyTotal, basis: energyTotalBasis, missing: tMissing },
    { key: "elec", labelKey: "ws_l_elec", unit: "krw", value: elecKrw, basis: elecBasis, missing: eMissing },
    { key: "service", labelKey: "ws_l_service", unit: "krw", value: serviceKrw, basis: serviceBasis, missing: sMissing },
    { key: "battery", labelKey: "ws_l_battery", unit: "krw", value: battKrw, basis: battBasis, missing: bMissing },
    { key: "total", labelKey: "ws_l_total", unit: "krw", value: totalKrw, basis: totalBasis, missing: wsUnion(pMissing, eMissing, sMissing, bMissing) },
    { key: "per_year", labelKey: "ws_l_per_year", unit: "krw", value: pyKrw, basis: pyBasis, missing: years === null ? ["ws_a_years"] : [] }
  ];
  return {
    cur: cur, rateCur: rateCur, fxDate: c.fxDate, c: c,
    vals: { years: years, shifts: shifts, hours: hours, days: days, elec: elec, service: service, interval: interval,
      bCost: bCost, userPrice: userPrice, runtime: runtime, battery: battery, chargesDay: chargesDay, kwhCharge: kwhCharge,
      energyYr: energyYr, energyTotal: energyTotal, replacements: replacements, purchaseKrw: purchaseKrw,
      elecKrw: elecKrw, serviceKrw: serviceKrw, battKrw: battKrw, totalKrw: totalKrw, pyKrw: pyKrw },
    lines: lines
  };
}

// ---- HTML: published catalog values table ----
function wsHost(u) {
  var s = String(u || "").replace(/^https?:\/\/(www\.)?/, "");
  return s.length > 42 ? s.slice(0, 39) + "…" : s;
}
function wsSourceCell(u) {
  return u ? `<a href="${esc(u)}" target="_blank" rel="noopener">${esc(wsHost(u))}</a>` : "—";
}
function wsFallbackInput(id, ariaKey, value) {
  var v = value === null || value === undefined ? "" : String(value);
  var label = t(ariaKey);
  return `<input class="wsfall" id="${esc(id)}" type="number" min="0" step="any" inputmode="decimal" value="${esc(v)}" aria-label="${esc(label)}" placeholder="${esc(t("ws_input_ph"))}">`;
}

function wsCatalogHTML(r, fx, st) {
  st = st || {};
  var c = wsCatalog(r, fx);
  var dateTxt = c.recordDate ? esc(c.recordDate) : `<span class="muted">${esc(t("ws_undated"))}</span>`;
  var recSrc = wsSourceCell(r.official_url);
  var h = `<thead><tr><th>${esc(t("ws_col_value"))}</th><th>${esc(t("ws_col_data"))}</th><th>${esc(t("ws_col_prov"))}</th><th>${esc(t("ws_col_date"))}</th><th>${esc(t("ws_col_source"))}</th></tr></thead><tbody>`;
  // Purchase price: the dated observation, or "price not published" with a blank field for the user.
  if (c.price) {
    var p = c.price;
    var val = `${esc(money(p.amount, p.currency))} <span class="muted">(${esc(kindText(p.kind))})</span>`
      + (p.krw != null ? `<div class="small">${krwText(p.krw)}</div>` : "")
      + (p.note ? `<div class="small muted">${esc(p.note)}</div>` : "");
    h += `<tr data-row="price"><td>${esc(t("ws_c_price"))}</td><td>${val}</td><td>${p.badge}</td><td>${esc(p.date)}</td><td class="small">${wsSourceCell(p.source)}</td></tr>`;
  } else {
    var extra = "";
    if (c.rental) {
      extra = `<div class="small muted">${esc(t("ws_price_note_rental", { amount: money(c.rental.amount, c.rental.currency), kind: kindText(c.rental.kind), date: c.rental.date }))}</div>`;
    } else if (r.price_usd != null || r.price_note) {
      extra = `<div class="small muted">${esc(t("ws_price_note_legacy"))}</div>`;
    }
    h += `<tr data-row="price"><td>${esc(t("ws_c_price"))}</td><td><span class="muted">${esc(t("ws_price_none"))}</span>${extra}`
      + `<div>${wsFallbackInput("wsPrice", "ws_f_price", st.price)}</div></td><td>—</td><td>—</td><td class="small">—</td></tr>`;
  }
  // Runtime per charge: published value with badge and date, or a blank field for the user.
  if (c.runtime) {
    h += `<tr data-row="runtime"><td>${esc(t("ws_c_runtime"))}</td><td>${esc(numText(c.runtime.value))} ${esc(t("ws_u_hour"))}</td><td>${c.runtime.badge}</td><td>${dateTxt}</td><td class="small">${recSrc}</td></tr>`;
  } else {
    h += `<tr data-row="runtime"><td>${esc(t("ws_c_runtime"))}</td><td><span class="muted">${esc(t("ws_not_published"))}</span> <div>${wsFallbackInput("wsRuntime", "ws_f_runtime", st.runtime)}</div></td><td>—</td><td>—</td><td class="small">—</td></tr>`;
  }
  // Battery capacity: published value (battery_wh, else battery_capacity_wh), or a blank field.
  if (c.battery) {
    h += `<tr data-row="battery"><td>${esc(t("ws_c_battery"))}</td><td>${esc(numText(c.battery.value))} ${esc(t("ws_u_wh"))}</td><td>${c.battery.badge}</td><td>${dateTxt}</td><td class="small">${recSrc}</td></tr>`;
  } else {
    h += `<tr data-row="battery"><td>${esc(t("ws_c_battery"))}</td><td><span class="muted">${esc(t("ws_not_published"))}</span> <div>${wsFallbackInput("wsBattery", "ws_f_battery", st.battery)}</div></td><td>—</td><td>—</td><td class="small">—</td></tr>`;
  }
  // These rows appear only when the record carries the value (never estimated, never a fallback).
  if (c.charge) {
    h += `<tr data-row="charge"><td>${esc(t("ws_c_charge"))}</td><td>${esc(numText(c.charge.value))} ${esc(t("ws_u_min"))}</td><td>${c.charge.badge}</td><td>${dateTxt}</td><td class="small">${recSrc}</td></tr>`;
  }
  if (c.swappable) {
    h += `<tr data-row="swappable"><td>${esc(t("ws_c_swap"))}</td><td>${c.swappable.value ? esc(t("yes")) : esc(t("no"))}</td><td>${c.swappable.badge}</td><td>${dateTxt}</td><td class="small">${recSrc}</td></tr>`;
  }
  if (c.warranty) {
    h += `<tr data-row="warranty"><td>${esc(t("ws_c_warranty"))}</td><td>${esc(c.warranty.text)}</td><td>${c.warranty.badge}</td><td>${dateTxt}</td><td class="small">${recSrc}</td></tr>`;
  }
  // FX rate row: the existing FX table and its rate date.
  h += `<tr data-row="fx"><td>${esc(t("ws_c_fx"))}</td><td>${esc(fxNote(fx))}</td><td class="small">ECB</td><td>${esc(c.fxDate || "—")}</td><td class="small">${wsSourceCell(c.fxSource)}</td></tr>`;
  return h + "</tbody>";
}

// ---- HTML: the plain arithmetic table ----
function wsLinesHTML(res) {
  var h = `<thead><tr><th>${esc(t("ws_col_item"))}</th><th>${esc(t("ws_col_amount"))}</th><th>${esc(t("ws_col_basis"))}</th></tr></thead><tbody>`;
  for (var i = 0; i < res.lines.length; i++) {
    var L = res.lines[i], amt;
    if (L.value === null) amt = `<span class="muted">—</span>`;
    else if (L.unit === "krw") {
      amt = krwText(L.value);
      if (L.native) amt += ` <span class="muted small">(${esc(money(L.native.amount, L.native.currency))})</span>`;
    } else {
      amt = `${esc(numText(L.value))} <span class="muted small">${esc(t(L.unit))}</span>`;
    }
    h += `<tr data-line="${esc(L.key)}"><td>${esc(t(L.labelKey))}</td><td class="num">${amt}</td><td class="small">${esc(L.basis)}</td></tr>`;
  }
  return h + "</tbody>";
}

// Everything the page renders for one robot and one set of assumptions.
function wsView(r, fx, st) {
  var res = wsCalc(r, fx, st);
  return { res: res, catalog: wsCatalogHTML(r, fx, st), lines: wsLinesHTML(res) };
}

// ---- CSV export: the same rows the page shows, no formatting, blank stays blank ----
function wsCsvNum(v) {
  if (v === null || v === undefined || !isFinite(v)) return "";
  return String(Math.round(v * 1e4) / 1e4);
}
function wsCsvCell(v) {
  if (v === null || v === undefined) return "";
  var s = String(v);
  return /[",\n\r]/.test(s) ? '"' + s.replace(/"/g, '""') + '"' : s;
}
function wsCSV(r, fx, st) {
  var c = wsCatalog(r, fx), res = wsCalc(r, fx, st), cur = res.cur;
  var recSrc = r.official_url || "";
  var rows = [];
  // catalog values
  if (c.price) {
    var p = c.price;
    var note = kindText(p.kind) + (p.krw != null ? " · KRW " + numText(Math.round(p.krw)) : "") + (p.note ? " · " + p.note : "");
    rows.push(["catalog", t("ws_c_price"), wsCsvNum(p.amount), p.currency, note, "price_observations", t("pv_" + p.prov), p.date, p.source || ""]);
  } else {
    rows.push(["catalog", t("ws_c_price"), "", "", t("ws_price_none"), "price_observations", "", "", ""]);
  }
  if (c.runtime) rows.push(["catalog", t("ws_c_runtime"), wsCsvNum(c.runtime.value), "h", "", "runtime_h", t("pv_" + c.runtime.prov), c.recordDate || "", recSrc]);
  if (c.battery) rows.push(["catalog", t("ws_c_battery"), wsCsvNum(c.battery.value), "Wh", "", c.battery.field, t("pv_" + c.battery.prov), c.recordDate || "", recSrc]);
  if (c.charge) rows.push(["catalog", t("ws_c_charge"), wsCsvNum(c.charge.value), "min", "", "charge_time_full_min", t("pv_" + c.charge.prov), c.recordDate || "", recSrc]);
  if (c.swappable) rows.push(["catalog", t("ws_c_swap"), c.swappable.value ? "true" : "false", "", "", "battery_swappable", t("pv_" + c.swappable.prov), c.recordDate || "", recSrc]);
  if (c.warranty) rows.push(["catalog", t("ws_c_warranty"), c.warranty.text, "", "", "warranty_period", t("pv_" + c.warranty.prov), c.recordDate || "", recSrc]);
  if (fx && fx.rates) {
    var curs = [];
    if (c.price && c.price.currency !== "KRW" && fx.rates[c.price.currency] != null) curs.push(c.price.currency);
    if (cur !== "KRW" && fx.rates[cur] != null && curs.indexOf(cur) < 0) curs.push(cur);
    for (var i = 0; i < curs.length; i++) {
      rows.push(["catalog", t("ws_c_fx") + " " + curs[i], wsCsvNum(fx.rates[curs[i]]), "KRW per " + curs[i], "ECB reference rate", "", "", fx.date || "", fx.source_url || ""]);
    }
  }
  // the user's assumptions (only the boxes that were filled in)
  var IN_UNIT = { years: "ws_u_years", shifts: "ws_u_shifts", hours: "ws_u_hours", days: "ws_u_days", elec: "ws_u_elec",
    service: "ws_u_service", batt_years: "ws_u_batt_years", batt_cost: "ws_u_batt_cost" };
  for (var k in IN_UNIT) {
    var v = wsNonNeg(st ? st[k] : null);
    if (v !== null) rows.push(["input", t(keyLabel(k)), wsCsvNum(v), t(IN_UNIT[k]), "", k, "", "", ""]);
  }
  if (!c.price && wsNonNeg(st ? st.price : null) !== null) rows.push(["input", t("ws_f_price"), wsCsvNum(st.price), cur, "", "price", "", "", ""]);
  if (!c.runtime && wsNonNeg(st ? st.runtime : null) !== null) rows.push(["input", t("ws_f_runtime"), wsCsvNum(st.runtime), "h", "", "runtime", "", "", ""]);
  if (!c.battery && wsNonNeg(st ? st.battery : null) !== null) rows.push(["input", t("ws_f_battery"), wsCsvNum(st.battery), "Wh", "", "battery", "", "", ""]);
  // calculated lines
  for (var j = 0; j < res.lines.length; j++) {
    var L = res.lines[j];
    var unit = L.unit === "krw" ? "KRW" : t(L.unit);
    var val = L.value === null ? "" : wsCsvNum(L.unit === "krw" ? Math.round(L.value) : L.value);
    rows.push(["line", t(L.labelKey), val, unit, L.basis, "", "", "", ""]);
  }
  var head = ["section", "item", "value", "unit", "basis", "field", "provenance", "date", "source"];
  return "\ufeff" + [head].concat(rows).map(function (row) { return row.map(wsCsvCell).join(","); }).join("\n") + "\n";
}
function keyLabel(k) {
  for (var i = 0; i < WS_NUM.length; i++) if (WS_NUM[i][0] === k) return WS_NUM[i][1];
  return k;
}

// ---- robot page entry (robot.html) ----
function worksheetEntryHTML(r) {
  var page = (typeof LANG !== "undefined" && LANG === "ko") ? "worksheet.ko.html" : "worksheet.html";
  return `<div class="panel" id="worksheet"><h2>${t("ws_title")}</h2><p class="small muted">${t("ws_entry_note")}</p>`
    + `<p style="margin:0"><a class="btn inline" data-lt="worksheet" href="${page}?id=${encodeURIComponent(r.id)}">${t("ws_entry_link")}</a></p></div>`;
}

// ---- page wiring (worksheet.html / worksheet.ko.html) ----
function wsInit() {
  if (typeof document === "undefined" || !document.getElementById) return;
  var byId = function (id) { return document.getElementById(id); };
  if (!byId("wsCatalog") || !byId("wsLines")) return;
  var robotEl = byId("wsRobot"), copyEl = byId("wsCopy"), expEl = byId("wsExport");
  var MONEY_IDS = { years: "wsYears", shifts: "wsShifts", hours: "wsHours", days: "wsDays", elec: "wsElec",
    service: "wsService", batt_years: "wsBattYears", batt_cost: "wsBattCost" };
  var curEl = byId("wsCur");
  var robot = null, meta = null, fx = null, aliases = null, aliasFrom = null;
  var st = wsState(location.search);

  function readInputs() {
    for (var k in MONEY_IDS) { var el = byId(MONEY_IDS[k]); st[k] = el ? wsNonNeg(el.value) : null; }
    if (curEl) st.cur = WS_CUR.indexOf(curEl.value) >= 0 ? curEl.value : WS_DEFAULT_CUR;
  }
  function writeInputs() {
    for (var k in MONEY_IDS) { var el = byId(MONEY_IDS[k]); if (el) el.value = st[k] === null || st[k] === undefined ? "" : String(st[k]); }
    if (curEl) curEl.value = WS_CUR.indexOf(st.cur) >= 0 ? st.cur : WS_DEFAULT_CUR;
  }
  function syncURL() {
    try { history.replaceState(null, "", location.pathname + wsQuery(st)); } catch (e) {}
  }
  function bindFallback() {
    var map = { wsPrice: "price", wsRuntime: "runtime", wsBattery: "battery" };
    Object.keys(map).forEach(function (id) {
      var el = byId(id);
      if (el) el.oninput = function () { st[map[id]] = wsNonNeg(el.value); render(false); };
    });
  }
  function render(rebuild) {
    readInputs();
    syncURL();
    var statusEl = byId("wsStatus"), lineEl = byId("wsRobotLine"), snapEl = byId("wsSnapshot");
    if (!robot) {
      if (statusEl) statusEl.textContent = st.id ? t("ws_notfound") : t("ws_pick");
      if (lineEl) lineEl.innerHTML = "";
      byId("wsCatalog").innerHTML = "";
      byId("wsLines").innerHTML = "";
      if (snapEl) snapEl.textContent = "";
      if (expEl) expEl.disabled = true;
      return;
    }
    if (statusEl) statusEl.textContent = "";
    if (lineEl) {
      var nm = (LANG === "ko" && robot.name_ko) ? robot.name_ko : robot.name;
      var mk = (LANG === "ko" && robot.manufacturer_ko) ? robot.manufacturer_ko : (robot.manufacturer || "");
      lineEl.innerHTML = `<a href="robot.html?id=${encodeURIComponent(robot.id)}">${esc(mk)} ${esc(nm)} ↗</a>`
        + (aliasFrom ? ` ${aliasNoticeHTML(aliasFrom, robot.id)}` : "");
    }
    if (rebuild) {
      byId("wsCatalog").innerHTML = wsCatalogHTML(robot, fx, st);
      bindFallback();
    }
    var res = wsCalc(robot, fx, st);
    byId("wsLines").innerHTML = wsLinesHTML(res);
    if (snapEl) snapEl.textContent = t("ws_snapshot", { d: (meta && meta.updated) ? meta.updated : "—" });
    if (expEl) expEl.disabled = false;
  }
  function setRobot(r, nameText, from) {
    robot = r;
    st.id = r ? r.id : null;
    aliasFrom = r && from ? from : null;
    st.price = null; st.runtime = null; st.battery = null;
    if (robotEl) robotEl.value = r ? (String(r.manufacturer || "") + " " + String(r.name || "")).trim() : (nameText || "");
    render(true);
  }

  loadData().then(function (d) {
    meta = d.meta;
    var robots = d.robots;
    return Promise.all([loadFx(), aliasLoad()]).then(function (pair) { fx = pair[0]; aliases = pair[1]; return { robots: robots }; });
  }).then(function (o) {
    var robots = o.robots;
    var dl = byId("wsRobots");
    if (dl) {
      var opts = [];
      for (var i = 0; i < robots.length; i++) {
        var r = robots[i];
        opts.push(`<option value="${esc((String(r.manufacturer || "") + " " + String(r.name || "")).trim())}">${esc(r.id)}</option>`);
      }
      dl.innerHTML = opts.join("");
    }
    var foot = byId("foot");
    if (foot) foot.innerHTML = footer(meta);
    // fill the assumption boxes from the URL first, then look up the robot
    writeInputs();
    if (st.id) {
      var found = null;
      for (var j = 0; j < robots.length; j++) if (robots[j].id === st.id) found = robots[j];
      if (!found && aliases) {
        var ah = aliasResolve(st.id, aliases);
        if (ah.movedFrom) {
          for (var j2 = 0; j2 < robots.length; j2++) if (robots[j2].id === ah.id) { found = robots[j2]; aliasFrom = ah.movedFrom; break; }
        }
      }
      if (found) {
        robot = found;
        st.id = found.id;
        if (robotEl) robotEl.value = (String(found.manufacturer || "") + " " + String(found.name || "")).trim();
        render(true);
      } else {
        if (robotEl) robotEl.value = st.id;
        render(false);
      }
    } else {
      render(false);
    }
    for (var k in MONEY_IDS) {
      var el = byId(MONEY_IDS[k]);
      if (el) el.oninput = function () { render(false); };
    }
    if (curEl) curEl.onchange = function () { render(false); };
    if (robotEl) robotEl.onchange = function () {
      var txt = robotEl.value;
      if (!String(txt || "").trim()) { setRobot(null, ""); return; }
      var r2 = wsPickRobot(txt, robots, aliases);
      if (r2) {
        var ah2 = aliases ? aliasResolve(String(txt || "").trim(), aliases) : { movedFrom: null };
        setRobot(r2, txt, ah2.movedFrom ? txt.trim() : null);
      }
      else {
        var statusEl = byId("wsStatus");
        if (statusEl) { statusEl.textContent = t("ws_notfound"); statusEl.className = "small"; }
      }
    };
    if (copyEl) copyEl.onclick = async function () {
      try { await navigator.clipboard.writeText(location.href); copyEl.textContent = t("ws_copied"); }
      catch (e) { copyEl.textContent = t("ws_copy_fail"); }
      setTimeout(function () { copyEl.textContent = t("ws_copy"); }, 2200);
    };
    if (expEl) expEl.onclick = function () {
      if (!robot) return;
      var out = wsCSV(robot, fx, st);
      var a = document.createElement("a");
      a.href = URL.createObjectURL(new Blob([out], { type: "text/csv" }));
      a.download = "robot-catalog-cost-worksheet-" + robot.id + ".csv";
      a.click();
      if (typeof gtag === "function") gtag("event", "worksheet_export", { robot_id: robot.id });
    };
  }).catch(function () {
    var el = byId("wsStatus");
    if (el) el.textContent = t("sf_error");
  });
}
