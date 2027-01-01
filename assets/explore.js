// Scatter explorer (issue #268): pick any two numeric record fields and plot every robot that
// publishes both values as an inline SVG scatter, coloured by category, from data/robots.json —
// no library, no new data, no build step. A field is offered only when at least EX_MIN (30)
// robots carry a finite numeric value for it. A value the maker does not publish is never imputed;
// a robot missing either field is left out of the plot and counted as missing. Points are neutral
// (no fitted line) and the same points are also listed as an accessible table.

const EX_MIN=30;

// Candidate numeric record fields (data/SCHEMA.md), with the i18n label key and the unit shown
// beside it. exFields() keeps only the fields with at least EX_MIN populated numeric values.
const EX_CANDIDATES=[
  {key:"length_mm",label:"f_length",unit:"mm"},
  {key:"width_mm",label:"f_width",unit:"mm"},
  {key:"height_mm",label:"f_height",unit:"mm"},
  {key:"weight_kg",label:"weight",unit:"kg"},
  {key:"payload_kg",label:"payload",unit:"kg"},
  {key:"max_speed_mps",label:"max_speed",unit:"m/s"},
  {key:"min_speed_mps",label:"min_speed",unit:"m/s"},
  {key:"dof",label:"dof",unit:""},
  {key:"runtime_h",label:"runtime",unit:"h"},
  {key:"battery_wh",label:"battery",unit:"Wh"},
  {key:"battery_capacity_wh",label:"batt_capacity",unit:"Wh"},
  {key:"charge_time_full_min",label:"col_charge_time",unit:"min"},
  {key:"release_year",label:"released",unit:""},
  {key:"wheel_count",label:"wheels",unit:""},
  {key:"wheel_diameter_mm",label:"wheel_d",unit:"mm"},
  {key:"max_slope_deg",label:"t_max_slope",unit:"°"},
  {key:"max_step_height_mm",label:"t_max_step",unit:"mm"},
  {key:"stairs_max_riser_mm",label:"t_stairs_riser",unit:"mm"},
  {key:"min_turning_radius_mm",label:"t_turn",unit:"mm"},
  {key:"ground_clearance_mm",label:"t_clearance",unit:"mm"},
  {key:"compute_tops",label:"compute_tops",unit:"TOPS"},
  {key:"compute_memory_gb",label:"compute_memory",unit:"GB"}
];

// A field value counts only when the record stores a finite number (null, a string and NaN are
// not a value). Never a conversion, never a fallback to another field.
function exNum(v){return typeof v==="number"&&isFinite(v)?v:null;}
function exCountField(robots,key){let n=0;for(let i=0;i<robots.length;i++)if(exNum(robots[i][key])!==null)n++;return n;}

// The fields the page offers: candidate fields with >= EX_MIN populated numeric values.
function exFields(robots){
  const out=[];
  for(let i=0;i<EX_CANDIDATES.length;i++){
    const f=EX_CANDIDATES[i],n=exCountField(robots,f.key);
    if(n>=EX_MIN)out.push({key:f.key,label:f.label,unit:f.unit,count:n});
  }
  return out;
}
function exField(fields,key){
  for(let i=0;i<fields.length;i++)if(fields[i].key===key)return fields[i];
  return fields[0];
}
function exFieldLabel(f){return t(f.label)+(f.unit?" ("+f.unit+")":"");}
function exFieldOptions(fields){
  let h="";
  for(let i=0;i<fields.length;i++)h+="<option value=\""+esc(fields[i].key)+"\">"+esc(exFieldLabel(fields[i]))+"</option>";
  return h;
}
function exCatOptions(robots){
  let h="<option value=\"\">"+esc(t("ex_all_cats"))+"</option>";
  for(let i=0;i<CATS.length;i++){
    const c=CATS[i];
    let seen=false;for(let j=0;j<robots.length;j++)if(robots[j].category===c){seen=true;break;}
    if(seen)h+="<option value=\""+esc(c)+"\">"+esc(tv(c))+"</option>";
  }
  return h;
}

// ---- URL state: ?x=<field>&y=<field>&cat=<category>&log=1 ----
function exParam(search,key){
  const s=String(search||"").replace(/^\?/,"");
  if(!s)return null;
  const parts=s.split("&");
  for(let i=0;i<parts.length;i++){
    const kv=parts[i].split("=");
    let k=kv[0]||"";
    try{k=decodeURIComponent(k.replace(/\+/g," "));}catch(e){}
    if(k===key){
      let v=kv.slice(1).join("=");
      try{v=decodeURIComponent(v.replace(/\+/g," "));}catch(e){}
      return v;
    }
  }
  return null;
}
function exState(search,fields){
  const keys=fields.map(f=>f.key);
  const pick=(name,fallback)=>{const v=exParam(search,name);return v!==null&&keys.indexOf(v)>=0?v:fallback;};
  let x=pick("x",keys.indexOf("weight_kg")>=0?"weight_kg":(keys[0]||""));
  let y=pick("y",keys.indexOf("payload_kg")>=0?"payload_kg":(keys.indexOf(x)>=0&&keys.length>1?(keys[0]===x?keys[1]:keys[0]):x));
  if(x===y&&keys.length>1)y=keys.filter(k=>k!==x)[0];
  const cr=exParam(search,"cat");
  const cat=cr!==null&&CATS.indexOf(cr)>=0?cr:"";
  const log=exParam(search,"log")==="1";
  return {x:x,y:y,cat:cat,log:log};
}
function exQuery(st){
  const parts=["x="+encodeURIComponent(st.x),"y="+encodeURIComponent(st.y)];
  if(st.cat)parts.push("cat="+encodeURIComponent(st.cat));
  if(st.log)parts.push("log=1");
  if(st.focus)parts.push("focus="+encodeURIComponent(st.focus));
  return "?"+parts.join("&");
}
// Focus (issue #276): ?focus=<id> highlights one robot's point and table row. An old id in
// data/aliases.json resolves to its current record; an id that is neither is ignored.
function exFocus(search){
  const v=exParam(search,"focus");
  return v!==null&&v.trim()?v.trim():"";
}
function exFocusTarget(focus,robots,aliases){
  const raw=String(focus||"").trim();
  if(!raw)return {id:"",from:null};
  const ah=aliases?aliasResolve(raw,aliases):{id:raw,movedFrom:null};
  for(let i=0;i<(robots||[]).length;i++)if(robots[i].id===ah.id)return {id:ah.id,from:ah.movedFrom||null};
  return {id:"",from:null};
}

// ---- selection: only robots with both values are plotted ----
function exSelect(robots,st){
  const base=[];
  for(let i=0;i<robots.length;i++)if(!st.cat||robots[i].category===st.cat)base.push(robots[i]);
  const points=[];
  let mx=0,my=0,both=0,np=0;
  for(let i=0;i<base.length;i++){
    const r=base[i],xv=exNum(r[st.x]),yv=exNum(r[st.y]);
    if(xv===null)mx++;
    if(yv===null)my++;
    if(xv===null&&yv===null){both++;continue;}
    if(xv===null||yv===null)continue;
    if(st.log&&(xv<=0||yv<=0)){np++;continue;}
    points.push({r:r,x:xv,y:yv});
  }
  const total=base.length,plotted=points.length;
  return {total:total,plotted:plotted,missing:total-plotted,missingX:mx,missingY:my,bothMissing:both,nonPositive:np,points:points};
}

// ---- formatting and axes ----
function exFmt(v){
  if(v===null||v===undefined||!isFinite(v))return "—";
  const r=Math.abs(v)>=100?Math.round(v):Math.round(v*1000)/1000;
  const s=String(r),p=s.split(".");
  p[0]=p[0].replace(/\B(?=(\d{3})+(?!\d))/g,",");
  return p.join(".");
}
function exLinTicks(lo,hi,want){
  const out=[];
  if(!(hi>lo))return [lo];
  const raw=(hi-lo)/Math.max(1,want||6);
  const mag=Math.pow(10,Math.floor(Math.log(raw)/Math.LN10));
  const n=raw/mag;
  const step=(n<=1?1:n<=2?2:n<=2.5?2.5:n<=5?5:10)*mag;
  const start=Math.ceil(lo/step-1e-9)*step;
  for(let i=0;i<40;i++){
    const v=start+i*step;
    if(v>hi+step*1e-9)break;
    out.push(+v.toFixed(10));
  }
  return out;
}
// Log ticks are raw positive values (1, 2, 5 × 10^k), filtered to the plotted range; if that is
// still too many, only powers of ten are kept.
function exLogTicks(lo,hi){
  const l0=Math.log(lo)/Math.LN10,l1=Math.log(hi)/Math.LN10;
  const mult=[1,2,5],out=[];
  for(let e=Math.floor(l0)-1;e<=Math.ceil(l1)+1;e++)
    for(let i=0;i<mult.length;i++){
      const v=mult[i]*Math.pow(10,e);
      if(v>=lo*(1-1e-9)&&v<=hi*(1+1e-9))out.push(+v.toPrecision(12));
    }
  if(out.length>8){
    const p=out.filter(v=>{const l=Math.log(v)/Math.LN10;return Math.abs(l-Math.round(l))<1e-9;});
    if(p.length>=2)return p;
    const stepN=Math.ceil(out.length/8),th=[];
    for(let i=0;i<out.length;i+=stepN)th.push(out[i]);
    return th;
  }
  if(out.length>=2)return out;
  return lo===hi?[lo]:[lo,hi];
}

const EX_W=760,EX_H=470,EX_PL=68,EX_PR=20,EX_PT=20,EX_PB=58;
function exScatter(sel,st,fx,fy){
  const pts=sel.points;
  const xs=pts.map(p=>p.x),ys=pts.map(p=>p.y);
  const xlo=Math.min.apply(null,xs),xhi=Math.max.apply(null,xs);
  const ylo=Math.min.apply(null,ys),yhi=Math.max.apply(null,ys);
  const lx=v=>st.log?Math.log(v)/Math.LN10:v;
  const padv=(lo,hi)=>lo===hi?[lo-(st.log?0.5:Math.max(Math.abs(lo)*0.1,0.5)),hi+(st.log?0.5:Math.max(Math.abs(hi)*0.1,0.5))]:[lo-(hi-lo)*0.06,hi+(hi-lo)*0.06];
  const xd=padv(lx(xlo),lx(xhi)),yd=padv(lx(ylo),lx(yhi));
  const X=v=>EX_PL+(lx(v)-xd[0])/(xd[1]-xd[0])*(EX_W-EX_PL-EX_PR);
  const Y=v=>EX_PT+(1-(lx(v)-yd[0])/(yd[1]-yd[0]))*(EX_H-EX_PT-EX_PB);
  const xt=st.log?exLogTicks(xlo,xhi):exLinTicks(xd[0],xd[1],6);
  const yt=st.log?exLogTicks(ylo,yhi):exLinTicks(yd[0],yd[1],5);
  const xl=exFieldLabel(fx),yl=exFieldLabel(fy);
  const aria=t("ex_chart_aria",{x:xl,y:yl,n:pts.length});
  const parts=[];
  // grid lines and tick labels
  for(let i=0;i<xt.length;i++){
    const x=X(xt[i]).toFixed(1);
    parts.push("<line class=\"exgrid\" x1=\""+x+"\" y1=\""+EX_PT+"\" x2=\""+x+"\" y2=\""+(EX_H-EX_PB)+"\"/>");
    parts.push("<text class=\"exsub\" x=\""+x+"\" y=\""+(EX_H-EX_PB+17)+"\" text-anchor=\"middle\">"+esc(exFmt(xt[i]))+"</text>");
  }
  for(let i=0;i<yt.length;i++){
    const y=Y(yt[i]).toFixed(1);
    parts.push("<line class=\"exgrid\" x1=\""+EX_PL+"\" y1=\""+y+"\" x2=\""+(EX_W-EX_PR)+"\" y2=\""+y+"\"/>");
    parts.push("<text class=\"exsub\" x=\""+(EX_PL-6)+"\" y=\""+(Y(yt[i])+3).toFixed(1)+"\" text-anchor=\"end\">"+esc(exFmt(yt[i]))+"</text>");
  }
  // axes
  parts.push("<line class=\"exaxis\" x1=\""+EX_PL+"\" y1=\""+(EX_H-EX_PB)+"\" x2=\""+(EX_W-EX_PR)+"\" y2=\""+(EX_H-EX_PB)+"\"/>");
  parts.push("<line class=\"exaxis\" x1=\""+EX_PL+"\" y1=\""+EX_PT+"\" x2=\""+EX_PL+"\" y2=\""+(EX_H-EX_PB)+"\"/>");
  // axis titles
  parts.push("<text class=\"exlbl\" x=\""+((EX_PL+EX_W-EX_PR)/2).toFixed(1)+"\" y=\""+(EX_H-16)+"\" text-anchor=\"middle\">"+esc(xl)+"</text>");
  const ymid=((EX_PT+EX_H-EX_PB)/2).toFixed(1);
  parts.push("<text class=\"exlbl\" x=\"16\" y=\""+ymid+"\" text-anchor=\"middle\" transform=\"rotate(-90 16 "+ymid+")\">"+esc(yl)+"</text>");
  // points: one circle per robot, wrapped in a link to its robot page and coloured by category
  for(let i=0;i<pts.length;i++){
    const p=pts[i],r=p.r,cx=X(p.x).toFixed(1),cy=Y(p.y).toFixed(1);
    const col=CAT_COLORS[r.category]||CAT_COLORS.Misc;
    const title=r.name+" — "+(r.manufacturer||"")+" · "+xl+" "+exFmt(p.x)+" · "+yl+" "+exFmt(p.y);
    const foc=st.focus===r.id;
    parts.push("<a class=\"exptlink\" href=\"robot.html?id="+encodeURIComponent(r.id)+"\"><circle class=\"expt"+(foc?" exfocus":"")+"\" data-id=\""+esc(r.id)+"\" cx=\""+cx+"\" cy=\""+cy+"\" r=\""+(foc?"7":"4.5")+"\" fill=\""+esc(col)+"\"><title>"+esc(title)+"</title></circle></a>");
  }
  return "<svg class=\"exscatter\" viewBox=\"0 0 "+EX_W+" "+EX_H+"\" width=\""+EX_W+"\" height=\""+EX_H+"\" role=\"img\" aria-label=\""+esc(aria)+"\"><title>"+esc(aria)+"</title>"+parts.join("")+"</svg>";
}

// Legend: every category with at least one plotted point, its colour swatch and point count.
function exLegend(sel){
  const c={};
  for(let i=0;i<sel.points.length;i++){
    const k=sel.points[i].r.category||"Misc";
    c[k]=(c[k]||0)+1;
  }
  const out=[];
  for(let i=0;i<CATS.length;i++){
    const cat=CATS[i];
    if(!c[cat])continue;
    out.push("<span class=\"exleg\"><i class=\"exswatch\" style=\"background:"+esc(CAT_COLORS[cat])+"\"></i>"+esc(tv(cat))+" <span class=\"muted\">"+c[cat]+"</span></span>");
  }
  return out.join("");
}

// Accessible fallback: the same plotted points as a table, alphabetical by robot name.
function exTable(sel,st,fx,fy){
  const xl=exFieldLabel(fx),yl=exFieldLabel(fy);
  const head="<thead><tr><th>"+esc(t("robot"))+"</th><th>"+esc(t("col_maker"))+"</th><th>"+esc(t("category"))+"</th><th>"+esc(xl)+"</th><th>"+esc(yl)+"</th></tr></thead>";
  const rows=sel.points.slice().sort(function(a,b){
    const an=String(a.r.name||"").toLowerCase(),bn=String(b.r.name||"").toLowerCase();
    if(an<bn)return -1;if(an>bn)return 1;
    const ai=String(a.r.id),bi=String(b.r.id);
    return ai<bi?-1:ai>bi?1:0;
  });
  if(!rows.length)return head+"<tbody><tr><td colspan=\"5\" class=\"muted\">"+esc(t("ex_none"))+"</td></tr></tbody>";
  let body="";
  for(let i=0;i<rows.length;i++){
    const p=rows[i],r=p.r;
    body+="<tr"+(st.focus===r.id?' class="exfocus"':"")+"><td><a href=\"robot.html?id="+encodeURIComponent(r.id)+"\">"+esc(r.name)+"</a></td><td class=\"small\">"+esc(r.manufacturer||"—")+"</td><td class=\"small\">"+esc(tv(r.category||""))+"</td><td class=\"num\">"+esc(exFmt(p.x))+pvBadge(r,st.x)+"</td><td class=\"num\">"+esc(exFmt(p.y))+pvBadge(r,st.y)+"</td></tr>";
  }
  return head+"<tbody>"+body+"</tbody>";
}

function exCountsHTML(sel,st,fx,fy){
  const xl=t(fx.label),yl=t(fy.label);
  let h="<b>"+esc(t("ex_count_line",{plotted:sel.plotted,missing:sel.missing}))+"</b>";
  h+=" <span class=\"muted\">— "+esc(t("ex_count_detail",{total:sel.total,mx:sel.missingX,my:sel.missingY,x:xl,y:yl}))+"</span>";
  if(st.log&&sel.nonPositive>0)h+=" <span class=\"muted\">· "+esc(t("ex_count_log",{n:sel.nonPositive}))+"</span>";
  return h;
}

function exTipHTML(p,fx,fy){
  const xl=exFieldLabel(fx),yl=exFieldLabel(fy);
  return "<b>"+esc(p.r.name)+"</b><br><span class=\"muted\">"+esc(p.r.manufacturer||"")+"</span><br>"+esc(xl)+": "+esc(exFmt(p.x))+"<br>"+esc(yl)+": "+esc(exFmt(p.y));
}

// Everything the page renders for one state: counts, legend, SVG and table.
function exView(robots,st,fields){
  const fx=exField(fields,st.x),fy=exField(fields,st.y);
  const sel=exSelect(robots,st);
  let counts=exCountsHTML(sel,st,fx,fy);
  if(st.focus){
    let fr=null;
    for(let i=0;i<robots.length;i++)if(robots[i].id===st.focus){fr=robots[i];break;}
    if(fr){
      const fn=LANG==="ko"&&fr.name_ko?fr.name_ko:fr.name;
      counts+=" <span class=\"exfocusnote\">"+esc(t("ex_focus_note",{name:fn,id:fr.id}))+(st.focusFrom?" · "+esc(t("alias_moved_from",{old:st.focusFrom,id:fr.id})):"")+"</span>";
    }
  }
  return {
    state:st,fx:fx,fy:fy,sel:sel,
    counts:counts,
    legend:exLegend(sel),
    chart:sel.plotted?exScatter(sel,st,fx,fy):"<p class=\"muted\">"+esc(t("ex_none"))+"</p>",
    table:exTable(sel,st,fx,fy)
  };
}

// Hover tooltip: name, maker and the two values; the click target is the <a> around each point.
function exBindTip(wrap,tip,points,st,fx,fy){
  if(!wrap||!tip)return;
  const byId={};
  for(let i=0;i<points.length;i++)byId[points[i].r.id]=points[i];
  tip.hidden=true;
  wrap.onmousemove=function(e){
    let el=e.target||null,id=null;
    while(el&&el!==wrap){
      if(el.getAttribute){id=el.getAttribute("data-id");if(id)break;}
      el=el.parentNode||null;
    }
    if(!id||!byId[id]){tip.hidden=true;return;}
    tip.innerHTML=exTipHTML(byId[id],fx,fy);
    tip.hidden=false;
    const rc=wrap.getBoundingClientRect?wrap.getBoundingClientRect():{left:0,top:0};
    const w=wrap.clientWidth||640;
    const left=(e.clientX-rc.left)+14,top=(e.clientY-rc.top)+14;
    tip.style.left=Math.max(0,Math.min(left,Math.max(0,w-230)))+"px";
    tip.style.top=top+"px";
  };
  wrap.onmouseleave=function(){tip.hidden=true;};
}

// Page wiring: fill the selects from the fields the data supports, read/write the URL state and
// redraw on every change.
function exInit(){
  const byId=function(id){return document.getElementById(id);};
  if(!byId||!byId("exx")||!byId("exchart"))return;
  loadData().then(function(d){return aliasLoad().then(function(al){return {d:d,al:al};});}).then(function(o){
    const d=o.d,al=o.al;
    const robots=d.robots,fields=exFields(robots);
    const sx=byId("exx"),sy=byId("exy"),sc=byId("excat"),lg=byId("exlog");
    sx.innerHTML=exFieldOptions(fields);
    sy.innerHTML=exFieldOptions(fields);
    sc.innerHTML=exCatOptions(robots);
    const st0=exState(location.search,fields);
    const ft=exFocusTarget(exFocus(location.search),robots,al);
    sx.value=st0.x;sy.value=st0.y;sc.value=st0.cat||"";lg.checked=!!st0.log;
    function render(){
      const st={x:sx.value,y:sy.value,cat:sc.value,log:!!lg.checked,focus:ft.id,focusFrom:ft.from};
      try{history.replaceState(null,"",location.pathname+exQuery(st));}catch(e){}
      const v=exView(robots,st,fields);
      byId("excount").innerHTML=v.counts;
      byId("exlegend").innerHTML=v.legend;
      byId("exchart").innerHTML=v.chart;
      byId("extable").innerHTML=v.table;
      const wrap=byId("exchartwrap");
      if(wrap){wrap.onmouseleave=function(){const tp=byId("extip");if(tp)tp.hidden=true;};}
      exBindTip(wrap,byId("extip"),v.sel.points,st,v.fx,v.fy);
    }
    sx.onchange=function(){if(sx.value===sy.value){const alt=fields.filter(f=>f.key!==sx.value)[0];if(alt)sy.value=alt.key;}render();};
    sy.onchange=function(){if(sy.value===sx.value){const alt=fields.filter(f=>f.key!==sy.value)[0];if(alt)sx.value=alt.key;}render();};
    sc.onchange=render;
    lg.onchange=render;
    render();
    const foot=byId("foot");if(foot)foot.innerHTML=footer(d.meta);
  }).catch(function(){
    const el=byId("exchart");if(el)el.innerHTML="<p class=\"muted\">"+esc(t("sf_error"))+"</p>";
  });
}
