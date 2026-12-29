// Scale panel (issue #264): a schematic size silhouette vs a 1.7 m human reference on a 1 m grid.
// Built client-side from the record's own published dimensions (length_mm, width_mm, height_mm) —
// no image, no new data, no second robot (Compare #34 is owner-deferred). A dimension the maker
// does not publish is left out and nothing is estimated. The panel appears only when height_mm
// exists or both length_mm and width_mm exist; side and top views appear when all three exist.
// The figure is a schematic bounding box, not a photo, and nothing is scored or ranked.

const SCALE_HUMAN_MM=1700;
const SCALE_GRID_MM=1000;

// Positive finite number or null: a missing, zero or non-numeric value is not a dimension.
function scaleDim(v){return typeof v==="number"&&isFinite(v)&&v>0?v:null;}
function scaleDims(r){r=r||{};return {l:scaleDim(r.length_mm),w:scaleDim(r.width_mm),h:scaleDim(r.height_mm)};}
// The panel appears only when height_mm exists, or length_mm and width_mm both exist.
function scaleHasPanel(r){const d=scaleDims(r);return d.h!==null||(d.l!==null&&d.w!==null);}

// Display formatting only — the stored record value is never changed.
function scaleGroup(v){return String(Math.round(v)).replace(/\B(?=(\d{3})+(?!\d))/g,",");}
function scaleMm(v){return scaleGroup(v)+" mm";}

// Canvas (viewBox units), margins for the axis and dimension labels, and the human reference bar.
const SCALE_VIEW_W=360,SCALE_VIEW_H=210,SCALE_PAD_L=46,SCALE_PAD_T=28,SCALE_PAD_R=70,SCALE_PAD_B=28;
const SCALE_GAP_MM=280,SCALE_HUMAN_W_MM=220;

// One view: side (length × height), front (width × height), top (length × width) or a height-only
// bar when neither length nor width is published. Drawn in a single scale (mm → viewBox units)
// so the robot box, the 1 m grid and the 1.7 m human bar are all comparable.
function scaleView(kind,d){
  const showHuman=kind!=="top";
  const boxW=kind==="height"?0:(kind==="front"?d.w:kind==="top"?d.l:d.l);
  const boxH=kind==="top"?d.w:d.h;
  const humanX=boxW+SCALE_GAP_MM;
  // At least one full 1 m cell is always drawn so the grid stays visible for tiny robots.
  const worldW=Math.max(showHuman?boxW+SCALE_GAP_MM+SCALE_HUMAN_W_MM:boxW,SCALE_GRID_MM);
  const worldH=Math.max(showHuman?Math.max(boxH,SCALE_HUMAN_MM):boxH,SCALE_GRID_MM);
  const s=Math.min(SCALE_VIEW_W/worldW,SCALE_VIEW_H/worldH);
  const x0=SCALE_PAD_L,y0=SCALE_PAD_T+SCALE_VIEW_H;
  const X=mm=>x0+mm*s,Y=mm=>y0-mm*s;
  const vw=SCALE_PAD_L+SCALE_VIEW_W+SCALE_PAD_R,vh=SCALE_PAD_T+SCALE_VIEW_H+SCALE_PAD_B;

  const aria=kind==="side"?t("scale_aria_side",{l:scaleMm(d.l),h:scaleMm(d.h)})
    :kind==="front"?t("scale_aria_front",{w:scaleMm(d.w),h:scaleMm(d.h)})
    :kind==="top"?t("scale_aria_top",{l:scaleMm(d.l),w:scaleMm(d.w)})
    :t("scale_aria_height",{h:scaleMm(d.h)});
  const titleKey=kind==="side"?"scale_side":kind==="front"?"scale_front":kind==="top"?"scale_top":"scale_height_only";
  const dims=kind==="height"?t("scale_height_dims",{h:scaleMm(d.h)})
    :t("scale_dims",{a:scaleMm(kind==="front"?d.w:d.l),b:scaleMm(kind==="top"?d.w:d.h)});

  const parts=[];
  const gridMaxX=Math.floor(worldW/SCALE_GRID_MM+1e-9)*SCALE_GRID_MM;
  const gridMaxY=Math.floor(worldH/SCALE_GRID_MM+1e-9)*SCALE_GRID_MM;
  // 1 m grid
  for(let mm=0;mm<=gridMaxX+1e-6;mm+=SCALE_GRID_MM)
    parts.push(`<line class="sgrid" x1="${X(mm).toFixed(1)}" y1="${y0.toFixed(1)}" x2="${X(mm).toFixed(1)}" y2="${Y(worldH).toFixed(1)}"/>`);
  for(let mm=0;mm<=gridMaxY+1e-6;mm+=SCALE_GRID_MM)
    parts.push(`<line class="sgrid" x1="${x0.toFixed(1)}" y1="${Y(mm).toFixed(1)}" x2="${X(worldW).toFixed(1)}" y2="${Y(mm).toFixed(1)}"/>`);
  // floor axis
  parts.push(`<line class="saxis" x1="${x0.toFixed(1)}" y1="${y0.toFixed(1)}" x2="${X(worldW).toFixed(1)}" y2="${y0.toFixed(1)}"/>`);
  // 1 m grid labels in metres (0, 1 m, 2 m …)
  for(let mm=0;mm<=gridMaxX+1e-6;mm+=SCALE_GRID_MM){
    const k=mm/SCALE_GRID_MM;
    parts.push(`<text class="ssub" x="${X(mm).toFixed(1)}" y="${(y0+13).toFixed(1)}" text-anchor="middle">${esc(k===0?"0":t("scale_meter",{n:k}))}</text>`);
  }
  for(let mm=SCALE_GRID_MM;mm<=gridMaxY+1e-6;mm+=SCALE_GRID_MM){
    const k=mm/SCALE_GRID_MM;
    parts.push(`<text class="ssub" x="${(x0-5).toFixed(1)}" y="${(Y(mm)+3).toFixed(1)}" text-anchor="end">${esc(t("scale_meter",{n:k}))}</text>`);
  }
  // robot silhouette: a box from the two published dimensions, or a dashed height-only bar when
  // the horizontal dimension is not published (the bar's width is schematic, not a measurement).
  if(kind==="height"){
    parts.push(`<rect class="srobot sbar" x="${x0.toFixed(1)}" y="${Y(boxH).toFixed(1)}" width="14" height="${(boxH*s).toFixed(1)}" rx="4"/>`);
  }else{
    parts.push(`<rect class="srobot" x="${x0.toFixed(1)}" y="${Y(boxH).toFixed(1)}" width="${(boxW*s).toFixed(1)}" height="${(boxH*s).toFixed(1)}" rx="3"/>`);
  }
  // 1.7 m human reference bar (side/front/height views only)
  if(showHuman){
    parts.push(`<rect class="shuman" x="${X(humanX).toFixed(1)}" y="${Y(SCALE_HUMAN_MM).toFixed(1)}" width="${(SCALE_HUMAN_W_MM*s).toFixed(1)}" height="${(SCALE_HUMAN_MM*s).toFixed(1)}" rx="3"/>`);
    parts.push(`<text class="slbl" x="${(X(humanX+SCALE_HUMAN_W_MM)+4).toFixed(1)}" y="${(Y(SCALE_HUMAN_MM)+10).toFixed(1)}">${esc(t("scale_human_short"))}</text>`);
  }
  // dimension label in millimetres above the silhouette
  parts.push(`<text class="slbl" x="${x0.toFixed(1)}" y="${(Y(boxH)-5).toFixed(1)}">${esc(dims)}</text>`);

  const svg=`<svg class="scalesvg" viewBox="0 0 ${vw} ${vh}" width="${vw}" height="${vh}" role="img" aria-label="${esc(aria)}"><title>${esc(aria)}</title>${parts.join("")}</svg>`;
  return {kind:kind,titleKey:titleKey,aria:aria,dims:dims,svg:svg};
}

// The robot page's Scale panel. Empty string when the record carries neither height_mm nor both
// length_mm and width_mm, so the panel simply does not appear on those records.
function scalePanelHTML(r){
  if(!scaleHasPanel(r))return "";
  const d=scaleDims(r);
  const views=[];
  if(d.h!==null){
    if(d.l!==null)views.push(scaleView("side",d));
    else if(d.w!==null)views.push(scaleView("front",d));
    else views.push(scaleView("height",d));
  }
  if(d.l!==null&&d.w!==null)views.push(scaleView("top",d));
  const figs=views.map(v=>`<figure class="scalefig"><figcaption><b>${t(v.titleKey)}</b> <span class="small muted">${esc(v.dims)}</span></figcaption>${v.svg}</figure>`).join("");
  return `<div class="panel" id="scale"><h2>${t("scale_title")}</h2><p class="small muted" style="margin:0 0 8px">${t("scale_sub")}</p><div class="scalegrid">${figs}</div><p class="small muted" style="margin:8px 0 0">${t("scale_human")} · ${t("scale_grid")}</p><p class="small muted" style="margin:4px 0 0">${t("scale_note")}</p></div>`;
}
