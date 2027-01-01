// Shortlist (issue #269): a star button on index cards, table rows and robot pages. The starred
// robot ids live in this browser's localStorage only — no account, no tracking of the list, up to
// 50 ids, in the order the user starred them. shortlist.html / shortlist.ko.html list the starred
// robots in a plain table with Export CSV (data/robots.csv column names, empty stays empty),
// Copy share link (?ids=a,b,c, read-only, no localStorage) and Clear.
// Nothing here scores, ranks, compares or diffs robots (Compare #34 is owner-deferred): rows stay
// in the order they were starred and every value is a catalogue field the record already carries.

const SL_KEY="shortlist";
const SL_MAX=50;

// The columns of the shortlist table and its CSV, in data/robots.csv column order. Each entry is
// [CSV column name, i18n label key, unit, display kind]. The CSV header repeats the robots.csv
// column names exactly; a value the record does not carry stays an empty cell.
const SL_COLUMNS=[
 ["name","robot","","name"],
 ["manufacturer","col_maker"],
 ["category","category","","tv"],
 ["release_year","col_year"],
 ["status","col_status","","tv"],
 ["length_mm","f_length","mm","num"],
 ["width_mm","f_width","mm","num"],
 ["height_mm","f_height","mm","num"],
 ["weight_kg","weight","kg","num"],
 ["payload_kg","payload","kg","num"],
 ["max_speed_mps","max_speed","m/s","num"],
 ["runtime_h","runtime","h","num"],
 ["battery_wh","battery","Wh","num"],
 ["ip_rating","ip"],
 ["api_support","api","","bool"],
 ["sdk_available","sdk","","bool"],
 ["onboard_compute","onboard","","bool"],
 ["ros_support","ros","","bool"],
 ["sensors","sensors","","list"],
 ["price_usd","price","USD","num"],
 ["price_note","col_pricenote"],
 ["official_url","f_official","","url"],
];

// ---- storage: localStorage, one JSON array of ids, at most 50, starred order ----
function shortlistClean(v){
  const out=[];
  if(!Array.isArray(v))return out;
  for(let i=0;i<v.length;i++){
    const id=v[i];
    if(typeof id==="string"&&id&&out.indexOf(id)<0&&out.length<SL_MAX)out.push(id);
  }
  return out;
}
function shortlistLoad(){
  try{return shortlistClean(JSON.parse(localStorage.getItem(SL_KEY)||"[]"));}
  catch(e){return [];}
}
function shortlistSave(ids){
  const clean=shortlistClean(ids);
  try{localStorage.setItem(SL_KEY,JSON.stringify(clean));}catch(e){}
  return clean;
}
function shortlistHas(id){return shortlistLoad().indexOf(id)>=0;}
// Add when it is not there (appended, so starred order is kept), remove when it is. A 51st id is
// refused: {ok:false, full:true} and the stored list is untouched.
function shortlistToggle(id){
  const ids=shortlistLoad();
  const at=ids.indexOf(id);
  if(at>=0){ids.splice(at,1);shortlistSave(ids);return {ok:true,on:false,full:false,count:ids.length,ids:ids};}
  if(ids.length>=SL_MAX)return {ok:false,on:false,full:true,count:ids.length,ids:ids};
  ids.push(id);
  shortlistSave(ids);
  return {ok:true,on:true,full:false,count:ids.length,ids:ids};
}
function shortlistClear(){shortlistSave([]);return [];}

// ---- share link: ?ids=a,b,c — read from the URL, never from localStorage ----
// Returns null when the address has no ids parameter (the page then reads localStorage), or the
// ordered, de-duplicated id list the link carries.
function shortlistIdsFromQuery(search){
  const s=String(search||"").replace(/^\?/,"");
  let raw=null;
  s.split("&").forEach(kv=>{
    if(!kv)return;
    const i=kv.indexOf("=");
    const k=i<0?kv:kv.slice(0,i);
    if(k!=="ids")return;
    raw=i<0?"":kv.slice(i+1);
  });
  if(raw===null)return null;
  const out=[];
  raw.split(",").forEach(part=>{
    let id=part.trim();
    try{id=decodeURIComponent(id);}catch(e){}
    if(id&&out.indexOf(id)<0)out.push(id);
  });
  return out;
}
function shortlistShareURL(base,ids){
  return base+"?ids="+(ids||[]).map(id=>encodeURIComponent(id)).join(",");
}
// Known records in the order of `ids`, the ids that are not in the catalogue (ignored, reported
// in a note), and any known ids past the 50-entry limit (also reported, not listed). An old id in
// data/aliases.json (issue #276) resolves to its current record and is listed in `moved` as
// [old_id, current_id] so the page can say so; an id in neither stays unknown.
function shortlistResolve(ids,robots,aliases){
  const by={};
  for(let i=0;i<(robots||[]).length;i++)by[robots[i].id]=robots[i];
  const rows=[],unknown=[],over=[],moved=[];
  for(let j=0;j<(ids||[]).length;j++){
    const id=ids[j];
    let cur=id,was=null;
    if(!by[id]&&aliases){const ah=aliasResolve(id,aliases);if(ah.movedFrom&&by[ah.id]){cur=ah.id;was=ah.movedFrom;}}
    const r=by[cur];
    if(!r){unknown.push(id);continue;}
    if(rows.some(function(x){return x.id===cur;}))continue;
    if(rows.length>=SL_MAX){over.push(cur);continue;}
    rows.push(r);
    if(was)moved.push([was,cur]);
  }
  return {rows:rows,unknown:unknown,over:over,moved:moved};
}

// ---- CSV: data/robots.csv column names, the same cell rules as scripts/catalog_data.py ----
function shortlistCsvCell(v){
  if(v===null||v===undefined)return "";
  if(typeof v==="boolean")return v?"true":"false";
  if(Array.isArray(v))return v.map(function(x){return x===null||x===undefined?"":String(x);}).join("; ");
  return String(v);
}
function shortlistCsvValue(v){
  const s=shortlistCsvCell(v);
  return /[",\n\r]/.test(s)?'"'+s.replace(/"/g,'""')+'"':s;
}
function shortlistCSV(rows){
  const head=SL_COLUMNS.map(function(c){return shortlistCsvValue(c[0]);}).join(",");
  const lines=(rows||[]).map(function(r){return SL_COLUMNS.map(function(c){return shortlistCsvValue(r[c[0]]);}).join(",");});
  return "\ufeff"+[head].concat(lines).join("\n")+"\n";
}

// ---- table ----
function shortlistLabel(c){const u=c[2];return t(c[1])+(u?" ("+u+")":"");}
function shortlistHost(u){
  const s=String(u||"").replace(/^https?:\/\/(www\.)?/,"");
  return s.length>42?s.slice(0,39)+"…":s;
}
function shortlistCellHTML(r,c){
  const k=c[0],kind=c[3]||"",v=r[k];
  if(k==="name"){
    const nm=LANG==="ko"?(r.name_ko||r.name):r.name;
    return `<td><a data-lt="shortlist_robot" href="robot.html?id=${encodeURIComponent(r.id)}">${esc(nm)}</a></td>`;
  }
  if(k==="manufacturer"){
    const m=LANG==="ko"?(r.manufacturer_ko||r.manufacturer):r.manufacturer;
    return `<td>${esc(m||"—")}</td>`;
  }
  if(k==="official_url"){
    return `<td>${v?`<a data-lt="shortlist_official" href="${esc(v)}" target="_blank" rel="noopener">${esc(shortlistHost(v))}</a>`:"—"}</td>`;
  }
  if(kind==="bool")return `<td>${yn(v)}</td>`;
  if(kind==="tv")return `<td>${v?esc(tv(v)):"—"}</td>`;
  if(kind==="list")return `<td class="small">${Array.isArray(v)&&v.length?v.map(esc).join(", "):"—"}</td>`;
  if(kind==="num")return `<td class="num">${fmt(v)}</td>`;
  return `<td>${v===null||v===undefined||v===""?"—":esc(v)}</td>`;
}
// A plain table in the given order — never sorted or ranked. The star column is left out in a
// shared (read-only) list.
function shortlistTableHTML(rows,opts){
  opts=opts||{};
  const star=opts.star!==false;
  const head=(star?`<th class="starcol">${esc(t("sl_col_star"))}</th>`:"")+SL_COLUMNS.map(function(c){return `<th>${esc(shortlistLabel(c))}</th>`;}).join("");
  const body=(rows||[]).map(function(r){
    const nm=LANG==="ko"&&r.name_ko?r.name_ko:r.name;
    return `<tr>${star?`<td class="starcol">${shortlistStarHTML(r.id,nm)}</td>`:""}${SL_COLUMNS.map(function(c){return shortlistCellHTML(r,c);}).join("")}</tr>`;
  }).join("");
  return `<thead><tr>${head}</tr></thead><tbody>${body}</tbody>`;
}

// ---- star button ----
function shortlistStarHTML(id,name,withText,cls){
  const on=shortlistHas(id);
  const label=t(on?"sl_star_remove_n":"sl_star_add_n",{name:name||id});
  const txt=withText?`${on?"★":"☆"} ${esc(t(on?"sl_in_list":"sl_star_add"))}`:(on?"★":"☆");
  return `<button type="button" class="star${withText?" starwith":""}${cls?" "+cls:""}" data-star="${esc(id)}" data-sl-name="${esc(name||id)}" data-sl-text="${withText?1:0}" data-lt="shortlist_star" aria-pressed="${on?"true":"false"}" aria-label="${esc(label)}" title="${esc(label)}">${txt}</button>`;
}
// Bring every star button on the page in line with what is stored now.
function shortlistSync(){
  if(typeof document==="undefined"||!document.querySelectorAll)return;
  document.querySelectorAll("[data-star]").forEach(function(b){
    const on=shortlistHas(b.dataset.star),name=b.dataset.slName||b.dataset.star;
    const label=t(on?"sl_star_remove_n":"sl_star_add_n",{name:name});
    b.setAttribute("aria-pressed",on?"true":"false");
    b.setAttribute("aria-label",label);
    b.title=label;
    if(b.dataset.slText==="1")b.textContent=(on?"★ ":"☆ ")+t(on?"sl_in_list":"sl_star_add");
    else b.textContent=on?"★":"☆";
  });
}
let SL_TOAST_T=null;
function shortlistToast(msg){
  if(typeof document==="undefined"||!document.body)return;
  let el=document.getElementById("slToast");
  if(!el){
    el=document.createElement("div");el.id="slToast";el.className="sltoast";el.setAttribute("role","status");
    document.body.appendChild(el);
  }
  el.textContent=msg;el.classList.add("on");
  if(SL_TOAST_T)clearTimeout(SL_TOAST_T);
  SL_TOAST_T=setTimeout(function(){el.classList.remove("on");},3200);
}
function shortlistInit(){
  if(typeof document==="undefined"||!document.addEventListener)return;
  document.addEventListener("click",function(e){
    const b=e.target&&e.target.closest?e.target.closest("[data-star]"):null;
    if(!b)return;
    e.preventDefault();
    const id=b.dataset.star,res=shortlistToggle(id);
    if(res.full)shortlistToast(t("sl_full",{max:SL_MAX}));
    shortlistSync();
    if(typeof gtag==="function")gtag("event","shortlist_star",{robot_id:id,starred:res.ok?res.on:shortlistHas(id),shortlist_size:res.count});
    if(typeof CustomEvent==="function")document.dispatchEvent(new CustomEvent("shortlistchange",{detail:res}));
  });
}
shortlistInit();
