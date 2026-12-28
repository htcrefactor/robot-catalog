// Use-case presets (issue #251): one-click filter bundles for table.html and index.html.
// A preset is a list of filters from data/presets.json and only sets filters the page already
// has: each filter reads a record field the catalog stores from a maker source (data/SCHEMA.md)
// — never a summary, a note or a derived value — and never fills one in. A preset does not score
// or rank a robot and leaves the page's own sort alone. Every applied filter is shown as a
// removable chip, a record whose maker states no value for a limited field is counted as
// "unknown" (not silently dropped), and the choice stays in the URL as ?preset=<slug>.

// Field -> how the filter is written, read from the page and matched against a record.
//   kind "text":   an exact value of a record field (category, status) — the page's select/chips
//   kind "verify": verification === "official" (the "Maker-verified only" checkbox, ?ver=1)
//   kind "num":    a minimum on a numeric field — reqfilter.js requirement minimum (?<req>_min)
//   kind "ip":     an IP rating at least the value — the same rule as reqfilter.js ipAtLeast
//   kind "price":  a ceiling on the published USD purchase price — same rule as table.html pmax
// `param` is the query-string key the page already writes for the filter; `req` is the
// requirement minimum's key in reqfilter.js.
const PRESET_FIELDS = {
  category: {ops: ["eq"], kind: "text", label: "category", param: "cat"},
  status: {ops: ["eq"], kind: "text", label: "col_status", param: "status"},
  verification: {ops: ["eq"], kind: "verify", label: "verified_only", value: "official", param: "ver"},
  payload_kg: {ops: ["gte"], kind: "num", label: "payload", unit: "kg", req: "payload"},
  runtime_h: {ops: ["gte"], kind: "num", label: "runtime", unit: "h", req: "runtime"},
  max_speed_mps: {ops: ["gte"], kind: "num", label: "max_speed", unit: "m/s", req: "speed"},
  max_slope_deg: {ops: ["gte"], kind: "num", label: "t_max_slope", unit: "°", req: "slope"},
  max_step_height_mm: {ops: ["gte"], kind: "num", label: "t_max_step", unit: "mm", req: "step"},
  ip_rating: {ops: ["ip_at_least"], kind: "ip", label: "ip", req: "ip"},
  battery_wh: {ops: ["gte"], kind: "num", label: "battery", unit: "Wh", req: "battery"},
  price_max_usd: {ops: ["price_max_usd"], kind: "price", label: "price", param: "pmax"}
};
const PRESET_PAGE_FIELDS = Object.keys(PRESET_FIELDS).filter(f => !PRESET_FIELDS[f].req);
const PRESET_REQ_FIELDS = Object.keys(PRESET_FIELDS).filter(f => PRESET_FIELDS[f].req);

// A number as the chips print it: 3500 -> "3,500", 1.5 -> "1.5".
function presetNum(v) {
  const n = Math.round((+v) * 100) / 100, s = String(n).split(".");
  return s[0].replace(/\B(?=(\d{3})+(?!\d))/g, ",") + (s[1] ? "." + s[1] : "");
}

// One record against one preset filter: "match", "fail", or "unknown" when the maker states no
// value for the field (the record is not counted as a match, and the count is shown on the chip).
function presetOutcome(r, f) {
  const spec = PRESET_FIELDS[f.field];
  if (!spec) return "fail";
  if (spec.kind === "verify") return r.verification === "official" ? "match" : "fail";
  if (spec.kind === "text") {
    const v = r[f.field];
    if (v === null || v === undefined || v === "") return "unknown";
    return v === f.value ? "match" : "fail";
  }
  if (spec.kind === "ip") {
    const ok = ipAtLeast(r.ip_rating, f.value);
    return ok === null ? "unknown" : (ok ? "match" : "fail");
  }
  if (spec.kind === "price") {
    const p = usdPrice(r);
    return p === null || p === undefined ? "unknown" : (p <= f.value ? "match" : "fail");
  }
  const v = r[f.field];
  if (typeof v !== "number" || isNaN(v)) return "unknown";
  return v >= f.value ? "match" : "fail";
}

function presetMatches(r, filters) {
  return filters.every(f => presetOutcome(r, f) === "match");
}

// Counts over the whole catalog for a filter bundle: match, fail, unknown (no filter fails but at
// least one value is not stated), and per field the records that pass every other filter and
// state no value for this one.
function presetStats(robots, filters) {
  const out = {match: 0, fail: 0, unknown: 0, per: {}};
  filters.forEach(f => { out.per[f.field] = 0; });
  robots.forEach(r => {
    const os = filters.map(f => presetOutcome(r, f));
    if (os.indexOf("fail") >= 0) out.fail++;
    else if (os.indexOf("unknown") >= 0) out.unknown++;
    else out.match++;
  });
  filters.forEach((f, i) => {
    out.per[f.field] = robots.filter(r => presetOutcome(r, f) === "unknown" &&
      filters.every((g, j) => j === i || presetOutcome(r, g) === "match")).length;
  });
  return out;
}

// One filter as a chip label, in the current language.
function presetCondText(f) {
  const spec = PRESET_FIELDS[f.field];
  if (!spec) return String(f.field);
  if (spec.kind === "verify") return t(spec.label);
  if (spec.kind === "text") return t("preset_cond_eq", {label: t(spec.label), value: tv(f.value)});
  if (spec.kind === "price") return t("preset_cond_price", {label: t(spec.label), value: presetNum(f.value)});
  const val = spec.kind === "ip" ? String(f.value) : presetNum(f.value) + (spec.unit ? " " + spec.unit : "");
  return t("preset_cond_gte", {label: t(spec.label), value: val});
}

function presetSameFilters(a, b) {
  if (a.length !== b.length) return false;
  const key = f => f.field + "|" + f.op + "|" + String(f.value);
  const have = new Set(a.map(key));
  return b.every(f => have.has(key(f)));
}

function presetKey(slug) { return String(slug).replace(/-/g, "_"); }

// Wire the preset row (element `el`) on a page whose filters are the page-level fields above plus
// the shared requirement minimums `req` (assets/reqfilter.js). `page.get(field)` / `page.set(field,
// value)` read and write the page's own filter controls; `page.sync()` runs the page's writeURL()
// and render().
async function initPresets({el, robots, req, page}) {
  let cfg = null;
  try { cfg = await (await fetch("data/presets.json", {cache: "no-cache"})).json(); } catch (e) { cfg = null; }
  const PRESETS = (cfg && Array.isArray(cfg.presets)) ? cfg.presets : [];
  if (!PRESETS.length) {
    el.innerHTML = "";
    return {refresh: () => {}, applyPreset: () => {}, clearPresetFilters: () => {}, currentFilters: () => []};
  }

  // The current filter values, as filter objects, in PRESET_FIELDS order.
  function currentFilters() {
    const out = [];
    Object.keys(PRESET_FIELDS).forEach(field => {
      const spec = PRESET_FIELDS[field];
      const v = spec.req ? req.state[spec.req] : page.get(field);
      if (v === null || v === undefined || v === "") return;
      out.push({field, op: spec.ops[0], value: v});
    });
    return out;
  }

  function syncPresetURL(active) {
    const p = new URLSearchParams(location.search);
    if (active) p.set("preset", active.slug); else p.delete("preset");
    const qs = p.toString();
    history.replaceState(null, "", location.pathname + (qs ? "?" + qs : "") + location.hash);
  }

  function refresh() {
    const cur = currentFilters();
    const active = PRESETS.find(p => presetSameFilters(p.filters, cur)) || null;
    const chips = PRESETS.map(p => {
      const on = !!(active && active.slug === p.slug), k = presetKey(p.slug);
      const n = robots.filter(r => presetMatches(r, p.filters)).length;
      return `<button type="button" class="chip${on ? " on" : ""}" data-preset="${esc(p.slug)}" aria-pressed="${on}"` +
        ` title="${esc(t("preset_desc_" + k))}">${esc(t("preset_name_" + k))} <span class="presetn">(${n})</span></button>`;
    }).join(" ");
    let html = `<div class="chiprow presetrow"><span class="small muted" title="${esc(t("preset_title_t"))}">${esc(t("preset_title"))}</span> ${chips}</div>`;
    if (cur.length) {
      const st = presetStats(robots, cur), inc = req.state.unknown && req.active();
      const af = cur.map(f => {
        const label = presetCondText(f), unk = st.per[f.field] || 0;
        const txt = unk ? t("preset_cond_unknown", {f: label, n: unk}) : label;
        return `<button type="button" class="chip on af" data-af="${esc(f.field)}" aria-label="${esc(t("preset_remove", {f: txt}))}"` +
          ` title="${esc(unk ? t("preset_unknown_t") : t("preset_remove", {f: label}))}">${esc(txt)} ×</button>`;
      }).join(" ");
      html += `<div class="chiprow afrow" role="group" aria-label="${esc(t("preset_active"))}"><span class="small muted">${esc(t("preset_active"))}</span> ${af}` +
        ` <button type="button" class="btn afclear" data-afclear title="${esc(t("preset_clear_t"))}">${esc(t("preset_clear"))}</button></div>`;
      if (active) {
        const k = presetKey(active.slug);
        html += `<p class="small muted presetnote"><b>${esc(t("preset_name_" + k))}</b> — ${esc(t("preset_desc_" + k))}</p>`;
      }
      const stats = [t("preset_match_n", {n: st.match})];
      if (st.unknown) stats.push(t("preset_unknown_n", {n: st.unknown}) + (inc ? t("preset_note_included") : t("preset_note_unknown")));
      html += `<p class="small muted presetstats">${esc(stats[0])}${stats[1] ? " · " + esc(stats[1]) : ""}</p>`;
    }
    el.innerHTML = html;
    syncPresetURL(active);
  }

  // Clear every filter a preset can set (the page's other filters — search, country, … — stay).
  function clearPresetFilters() {
    PRESET_PAGE_FIELDS.forEach(f => page.set(f, ""));
    const vals = {unknown: false};
    PRESET_REQ_FIELDS.forEach(f => { vals[PRESET_FIELDS[f].req] = ""; });
    req.set(vals);
    page.sync();
  }

  function applyPreset(p) {
    PRESET_PAGE_FIELDS.forEach(f => page.set(f, ""));
    const vals = {};
    PRESET_REQ_FIELDS.forEach(f => { vals[PRESET_FIELDS[f].req] = ""; });
    p.filters.forEach(f => {
      const spec = PRESET_FIELDS[f.field];
      if (!spec) return;
      if (spec.req) vals[spec.req] = f.value; else page.set(f.field, f.value);
    });
    req.set(vals);
    page.sync();
  }

  function removeFilter(field) {
    const spec = PRESET_FIELDS[field];
    if (!spec) return;
    if (spec.req) req.set({[spec.req]: ""}); else page.set(field, "");
    page.sync();
  }

  el.addEventListener("click", e => {
    const b = e.target.closest ? e.target.closest("button") : null;
    if (!b) return;
    if (b.dataset.preset) {
      const p = PRESETS.find(x => x.slug === b.dataset.preset);
      if (!p) return;
      if (b.getAttribute("aria-pressed") === "true") clearPresetFilters(); else applyPreset(p);
    } else if (b.dataset.af) removeFilter(b.dataset.af);
    else if (b.hasAttribute("data-afclear")) clearPresetFilters();
  });

  // On load: ?preset=<slug> reproduces the bundle. An explicit filter parameter in the same
  // address (for example ?preset=warehouse-indoor&payload_min=50) wins for its own field.
  const P0 = new URLSearchParams(location.search);
  const want = PRESETS.find(p => p.slug === P0.get("preset"));
  let applied = false;
  if (want) {
    const vals = {};
    want.filters.forEach(f => {
      const spec = PRESET_FIELDS[f.field];
      if (!spec) return;
      if (spec.req) {
        if (!P0.has(spec.req + "_min")) { vals[spec.req] = f.value; applied = true; }
      } else if (spec.kind === "verify") {
        if (!P0.has("ver")) { page.set("verification", f.value); applied = true; }
      } else if (spec.kind === "price") {
        if (!P0.has("pmax")) { page.set(f.field, f.value); applied = true; }
      } else if (!P0.has(spec.param)) {
        page.set(f.field, f.value); applied = true;
      }
    });
    if (Object.keys(vals).length) req.set(vals);
  }
  if (applied) page.writeURL();
  return {refresh, applyPreset, clearPresetFilters, currentFilters};
}
