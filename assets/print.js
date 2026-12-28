// Print-ready spec sheet (issue #240): one A4/Letter sheet per robot, built only from the values
// the record and its full spec sheet already store. Nothing is filled in, estimated, scored or
// ranked; an empty field is left out (never shown as zero) and an unconfirmed record keeps its
// "Unconfirmed" mark. Fields are grouped the same way as the glossary: PS_GROUPS is the same
// order as scripts/build_glossary.py GROUPS and assets/specs-i18n.js GROUP_KO, and spec-sheet rows
// keep the group data/specs/<id>.json gives them. robot.html renders the sheet into #printSheet;
// assets/style.css shows it only in print (@media print) and in the ?print=1 view (html.printview).

const PS_GROUPS=["Identity","Dimensions & Mass","Mobility & Performance","Terrain & Navigation Limits","Power & Battery","Charging & Docking","Environment & Protection","Sensors & Perception","Compute & Software","Connectivity & Interfaces","Payload & Mounting","Manipulation","Actuation & Joints","Safety & Compliance","Controls & Operation","Audio, Lights & HMI","Transport & Storage","Commercial","Support & warranty"];

// The source domain of a URL (www. stripped); the URL itself stays the link target.
const psHost=u=>{const m=String(u||"").match(/^[a-z][a-z0-9+.-]*:\/\/([^\/?#:\s]+)/i);return m?m[1].replace(/^www\./i,""):String(u||"");};
// Plain text of a value (tags dropped) — used for the empty check and the core/spec-sheet dedupe.
const psText=h=>String(h??"").replace(/<[^>]*>/g," ").replace(/\s+/g," ").trim();
const psKey=(label,text)=>String(label||"").toLowerCase().replace(/[^0-9a-z\u00c0-\uffff]+/g,"")+"|"+String(text||"").toLowerCase().replace(/[^0-9a-z\u00c0-\uffff]+/g,"");
const psYesNo=v=>v===true?t("yes"):v===false?t("no"):"";

// The robot page's own record fields (the glossary's "core fields on a robot page"), placed in
// the glossary group each one belongs to. A field the record leaves empty produces no row.
function psCoreRows(r, robots){
  const rows=[];
  const byId=id=>{const x=(robots||[]).find(q=>q.id===id);return x?`${x.manufacturer} ${x.name}`:id;};
  const dflt=r.official_url||(r.sources||[])[0]||"";
  const sdk=r.sdk||null;
  const add=(group,field,label,value,opts)=>{
    opts=opts||{};
    const text=psText(value);
    if(!text)return;
    rows.push({group,field:field||"",label:label,value:value,text:text,note:opts.note||"",
               source:opts.source!==undefined?(opts.source||""):dflt});
  };
  const num=(group,field,key,unit,opts)=>{
    if(!hasVal(r[field]))return;
    const v=r[field];
    let s=typeof v==="boolean"?psYesNo(v):fmt(v,unit||"");
    let note=(opts&&opts.note)||"";
    const d=typeof derivedNote==="function"?derivedNote(r,field):null;
    if(d){s+=` <span class="pv derived">${t("pv_derived")}</span>`;note=note||d;}
    add(group,field,t(key),s,{...opts,note});
  };

  // Identity — the maker's own product family and lineage.
  if(hasVal(r.product_family))add("Identity","product_family",t("lin_family"),esc(r.product_family),{source:r.lineage_source||dflt});
  if((r.predecessor_ids||[]).length)add("Identity","predecessor_ids",t("lin_prev"),r.predecessor_ids.map(id=>esc(byId(id))).join(", "),{source:r.lineage_source||dflt});
  if((r.successor_ids||[]).length)add("Identity","successor_ids",t("lin_next"),r.successor_ids.map(id=>esc(byId(id))).join(", "),{source:r.lineage_source||dflt});

  // Dimensions & Mass — length, width and height only when the record carries them.
  {const L=r.length_mm,W=r.width_mm,H=r.height_mm;
   if([L,W,H].some(hasVal)){
     const s=[L,W,H].every(hasVal)?`${fmt(L)} × ${fmt(W)} × ${fmt(H)} mm`
       :[["f_length",L],["f_width",W],["f_height",H]].filter(p=>hasVal(p[1])).map(p=>`${t(p[0])} ${fmt(p[1],"mm")}`).join(" · ");
     add("Dimensions & Mass","length_mm",t("dims"),s,{});
   }}
  num("Dimensions & Mass","weight_kg","weight","kg");

  // Mobility & Performance
  num("Mobility & Performance","payload_kg","payload","kg");
  if(hasVal(r.max_speed_mps))add("Mobility & Performance","max_speed_mps",t("max_speed"),`${fmt(r.max_speed_mps,"m/s")} (${fmt(kmh(r.max_speed_mps),"km/h")})`,{});
  num("Mobility & Performance","min_speed_mps","min_speed","m/s");
  num("Mobility & Performance","runtime_h","runtime","h");
  num("Mobility & Performance","battery_wh","battery","Wh");
  num("Mobility & Performance","dof","dof","");
  num("Mobility & Performance","wheel_diameter_mm","wheel_d","mm");
  num("Mobility & Performance","wheel_count","wheels","");

  // Terrain & Navigation Limits
  {const tp={source:r.terrain_source||dflt};
   num("Terrain & Navigation Limits","max_slope_deg","t_max_slope","°",tp);
   num("Terrain & Navigation Limits","max_step_height_mm","t_max_step","mm",tp);
   if(hasVal(r.stairs))add("Terrain & Navigation Limits","stairs",t("t_stairs"),esc(t("stairs_"+r.stairs)),tp);
   num("Terrain & Navigation Limits","stairs_max_riser_mm","t_stairs_riser","mm",tp);
   num("Terrain & Navigation Limits","min_turning_radius_mm","t_turn","mm",tp);
   num("Terrain & Navigation Limits","ground_clearance_mm","t_clearance","mm",tp);
   num("Terrain & Navigation Limits","min_door_width_mm","t_door","mm",tp);}

  // Power & Battery
  if(hasVal(r.battery_capacity_wh)&&r.battery_capacity_wh!==r.battery_wh)num("Power & Battery","battery_capacity_wh","batt_capacity","Wh");
  if(hasVal(r.battery_chemistry))add("Power & Battery","battery_chemistry",t("batt_chemistry"),esc(r.battery_chemistry),{});
  if(typeof r.battery_swappable==="boolean")add("Power & Battery","battery_swappable",t("batt_swappable"),psYesNo(r.battery_swappable),{});
  num("Power & Battery","charge_time_full_min","batt_charge_time","min");
  if(typeof r.opportunity_charging==="boolean")add("Power & Battery","opportunity_charging",t("batt_opp_charging"),psYesNo(r.opportunity_charging),{});

  // Charging & Docking
  if(typeof r.auto_dock==="boolean")add("Charging & Docking","auto_dock",t("batt_auto_dock"),psYesNo(r.auto_dock),{});
  if(hasVal(r.dock_type))add("Charging & Docking","dock_type",t("batt_dock_type"),esc(dockLabel(r.dock_type)),{});

  // Environment & Protection
  num("Environment & Protection","ip_rating","ip","");

  // Sensors & Perception
  if((r.sensors||[]).length)add("Sensors & Perception","sensors",t("sensors"),r.sensors.map(esc).join(", "),{});

  // Compute & Software — the robot page's "Build with it" values
  {const cp={source:r.compute_source||dflt};
   num("Compute & Software","onboard_compute","onboard","",cp);
   num("Compute & Software","compute_detail","compute","",cp);
   if(hasVal(r.compute_soc))add("Compute & Software","compute_soc",t("compute_soc"),esc(r.compute_soc),cp);
   if(hasVal(r.compute_tops))add("Compute & Software","compute_tops",t("compute_tops"),`${fmt(r.compute_tops,"TOPS")}${r.compute_tops_precision?` <span class="psnote-inline">${esc(r.compute_tops_precision)}</span>`:""}`,cp);
   num("Compute & Software","compute_memory_gb","compute_memory","GB",cp);}
  num("Compute & Software","api_support","api","");
  if(hasVal(r.api_access))add("Compute & Software","api_access",t("api_access"),esc(t("api_"+r.api_access)),{source:r.api_source||dflt});
  {const av=r.sdk_available==null&&sdk?true:r.sdk_available;
   if(av!==null&&av!==undefined){
     let s=typeof av==="boolean"?psYesNo(av):esc(String(av));
     const bits=[];
     if(r.sdk_name)bits.push(esc(r.sdk_name));
     if(sdk){
       if((sdk.languages||[]).length)bits.push(`${t("sdk_langs")}: ${sdk.languages.map(esc).join(", ")}`);
       if(sdk.open_source===true)bits.push(t("sdk_open"));else if(sdk.open_source===false)bits.push(t("sdk_closed"));
       if(sdk.license)bits.push(esc(sdk.license));
     }
     if(bits.length)s+=` <span class="psnote-inline">${bits.join(" · ")}</span>`;
     add("Compute & Software","sdk_available",t("sdk"),s,{source:(sdk&&sdk.url)||dflt});
   }}
  {const rs=r.ros_support==null&&r.ros2_support===true?true:r.ros_support;
   if(rs!==null&&rs!==undefined)add("Compute & Software","ros_support",t("ros"),typeof rs==="boolean"?psYesNo(rs):esc(String(rs)),{source:r.ros2_url||dflt});}
  if(r.ros2_support!==null&&r.ros2_support!==undefined)add("Compute & Software","ros2_support",t("ros2"),psYesNo(r.ros2_support),{source:r.ros2_url||dflt});
  if((r.ros_distros||[]).length)add("Compute & Software","ros_distros",t("ros_distros"),r.ros_distros.map(esc).join(", "),{source:r.ros_source||dflt});
  if(r.sim_models){const sims=SIMK.filter(k=>r.sim_models[k]);
   if(sims.length){const s=sims.map(k=>`<a href="${esc(r.sim_models[k].url||"")}" target="_blank" rel="noopener">${esc(t("sim_"+k))}</a>`).join(", ");
     add("Compute & Software","sim_models",t("sim_models"),s,{source:r.sim_models[sims[0]].url||dflt});}}
  if((r.open_source_repos||[]).length)add("Compute & Software","open_source_repos",t("oss_repos"),
    r.open_source_repos.map(o=>`<a href="${esc(o.url)}" target="_blank" rel="noopener">${esc(psHost(o.url))}</a>${o.license?` <span class="psnote-inline">${esc(o.license)}</span>`:""}`).join(", "),{source:r.open_source_repos[0].url||dflt});

  // Safety & Compliance
  {const sf={source:r.safety_source||dflt};
   if((r.certifications||[]).length)add("Safety & Compliance","certifications",t("certifications"),r.certifications.map(esc).join(", "),sf);
   if((r.safety_standards||[]).length)add("Safety & Compliance","safety_standards",t("standards"),r.safety_standards.map(esc).join(", "),sf);
   num("Safety & Compliance","safety_pl","perf_level","",sf);
   if(hasVal(r.safety_note))add("Safety & Compliance","safety_note",t("safety_note"),esc(r.safety_note),sf);}

  // Commercial — release year and the published price (dated observations first, as stored).
  if(hasVal(r.release_year))add("Commercial","release_year",t("released"),esc(String(r.release_year)),{});
  {const obs=typeof obsList==="function"?obsList(r):[];
   if(obs.length)obs.slice().reverse().forEach(o=>add("Commercial","price",t("price"),`${esc(money(o.amount,o.currency))} <span class="psnote-inline">${esc(kindText(o.kind))} · ${esc(o.date)}</span>`,{source:o.source||dflt}));
   else if(hasVal(r.price_usd))add("Commercial","price",t("price"),`${esc(money(r.price_usd,"USD"))} <span class="psnote-inline">${esc(t("price_legacy"))}</span>`,{});
   else if(hasVal(r.price_note))add("Commercial","price",t("price"),esc(r.price_note),{});}

  // Downloads — maker-published documents (the glossary's downloads field), one row per file.
  {const dls=typeof downloadList==="function"?downloadList(r):[];
   dls.forEach(d=>add(t("dl_title"),"downloads",dlTypeLabel(d.type)+(d.lang?` (${esc(d.lang)})`:""),
     `<a href="${esc(d.url)}" target="_blank" rel="noopener">${esc(d.label||d.url)}</a>`,{source:d.url}));}

  return rows;
}

// The full spec sheet's rows (data/specs/<id>.json), each under the group the data gives it.
// A spec row whose value is empty is left out; a stored 0 stays 0.
function psSpecRows(sp){
  const out=[];
  ((sp&&sp.specs)||[]).forEach(x=>{
    if(!x||!hasVal(x.value))return;
    const unit=x.unit||"";
    let value;
    if(typeof x.value==="boolean")value=psYesNo(x.value);
    else if(typeof x.value==="number")value=(+x.value.toFixed(4)).toLocaleString()+(unit?` ${esc(unit)}`:"");
    else value=esc(x.value)+(unit?` ${esc(unit)}`:"");
    const text=psText(value);
    if(!text)return;
    out.push({group:x.group||"Other",field:x.key||"",label:x.label||x.key||"",value:value,text:text,note:x.note||"",source:x.source||""});
  });
  return out;
}

// Core record fields and the full spec sheet merged into glossary groups, in glossary order.
// Extra groups (e.g. Downloads, or a group the spec sheet adds) follow at the end. A spec row
// whose label and value the record's own core row already prints is skipped, so the same pair
// is not printed twice in one group.
function printSheetGroups(r, sp, data){
  const core=psCoreRows(r,(data&&data.robots)||[]);
  const spec=psSpecRows(sp);
  const order=PS_GROUPS.slice();
  const by={};
  const push=(g,row)=>{if(!by[g]){by[g]=[];if(order.indexOf(g)<0)order.push(g);}by[g].push(row);};
  const seen={};
  core.forEach(x=>{push(x.group,x);(seen[x.group]=seen[x.group]||new Set()).add(psKey(x.label,x.text));});
  spec.forEach(x=>{const s=seen[x.group]||(seen[x.group]=new Set());const k=psKey(x.label,x.text);if(s.has(k))return;s.add(k);push(x.group,x);});
  return order.filter(g=>by[g]&&by[g].length).map(g=>({group:g,title:typeof tg==="function"?tg(g):g,rows:by[g]}));
}

// The whole print sheet as HTML: header (name, maker, category, status, photo, verification
// mark), the glossary-grouped tables with a source domain per row, and a footer with the check
// date, the catalog URL and the CC licence line.
function printSheetHTML(r, sp, data){
  const meta=(data&&data.meta)||{};
  const ko=typeof LANG!=="undefined"&&LANG==="ko";
  const groups=printSheetGroups(r,sp,data);
  const titleName=ko&&r.name_ko?r.name_ko:r.name;
  const titleSub=ko?(r.name_ko?r.name:""):(r.name_ko||"");
  const maker=ko&&r.manufacturer_ko?r.manufacturer_ko:r.manufacturer;
  const makerSub=ko?(r.manufacturer_ko?r.manufacturer:""):(r.manufacturer_ko||"");
  const summary=ko&&r.summary_ko?r.summary_ko:r.summary;
  const ver=r.verification==="official"?"official":"unconfirmed";
  const verBadge=`<span class="pv ${ver}">${t("pv_"+ver)}</span> <span class="psnote-inline">${t(ver==="official"?"pv_official_s":"pv_unconfirmed_s")}</span>`;
  const photo=r.image_url?`<figure class="psphoto"><img src="${esc(r.image_url)}" alt="${esc(titleName)}" loading="lazy">${r.image_source?`<figcaption>${t("print_photo_credit",{s:`<a href="${esc(r.image_source)}" target="_blank" rel="noopener">${esc(psHost(r.image_source))}</a>`})}</figcaption>`:""}</figure>`:"";
  const tables=groups.length?groups.map(g=>`<section class="psgroup"><h2>${esc(g.title)}</h2><table class="pst"><thead><tr><th>${t("print_field")}</th><th>${t("print_value")}</th><th>${t("print_source")}</th></tr></thead><tbody>${g.rows.map(x=>`<tr><td class="pslbl">${esc(x.label)}</td><td class="psval">${x.value}${x.note?`<div class="psnote">${esc(x.note)}</div>`:""}</td><td class="pssrc">${x.source?`<a href="${esc(x.source)}" target="_blank" rel="noopener">${esc(psHost(x.source))}</a>`:""}</td></tr>`).join("")}</tbody></table></section>`).join(""):`<p class="psempty">${t("print_no_values")}</p>`;
  const h=(typeof location!=="undefined"&&location.href)||"";
  const cut=h.indexOf("robot.html");
  const base=cut>=0?h.slice(0,cut):"https://htcrefactor.github.io/robot-catalog/";
  const catUrl=base+"robot.html?id="+encodeURIComponent(r.id);
  const lic=meta.license||"CC BY 4.0", licUrl=meta.license_url||"https://creativecommons.org/licenses/by/4.0/";
  const checked=r.last_verified?t("print_last_verified",{d:esc(r.last_verified)}):t("print_last_verified_none");
  const specChecked=(sp&&sp.checked)?` · ${t("print_spec_checked",{d:esc(sp.checked)})}`:"";
  return `<article class="psdoc">
<div class="psbar noprint"><button class="btn" id="printBtn2" type="button">${t("print_btn")}</button></div>
<header class="pshead">
<div class="psmain">
<div class="psmaker">${esc(maker)}${makerSub?` · ${esc(makerSub)}`:""}${r.country?` · ${esc(tv(r.country))}`:""}</div>
<h1 class="psname">${esc(titleName)}${titleSub?` <span class="pssub">${esc(titleSub)}</span>`:""}</h1>
<p class="pstags"><span class="tag">${esc(tv(r.category))}</span><span class="tag">${esc(tv(r.locomotion))}</span><span class="tag">${esc(tv(r.status))}</span></p>
<p class="psverify">${verBadge}</p>
${summary?`<p class="pssummary">${esc(summary)}</p>`:""}
</div>
${photo}
</header>
${tables}
<footer class="psfoot">
<div><b>${t("print_doc_label")}</b> · ${t("print_catalog_url",{u:`<a href="${esc(catUrl)}">${esc(catUrl)}</a>`})}</div>
<div>${checked}${specChecked}</div>
<div>${t("print_license",{l:esc(lic)})}<a href="${esc(licUrl)}" rel="license" target="_blank">${esc(licUrl)}</a></div>
<div class="psnote">${t("print_note")}</div>
</footer>
</article>`;
}
