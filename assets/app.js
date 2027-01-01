const CATS=["AMR","AGV","Humanoid","Quadruped","Wheel-legged","Indoor delivery","Outdoor delivery","Mobile platform","Misc"];
const CAT_COLORS={"AMR":"#2f5bea","AGV":"#7a5af8","Humanoid":"#e04f16","Quadruped":"#16b364","Wheel-legged":"#0ba5ec","Indoor delivery":"#ee46bc","Outdoor delivery":"#eaaa08","Mobile platform":"#8a94a6","Misc":"#667085"};
// ---- theme (set before paint) ----
const THEME=localStorage.getItem("theme")||(matchMedia("(prefers-color-scheme: dark)").matches?"dark":"light");
document.documentElement.dataset.theme=THEME;
function toggleTheme(){const t=document.documentElement.dataset.theme==="dark"?"light":"dark";document.documentElement.dataset.theme=t;localStorage.setItem("theme",t);
 const b=document.getElementById("themeBtn");if(b)b.textContent=t==="dark"?"☀️":"🌙";document.dispatchEvent(new Event("themechange"));}
// ---- language ----
let LANG=localStorage.getItem("lang")||((navigator.language||"").toLowerCase().startsWith("ko")?"ko":"en");if(!I18N[LANG])LANG="en";
document.documentElement.lang=LANG;
function t(k,v){let s=(I18N[LANG]&&I18N[LANG][k])??I18N.en[k]??k;if(v)for(const x in v)s=s.replace("{"+x+"}",v[x]);return s;}
function tv(s){return LANG==="ko"&&VALUE_KO[s]?VALUE_KO[s]:s;} // translate a data value (category, status…)
function setLang(l){localStorage.setItem("lang",l);location.reload();}
// ---- accessibility (issue #182) ----
// A control with no visible <label> names itself through the string table: data-i18n-ph reuses the
// placeholder string (a search box), data-i18n-aria="key" names any other control (a select a script
// fills). scripts/check_a11y.py looks for ariaFromKey() to know that both attributes become a name.
function ariaFromKey(e){e.setAttribute("aria-label",t(e.dataset.i18nAria));}
function ariaFromPlaceholder(e){const s=t(e.dataset.i18nPh);e.placeholder=s;e.setAttribute("aria-label",s);}
function applyI18n(){document.querySelectorAll("[data-i18n]").forEach(e=>e.textContent=t(e.dataset.i18n));
 document.querySelectorAll("[data-i18n-ph]").forEach(ariaFromPlaceholder);
 document.querySelectorAll("[data-i18n-aria]").forEach(ariaFromKey);}
document.addEventListener("DOMContentLoaded",applyI18n);
// ---- helpers ----
const FEATURES=[["api_support","api"],["sdk_available","sdk"],["ros_support","ros"],["ros2_support","ros2"],["onboard_compute","onboard"]];
// Developer-readiness filters (issue #29): each one narrows the list, nothing is scored.
const SIMK=["urdf","mjcf","usd","isaac","mujoco","gazebo"];
const hasSim=(r,k)=>!!(r.sim_models&&r.sim_models[k]);
// Software ecosystem (issue #186): the SDK languages, the simulation formats and the ROS distributions a
// record states. Every one of these reads a maker value the record already holds; nothing is derived.
const sdkLangs=r=>(r.sdk&&Array.isArray(r.sdk.languages))?r.sdk.languages:[];
const simFormats=r=>SIMK.filter(k=>hasSim(r,k));
const rosDistros=r=>Array.isArray(r.ros_distros)?r.ros_distros:[];
const DEV_FILTERS=[["sdk",r=>r.sdk_available===true||!!r.sdk],["ros2",r=>r.ros2_support===true],["urdf",r=>hasSim(r,"urdf")],["mjcf",r=>hasSim(r,"mjcf")],["usd",r=>hasSim(r,"usd")||hasSim(r,"isaac")],["mujoco",r=>hasSim(r,"mjcf")||hasSim(r,"mujoco")],["oss",r=>!!(r.sdk&&r.sdk.open_source===true)||(r.open_source_repos||[]).length>0],["apio",r=>r.api_access==="open"],["distro",r=>rosDistros(r).length>0]];
const esc=s=>String(s??"").replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
const fmt=(v,u="")=>v===null||v===undefined||v===""?"—":(typeof v==="number"?(+v.toFixed(2)).toLocaleString():esc(v))+(u?` ${u}`:"");
const yn=v=>v===true?`<span class="badge yes">${t("yes")}</span>`:v===false?`<span class="badge no">${t("no")}</span>`:`<span class="badge unk">${t("ns")}</span>`;
const kmh=mps=>mps==null?null:mps*3.6;
const css=n=>getComputedStyle(document.documentElement).getPropertyValue(n).trim();
function nav(on){const links=[["index.html","nav_robots"],["korea.html","nav_korea"],["use/index.html","nav_use"],["maker/index.html","nav_makers"],["chips.html","nav_chips"],["dashboard.html","nav_dash"],["table.html","nav_table"],["explore.html","nav_explore"],["interop.html","nav_interop"],["sitefit.html","nav_sitefit"],["pipeline.html","nav_pipeline"],["launches.html","nav_launches"],["shortlist.html","nav_shortlist"],["worksheet.html","nav_worksheet"],["specs.html","nav_specs"],["glossary.html","nav_glossary"],["flywheel.html","nav_flywheel"],["freshness.html","nav_fresh"],["data.html","nav_data"]];
document.write(`<header class="top"><a class="brand" href="index.html">🤖 ${t("brand")}</a><nav>${links.map(([h,k])=>`<a href="${h}" class="${on===h?"on":""}">${t(k)}</a>`).join("")}</nav>
<div class="tools"><div class="seg">${Object.entries(LANGS).map(([k,l])=>`<button class="${k===LANG?"on":""}" onclick="setLang('${k}')">${l}</button>`).join("")}</div>
<button class="iconbtn" id="themeBtn" title="${t("theme_dark")} / ${t("theme_light")}" onclick="toggleTheme()">${THEME==="dark"?"☀️":"🌙"}</button></div></header>`);}
function footer(meta){const ko=LANG==="ko";return `<footer>${t("footer")} ${meta&&meta.updated?t("updated",{d:esc(meta.updated)}):""}<div class="small" style="margin-top:6px"><a href="changes${ko?".ko":""}.html">${t("nav_changes")}</a> · <a href="use/index${ko?".ko":""}.html">${t("nav_use")}</a> · <a href="maker/index${ko?".ko":""}.html">${t("nav_makers")}</a></div></footer>`}
async function loadData(){return (await fetch("data/robots.json",{cache:"no-cache"})).json();}
// ---- maker profile pages (issue #174) ----
// scripts/build_makers.py writes one page per manufacturer with at least MAKER_MIN models, English
// and Korean. Its file name is the maker name lowercased with every run of other characters turned
// into one hyphen — the same rule as makerSlug() here. Two names that slugify alike (a spelling
// difference such as "UBTECH Robotics" / "UBTech Robotics") keep their own page: the one that sorts
// later gets a "-2" suffix, in the same alphabetical order as the builder.
const MAKER_MIN=2;
const makerSlug=n=>String(n||"").toLowerCase().replace(/[^a-z0-9]+/g,"-").replace(/^-+|-+$/g,"");
function makerPage(robots,name){const counts={};
 robots.forEach(r=>{if(r.manufacturer)counts[r.manufacturer]=(counts[r.manufacturer]||0)+1});
 if((counts[name]||0)<MAKER_MIN)return "";
 const used=new Set();let slug="";
 Object.keys(counts).sort().forEach(n=>{if(counts[n]<MAKER_MIN)return;let s=makerSlug(n);
  if(used.has(s)){let i=2;while(used.has(s+"-"+i))i++;s=s+"-"+i;}
  used.add(s);if(n===name)slug=s;});
 return slug?"maker/"+slug+(LANG==="ko"?".ko":"")+".html":"";}
// ---- maker spec-gap report (issue #260) ----
// scripts/build_api.py gives every maker name a slug (all makers, alphabetical, ".-2" on a
// collision); scripts/build_maker_gaps.py anchors each maker in makers-gaps.html with that slug.
function apiMakerSlug(robots,name){const names=[...new Set(robots.map(r=>r.manufacturer).filter(Boolean))].sort();
 const used=new Set();let out="";
 for(const n of names){let s=makerSlug(n);if(used.has(s)){let i=2;while(used.has(s+"-"+i))i++;s=s+"-"+i;}used.add(s);if(n===name){out=s;break;}}
 return out;}
// ---- data completeness and per-value provenance (issue #26) ----
// Core fields: the values this catalog keeps for every robot. A core field is a group of record
// keys that count as one: 'dims' needs all three of L/W/H (every); 'price' is any one of a USD
// figure, a stated price note or a dated price observation (some), because a record migrated to
// dated observations carries price_usd: null / price_note: null by rule. Fields that cannot apply
// to a robot are left out of that robot's denominator, so a
// legged robot is not marked down for having no wheel size: wheel diameter and wheel count apply
// to Wheeled / Tracked / Wheel-legged robots, DoF to Legged / Wheel-legged robots.
const CORE_BASE=[["dims",["length_mm","width_mm","height_mm"]],["weight_kg"],["payload_kg"],["max_speed_mps"],["runtime_h"],["battery_wh"],["ip_rating"],["release_year"],["price",["price_usd","price_note","price_observations"],"any"],["api_support"],["sdk_available"],["ros_support"],["onboard_compute"],["sensors"]];
const CORE_WHEEL=[["wheel_diameter_mm"],["wheel_count"]];
const CORE_LEG=[["dof"]];
const hasVal=v=>v!==null&&v!==undefined&&!(Array.isArray(v)&&!v.length)&&!(typeof v==="string"&&!v.trim());
function coreFields(r){const f=CORE_BASE.slice(),l=r.locomotion||"";
 if(l==="Wheeled"||l==="Tracked"||l==="Wheel-legged")f.push(...CORE_WHEEL);
 if(l==="Legged"||l==="Wheel-legged")f.push(...CORE_LEG);return f;}
// A group is full when every listed key has a value, or when the group is marked 'any' and at least
// one key has one (the third element of a CORE_* entry).
function completeness(r){const f=coreFields(r);let n=0;
 f.forEach(g=>{const keys=g[1]||[g[0]],hit=g[2]==="any"?keys.some(k=>hasVal(r[k])):keys.every(k=>hasVal(r[k]));if(hit)n++;});
 return {n:n,d:f.length,pct:f.length?Math.round(100*n/f.length):0};}
// A value is 'derived' when the record's own note says it was computed rather than stated by the
// maker (e.g. "battery_wh computed from 48V×30Ah"). Only explicit wording counts, so a note that
// merely maps or bounds a value ("runtime_h = lower bound") stays out.
const DERIVED_WORD="(?:computed|derived|calculated)";
function derivedNote(r,key){const n=r.note||"";if(!n||!hasVal(r[key]))return null;
 const a=new RegExp("\\b"+key+"\\b[^.;]{0,24}"+DERIVED_WORD,"i"),b=new RegExp(DERIVED_WORD+"[^.;]{0,24}\\b"+key+"\\b","i");
 const sents=n.split(/[.;]\s+/);
 for(let i=0;i<sents.length;i++)if(a.test(sents[i])||b.test(sents[i]))return sents[i].trim();
 if(key==="battery_wh"){const m=n.match(new RegExp("[^.;]{0,60}[\\d.,]+\\s*Wh\\s*"+DERIVED_WORD,"i"));if(m)return m[0].trim().replace(/^[,;]\s*/,"");}
 return null;}
// Provenance of one value, from what the data records: a derivation note in the record wins, then
// the record's `verification` (official = checked against a maker source). No per-value provenance
// field exists in the data yet, so the record-level check is the basis -- and an unchecked record
// (verification null) is shown as unconfirmed rather than silently promoted.
function provenance(r,fields){const fs=Array.isArray(fields)?fields:[fields];
 for(let i=0;i<fs.length;i++){const s=derivedNote(r,fs[i]);if(s)return {l:"derived",why:t("pv_derived_t",{n:s})};}
 if(r.verification==="official")return {l:"official",why:t("pv_official_t")};
 return {l:"unconfirmed",why:r.verification==="unconfirmed"?t("pv_unconfirmed_t"):t("pv_unchecked_t")};}
function pvBadge(r,fields){const fs=Array.isArray(fields)?fields:[fields];
 if(!fs.some(k=>hasVal(r[k])))return "";
 const p=provenance(r,fs);
 return ` <span class="pv ${p.l}" title="${esc(p.why)}">${t("pv_"+p.l)}</span>`;}
function pvLegend(){return `<div class="pvlegend">${[["official","pv_official_s"],["derived","pv_derived_s"],["unconfirmed","pv_unconfirmed_s"]].map(([l,k])=>`<span><span class="pv ${l}">${t("pv_"+l)}</span> ${t(k)}</span>`).join("")}</div>`;}
const makerVerified=r=>r.verification==="official";
// ---- availability and where to buy (issue #178) ----
// A record's `availability` block holds only what the maker's own page states: the ISO 3166-1
// alpha-2 countries the robot is sold or supported in, how a buyer can order it, and the
// distributors the maker publishes. Nothing is filled in here, and a record without the block
// shows no availability panel and matches no country filter.
const ORDER_MODES=["direct","distributor-only","quote-only","pre-order","research-program"];
const orderKey=v=>"ord_"+String(v||"").replace(/-/g,"_");
function countryName(code){try{return new Intl.DisplayNames([LANG==="ko"?"ko":"en"],{type:"region"}).of(String(code))||String(code)}catch(e){return String(code)}}
function countryFlag(code){return String(code||"").toUpperCase().replace(/[A-Z]/g,c=>String.fromCodePoint(127397+c.charCodeAt(0)))}
function availBlock(r){return (r&&r.availability)||null;}
function soldIn(r){const a=availBlock(r);return (a&&a.sold_in)||[];}
function availSource(r){const a=availBlock(r);return a?(a.source||(a.sources||[])[0]||""):"";}
// ---- fleet interoperability (issue #187) ----
// A record's `interop` block holds only what the maker's own documentation states: the standard fleet
// interfaces it names (VDA 5050 and its version, the MassRobotics standard, OPC UA, Open-RMF, or
// vendor-only when the maker says the robot works only with its own fleet software) and the integration
// interfaces it publishes (REST API, MQTT, ROS 2, PLC I/O, WMS connector). Wording such as "open" is not
// read as VDA 5050 support, nothing is inferred, and a record without the block matches no filter.
const FLEET_PROTOCOLS=["VDA 5050 v1","VDA 5050 v2","VDA 5050 v3","VDA 5050","MassRobotics","OPC UA","Open-RMF","vendor-only"];
const INTEGRATION_INTERFACES=["REST API","MQTT","ROS 2","PLC I/O","WMS connector"];
function interopBlock(r){return (r&&r.interop)||null;}
function fleetProtocols(r){const i=interopBlock(r);return (i&&i.fleet_protocols)||[];}
function integrationInterfaces(r){const i=interopBlock(r);return (i&&i.integration_interfaces)||[];}
function interopSource(r){const i=interopBlock(r);return i?(i.source||(i.sources||[])[0]||""):"";}
const protoKey=v=>"fp_"+String(v).toLowerCase().replace(/[^a-z0-9]+/g,"_");
const ifaceKey=v=>"if_"+String(v).toLowerCase().replace(/[^a-z0-9]+/g,"_");
const protoLabel=v=>t(protoKey(v));
const ifaceLabel=v=>t(ifaceKey(v));
// ---- battery and charging (issue #192) ----
// A record carries only the battery and charging values its maker states: a maker-stated capacity in
// Wh, the chemistry, whether the pack is swappable, the full-charge time in minutes, autonomous
// docking, the dock type, opportunity charging and the battery safety certifications. Empty is not
// "no": a boolean is read only where the maker states true or false, and nothing is scored or ranked.
const DOCK_TYPES=["charging dock","battery swap station","wireless charging","cable","contact plate"];
const dockKey=v=>"dock_"+String(v||"").toLowerCase().replace(/[^a-z0-9]+/g,"_");
const dockLabel=v=>t(dockKey(v));
const hasBatteryInfo=r=>["battery_capacity_wh","battery_chemistry","battery_swappable","charge_time_full_min","auto_dock","dock_type","opportunity_charging","battery_certs"].some(k=>hasVal(r&&r[k]));
// ---- official downloads (issue #206) ----
// A record's `downloads` list holds only documents the maker publishes on its own site, documentation
// site or repository: datasheet, manual, CAD, URDF, MJCF, SDK or other. Nothing is inferred, and a
// record without the list shows no panel and matches no download filter.
const DOWNLOAD_TYPES=["datasheet","manual","cad","urdf","mjcf","sdk","other"];
const dlTypeKey=v=>"dl_type_"+String(v||"").toLowerCase().replace(/[^a-z0-9]+/g,"_");
const dlTypeLabel=v=>t(dlTypeKey(v));
function downloadList(r){return (r&&Array.isArray(r.downloads))?r.downloads.filter(d=>d&&d.url):[];}
function hasDownloads(r){return downloadList(r).length>0;}
function downloadTypes(r){const have=new Set(downloadList(r).map(d=>d.type));return DOWNLOAD_TYPES.filter(x=>have.has(x));}
// ---- simulation and developer assets (issue #277) ----
// A record's `dev_assets` list holds maker-official developer links only: a simulation model
// (urdf, mjcf, usd), a ROS 2 package (ros2), an SDK repository (sdk) or developer documentation
// (docs), each as {type, url, source_url}. Nothing is inferred, and a record without the list
// shows no panel and matches no dev_assets filter. The sim-model and ROS 2 filters also count the
// older maker fields they overlap (sim_models, ros2_support), so a record keeps matching either way.
const DEV_ASSET_TYPES=["urdf","mjcf","usd","ros2","sdk","docs"];
const daTypeKey=v=>"da_type_"+String(v||"").toLowerCase().replace(/[^a-z0-9]+/g,"_");
const daTypeLabel=v=>t(daTypeKey(v));
function devAssetList(r){return (r&&Array.isArray(r.dev_assets))?r.dev_assets.filter(d=>d&&d.url):[];}
function devAssetTypes(r){const have=new Set(devAssetList(r).map(d=>d.type));return DEV_ASSET_TYPES.filter(x=>have.has(x));}
function hasDevAsset(r,ty){return devAssetList(r).some(d=>d.type===ty);}
function hasOfficialSimModel(r){return hasDevAsset(r,"urdf")||hasDevAsset(r,"mjcf")||hasDevAsset(r,"usd")||!!(r&&r.sim_models&&Object.keys(r.sim_models).some(k=>SIMK.indexOf(k)>=0));}
function hasRos2Package(r){return hasDevAsset(r,"ros2")||(r&&r.ros2_support===true);}
function devAssetMatch(r,v){if(!v)return true;if(v==="sim")return hasOfficialSimModel(r);if(v==="ros2")return hasRos2Package(r);return hasDevAsset(r,v);}
// ---- product lineage (issue #235) ----
// A record's optional lineage values: the maker's own product family name, and the catalog ids the
// maker's page states as the previous / next model in that line. Nothing is inferred: a record
// without any of the three shows no lineage strip and matches no family filter.
function lineageFamily(r){return (r&&typeof r.product_family==="string")?r.product_family:"";}
function lineagePrev(r){return (r&&Array.isArray(r.predecessor_ids))?r.predecessor_ids:[];}
function lineageNext(r){return (r&&Array.isArray(r.successor_ids))?r.successor_ids:[];}
function hasLineage(r){return !!(lineageFamily(r)||lineagePrev(r).length||lineageNext(r).length);}
// Per-robot change history (data/history/<id>.json, written by scripts/merge.py): one entry per merge
// that added the record or changed a field, newest first, with old → new values and the source.
function changeListHTML(events){
 const fld=k=>esc(FIELD_LABEL[k]?t(FIELD_LABEL[k]):k);
 const val=(v,k)=>{const u=FIELD_UNIT[k];let s;if(v===null||v===undefined||v==="")s="—";else if(typeof v==="boolean")s=v?t("yes"):t("no");else if(typeof v==="object"){s=v instanceof Array?v.map(String).join("; "):JSON.stringify(v);if(s.length>120)s=s.slice(0,117)+"…";s=esc(s);}else s=esc(typeof v==="number"?v.toLocaleString():String(v));return s+(u&&v!==null&&v!==undefined&&v!==""?` ${u}`:"");};
 const badge=e=>e.type==="added"?"yes":e.type==="removed"?"no":"unk";
 const ev=events||[];
 const diff=e=>(e.changes||[]).length?`<ul>${e.changes.map(c=>`<li>${fld(c.field)}: <span class="muted">${val(c.from,c.field)}</span> → <b>${val(c.to,c.field)}</b></li>`).join("")}</ul>`:"";
 const item=e=>`<li><span class="badge ${badge(e)}">${t("cl_"+e.type)}</span> <b>${esc(e.date||"")}</b>${e.source?` <a href="${esc(e.source)}" target="_blank" rel="noopener">${t("ch_source")} ↗</a>`:""}${diff(e)}</li>`;
 return `<h2>${t("ch_title")}${ev.length?` <span class="muted small">${ev.length}</span>`:""}</h2><p class="muted small">${t("ch_sub")}</p>`+
  (ev.length?`<ul class="small ch">${ev.slice().reverse().map(item).join("")}</ul>`:`<p class="small muted">${t("ch_none")}</p>`)+
  `<p class="small"><a href="feed.xml">${t("ch_feed")}</a> · <a href="changelog.html">${t("ch_all")}</a></p>`;
}
