// Embeddable spec card (issue #254, extending #159): one robot from data/robots.json drawn as a
// compact card for an iframe (embed.html), the iframe snippet the robot page copies, and the same
// URL the static oEmbed files (data/oembed/<id>.json) point at. Only values the record already
// stores are shown — an empty spec is left out, never shown as 0 or a dash — and the card keeps the
// record's verification label. Nothing is filled in, scored or ranked.
// embed.html renders via embedCardHTML(); robot.html copies embedIframe(); scripts/build_oembed.py
// writes the same snippet and URL into data/oembed/<id>.json (scripts/test_embed.py checks they agree).

const EMBED_MAX_SPECS=6, EMBED_WIDTH=360, EMBED_HEIGHT=420;

// Headline specs: up to six recorded values, in a fixed order, each with its unit. A value the
// record leaves empty (or that is not a number/string it carries) produces no row, so an empty
// spec is omitted rather than printed as 0 or "—". A stored 0 stays 0.
function embedHeadlineSpecs(r){
  const out=[];
  const L=r.length_mm,W=r.width_mm,H=r.height_mm;
  if([L,W,H].some(hasVal)){
    const s=[L,W,H].every(hasVal)?`${fmt(L)} × ${fmt(W)} × ${fmt(H)} mm`
      :[["f_length",L],["f_width",W],["f_height",H]].filter(p=>hasVal(p[1])).map(p=>`${t(p[0])} ${fmt(p[1],"mm")}`).join(" · ");
    out.push(["dims",s]);
  }
  [["weight",r.weight_kg,"kg"],["payload",r.payload_kg,"kg"],["max_speed",r.max_speed_mps,"m/s"],
   ["runtime",r.runtime_h,"h"],["battery",r.battery_wh,"Wh"],["dof",r.dof,""],
   ["ip",r.ip_rating,""],["released",r.release_year,""]].forEach(([k,v,u])=>{
    if(hasVal(v))out.push([k,fmt(v,u)]);
  });
  return out.slice(0,EMBED_MAX_SPECS);
}

// The embed.html address: id, optional lang (en|ko) and theme (light|dark). The query string is
// plain here; embedIframe() escapes "&" for the attribute it writes.
function embedUrl(site,id,lang,theme){
  const q=["id="+encodeURIComponent(id)];
  if(lang==="en"||lang==="ko")q.push("lang="+lang);
  if(theme==="light"||theme==="dark")q.push("theme="+theme);
  return site+"embed.html?"+q.join("&");
}

// The iframe snippet a robot page copies. "&" is written as &amp; because the snippet is HTML to
// paste into a page.
function embedIframe(r,opt){
  opt=opt||{};
  const site=opt.site||new URL(".",location.href).href;
  const lang=(opt.lang||LANG)==="ko"?"ko":"en";
  const theme=(opt.theme||"light")==="dark"?"dark":"light";
  const url=embedUrl(site,r.id,lang,theme).replace(/&/g,"&amp;");
  const title=esc("Robot Catalog — "+r.manufacturer+" "+r.name);
  return `<iframe src="${url}" width="${EMBED_WIDTH}" height="${EMBED_HEIGHT}" title="${title}" loading="lazy" style="border:1px solid #e4e4e0;border-radius:12px;max-width:100%"></iframe>`;
}

function embedCardHTML(r,opt){
  opt=opt||{};
  const site=opt.site||new URL(".",location.href).href;
  const recUrl=site+"robot.html?id="+encodeURIComponent(r.id);
  const maker=LANG==="ko"&&r.manufacturer_ko?r.manufacturer_ko:r.manufacturer;
  const makerSub=LANG==="ko"?(r.manufacturer_ko?r.manufacturer:""):(r.manufacturer_ko||"");
  const name=LANG==="ko"&&r.name_ko?r.name_ko:r.name;
  const nameSub=LANG==="ko"?(r.name_ko?r.name:""):(r.name_ko||"");
  const pv=r.verification==="official"?["official",t("pv_official_t")]:["unconfirmed",r.verification==="unconfirmed"?t("pv_unconfirmed_t"):t("pv_unchecked_t")];
  const col=CAT_COLORS[r.category]||"#667085";
  const makerLine=[esc(maker)+(makerSub?` · ${esc(makerSub)}`:""),r.country?esc(tv(r.country)):""].filter(Boolean).join(" · ");
  const tags=`<span class="tag" style="background:${col}22;color:${col}">${esc(tv(r.category))}</span>`+
    (r.locomotion?`<span class="tag plain">${esc(tv(r.locomotion))}</span>`:"")+
    (r.status?`<span class="tag plain">${esc(tv(r.status))}</span>`:"")+
    `<span class="pv ${pv[0]}" title="${esc(pv[1])}" style="margin-left:0">${t("pv_"+pv[0])}</span>`;
  const specs=embedHeadlineSpecs(r);
  const kv=specs.map(([k,v])=>`<span>${t(k)}</span><span>${v}</span>`).join("");
  const photo=r.image_url?`<figure class="embedphoto"><img src="${esc(r.image_url)}" alt="${esc(name)}" loading="lazy"></figure>`:"";
  const foot=[
    r.official_url?`<a href="${esc(r.official_url)}" target="_blank" rel="noopener" title="${esc(r.official_url)}">${t("embed_official")} ↗</a>`:"",
    `<a href="${esc(recUrl)}" target="_blank" rel="noopener">${t("embed_open")} ↗</a>`,
    opt.checked?`<span class="muted">${t("embed_checked",{d:esc(opt.checked)})}</span>`:"",
  ].filter(Boolean).join("");
  return `<div class="card embedcard">
<div class="embedtop">${photo}<div class="embedhead">
<div class="mk">${makerLine}</div>
<div class="cn">${esc(name)}${nameSub?` <span class="muted small">${esc(nameSub)}</span>`:""}</div>
<div class="tags">${tags}</div>
</div></div>
${specs.length?`<div class="kv">${kv}</div>`:""}
<div class="foot">${foot}</div>
</div>`;
}
