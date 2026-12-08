// schema.org structured data (JSON-LD) for a robot page.
// A robot page is rendered from data/robots.json by script, so this runs once the record is
// known and writes one <script type="application/ld+json"> into the document head: search
// engines, feed readers and agents then get the same specs the page shows, with the same
// null-is-unknown rule (a value the record does not carry is left out, never guessed).
function robotJsonLd(r, siteBase) {
  if (!r || !r.id || !r.name) return null;
  const base = siteBase || (location.origin + location.pathname.replace(/[^/]*$/, ""));
  const url = base + "robot.html?id=" + encodeURIComponent(r.id);
  const props = [];
  const pv = (name, value, unit) => {
    if (value === null || value === undefined || value === "") return;
    const o = { "@type": "PropertyValue", name: name, value: value };
    if (unit) o.unitText = unit;
    props.push(o);
  };
  pv("country", r.country);
  pv("category", r.category);
  pv("locomotion", r.locomotion);
  pv("release year", r.release_year);
  pv("length", r.length_mm, "mm");
  pv("width", r.width_mm, "mm");
  pv("height", r.height_mm, "mm");
  pv("weight", r.weight_kg, "kg");
  pv("payload", r.payload_kg, "kg");
  pv("maximum speed", r.max_speed_mps, "m/s");
  pv("degrees of freedom", r.dof);
  pv("runtime", r.runtime_h, "h");
  pv("battery capacity", r.battery_wh, "Wh");
  pv("IP rating", r.ip_rating);
  pv("status", r.status);
  pv("verification", r.verification);
  const o = {
    "@context": "https://schema.org",
    "@type": "Product",
    name: r.name,
    identifier: r.id,
    brand: { "@type": "Brand", name: r.manufacturer },
    manufacturer: { "@type": "Organization", name: r.manufacturer },
    category: r.category,
    url: url,
    additionalProperty: props,
    isPartOf: { "@type": "WebSite", name: "Robot Catalog", url: base }
  };
  if (r.name_ko) o.alternateName = r.name_ko;
  if (r.summary) o.description = r.summary;
  return o;
}

function injectJsonLd(o, doc) {
  const d = doc || (typeof document !== "undefined" ? document : null);
  if (!o || !d || !d.head) return false;
  let s = d.getElementById("jsonld");
  if (!s) {
    s = d.createElement("script");
    s.type = "application/ld+json";
    s.id = "jsonld";
    d.head.appendChild(s);
  }
  s.textContent = JSON.stringify(o);
  return true;
}
